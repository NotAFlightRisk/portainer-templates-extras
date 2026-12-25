"""arcane.json, a template registry for Arcane"""

import hashlib
import json

from model import SITE
from notes import filled_in

from stores import compose
from stores.portainer import REPO

NAME = "Arcane"
URL = f"{SITE}/arcane.json"
HOW_TO_ADD = "Templates --> Registries --> Add Registry"
AUTHOR = "NotAFlightRisk"
TAGS = {
    "Cloud": "storage",
    "Downloaders": "downloads",
    "File Sharing": "files",
    "Messaging": "notifications",
    "Project Management": "tasks",
    "Proxy": "reverse-proxy",
}

changeable = compose.changeable
asks = compose.asks


def tags(app):
    """Our categories as the tags Arcane's own templates use, wherever it has one"""
    found = [TAGS.get(c, c.lower().replace(" ", "-")) for c in app.categories]
    return [*dict.fromkeys(found)]


def template(app):
    contents = "".join(compose.files([app]).values())
    return {
        "id": app.slug,
        "name": app.name,
        "description": app.description,
        "version": f"1.0.{app.version}",
        "author": AUTHOR,
        "compose_url": f"{SITE}/{app.slug}/compose.yml",
        "env_url": f"{SITE}/{app.slug}/example.env",
        "documentation_url": f"{SITE}/{app.slug}",
        "icon_url": app.logo,
        "content_hash": hashlib.sha256(contents.encode()).hexdigest(),
        "tags": tags(app),
    }


def guide(app):
    return filled_in(app, compose.on_its_port(app), "its `.env`")


def files(apps):
    registry = {
        "$schema": "https://registry.getarcane.app/schema.json",
        "name": "Selfhosted Templates",
        "description": "Ready-to-run self-hosted apps that aren't in the usual lists",
        "version": f"1.0.{sum(app.version for app in apps)}",
        "author": AUTHOR,
        "url": REPO,
        "templates": [template(app) for app in apps],
    }
    return {"arcane.json": json.dumps(registry, indent=2, ensure_ascii=False) + "\n"}
