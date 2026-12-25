"""A template source for Dokploy, which makes up each secret and picks the address itself"""

import json
from dataclasses import replace
from pathlib import PurePosixPath
from urllib.parse import urlsplit

from model import SITE
from notes import filled_in
from rewrite import behind_proxy, to_yaml

from stores.compose import env_file

NAME = "Dokploy"
URL = f"{SITE}/dokploy"
HOW_TO_ADD = "Create --> Template --> Template source"
HOST = "${main_domain}"
ALLOW_PORTS = "# dokploy: allow-host-ports\n"
TEMPLATE = """\
[variables]
main_domain = "${{domain}}"

[config]
env = ['''
{env}''']
"""
DOMAIN = """
[[config.domains]]
serviceName = "{service}"
port = {port}
host = "${{main_domain}}"
"""


def folder(app):
    return f"dokploy/blueprints/{app.slug}"


def logo(app):
    """Dokploy only loads logos from next to the template, so logos.py saves them there"""
    return "logo" + (PurePosixPath(urlsplit(app.logo).path).suffix or ".png")


def filled(setting):
    """A setting with its value in already, if Dokploy can work it out"""
    if setting.secret or (setting.required and setting.recipe):
        kind, size = setting.recipe
        value = f"${{hash:{int(size) * 2}}}" if kind == "hex" else f"${{base64:{size}}}"
    elif setting.url and (setting.required or setting.default):
        value = setting.address(f"http://{HOST}", HOST)
    else:
        value = setting.proxied
    if not value:
        return setting
    return replace(setting, default=value, secret="", password="", advanced=False)


def changeable(app):
    return {setting.name: setting for setting in behind_proxy(app).settings}


def asks(app):
    settings = map(filled, app.settings)
    return [setting for setting in settings if setting.required and not setting.default]


def guide(app):
    return filled_in(app, "http://<your-domain>", "its Environment tab")


def about(app):
    return {
        "id": app.slug,
        "name": app.name,
        "version": app.images[0].rpartition(":")[2],
        "description": app.description,
        "logo": logo(app),
        "links": {
            "github": app.source,
            "website": f"{SITE}/{app.slug}",
            "docs": app.docs or app.source,
        },
        "tags": [category.lower() for category in app.categories],
    }


def compose_file(app):
    marker = ALLOW_PORTS if any(s.get("ports") for s in app.services.values()) else ""
    return marker + to_yaml(app.compose)


def template(app):
    app = replace(app, settings=[filled(setting) for setting in app.settings])
    toml = TEMPLATE.format(env=env_file(app, f"http://{HOST}"))
    return toml + (DOMAIN.format(**app.web) if app.web else "")


def files(apps):
    listed = json.dumps([about(app) for app in apps], indent=2, ensure_ascii=False)
    found = {"dokploy/meta.json": listed + "\n"}
    for app in map(behind_proxy, apps):
        found[f"{folder(app)}/docker-compose.yml"] = compose_file(app)
        found[f"{folder(app)}/template.toml"] = template(app)
    return found
