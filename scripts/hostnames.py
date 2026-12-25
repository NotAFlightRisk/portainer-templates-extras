"""Finds where an app's services look for each other, as some platforms rename them all"""

import re
from dataclasses import replace

LOOKED_IN = ("environment", "command", "entrypoint")
HOST = re.compile(r"(host|^backend)$", re.IGNORECASE)
NOT_A_HOST = re.compile(r"(name|user|database|db|type|dialect)$", re.IGNORECASE)
LOGIN = r"(?:\$\{[^}]*\}|[^\s/@])*@"


def address(names):
    """Matches those names in a URL, after host=, or with a port on the end"""
    name = f"(?:{'|'.join(map(re.escape, names))})"
    return re.compile(
        rf"(?:(?:(?<=//)|(?<=@)|(?i:(?<=host=))){name}(?=[:/;\s]|$)"
        rf"|(?<![\w.:/@-]){name}(?=:\d))(?!{LOGIN})"
    )


def pointed_at(service, hosts):
    """A service with hosts[name] wherever it looks for one of those"""
    found = address(hosts)

    def changed(node, key=""):
        if isinstance(node, dict):
            return {name: changed(value, name) for name, value in node.items()}
        if isinstance(node, list):
            return [changed(item) for item in node]
        if HOST.search(key) and node in hosts:
            return hosts[node]
        return found.sub(lambda m: hosts[m[0]], node) if isinstance(node, str) else node

    return service | {key: changed(service[key]) for key in LOOKED_IN if key in service}


def renamed(app, name):
    """The app with name(service) wherever one of its services looks for another"""
    hosts = {service: name(service) for service in app.services}
    services = {key: pointed_at(spec, hosts) for key, spec in app.services.items()}
    return replace(app, compose=app.compose | {"services": services})


def looks_for(service, other):
    return pointed_at(service, {other: "somewhere-else"}) != service


def unclear(service, names):
    """{setting: value} for anything that could be one of those names or just a word"""
    return {
        key: value
        for key, value in (service.get("environment") or {}).items()
        if value in names and not HOST.search(key) and not NOT_A_HOST.search(key)
    }
