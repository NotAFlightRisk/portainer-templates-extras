"""Does what a platform does to our files before it starts them, for trying them out without it"""

import base64
import json
import re
import secrets
import tomllib
from urllib.parse import urlsplit

import yaml
from model import Loader, variables
from rewrite import to_yaml
from stores import coolify, dokploy
from stores.compose import quoted

STAND_IN = "smoke-test-only".ljust(32, "0")  # some apps want keys exactly 32 long
COOLIFY_KEY = re.compile(r"SERVICE_(HEX|REALBASE64)_(32|64|128)_[A-Z0-9]+")


def generate(kind, size):
    """What openssl rand would give you"""
    key = secrets.token_bytes(int(size))
    return key.hex() if kind == "hex" else base64.b64encode(key).decode()


def form_value(setting, address):
    if not setting.required:
        return setting.default
    if setting.url:
        return setting.address(address, urlsplit(address).hostname)
    return generate(*setting.recipe) if setting.recipe else STAND_IN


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


PLATFORMS = {"portainer": as_portainer, "dokploy": as_dokploy, "coolify": as_coolify}


def published(app):
    """An extra compose file that opens the web port, in place of the platform's proxy"""
    ports = [f"{app.web_port}:{app.web['port']}"]
    return json.dumps({"services": {app.web["service"]: {"ports": ports}}})


def write(app, platform, address, folder):
    """Everything docker compose up needs to start the app like that platform would"""
    compose, env = PLATFORMS[platform](app, address)
    (folder / "compose.yml").write_text(compose)
    (folder / ".env").write_text(env)
    if app.web and platform != "portainer":
        (folder / "compose.override.yml").write_text(published(app))
