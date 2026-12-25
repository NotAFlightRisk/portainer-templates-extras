"""Portainer, with our list as its App Templates"""

import json
import re
import subprocess
from urllib.parse import urlencode

from browser import Browser, password, wait_for
from pretend import form_values

from platforms import Installed, on_its_port, relabelled, start

API = Browser("http://127.0.0.1:9000/api")
WHERE = {}


def setup_token():
    """It's in the logs, so that only somebody with access to the machine can sign up"""
    logs = subprocess.run(
        ["docker", "logs", "platform"], check=True, capture_output=True, text=True
    )
    found = re.search(r"setup_token=(\S+)", logs.stdout + logs.stderr)
    return found and found[1]


def install():
    start("portainer/portainer-ce:lts", 9000, "--log-mode=NOCOLOR")
    me = {"Username": "smoke", "Password": password()}
    token = wait_for("Portainer", setup_token)
    Browser(API.address, **{"X-Setup-Token": token}).open("/users/admin/init", me)
    API.headers["Authorization"] = f"Bearer {API.ask('/auth', me)['jwt']}"
    local = {"Name": "local", "EndpointCreationType": 1}
    WHERE["endpointId"] = json.loads(API.open("/endpoints", form=local))["Id"]


def templates():
    return API.ask("/templates")["templates"]


def listed(_, store):
    API.ask("/settings", {"TemplatesURL": f"{store}/templates.json"}, method="PUT")
    return len(templates())


def deploy(app, _):
    template = next(t for t in templates() if t["name"] == app.slug)
    address = on_its_port(app)
    settings = form_values(app, address)
    stack = {
        "Name": app.slug,
        "RepositoryURL": template["repository"]["url"],
        "ComposeFile": template["repository"]["stackfile"],
        "Env": [{"name": name, "value": value} for name, value in settings.items()],
        "FromAppTemplate": True,
    }
    create = f"/stacks/create/standalone/repository?{urlencode(WHERE)}"
    made = API.ask(create, stack)
    return Installed(made["Id"], address, settings)


def update(app, installed):
    """What the Editor tab does, as it's the only way to update an app from a template"""
    stack = f"/stacks/{installed.id}"
    compose = API.ask(f"{stack}/file")["StackFileContent"]
    changes = {
        "StackFileContent": relabelled(compose, app),
        "Env": API.ask(stack)["Env"],
        "PullImage": True,
    }
    API.ask(f"{stack}?{urlencode(WHERE)}", changes, method="PUT")
