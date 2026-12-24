"""templates.json, which Portainer and Dockhand both read"""

import html
import json
import re

REPO = "https://github.com/NotAFlightRisk/selfhosted-templates"
MARKDOWN = re.compile(
    r"`([^`]+)`|\[([^\]]+)\]\((https?://[^)\s\"]+)\)|\*\*(.+?)\*\*|(?<!\w)_(.+?)_(?!\w)"
)


def to_html(text):
    """Already escaped Markdown as HTML, for the four things a note can use"""

    def tag(match):
        code, words, link, bold, italics = match.groups()
        if code:
            return f"<code>{code}</code>"
        if link:
            return f'<a href="{link}" target="_blank">{to_html(words)}</a>'
        return f"<b>{to_html(bold)}</b>" if bold else f"<i>{to_html(italics)}</i>"

    return MARKDOWN.sub(tag, text)


def field(setting):
    """One line of the deploy form"""
    shown = {
        "name": setting.name,
        "label": f"{setting.label} (required)" if setting.required else setting.label,
    }
    if setting.help:
        shown["description"] = setting.help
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
        "note": "<br><br>".join(
            to_html(html.escape(text, quote=False)) for text in app.paragraphs
        ),
        "repository": {"url": REPO, "stackfile": f"apps/{app.slug}/compose.yml"},
    }


def files(apps):
    templates = [template(number, app) for number, app in enumerate(apps, start=1)]
    output = {"version": "3", "templates": templates}
    return {"templates.json": json.dumps(output, indent=2, ensure_ascii=False) + "\n"}
