"""templates.json, which Portainer and Dockhand both read"""

import html
import json
import re

from model import SITE
from notes import SETTINGS, filled_in, to_html

from stores import compose

NAME = "Portainer"
URL = f"{SITE}/templates.json"
HOW_TO_ADD = "Settings --> App Templates"
REPO = "https://github.com/NotAFlightRisk/selfhosted-templates"

changeable = compose.changeable
asks = compose.asks


def listed(names):
    *most, last = names
    return f"{', '.join(most)} and {last}" if most else last


def inline(label):
    """A label as it'd read halfway through a sentence"""
    return label[0].lower() + label[1:] if label[1:2].islower() else label


def before_you_deploy(app):
    needed = [f"**{inline(setting.label)}**" for setting in asks(app)]
    if not needed:
        return ""
    them = "them" if len(needed) > 1 else "it"
    return (
        f"Fill in the {listed(needed)} before you deploy, "
        f"since the stack won't start without {them}. "
    )


def docs(app):
    if not app.docs:
        return ""
    shown = app.docs.removeprefix("https://").removeprefix("www.")
    shown = re.split(r"/(?:blob|tree)/|#", shown)[0].rstrip("/")
    return f" Docs: [{shown}]({app.docs})"


def note(app):
    text = before_you_deploy(app) + "\n".join(app.paragraphs) + docs(app)
    shown = to_html(html.escape(text, quote=False)).replace("\n", "<br><br>")
    first = re.compile(r"(<code>\{url\}[^<]*</code>)")
    shown = first.sub(r"\1 (or whichever port you picked)", shown, count=1)
    return shown.replace("{url}", f"http://&lt;your-host&gt;:{app.web_port}")


def guide(app):
    return filled_in(app, compose.on_its_port(app), SETTINGS)


def field(setting):
    """One line of the deploy form"""
    shown = {
        "name": setting.name,
        "label": f"{setting.label} (required)" if setting.required else setting.label,
    }
    if setting.help or setting.recipe:
        shown["description"] = f"{setting.help} {setting.how_to_make}".strip()
    if setting.options:
        shown["select"] = [
            {"text": text, "value": value}
            | ({"default": True} if value == setting.default else {})
            for value, text in setting.options.items()
        ]
    elif setting.default:
        shown["default"] = setting.default
    return shown


def template(number, app):
    return {
        "id": number,
        "type": 3,
        "title": app.name,
        "name": app.slug,
        "description": f"{app.description} Source: {app.source}",
        "categories": app.categories,
        "platform": "linux",
        "logo": app.logo,
        "restart_policy": "unless-stopped",
        "env": [field(setting) for setting in app.settings if not setting.advanced],
        "note": note(app),
        "repository": {"url": REPO, "stackfile": f"apps/{app.slug}/compose.yml"},
    }


def files(apps):
    templates = [template(number, app) for number, app in enumerate(apps, start=1)]
    output = {"version": "3", "templates": templates}
    return {"templates.json": json.dumps(output, indent=2, ensure_ascii=False) + "\n"}
