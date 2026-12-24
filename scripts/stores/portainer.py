"""templates.json, which Portainer and Dockhand both read"""

import html
import json
import re

REPO = "https://github.com/NotAFlightRisk/selfhosted-templates"
MARKDOWN = re.compile(
    r"`([^`]+)`|(\{url\}(?:/[\w/?=-]*)?)|\[([^\]]+)\]\((https?://[^)\s\"]+)\)"
    r"|\*\*(.+?)\*\*|(?<!\w)_(.+?)_(?!\w)"
)


def to_html(text):
    """Already escaped Markdown as HTML, for the few things a note can have in it"""

    def tag(match):
        code, url, words, link, bold, italics = match.groups()
        if code or url:
            return f"<code>{code or url}</code>"
        if link:
            return f'<a href="{link}" target="_blank">{to_html(words)}</a>'
        return f"<b>{to_html(bold)}</b>" if bold else f"<i>{to_html(italics)}</i>"

    return MARKDOWN.sub(tag, text)


def listed(names):
    *most, last = names
    return f"{', '.join(most)} and {last}" if most else last


def inline(label):
    """A label as it'd read halfway through a sentence"""
    return label[0].lower() + label[1:] if label[1:2].islower() else label


def before_you_deploy(app):
    needed = [f"**{inline(s.label)}**" for s in app.settings if s.required]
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


def help_text(setting):
    """What the field's for, and how to make one if it's something nobody has lying around"""
    parts = [setting.help]
    if setting.recipe:
        kind, size = setting.recipe
        start = "Generate one" if setting.secret else "Pick a long one, or generate it"
        parts.append(f"{start} with: openssl rand -{kind} {size}")
    return " ".join(filter(None, parts))


def field(setting):
    """One line of the deploy form"""
    shown = {
        "name": setting.name,
        "label": f"{setting.label} (required)" if setting.required else setting.label,
    }
    if help_text(setting):
        shown["description"] = help_text(setting)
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
