"""The rules a schema can't say, each one a function that yields what's wrong with an app"""

import re
import string

from hostnames import looks_for, unclear
from model import split_port, variables, volume_source
from stores import umbrel

TAGGED_IMAGE = re.compile(r"[^\s@]+:(\$\{[^}]+\}|\w[\w.-]{0,127})")
SECRET_NAME = re.compile(
    r"PASSW(OR)?D|SECRET|TOKEN|AUTH_CODE|(^|_)(KEY|PASS)$", re.IGNORECASE
)
SLUG = re.compile(r"[a-z0-9][a-z0-9-]*")
PLATFORMS = [
    "portainer",
    "dockhand",
    "arcane",
    "dokploy",
    "coolify",
    "truenas",
    "docker-compose",
    "runtipi",
    "umbrel",
    "caprover",
    "zimaos",
    "casaos",
]
RAW_MARKUP = re.compile(r"</?\w[^>]*>|^\s*([-*+>]|#+|1\.) ", re.MULTILINE)
PLACEHOLDER = re.compile(r"\{\w*\}")
HOST_ACCESS = {"privileged", "devices", "cap_add"}
HOST_NAMESPACES = ("network_mode", "pid", "ipc")


def slugs(app):
    if not SLUG.fullmatch(app.slug):
        yield f"rename the folder, {app.slug} isn't all lowercase letters, numbers and dashes"
    if app.slug in PLATFORMS:
        yield f"rename the folder, /{app.slug} on the site is for the platform"


def notes(app):
    """Portainer shows anything fancier than bold, italics, code and links as it's typed"""
    if RAW_MARKUP.search(re.sub(r"`[^`]*`", "", app.note)):
        yield "note can only have **bold**, _italics_, `code` and [links](https://...) in it"


def options(app):
    for setting in app.settings:
        if setting.options and setting.default not in setting.options:
            yield f"{setting.name} defaults to {setting.default!r}, which isn't one of its options"


def addresses(app):
    """{url} is whatever address the app ends up on, which isn't up to the note"""
    if set(PLACEHOLDER.findall(app.note)) - ({"{url}"} if app.web else set()):
        yield "{url} is the only placeholder a note can have, and only if web is set"
    if app.web_port and f"<your-host>:{app.web_port}" in app.note:
        yield f"note has port {app.web_port} in it, write {{url}} for the address instead"


def kinds(app):
    """Platforms that fill a field in themselves have to know what goes in it"""
    for setting in app.settings:
        name, secret = setting.name, setting.secret or setting.password
        if bool(setting.secret) + bool(setting.password) + bool(setting.url) > 1:
            yield f"{name} can only be one of secret, password and url"
        elif SECRET_NAME.search(name) and not secret:
            yield f"{name} looks like a secret, so mark it as a secret or a password"
        elif setting.required and not (secret or setting.url):
            yield f"{name} is required, so mark it as a secret, a password or a url"
        if secret and setting.default and not (setting.advanced and secret == "chosen"):
            yield f"{name} is a secret, so it can't have a default"


def logins(app):
    settings = {setting.name: setting for setting in app.settings}
    for key in ("username", "password"):
        value = app.login.get(key, "")
        if value.isupper() and value not in settings:
            yield f"login.{key} is {value}, which isn't in settings"
    password = settings.get(app.login.get("password"))
    if password and not password.password:
        yield f"{password.name} is what people log in with, so mark it as a password"


def owners(app):
    for volume in app.owner:
        if volume not in app.volumes:
            yield f"owner has {volume}, but compose.yml has no volume called that"


def form(app):
    """Portainer sends every field on its form, even the ones left blank"""
    used = variables(app.compose)
    for setting in app.settings:
        name, operators = setting.name, {operator for operator, _ in used[setting.name]}
        if operators & {"", "-", "?", "+"}:
            yield f"write {name} as ${{{name}:-default}} or ${{{name}:?}} in compose.yml"
        if setting.advanced and setting.required:
            yield f"{name} is required, so it has to be on the form rather than advanced"
        if setting.bare and not setting.advanced:
            yield f"{name} has to stay unset, so mark it advanced to keep it off the form"
        if len({value for operator, value in used[name] if operator == ":-"}) > 1:
            yield f"{name} has more than one default in compose.yml"
        if any("$" in value for _, value in used[name]):
            yield f"{name} has another variable in its default, so give it a plain one"


def version(app):
    if "version" in app.compose:
        yield "has a top-level version key, drop it"


def images(app):
    for name, service in app.services.items():
        if "build" in service:
            yield f"{name} uses build, but it needs a published image"
        elif not TAGGED_IMAGE.fullmatch(str(service.get("image"))):
            yield f"{name} needs an image with a tag"


def names(app):
    for name, service in app.services.items():
        if "container_name" in service:
            yield f"{name} sets container_name, so the stack could only run once"


def restarts(app):
    for name, service in app.services.items():
        if service.get("restart") != "unless-stopped":
            yield f"{name} needs restart: unless-stopped"


def host_access(app):
    for name, service in app.services.items():
        risky = sorted(HOST_ACCESS & service.keys())
        risky += [key for key in HOST_NAMESPACES if service.get(key) == "host"]
        if risky:
            yield f"{name} asks for host access ({', '.join(risky)})"


def host_paths(app):
    for name, service in app.services.items():
        sources = [volume_source(volume) for volume in service.get("volumes") or []]
        if any(source.startswith((".", "~", "/")) for source in sources):
            yield f"{name} binds a host path, use a named volume"


def hostnames(app):
    """On platforms that rename the services, we have to know where one looks for another"""

    def sources(name):
        volumes = app.services.get(name, {}).get("volumes") or []
        return {volume_source(volume) for volume in volumes}

    for name, service in app.services.items():
        for other in service.get("depends_on") or []:
            if not (looks_for(service, other) or sources(name) & sources(other)):
                yield f"{name} waits for {other}, so put its hostname in environment, even if the image knows it already"
        for key, value in unclear(service, app.services.keys() - {name}).items():
            yield f"{name} has {key}: {value}, which could be a hostname. If so, put the port on the end, or else rename the service"


def ports(app):
    for name, service in app.services.items():
        for port in service.get("ports") or []:
            numbers = [] if isinstance(port, dict) else split_port(port)
            if len(numbers) != 2:
                yield f'{name} needs its ports written like "8080:80"'
            elif not all(n.isdigit() and 1 <= int(n) <= 65535 for n in numbers):
                yield f"{name} port {port} is out of range"


RULES = {
    "app.yml": [slugs, notes, addresses, options, kinds, logins, owners, form],
    "compose.yml": [
        version,
        images,
        names,
        restarts,
        host_access,
        host_paths,
        hostnames,
        ports,
    ],
}


def title_key(title):
    """Same squashing the main list dedupes on, so a clash here is a clash there"""
    return (
        title.translate(str.maketrans("", "", string.punctuation))
        .replace(" ", "")
        .lower()
    )


def doubles(apps, file, what, key):
    """Every app that has the same one of something as an app before it"""
    taken = {}
    for app in apps:
        first = taken.setdefault(key(app), app.slug)
        if first != app.slug:
            yield f"apps/{app.slug}/{file}", f"same {what} as apps/{first}"


def clashes(apps):
    """Apps the main list would take for the same one, or that Umbrel would give the same port"""
    names = doubles(apps, "app.yml", "name", lambda app: title_key(app.name))
    with_web = [app for app in apps if app.web]
    ports = doubles(with_web, "compose.yml", "port on Umbrel", umbrel.port)
    return [*names, *ports]


def check(apps):
    """Everything wrong with these apps, as (file, problem)"""
    return clashes(apps) + [
        (f"apps/{app.slug}/{file}", problem)
        for app in apps
        for file, rules in RULES.items()
        for rule in rules
        for problem in rule(app)
    ]
