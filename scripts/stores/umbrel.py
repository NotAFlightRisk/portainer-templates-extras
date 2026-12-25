"""An app store for Umbrel, which makes the secrets up and has every app on the same network"""

import hashlib
import re
from dataclasses import replace
from functools import partial

from hostnames import renamed
from model import NAME as VARIABLE_NAME
from model import SITE, VARIABLE, defaulted
from notes import filled_in
from rewrite import behind_proxy, in_folders, swap, to_yaml

NAME = "Umbrel"
URL = f"{SITE}/umbrel.git"
HOW_TO_ADD = "App Store --> three dots --> Community App Stores"
SETTINGS = "its environment variables"
ID = "selfhosted"
ADDRESS, HOST = (
    "http://${DEVICE_DOMAIN_NAME}:${APP_PROXY_PORT}",
    "${DEVICE_DOMAIN_NAME}",
)
DATA = "${APP_DATA_DIR}/data"
OWNER = "1000:1000"
LONGEST_NOTE = 300
ISSUES = "https://github.com/NotAFlightRisk/selfhosted-templates/issues"
PASSWORD = "Umbrel makes up the password, and shows you it when you open the app."
LOCKED = (
    "Umbrel asks for your Umbrel password before it opens an app. To let other people or other"
    " apps in, right-click its icon, open Settings and turn off **Require Umbrel login**."
)
WHERE = " Its environment variables are in there too, under Advanced."
NO_PI = "It only runs on Intel and AMD, so not on a Raspberry Pi."
CATEGORIES = {
    "AI": "ai",
    "Automation": "automation",
    "Books": "media",
    "Chat": "social",
    "Database": "developer",
    "Development": "developer",
    "Finance": "finance",
    "Home Automation": "automation",
    "Media": "media",
    "Music": "media",
    "Networking": "networking",
    "Social": "social",
    "Video": "media",
}
EXPORTS = """\
secret() {
  for part in 1 2; do derive_entropy "${app_entropy_identifier}-$1-$part"; done |
    tr -d '\\n' | head -c "$2"
}
"""
HOOK = """\
#!/bin/sh
# Umbrel owns every folder, and these need to be somebody else's
set -eu
give() {
  folder="${APP_DATA_ROOT:-$APP_DATA_DIR/data}/$1"
  mkdir -p "$folder"
  [ "$(stat -c %u:%g "$folder")" = "$2" ] || chown -R "$2" "$folder"
}
"""


def skips(app):
    return app.skip.get("folders")


def folder(app):
    return f"{ID}-{app.slug}"


def port(app):
    """A 2 in front of the usual one, as something in Umbrel's own store has half of those"""
    usual = int(app.web_port)
    return usual if usual > 9999 else 20000 + usual


def container(app, service):
    return f"{folder(app)}_{service}_1"


def alias(app, service):
    """Where the app's own services look for it, as Umbrel has every app on one network"""
    return f"{folder(app)}-{service}"


def made_up(setting):
    return bool(setting.secret and setting.recipe and not setting.bare)


def is_address(setting):
    return bool(setting.url and (setting.required or setting.default))


def is_password(setting):
    return bool(setting.password and setting.required)


def value(setting):
    """What a setting is until somebody changes it, as there's no form to ask them on"""
    if made_up(setting):
        return f"${{{setting.name}}}"
    if is_address(setting):
        return setting.address(ADDRESS, HOST)
    return "${APP_PASSWORD}" if setting.required else setting.default


def found_in(app):
    """{setting: {variable: [service]}} for the ones that are all there is in a variable"""
    settings, found = {setting.name for setting in app.settings}, {}
    for service, spec in app.services.items():
        for name, text in (spec.get("environment") or {}).items():
            match = VARIABLE.fullmatch(f"${name}" if text is None else str(text))
            setting = match and (match[1] or match[4])
            if setting in settings and match[2] != ":+":
                found.setdefault(setting, {}).setdefault(name, []).append(service)
    return found


def changeable(app):
    """Umbrel changes a container's own variables, so they go by the names that it has for them"""
    app = behind_proxy(app)
    login, found = app.login.get("password"), found_in(app)
    return {
        setting.name: replace(setting, name=next(iter(found[setting.name])))
        for setting in app.settings
        if setting.name in found
        and not made_up(setting)
        and (setting.name == login or not is_password(setting))
    }


def asks(_):
    return []


def address(app):
    return f"http://umbrel.local:{port(app)}"


def guide(app):
    changes = changeable(app)
    names = {name: next(iter(found)) for name, found in found_in(app).items()}
    notes = [
        re.sub(VARIABLE_NAME, lambda m: names.get(m[0], m[0]), text)
        for text in filled_in(app, address(app), SETTINGS)
    ]
    stuck = [
        f"`{setting.name}` can't be changed on Umbrel, so skip that bit."
        for setting in behind_proxy(app).settings
        if not setting.required
        and setting.name not in names
        and f"`{setting.name}`" in app.note
    ]
    moved = [
        f"`{setting.name}` starts out as `{setting.address(address(app), 'umbrel.local')}`,"
        " so change that if you open it on any other address."
        for setting in changes.values()
        if is_address(setting)
    ]
    password = [PASSWORD] if any(map(is_password, app.settings)) else []
    locked = LOCKED + (WHERE if changes else "")
    limits = [] if app.arm64 else [NO_PI]
    return [*password, *notes, *stuck, *moved, locked, *limits]


def compose_file(app):
    app = in_folders(behind_proxy(app), DATA)
    app = renamed(app, partial(alias, app))
    compose = swap(
        app.compose, {setting.name: value(setting) for setting in app.settings}
    )
    for name, service in compose["services"].items():
        image = service["image"]
        if image in app.digests:
            service["image"] = f"{image}@{app.digests[image]}"
        if len(app.services) > 1:
            service["networks"] = {"default": {"aliases": [alias(app, name)]}}
    host = container(app, app.web["service"])
    proxy = {"environment": {"APP_HOST": host, "APP_PORT": app.web["port"]}}
    return to_yaml({"services": {"app_proxy": proxy} | compose["services"]})


def exports(app):
    """Shell that Umbrel runs before it starts the app, for the same secrets every time"""
    lines = []
    for setting in filter(made_up, app.settings):
        kind, size = setting.recipe
        length = int(size) * (2 if kind == "hex" else 1)
        encoded = " | base64 | tr -d '\\n'" if kind == "base64" else ""
        lines.append(
            f'export {setting.name}="$(secret {setting.name} {length}{encoded})"'
        )
    return EXPORTS + "\n".join([*lines, ""]) if lines else ""


def hook(app):
    """What gives each folder to whoever the app runs as"""
    lines = [
        f"give {name} {owner}\n" for name, owner in app.owner.items() if owner != OWNER
    ]
    return HOOK + "".join(lines) if lines else ""


def runs(app):
    """Everything that makes a difference to what's running"""
    files = {
        "docker-compose.yml": compose_file(app),
        "exports.sh": exports(app),
        "hooks/pre-start": hook(app),
    }
    return {path: text for path, text in files.items() if text}


def login(app):
    settings = {setting.name: setting for setting in app.settings}
    username, password = app.login.get("username", ""), app.login.get("password", "")
    found = {}
    if username:
        known = settings.get(username)
        found["defaultUsername"] = known.default if known else username
    if any(map(is_password, app.settings)):
        found["deterministicPassword"] = True
    elif password:
        found["defaultPassword"] = password
    return found


def suggested(app, setting, name, services):
    """A setting that people can change once the app's installed, with what's in it now"""
    label = setting.label if setting.label.endswith("?") else f"{setting.label}."
    note = f"{label} {setting.help}".strip()
    default = "made by Umbrel" if is_password(setting) else setting.default
    if is_address(setting):
        default = setting.address(address(app), "umbrel.local")
    about = {
        "name": name,
        "services": services,
        "default": default,
        "note": note if len(note) <= LONGEST_NOTE else label,
    }
    options = [option for option in setting.options if option]
    return about | ({"options": options} if options else {})


def switched_on(app, names):
    """Variables that wait for somebody to fill in a setting, which Umbrel can't do for them"""
    for service, spec in app.services.items():
        for name, text in (spec.get("environment") or {}).items():
            match = VARIABLE.fullmatch(str(text))
            if match and match[2] == ":+" and match[1] in names:
                note = f"Set this to {match[3]} once you've filled in {names[match[1]].name}."
                yield {"name": name, "services": [service], "default": "", "note": note}


def environment(app):
    names, proxied = changeable(app), behind_proxy(app)
    found = found_in(proxied)
    settings = [
        suggested(app, setting, name, services)
        for setting in proxied.settings
        if setting.name in names
        for name, services in found[setting.name].items()
    ]
    return settings + [*switched_on(proxied, names)]


def manifest(app, files):
    image = defaulted(app.services[app.web["service"]]["image"])
    tag, build = image.rpartition(":")[2], hashlib.sha256(repr(files).encode())
    category = next((CATEGORIES[c] for c in app.categories if c in CATEGORIES), "files")
    docs = [f"Docs: {app.docs}"] if app.docs else []
    return {
        "manifestVersion": 1.1,
        "id": folder(app),
        "name": app.name,
        "tagline": app.tagline,
        "icon": app.logo,
        "category": category,
        "version": f"{tag}-{build.hexdigest()[:7]}",
        "port": port(app),
        "path": app.web.get("path", ""),
        "description": "\n\n".join([app.description, *guide(app), *docs]),
        "developer": app.source.split("/")[3],
        "website": f"{SITE}/{app.slug}",
        "repo": app.source,
        "support": ISSUES,
        "gallery": [],
        "dependencies": [],
        "releaseNotes": "",
        **login(app),
        "storage": {"dataRoot": "data"},
        "environment": environment(app),
    }


def files(apps):
    """These go in a git repo of their own, next to the ones for Runtipi"""
    found = {
        "umbrel-app-store.yml": to_yaml({"id": ID, "name": "Selfhosted Templates"})
    }
    for app in apps:
        needed = runs(app)
        found |= {f"{folder(app)}/{path}": text for path, text in needed.items()}
        found[f"{folder(app)}/umbrel-app.yml"] = to_yaml(manifest(app, needed))
        found |= {f"{folder(app)}/data/{volume}/.gitkeep": "" for volume in app.volumes}
    return found
