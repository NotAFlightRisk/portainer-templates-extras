"""A compose file to paste into Coolify, which makes up each secret and picks the address"""

import re

from model import NAME as VARIABLE_NAME
from model import SITE, VARIABLE, strings
from rewrite import behind_proxy, swap, to_yaml
from stores.compose import comment, note

NAME = "Coolify"
WHERE = "under Environment Variables"
KEYS = {
    "hex 16": "HEX_32",
    "hex 32": "HEX_64",
    "hex 64": "HEX_128",
    "base64 32": "REALBASE64_32",
    "base64 64": "REALBASE64_64",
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
    """The variable that Coolify puts a new secret in, or None if it can't do that size"""
    recipe = setting.secret or (setting.password if setting.required else "")
    if recipe not in KEYS:
        return None
    return f"SERVICE_{KEYS[recipe]}_{squashed(setting.name)}"


def reference(setting, web):
    """A setting the way Coolify wants it, which takes any words after a :? as the value"""
    if made_up(setting):
        return f"${{{made_up(setting)}}}"
    if setting.url and (setting.required or setting.default):
        return setting.address(f"${{SERVICE_URL_{web}}}", f"${{SERVICE_FQDN_{web}}}")
    if setting.required:
        return f"${{{setting.name}:?}}"
    return f"${{{setting.name}:-{setting.proxied or setting.default}}}"


def with_secrets(service, secrets):
    """Coolify only makes up what it finds in environment, so list any others in there too"""
    environment = service.get("environment") or {}

    def named(node):
        return {m[1] or m[4] for text in strings(node) for m in VARIABLE.finditer(text)}

    unset = {name for name, value in environment.items() if value is None}
    missing = (named(service) | unset) - named(environment)
    lines = {name: f"${{{name}}}" for name in secrets if name in missing}
    return {**service, "environment": environment | lines} if lines else service


def with_domain(service, web, port):
    domain = {f"SERVICE_URL_{web}_{port}": None}
    return {**service, "environment": domain | (service.get("environment") or {})}


def by_hand(setting):
    """What's left for a person to do about a setting, if anything"""
    if setting.password and made_up(setting):
        return (
            f"{setting.label}: Coolify makes one up, it's {made_up(setting)} {WHERE}."
        )
    if setting.required and not (setting.url or made_up(setting)):
        needed = (
            f"{setting.label}: fill in {setting.name} {WHERE} before you deploy it."
        )
        return f"{needed} {setting.how_to_make}"
    return None


def labelled(text, settings):
    """Coolify shows whatever's after the # next to that variable"""
    labels = {made_up(setting) or setting.name: setting.label for setting in settings}
    return ONLY_A_VARIABLE.sub(
        lambda m: f"{m[0]} # {labels[m[1]]}" if m[1] in labels else m[0], text
    )


def compose_file(app):
    app = behind_proxy(app)
    web = squashed(app.web["service"]) if app.web else ""
    secrets = [setting.name for setting in app.settings if made_up(setting)]
    services = {
        name: with_secrets(service, secrets) for name, service in app.services.items()
    }
    if app.web:
        name = app.web["service"]
        services[name] = with_domain(services[name], web, app.web["port"])
    changes = {setting.name: reference(setting, web) for setting in app.settings}
    compose = swap(app.compose | {"services": services}, changes)
    top = [
        f"{app.name}, from {SITE}/{app.slug}",
        *note(app, "http://<your-domain>", WHERE.removeprefix("under ")),
        *filter(None, map(by_hand, app.settings)),
    ]
    header = "\n#\n".join(comment(part) for part in top)
    return f"{header}\n\n{labelled(to_yaml(compose), app.settings)}"


def files(apps):
    return {path(app): compose_file(app) for app in apps}
