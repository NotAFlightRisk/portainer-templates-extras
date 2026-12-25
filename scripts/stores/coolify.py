"""A compose file to paste into Coolify, which makes up each secret and picks the address"""

import re
from dataclasses import replace

from model import NAME as VARIABLE_NAME
from model import SITE, VARIABLE, strings, variables
from notes import filled_in
from rewrite import behind_proxy, swap, to_yaml

from stores.compose import comment, note

NAME = "Coolify"
HOW_TO_ADD = "New resource --> Docker Compose"
TAB = "Environment Variables"
ADDRESS = "http://<your-domain>"
KEYS = {
    "hex 16": "HEX_32",
    "hex 32": "HEX_64",
    "hex 64": "HEX_128",
    "base64 32": "REALBASE64_32",
    "base64 64": "REALBASE64_64",
    "base64 128": "REALBASE64_128",
}
ONLY_A_VARIABLE = re.compile(
    rf"^ +{VARIABLE_NAME}: \$\{{({VARIABLE_NAME})[^}}]*\}}$", re.MULTILINE
)


def path(app):
    return f"coolify/{app.slug}.yml"


def squashed(name):
    """Coolify splits its own variables on every _, so there can't be one in a name"""
    return re.sub(r"[\W_]", "", name).upper()


def made_up(setting):
    """The variable Coolify puts a new secret in, or None if it can't do that size"""
    recipe = setting.secret or (setting.password if setting.required else "")
    key = KEYS.get(recipe)
    return key and f"SERVICE_{key}_{squashed(setting.name)}"


def is_address(setting):
    """Whether it's a URL that Coolify fills in with the app's domain"""
    return setting.url and (setting.required or setting.default)


def reference(setting, web):
    """A setting the way Coolify wants it, where any words after a :? become the value"""
    if made_up(setting):
        return f"${{{made_up(setting)}}}"
    if is_address(setting):
        return setting.address(f"${{SERVICE_URL_{web}}}", f"${{SERVICE_FQDN_{web}}}")
    if setting.required:
        return f"${{{setting.name}:?}}"
    return f"${{{setting.name}:-{setting.default}}}"


def noticed(app, web):
    """Coolify only looks in environment, so its domain and every secret go in there"""
    secrets = [setting.name for setting in app.settings if made_up(setting)]
    services = {}
    for name, service in app.services.items():
        environment = service.get("environment") or {}
        found = [VARIABLE.finditer(text) for text in strings(environment)]
        there = {match[1] or match[4] for matches in found for match in matches}
        missing = variables({"services": {name: service}}).keys() - there
        extra = {key: f"${{{key}}}" for key in secrets if key in missing}
        environment = environment | extra
        if name == app.web.get("service"):
            environment = {f"SERVICE_URL_{web}_{app.web['port']}": None} | environment
        services[name] = service | ({"environment": environment} if environment else {})
    return app.compose | {"services": services}


def changeable(app):
    """Whatever it makes up gets another name, and an app's address isn't a setting at all"""
    return {
        setting.name: replace(setting, name=made_up(setting) or setting.name)
        for setting in behind_proxy(app).settings
        if made_up(setting) or not is_address(setting)
    }


def asks(app):
    return [s for s in app.settings if s.required and not (made_up(s) or s.url)]


def by_hand(app):
    """What's left for a person to do about each setting"""
    for setting in app.settings:
        if setting in asks(app):
            name = f"{setting.label}: fill in {setting.name} in {TAB}"
            yield f"{name} before you deploy. {setting.how_to_make}"
        elif setting.password and made_up(setting):
            name = made_up(setting)
            yield f"{setting.label}: Coolify makes one up, and it's {name} in {TAB}."


def guide(app):
    return filled_in(app, ADDRESS, TAB)


def labelled(text, settings):
    """Coolify shows whatever's after the # next to that variable"""
    labels = {made_up(setting) or setting.name: setting.label for setting in settings}
    return ONLY_A_VARIABLE.sub(
        lambda m: f"{m[0]} # {labels[m[1]]}" if m[1] in labels else m[0], text
    )


def compose_file(app):
    app = behind_proxy(app)
    web = squashed(app.web["service"]) if app.web else ""
    changes = {setting.name: reference(setting, web) for setting in app.settings}
    compose = swap(noticed(app, web), changes)
    top = [
        f"{app.name}, from {SITE}/{app.slug}",
        *note(app, ADDRESS, TAB),
        *by_hand(app),
    ]
    header = "\n#\n".join(comment(part) for part in top)
    return f"{header}\n\n{labelled(to_yaml(compose), app.settings)}"


def files(apps):
    return {path(app): compose_file(app) for app in apps}
