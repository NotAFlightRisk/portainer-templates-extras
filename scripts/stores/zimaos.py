"""An app store for ZimaOS, which is CasaOS's one with a file for everything instead of a zip"""

import hashlib
import json

from model import SITE
from rewrite import to_yaml

from stores import casaos, dokploy

NAME = "ZimaOS"
FOLDER = "zimaos"
URL = f"{SITE}/{FOLDER}/store.json"
HOW_TO_ADD = "App Store --> gear by Community store --> +"
RUNS = ("id", "main", "index", "port_map", "scheme", "icon", "title", "version")
LISTED = (
    "id",
    "title",
    "tagline",
    "category",
    "categories",
    "author",
    "developer",
    "architectures",
    "thumbnail",
    "version",
)
changeable, asks = casaos.changeable, casaos.asks


def skips(app):
    return casaos.skips(app, NAME)


def guide(app):
    return casaos.guide(app, NAME)


def where(app, file):
    return f"/apps/{casaos.identity(app)}/{file}"


def logo(app):
    """It won't load a picture from anywhere but a folder called assets"""
    return where(app, f"assets/{dokploy.logo(app)}")


def fingerprint(text):
    return hashlib.sha256(text.encode()).hexdigest()[:8]


def about(app):
    details = casaos.about(app, NAME)
    changes = {
        "icon": f"{SITE}/{FOLDER}{logo(app)}",
        "version": f"{details['version']}+{fingerprint(to_yaml(casaos.compose(app)))}",
        "categories": [details["category"].lower()],
    }
    return details | changes


def as_json(details):
    return json.dumps(details, indent=2, ensure_ascii=False) + "\n"


def app_files(app):
    """How it runs, which is the same everywhere, and what the store says about it"""
    details = about(app)
    extra = {key: details[key] for key in RUNS} | {"title": {"en_US": app.name}}
    runs = to_yaml(casaos.compose(app) | {"x-casaos": extra})
    only_runs = {*RUNS} - {"id", "title", "version"}
    meta = {key: value for key, value in details.items() if key not in only_runs}
    meta |= {"base_url": f"{SITE}/{FOLDER}", "min_memory": 0, "min_image_size": {}}
    composes = ["docker-compose.yml"]
    composes += [f"docker-compose.{kind}.yml" for kind in app.architectures]
    return dict.fromkeys(composes, runs) | {"meta.json": as_json(meta)}


def listed(app):
    details, found = about(app), app_files(app)
    return {key: details[key] for key in LISTED} | {
        "icon": logo(app),
        "compose_url": where(app, "docker-compose.yml"),
        "meta_url": where(app, "meta.json"),
        "content_hash": fingerprint("".join(found.values())),
    }


def files(apps):
    store = {
        "version": 2,
        "store_id": "selfhosted-templates",
        "name": "Selfhosted Templates",
        "description": "Self-hosted apps that are ready to run, and set up to keep your data",
        "maintainer": "NotAFlightRisk",
        "url": SITE,
    }
    index = {
        "version": 2,
        "app_count": len(apps),
        "base_url": f"{SITE}/{FOLDER}",
        "apps": [listed(app) for app in apps],
    }
    found = {"/store.json": as_json(store), "/index.json": as_json(index)}
    for app in apps:
        found |= {where(app, file): text for file, text in app_files(app).items()}
    return {f"{FOLDER}{path}": text for path, text in found.items()}
