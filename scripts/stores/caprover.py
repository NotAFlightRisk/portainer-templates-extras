"""A list of apps for CapRover, which makes each service into an app of its own"""

import json
from dataclasses import replace
from functools import partial

from hostnames import renamed
from inside import environments, names, switches
from model import SITE, VARIABLE, volume_source
from notes import cant_change, filled_in
from rewrite import behind_proxy, each_string

NAME = "CapRover"
URL = f"{SITE}/caprover"
HOW_TO_ADD = "Apps --> Create App --> One-Click App"
SETTINGS = "its App Configs"
FOLDER = "caprover/v4"
APP, ROOT = "$$cap_appname", "$$cap_root_domain"
DOMAIN = f"{APP}.{ROOT}"
KEPT = ("image", "hostname", "cap_add", "entrypoint", "command")
CANT = {
    "user": "it has to run as a certain user, and CapRover can't do that",
    "shm_size": "it needs more shared memory than CapRover gives an app",
}
PASSWORD = (
    "The password's already on the form, so save it somewhere before you deploy it."
)
NEWER = "It needs CapRover 1.17 or newer."
NO_HOST = (
    "`host.docker.internal` won't work on CapRover, so use your server's IP address."
)
SLOW = (
    "Give it a few minutes after you deploy or update it, as CapRover doesn't open it "
    "until its first healthcheck."
)


def skips(app):
    if "caprover" in app.skip:
        return app.skip["caprover"]
    used = {key for service in app.services.values() for key in service}
    return next((reason for key, reason in CANT.items() if key in used), None)


def where(app):
    return f"{FOLDER}/apps/{app.slug}"


def called(app, service):
    """The app that you open gets the name you pick, and the rest have theirs on the end"""
    if service == app.web["service"]:
        return APP
    return f"{APP}-{service.removeprefix(f'{app.slug}-')}"


def host(app, service):
    return f"srv-captain--{called(app, service)}"


def blank(name):
    """What CapRover swaps for a field, closed off as some names start with another one"""
    return f"$$cap_{name.lower()}$$"


def on_form(setting):
    return not setting.advanced and not setting.is_address


def made_up(setting):
    """A new secret each time that the form's opened, where base64 is hex that decodes to enough"""
    kind, size = setting.recipe[0], int(setting.recipe[1])
    whole, left = divmod(size, 3)
    length = size * 2 if kind == "hex" else whole * 4 + left
    end = ("", "A==", "A=")[left] if kind == "base64" else ""
    return f"$$cap_gen_random_hex({length}){end}"


def changeable(app):
    """What's on the form, and anything else that a container has a variable of its own for"""
    app = behind_proxy(app)
    found = names(app)
    return {
        setting.name: replace(setting, name=found.get(setting.name, setting.name))
        for setting in app.settings
        if on_form(setting) or setting.name in found
    }


def asks(app):
    settings = behind_proxy(app).settings
    return [s for s in settings if on_form(s) and s.required and not s.recipe]


def resolved(app):
    """The app with no variables left in it, as CapRover only fills in its own"""
    app = behind_proxy(app)
    values = {setting.name: setting.default for setting in app.settings}
    for setting in app.settings:
        if setting.is_address:
            values[setting.name] = setting.address(f"http://{DOMAIN}", DOMAIN)
        elif on_form(setting):
            values[setting.name] = blank(setting.name)

    def filled(text):
        parts = [
            VARIABLE.sub(lambda m: values[m[1] or m[4]], p) for p in text.split("$$")
        ]
        return "$".join(parts)

    services = each_string(app.services, filled)
    for service, name, _, _ in switches(app):
        services[service]["environment"][name] = blank(name)
    app = replace(app, compose=app.compose | {"services": services})
    return renamed(app, partial(host, app))


def service(app, name):
    """The parts of a service that CapRover reads"""
    spec = app.services[name]
    found = {key: spec[key] for key in KEPT if key in spec}
    environment = spec.get("environment") or {}
    volumes = [
        f"{APP}-{volume.removeprefix(f'{app.slug}-')}"
        if volume_source(volume) in app.volumes
        else volume
        for volume in spec.get("volumes") or []
    ]
    about = {
        "environment": {k: v for k, v in environment.items() if v is not None},
        "volumes": volumes,
        "ports": spec.get("ports"),
        "depends_on": [called(app, other) for other in spec.get("depends_on") or []],
    }
    web = {"containerHttpPort": app.web["port"], "websocketSupport": True}
    extra = web if name == app.web["service"] else {"notExposeAsWebApp": True}
    return found | {k: v for k, v in about.items() if v} | {"caproverExtra": extra}


def field(app, setting, name):
    """A box on the form, as it hasn't got anything but text ones"""
    options = [
        f"`{value}` ({text})" for value, text in setting.options.items() if value
    ]
    hints = [
        setting.help,
        f"It can be {' or '.join(options)}." if options else "",
        f"This is `{name}` in the notes." if f"`{setting.name}`" in app.note else "",
    ]
    made = setting.required and setting.recipe
    needed = {"validRegex": "/.+/"} if setting.required or setting.default else {}
    return {
        "id": blank(setting.name),
        "label": setting.label,
        "defaultValue": made_up(setting) if made else setting.default,
        "description": " ".join(filter(None, hints)),
    } | needed


def form(app):
    changes, app = changeable(app), behind_proxy(app)
    fields = [
        field(app, setting, changes[setting.name].name)
        for setting in app.settings
        if on_form(setting)
    ]
    for _, name, setting, word in switches(app):
        hint = f"Set this to `{word}` if you fill in the {changes[setting].label}."
        about = {"id": blank(name), "label": name, "defaultValue": ""}
        fields.append(about | {"description": hint})
    return fields


def needs_newer(app):
    """Whether it changes what a container runs, which older ones get wrong"""
    used = {key for spec in app.services.values() for key in spec}
    return bool(used & {"command", "entrypoint"})


def slow(app):
    """Whether we speed its image's own healthcheck up, which CapRover takes no notice of"""
    checks = [spec.get("healthcheck", {}) for spec in app.services.values()]
    return any("interval" in check and "test" not in check for check in checks)


def passwords(app):
    return [s for s in app.settings if s.password and s.required and s.recipe]


def https(app, address):
    """What to change after switching HTTPS on, as CapRover does that once an app's running"""
    shown = address.removeprefix("http://").split(".")[0]
    found = [
        f"`{name}` in `{called(app, service).replace(APP, shown)}`"
        for service, name, text in environments(resolved(app))
        if f"http://{DOMAIN}" in text
    ]
    where = f"{SETTINGS}. That's {' and '.join(found)}"
    return [f"If you turn on HTTPS, change the address in {where}."] if found else []


def notes(app, address):
    found = names(behind_proxy(app))
    on_there = found | {s.name: s.name for s in app.settings if on_form(s)}
    hosts = any("extra_hosts" in spec for spec in app.services.values())
    return [
        *filled_in(app, address, SETTINGS, found),
        *cant_change(behind_proxy(app), NAME, on_there),
        *https(app, address),
        *([NO_HOST] if hosts else []),
        *([SLOW] if slow(app) else []),
    ]


def before(app):
    """What to know before you deploy it"""
    return [
        *([PASSWORD] if passwords(app) else []),
        *([NEWER] if needs_newer(app) else []),
    ]


def guide(app):
    return [*before(app), *notes(app, "http://<app-name>.<your-domain>")]


def template(app):
    saved = [f"{s.label}: `{blank(s.name)}`" for s in passwords(app)]
    ready, docs = resolved(app), app.docs or app.source
    return {
        "captainVersion": 5 if needs_newer(app) else 4,
        "services": {called(app, name): service(ready, name) for name in app.services},
        "caproverOneClickApp": {
            "displayName": app.name,
            "isOfficial": False,
            "description": app.tagline,
            "documentation": docs,
            "variables": form(app),
            "instructions": {
                "start": "\n\n".join([app.description, *before(app), f"Docs: {docs}"]),
                "end": "\n\n".join([*saved, *notes(app, f"http://{DOMAIN}")]),
            },
        },
    }


def files(apps):
    listed = [
        {
            "name": app.slug,
            "displayName": app.name,
            "description": app.tagline,
            "isOfficial": False,
            "logoUrl": app.logo,
        }
        for app in apps
    ]
    found = {f"{FOLDER}/list": {"oneClickApps": listed}}
    found |= {where(app): template(app) for app in apps}
    return {
        path: json.dumps(about, indent=2, ensure_ascii=False) + "\n"
        for path, about in found.items()
    }
