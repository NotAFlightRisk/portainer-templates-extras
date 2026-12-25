"""An app store for Runtipi, which makes the secrets up and keeps data in each app's folder"""

import json
from urllib.parse import urlsplit

from model import SITE, defaulted
from notes import filled_in
from rewrite import in_folders, off_its_port, swap, to_yaml

NAME = "Runtipi"
URL = f"{SITE}/runtipi.git"
HOW_TO_ADD = "Settings --> App Stores --> Add appstore"
ADDRESS, HOST = "${APP_PROTOCOL}://${APP_DOMAIN}", "${APP_HOST}"
DATA = "${APP_DATA_DIR}/data"
LONGEST = 32  # in bytes, as its secrets are all SHA-256 hashes
FILLED_IN = (
    "Runtipi fills in the address itself, so skip any bits about setting it. It uses your"
    " server's IP address, or the app's domain if you give it one, so open it on that."
)
CATEGORIES = {
    "AI": "ai",
    "Automation": "automation",
    "Books": "books",
    "Database": "data",
    "Development": "development",
    "Finance": "finance",
    "Home Automation": "automation",
    "Media": "media",
    "Music": "music",
    "Networking": "network",
    "Security": "security",
    "Social": "social",
    "Video": "media",
}


def skips(app):
    return app.skip.get("folders")


def folder(app):
    return f"apps/{app.slug}"


def made_up(setting):
    """Whether Runtipi can make it, though apps that use the same name get the same secret"""
    return bool(
        setting.secret
        and setting.recipe
        and int(setting.recipe[1]) <= LONGEST
        and not setting.bare
    )


def changeable(app):
    """Everything on its form, which leaves out the secrets that it makes"""
    return {
        setting.name: setting
        for setting in off_its_port(app).settings
        if not (made_up(setting) or setting.is_address)
    }


def asks(app):
    return [setting for setting in changeable(app).values() if setting.required]


def guide(app):
    address = f"http://<your-host>:{app.web_port}"
    notes = filled_in(app, address, "its settings", kept_in="folder")
    return [FILLED_IN, *notes] if any(s.is_address for s in app.settings) else notes


def field(app, setting):
    """A setting on the form, or a secret that Runtipi makes and leaves off it"""
    about = {"env_variable": setting.name, "label": setting.label}
    if made_up(setting):
        kind, size = setting.recipe
        length = int(size) * (2 if kind == "hex" else 1)
        return about | {"type": "random", "encoding": kind, "min": length}
    # The notes go by a setting's name, and the form only has its label
    name = f"This is {setting.name} in the notes." if setting.name in app.note else ""
    about["type"] = "password" if setting.secret or setting.password else "text"
    about["required"] = setting.required
    if hint := " ".join(filter(None, [setting.help, setting.how_to_make, name])):
        about["hint"] = hint
    if setting.default:
        about["default"] = setting.default
    if setting.options:
        about["options"] = [
            {"value": value, "label": text} for value, text in setting.options.items()
        ]
    return about


def config(app):
    settings = sorted(off_its_port(app).settings, key=lambda s: s.advanced)
    image = defaulted(app.services[app.web["service"]]["image"])
    return {
        "$schema": "https://schemas.runtipi.io/v2/app-info.json",
        "id": app.slug,
        "available": True,
        "name": app.name,
        "tipi_version": app.version,
        "version": image.rpartition(":")[2],
        "short_desc": app.tagline,
        "author": urlsplit(app.source).path.split("/")[1],
        "source": app.source,
        "website": f"{SITE}/{app.slug}",
        "categories": [
            *dict.fromkeys(CATEGORIES.get(c, "utilities") for c in app.categories)
        ],
        "port": int(app.web_port),
        "url_suffix": app.web.get("path", ""),
        "supported_architectures": app.architectures,
        "exposable": True,
        "dynamic_config": True,
        "force_pull": True,
        "form_fields": [field(app, s) for s in settings if not s.is_address],
    }


def compose_file(app):
    app = in_folders(off_its_port(app), DATA)
    addresses = {
        setting.name: setting.address(ADDRESS, HOST)
        for setting in app.settings
        if setting.is_address
    }
    compose = swap(app.compose, addresses)
    main = {"is_main": True, "internal_port": app.web["port"]}
    compose["services"][app.web["service"]]["x-runtipi"] = main
    return to_yaml(compose | {"x-runtipi": {"schema_version": 2, "overrides": []}})


def description(app):
    docs = [f"Docs: {app.docs}"] if app.docs else []
    return "\n\n".join([app.description, *guide(app), *docs]) + "\n"


def files(apps):
    """These go in a git repo of their own, along with a logo.jpg for each app from logos.py"""
    found = {}
    for app in apps:
        found |= {
            f"{folder(app)}/config.json": json.dumps(
                config(app), indent=2, ensure_ascii=False
            )
            + "\n",
            f"{folder(app)}/docker-compose.yml": compose_file(app),
            f"{folder(app)}/metadata/description.md": description(app),
        }
        found |= {f"{folder(app)}/data/{volume}/.gitkeep": "" for volume in app.volumes}
    return found
