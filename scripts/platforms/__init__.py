"""Each file in here sets up a platform, then installs and updates apps on it"""

import subprocess
from dataclasses import dataclass

import yaml
from model import Loader
from rewrite import to_yaml

LABEL = "smoke.updated"


@dataclass
class Installed:
    """An app that's running on a platform, with the settings it ended up with"""

    id: str
    address: str
    settings: dict


def start(image, port, *args, options=()):
    """For platforms that are only a container, and run the apps through Docker's socket"""
    socket = "/var/run/docker.sock"
    command = ["docker", "run", "-d", "--name=platform", f"--volume={socket}:{socket}"]
    published = f"--publish=127.0.0.1:{port}:{port}"
    subprocess.run([*command, published, *options, image, *args], check=True)


def on_its_port(app):
    return f"http://127.0.0.1:{app.web_port}"


def relabelled(compose, app):
    """A compose file that's changed just enough for an update to replace every container"""
    compose = yaml.load(compose, Loader)
    for service in compose["services"].values():
        service["labels"] = {**(service.get("labels") or {}), LABEL: app.slug}
    return to_yaml(compose)


def replaced(app):
    """True once every container is a new one"""
    labels = ["--filter", f"label={LABEL}={app.slug}", "--filter", "status=running"]
    found = subprocess.run(
        ["docker", "ps", "-q", *labels], capture_output=True, check=True
    )
    return len(found.stdout.split()) == len(app.services)
