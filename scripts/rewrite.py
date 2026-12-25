"""Changes to a compose file for the platforms that can't take it as it is"""

from dataclasses import replace

import yaml
from model import VARIABLE, split_port, variables


class Dumper(yaml.SafeDumper):
    """YAML laid out the way a person would, with every anchor written out in full"""

    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, False)

    def ignore_aliases(self, data):
        return True

    def text(self, value):
        style = "|" if "\n" in value else None
        return self.represent_scalar("tag:yaml.org,2002:str", value, style=style)

    def nothing(self, _):
        return self.represent_scalar("tag:yaml.org,2002:null", "")


Dumper.add_representer(str, Dumper.text)
Dumper.add_representer(type(None), Dumper.nothing)


def to_yaml(compose):
    return yaml.dump(
        compose, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=float("inf")
    )


def behind_proxy(app):
    """The app without its web port or anything that was only there for it"""
    services = dict(app.services)
    if app.web:
        web = dict(services[app.web["service"]])
        ports = [
            p for p in web.pop("ports") if int(split_port(p)[1]) != app.web["port"]
        ]
        services[app.web["service"]] = web | ({"ports": ports} if ports else {})
    compose = {k: v for k, v in app.compose.items() if not k.startswith("x-")}
    compose |= {"services": services}
    used = variables(compose)
    settings = [setting for setting in app.settings if setting.name in used]
    return replace(app, compose=compose, settings=settings)


def swap(node, changes):
    """Part of a compose file, with some of its variables swapped for something else"""
    if isinstance(node, dict):
        return {key: swap(value, changes) for key, value in node.items()}
    if isinstance(node, list):
        return [swap(item, changes) for item in node]
    if isinstance(node, str):
        return VARIABLE.sub(lambda m: changes.get(m[1] or m[4], m[0]), node)
    return node
