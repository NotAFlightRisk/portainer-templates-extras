"""apps.json, with everything that the website shows about each app and platform"""

import html
import json

from notes import to_html
from stores import compose, skips, slug


def platform(store):
    return {
        "id": slug(store),
        "name": store.NAME,
        "url": getattr(store, "URL", None),
        "how_to_add": getattr(store, "HOW_TO_ADD", None),
    }


def field(setting):
    return {
        "name": setting.name,
        "label": setting.label,
        "help": setting.help,
        "how_to_make": setting.how_to_make,
        "default": setting.default,
        "options": setting.options,
        "required": setting.required,
        "advanced": setting.advanced,
        "secret": bool(setting.secret),
        "recipe": setting.recipe,
        "url": setting.url or None,
    }


def on(store, app):
    """What's different about an app on one platform, with its file if you paste that in"""
    if reason := skips(store, app):
        nothing = {"settings": {}, "asks": [], "guide": [], "file": None}
        return {"skip": reason, "address": None} | nothing
    return {
        "skip": None,
        "address": store.address(app) if hasattr(store, "address") else None,
        "settings": {
            name: {"name": setting.name, "default": setting.default}
            for name, setting in store.changeable(app).items()
        },
        "asks": [setting.name for setting in store.asks(app)],
        "guide": [to_html(html.escape(text, quote=False)) for text in store.guide(app)],
        "file": store.compose_file(app) if hasattr(store, "path") else None,
    }


def details(app, stores):
    return {
        "slug": app.slug,
        "name": app.name,
        "tagline": app.tagline,
        "description": app.description,
        "categories": app.categories,
        "source": app.source,
        "docs": app.docs or None,
        "logo": app.logo,
        "web": {"port": app.web_port, "path": app.web.get("path", "/")},
        "settings": [field(setting) for setting in app.settings],
        "compose": app.compose_text,
        "env": compose.env_file(app, compose.on_its_port(app)),
        "on": {slug(store): on(store, app) for store in stores},
    }


def files(apps, stores):
    output = {
        "platforms": [platform(store) for store in stores],
        "apps": [details(app, stores) for app in apps],
    }
    return {"apps.json": json.dumps(output, ensure_ascii=False) + "\n"}
