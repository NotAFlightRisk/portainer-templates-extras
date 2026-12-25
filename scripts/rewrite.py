"""Changes to a compose file for the platforms that can't take it as it is"""

from dataclasses import replace

import yaml
from model import VARIABLE, split_port, variables, volume_source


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


def to_yaml(compose, dumper=Dumper):
    return yaml.dump(
        compose, Dumper=dumper, sort_keys=False, allow_unicode=True, width=float("inf")
    )


def off_its_port(app):
    """The app without its web port, or the settings for it"""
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


def behind_proxy(app):
    """The app off its port, and with what a proxy needs switched on"""
    app = off_its_port(app)
    settings = [replace(s, default=s.proxied or s.default) for s in app.settings]
    return replace(app, settings=settings)


def in_folders(app, parent):
    """The app with every volume as a folder in there, for platforms that keep data in plain sight"""

    def moved(volume):
        return f"{parent}/{volume}" if volume_source(volume) in app.volumes else volume

    services = {
        name: service | {"volumes": [moved(volume) for volume in service["volumes"]]}
        if service.get("volumes")
        else service
        for name, service in app.services.items()
    }
    compose = {key: value for key, value in app.compose.items() if key != "volumes"}
    return replace(app, compose=compose | {"services": services})


def each_string(node, change):
    """Part of a compose file, with change(text) in place of every bit of text in it"""
    if isinstance(node, dict):
        return {key: each_string(value, change) for key, value in node.items()}
    if isinstance(node, list):
        return [each_string(item, change) for item in node]
    return change(node) if isinstance(node, str) else node


def each_variable(node, change):
    """Part of a compose file, with change(match) in place of every variable in it"""
    return each_string(node, lambda text: VARIABLE.sub(change, text))


def swap(node, changes):
    """Swaps some variables for something else, but not ${VAR:+word} as that's only a question"""

    def swapped(match):
        name, operator = match[1] or match[4], match[2]
        return match[0] if operator == ":+" else changes.get(name, match[0])

    return each_variable(node, swapped)
