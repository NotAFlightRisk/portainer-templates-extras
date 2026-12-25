"""Does what a platform does to our files before it starts them, for trying them out without it"""

import base64
import json
import os
import re
import secrets
import subprocess
import tomllib
from urllib.parse import urlsplit

import yaml
from model import VARIABLE, Loader, variables, volume_source
from rewrite import to_yaml
from stores import caprover, casaos, coolify, dokploy, runtipi, truenas, umbrel
from stores.compose import quoted

STAND_IN = "smoke-test-only".ljust(32, "0")  # some apps want keys exactly 32 long
COOLIFY_KEY = re.compile(r"SERVICE_(HEX|REALBASE64)_(32|64|128)_[A-Z0-9]+")
CAPROVER_HEX = re.compile(r"\$\$cap_gen_random_hex\((\d+)\)")


def generate(kind, size):
    """What openssl rand would give you"""
    key = secrets.token_bytes(int(size))
    return key.hex() if kind == "hex" else base64.b64encode(key).decode()


def made_up(setting, address):
    if setting.url:
        return setting.address(address, urlsplit(address).hostname)
    return generate(*setting.recipe) if setting.recipe else STAND_IN


def form_value(setting, address):
    return made_up(setting, address) if setting.required else setting.default


def form_values(app, address):
    """What a deploy with the form left alone sends, standing in for required fields"""
    return {s.name: form_value(s, address) for s in app.settings if not s.advanced}


def as_portainer(app, address):
    """(compose file, .env) with the form's values in it"""
    values = form_values(app, address).items()
    return app.compose_text, "\n".join(f"{k}={quoted(v)}" for k, v in values)


def as_dokploy(app, address):
    """(compose file, .env) with the domain and the secrets it makes up"""
    files, folder = dokploy.files([app]), dokploy.folder(app)
    env = "\n".join(tomllib.loads(files[f"{folder}/template.toml"])["config"]["env"])
    env = env.replace(f"http://{dokploy.HOST}", address)
    env = env.replace(dokploy.HOST, urlsplit(address).hostname)
    env = re.sub(r"\$\{hash:(\d+)\}", lambda m: generate("hex", int(m[1]) / 2), env)
    env = re.sub(r"\$\{base64:(\d+)\}", lambda m: generate("base64", m[1]), env)
    return files[f"{folder}/docker-compose.yml"], env


def coolify_value(name, address):
    """What Coolify puts in one of its own variables, None if it's not one"""
    if key := COOLIFY_KEY.fullmatch(name):
        kind, size = key[1], int(key[2])
        return generate("hex", size / 2) if kind == "HEX" else generate("base64", size)
    if name.startswith("SERVICE_URL_"):
        return address
    return urlsplit(address).hostname if name.startswith("SERVICE_FQDN_") else None


def as_coolify(app, address):
    """(compose file, .env) with what Coolify makes up, all of it given to every container"""
    compose = yaml.load(coolify.files([app])[coolify.path(app)], Loader)
    environments = {
        name: {"environment": service.get("environment")}
        for name, service in compose["services"].items()
    }
    asked = {s.name: form_value(s, address) for s in app.settings if s.required}
    env = ""
    for name in variables({"services": environments}):
        if value := coolify_value(name, address) or asked.get(name):
            env += f"{name}={quoted(value)}\n"
    for service in compose["services"].values():
        service["env_file"] = ".env"
    return to_yaml(compose), env


def caprover_form(template, name):
    """(template, {variable: value}) once you've named it and hit Deploy, with the rest left alone"""
    template = json.loads(
        CAPROVER_HEX.sub(lambda m: secrets.token_hex(128)[: int(m[1])], template)
    )
    fields = template["caproverOneClickApp"]["variables"]
    values = {field["id"]: field["defaultValue"] for field in fields}
    blank = [f["id"] for f in fields if "validRegex" in f and not f["defaultValue"]]
    fields.insert(0, {"id": caprover.APP, "label": "App Name"})
    return template, {caprover.APP: name} | values | dict.fromkeys(blank, STAND_IN)


def as_caprover(app, address):
    """(compose file, empty .env) with every service under the name that it gets there"""
    text = caprover.files([app])[caprover.where(app)]
    text = text.replace(f"http://{caprover.DOMAIN}", address)
    text = text.replace(caprover.DOMAIN, urlsplit(address).hostname)
    template, values = caprover_form(text, app.slug)
    text = json.dumps(template["services"])
    for name, value in values.items():
        text = text.replace(name, json.dumps(value)[1:-1])
    services, volumes = json.loads(text), {}
    for name, spec in services.items():
        web = spec.pop("caproverExtra").get("containerHttpPort")
        spec["ports"] = spec.get("ports", []) + (
            [f"{app.web_port}:{web}"] if web else []
        )
        spec["networks"] = {"default": {"aliases": [f"srv-captain--{name}"]}}
        spec["restart"] = "unless-stopped"
        volumes |= {volume_source(v): {} for v in spec.get("volumes", [])}
    compose = {"services": services, "volumes": volumes}
    return to_yaml(compose).replace("$", "$$"), ""


def as_truenas(app, address):
    """(compose file, empty .env) with every blank filled in, like the website does it"""
    values = {s.name: made_up(s, address) for s in truenas.asks(app)}
    return VARIABLE.sub(lambda m: values[m[1]], truenas.compose_file(app)), ""


def runtipi_value(field, asked):
    """What Runtipi puts in a field, None if it leaves it out"""
    if field["type"] != "random":
        return asked.get(field["env_variable"], field.get("default"))
    size = field["min"]
    kind = field["encoding"]
    return generate(kind, size // 2 if kind == "hex" else size)


def as_runtipi(app, address):
    """(compose file, .env) with the form filled in, and what it knows about where the app is"""
    files, folder, url = runtipi.files([app]), runtipi.folder(app), urlsplit(address)
    asked = {s.name: form_value(s, address) for s in runtipi.asks(app)}
    env = {
        "APP_PROTOCOL": url.scheme,
        "APP_DOMAIN": url.netloc,
        "APP_HOST": url.hostname,
        "APP_DATA_DIR": ".",
    }
    for field in json.loads(files[f"{folder}/config.json"])["form_fields"]:
        if value := runtipi_value(field, asked):
            env[field["env_variable"]] = value
    lines = [f"{name}={value}" for name, value in env.items()]
    return files[f"{folder}/docker-compose.yml"], "\n".join(lines)


def exported(script):
    """{name: value} for what a script exports, with the bits of Umbrel's own that it needs"""
    umbrel_does = """app_entropy_identifier=smoke
derive_entropy() { printf %s "$1" | openssl dgst -sha256 -hmac smoke | sed 's/^.* //'; }
"""
    script = f"{umbrel_does}{script}\nenv -0"
    command = ["env", "-i", f"PATH={os.environ['PATH']}", "bash", "-euc", script]
    done = subprocess.run(command, capture_output=True, text=True, check=True)
    return dict(line.split("=", 1) for line in done.stdout.split("\0") if line)


def as_umbrel(app, address):
    """(compose file, .env) with the names it gives containers, so the ones in ours lead nowhere"""
    files, url, services = umbrel.runs(app), urlsplit(address), {}
    for name, spec in yaml.load(files["docker-compose.yml"], Loader)[
        "services"
    ].items():
        needs = spec.get("depends_on") or []
        others = [umbrel.container(app, other) for other in needs]
        if isinstance(needs, dict):
            others = dict(zip(others, needs.values(), strict=True))
        services[umbrel.container(app, name)] = spec | {"depends_on": others}
    proxy = services.pop(umbrel.container(app, "app_proxy"))["environment"]
    web = services[proxy["APP_HOST"]]
    web["ports"] = [*web.get("ports", []), f"{app.web_port}:{proxy['APP_PORT']}"]
    made = exported(files.get("exports.sh", ""))
    env = {
        "APP_DATA_DIR": ".",
        "APP_PASSWORD": generate("hex", 32),
        "DEVICE_DOMAIN_NAME": url.hostname,
        "APP_PROXY_PORT": url.port,
    }
    env |= {s.name: made[s.name] for s in app.settings if s.name in made}
    return to_yaml({"services": services}), "\n".join(
        f"{k}={v}" for k, v in env.items()
    )


def as_casaos(app, _):
    """(compose file, empty .env) with its data in here, which is the same on ZimaOS"""
    compose = casaos.compose_file(app).replace(casaos.DATA, "./data")
    return compose.replace("$TZ", "Europe/London"), ""


PLATFORMS = {
    "portainer": as_portainer,
    "dokploy": as_dokploy,
    "coolify": as_coolify,
    "caprover": as_caprover,
    "truenas": as_truenas,
    "runtipi": as_runtipi,
    "umbrel": as_umbrel,
    "casaos": as_casaos,
}
OPENS_ITS_PORT = {"dokploy", "coolify", "runtipi"}


def published(app):
    """An extra compose file that opens the web port, on platforms where ours doesn't"""
    ports = [f"{app.web_port}:{app.web['port']}"]
    return json.dumps({"services": {app.web["service"]: {"ports": ports}}})


def write(app, platform, address, folder):
    """Everything docker compose up needs to start the app like that platform would"""
    compose, env = PLATFORMS[platform](app, address)
    (folder / "compose.yml").write_text(compose)
    (folder / ".env").write_text(env)
    if app.web and platform in OPENS_ITS_PORT:
        (folder / "compose.override.yml").write_text(published(app))
