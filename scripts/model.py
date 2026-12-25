"""Reads apps/, joining each app's app.yml and compose.yml into one App"""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent
APPS = ROOT / "apps"
SCHEMAS = ROOT / "scripts" / "schemas"
SITE = "https://selfhosted-templates.peng.ly"
NAME = r"[A-Za-z_][A-Za-z0-9_]*"
VARIABLE = re.compile(rf"(?<!\$)\$(?:\{{({NAME})(?:(:?[-?+])([^}}]*))?\}}|({NAME}))")
SHAPES = {"environment": dict, "ports": list, "volumes": list}
BOOL, MERGE, TEXT = (f"tag:yaml.org,2002:{kind}" for kind in ("bool", "merge", "str"))


def validator(name):
    schema = json.loads((SCHEMAS / name).read_text())
    return Draft202012Validator(schema, format_checker=FormatChecker())


APP_YML = validator("app.json")


class Loader(yaml.SafeLoader):
    """YAML where No is just a word, keys are always text and nothing's listed twice"""

    def compose_mapping_node(self, anchor):
        node = super().compose_mapping_node(anchor)
        seen = set()
        for key, _ in node.value:
            if not isinstance(key, yaml.ScalarNode) or key.tag == MERGE:
                continue
            if key.value in seen:
                raise yaml.MarkedYAMLError(
                    problem=f"{key.value} is listed twice", problem_mark=key.start_mark
                )
            seen.add(key.value)
            key.tag = TEXT
        return node


Loader.yaml_implicit_resolvers = {
    first: [(tag, pattern) for tag, pattern in resolvers if tag != BOOL]
    for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}
Loader.add_implicit_resolver(BOOL, re.compile(r"^(true|false)$"), "tf")


class Broken(Exception):
    """An app that won't load, with a (file, problem) for every reason why"""

    def __init__(self, path, problems):
        super().__init__(f"{path.parent.name}/{path.name}")
        where = f"apps/{path.parent.name}/{path.name}"
        self.problems = [(where, problem) for problem in problems]


@dataclass(frozen=True)
class Setting:
    """A variable from compose.yml, with what app.yml says about it"""

    name: str
    default: str
    required: bool
    label: str
    help: str = ""
    options: dict = field(default_factory=dict)
    secret: str = ""
    password: str = ""
    url: str = ""
    proxied: str = ""
    advanced: bool = False
    bare: bool = False

    @property
    def recipe(self):
        """What openssl rand needs to make one, or None if it has to come from a person"""
        made = self.secret or self.password
        return made.split() if made and made != "chosen" else None

    @property
    def how_to_make(self):
        """The command for one, if it's something nobody has lying around"""
        if not self.recipe:
            return ""
        kind, size = self.recipe
        start = "Generate one" if self.secret else "Pick a long one, or generate it"
        return f"{start} with: openssl rand -{kind} {size}"

    @property
    def is_address(self):
        """Whether it always has the app's address in it, and not only if somebody wants it to"""
        return bool(self.url and (self.required or self.default))

    def address(self, full, host):
        """The app's address the way this setting wants it"""
        if self.url == "host":
            return host
        return full + ("/" if self.default.endswith("/") else "")


@dataclass(frozen=True)
class App:
    slug: str
    name: str
    tagline: str
    description: str
    categories: list
    source: str
    logo: str
    note: str
    settings: list
    compose: dict
    compose_text: str
    docs: str = ""
    web: dict = field(default_factory=dict)
    login: dict = field(default_factory=dict)
    owner: dict = field(default_factory=dict)
    skip: dict = field(default_factory=dict)
    arm64: bool = True
    version: int = 1
    digests: dict = field(default_factory=dict)

    @property
    def services(self):
        return self.compose["services"]

    @property
    def images(self):
        return [defaulted(service["image"]) for service in self.services.values()]

    @property
    def architectures(self):
        return ["amd64", "arm64"] if self.arm64 else ["amd64"]

    @property
    def volumes(self):
        return [*(self.compose.get("volumes") or {})]

    @property
    def web_port(self):
        """The host port the web UI is on until somebody changes it, None if it hasn't got one"""
        if not self.web:
            return None
        return published(self.services[self.web["service"]])[self.web["port"]]

    @property
    def paragraphs(self):
        """The note, with the lines it's wrapped over joined back up"""
        parts = re.split(r"\n\s*\n", self.note.strip())
        return [" ".join(part.split()) for part in parts]


def strings(node):
    """Every string in a parsed compose file, so a variable in a comment doesn't count"""
    if isinstance(node, dict):
        return [text for value in node.values() for text in strings(value)]
    if isinstance(node, list):
        return [text for item in node for text in strings(item)]
    return [node] if isinstance(node, str) else []


def variables(compose):
    """{name: {(operator, value), ...}} for everything a parsed compose file asks for"""
    found = {}
    for text in strings(compose):
        for braced, operator, value, bare in VARIABLE.findall(text):
            found.setdefault(braced or bare, set()).add((operator, value))
    for service in compose["services"].values():
        for name, value in (service.get("environment") or {}).items():
            if value is None:
                found.setdefault(name, set()).add((None, ""))
    return found


def defaulted(text):
    """Compose text with every variable swapped for its default"""
    return VARIABLE.sub(lambda m: m[3] if m[2] in ("-", ":-") else "", text)


def split_port(port):
    """['8080', '80'] for "${APP_PORT:-8080}:80/tcp", with the defaults filled in"""
    return defaulted(str(port)).split("/")[0].split(":")[-2:]


def volume_source(volume):
    """What comes before the colon in "app-data:/data", or nothing if there isn't one"""
    if isinstance(volume, dict):
        return str(volume.get("source", ""))
    return volume.split(":")[0] if isinstance(volume, str) and ":" in volume else ""


def published(service):
    """{container port: host port} for everything a service opens up"""
    pairs = [split_port(port) for port in service.get("ports") or []]
    return {int(pair[1]): pair[0] for pair in pairs if pair[1:] and pair[1].isdigit()}


def read(path):
    try:
        found = yaml.load(path.read_text(), Loader)
    except FileNotFoundError:
        raise Broken(path, ["is missing"]) from None
    except yaml.YAMLError as err:
        raise Broken(path, [f"is not valid YAML ({err})"]) from None
    if not isinstance(found, dict):
        raise Broken(path, ["should be a list of keys and values"])
    return found


def read_compose(path):
    compose = read(path)
    services = compose.get("services")
    if not isinstance(services, dict) or not services:
        raise Broken(path, ["no services"])
    problems = [
        f"{name} is empty" for name, s in services.items() if not isinstance(s, dict)
    ] or [
        f"{name} needs its {key} as {'a list' if shape is list else 'NAME: value'}"
        for name, service in services.items()
        for key, shape in SHAPES.items()
        if not isinstance(service.get(key) or shape(), shape)
    ]
    if problems:
        raise Broken(path, problems)
    return compose


def read_details(path):
    details = read(path)
    problems = [f"{e.json_path}: {e.message}" for e in APP_YML.iter_errors(details)]
    if problems:
        raise Broken(path, problems)
    return details


def join(details, compose):
    """The settings in app.yml's order, once both files agree on what they are"""
    described, used = details.get("settings", {}), variables(compose)
    problems = [
        f"settings has {name}, but compose.yml never uses it"
        for name in described
        if name not in used
    ]
    problems += [
        f"settings needs {name}, as compose.yml uses it"
        for name in used
        if name not in described
    ]
    settings = [
        Setting(
            name,
            default=next((v for op, v in used[name] if op in ("-", ":-")), ""),
            required=any(op in ("?", ":?") for op, _ in used[name]),
            bare=any(op is None for op, _ in used[name]),
            **about,
        )
        for name, about in described.items()
        if name in used
    ]
    return settings, problems


def web_problems(web, services):
    if not web:
        return []
    service, port = web["service"], web["port"]
    if service not in services:
        return [f"web.service is {service}, but compose.yml has no service called that"]
    if port not in published(services[service]):
        return [
            f"web.port is {port}, but {service} doesn't publish that in compose.yml"
        ]
    return []


def load(folder):
    details = read_details(folder / "app.yml")
    compose = read_compose(folder / "compose.yml")
    settings, problems = join(details, compose)
    problems += web_problems(details.get("web"), compose["services"])
    if problems:
        raise Broken(folder / "app.yml", problems)
    return App(
        slug=folder.name,
        compose=compose,
        compose_text=(folder / "compose.yml").read_text(),
        **(details | {"settings": settings}),
    )


def load_all(folder=APPS):
    """Every app that loads, by name, and a (file, problem) for whatever's wrong with the rest"""
    apps, problems = [], []
    for path in sorted(path for path in folder.iterdir() if path.is_dir()):
        try:
            apps.append(load(path))
        except Broken as err:
            problems += err.problems
    return sorted(apps, key=lambda app: app.name.lower()), problems
