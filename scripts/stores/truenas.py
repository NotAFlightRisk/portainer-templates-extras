"""A compose file to paste into TrueNAS, with blanks for the website to fill in first"""

import re

from model import SITE, VARIABLE, defaulted
from notes import filled_in
from rewrite import Dumper, each_variable, to_yaml
from stores.compose import comment

NAME = "TrueNAS"
HOW_TO_ADD = "Discover Apps --> Custom App --> Install via YAML"
WHERE = "its YAML"
ADD = re.compile(rf"\b([Aa])dd `(\w+)(?:=|`[ \w]+`)([^`]+)` to {WHERE}")
MENTIONED = re.compile(r"`([A-Z][A-Z0-9_]*)(?:=([^`]+))?`")


class Quoted(Dumper):
    """Quotes anything with a blank in it, so whatever goes there can only be text"""

    def text(self, value):
        if VARIABLE.search(value):
            return self.represent_scalar("tag:yaml.org,2002:str", value, style='"')
        return super().text(value)


Quoted.add_representer(str, Quoted.text)


def path(app):
    return f"truenas/{app.slug}.yml"


def changeable(app):
    """None of them, as it's all in the YAML under the app's own names"""
    return {}


def asks(app):
    """What the website makes up or asks for, as TrueNAS has no form to do it on"""
    return [
        setting
        for setting in app.settings
        if setting.required or setting.secret or (setting.url and setting.default)
    ]


def blank(setting):
    """TrueNAS won't take a file with one of these still in it, unless it has a default"""
    needed = setting.required or setting.secret
    return f"${{{setting.name}{':?' if needed else f':-{setting.default}'}}}"


def written_in(app):
    """The app's services and volumes, with every setting that isn't a blank at its default"""
    blanks = {setting.name: blank(setting) for setting in asks(app)}

    def value(match):
        name = match[1] or match[4]
        if name not in blanks:
            return defaulted(match[0])
        return match[3] if match[2] == ":+" else blanks[name]

    compose = {k: v for k, v in app.compose.items() if not k.startswith("x-")}
    compose = each_variable(compose, value)
    for service in compose["services"].values():
        for name, text in (service.get("environment") or {}).items():
            if text is None:
                service["environment"][name] = blanks.get(name)
    return compose


def places(node, key=""):
    """(key, text) for every string in a compose file"""
    if isinstance(node, dict):
        return [found for name, item in node.items() for found in places(item, name)]
    if isinstance(node, list):
        return [found for item in node for found in places(item, key)]
    return [(key, node)] if isinstance(node, str) else []


def name_in_yaml(app, setting):
    """What the YAML calls a setting, as its own name isn't in there"""
    found = []
    for key, text in places(app.services):
        match = VARIABLE.fullmatch(text)
        if match and match[1] == setting:
            found.append(f"`{key}` = `{match[3]}`" if match[2] == ":+" else f"`{key}`")
        elif key == "image" and setting in text:
            found.append("the tag on its `image`")
    return " and ".join(dict.fromkeys(found)) or f"`{setting}`"


def guide(app):
    def named(match):
        value = f" = `{match[2]}`" if match[2] else ""
        return name_in_yaml(app, match[1]) + value

    def changed(match):
        change = "Change" if match[1] == "A" else "change"
        return f"{change} `{match[2]}` to `{match[3]}` in {WHERE}"

    paragraphs = filled_in(app, f"http://<your-truenas>:{app.web_port}", WHERE)
    return [MENTIONED.sub(named, ADD.sub(changed, text)) for text in paragraphs]


def compose_file(app):
    extra = {}
    if app.web:
        page = {"name": "Web UI", "scheme": "http", "host": "0.0.0.0"}
        page |= {"port": int(app.web_port), "path": app.web.get("path", "/")}
        extra["x-portals"] = [page]
    docs = [f"Docs: {app.docs}"] if app.docs else []
    extra["x-notes"] = "\n\n".join([*guide(app), *docs]) + "\n"
    header = comment(f"{app.name}, from {SITE}/{app.slug}")
    return f"{header}\n\n{to_yaml(written_in(app) | extra, Quoted)}"


def files(apps):
    return {path(app): compose_file(app) for app in apps}
