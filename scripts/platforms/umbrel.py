"""Umbrel in a container, with our store added to it"""

import json
import subprocess
import tempfile
from urllib.parse import quote

from browser import Browser, password, wait_for
from stores import umbrel

from platforms import Installed, relabelled, start

IMAGE = "dockurr/umbrel"
API = Browser("http://127.0.0.1/trpc")
INSIDE = ["docker", "exec", "-i", "platform", "sh", "-c"]


def tell(what, **given):
    return API.ask(f"/{what}", given)["result"].get("data")


def ask(what, **given):
    return API.ask(f"/{what}?input={quote(json.dumps(given))}")["result"]["data"]


def booted():
    """It answers before this, but then any app that you install gets started twice"""
    logs = ["docker", "logs", "platform"]
    found = subprocess.run(logs, capture_output=True, text=True, check=True)
    return "Starting apps" in found.stdout + found.stderr


def install():
    data = f"--volume={tempfile.mkdtemp()}:/data"
    start(IMAGE, 80, options=["--pid=host", "--privileged", data])
    wait_for("Umbrel", booted)
    secret = password()
    tell("user.register", name="Smoke", password=secret)
    API.headers["Authorization"] = f"Bearer {tell('user.login', password=secret)}"


def listed(_, store):
    tell("appStore.addRepository", url=f"{store}/umbrel.git")
    stores = ask("appStore.registry")
    return next(len(s["apps"]) for s in stores if s["meta"]["id"] == umbrel.ID)


def ready(name):
    return ask("apps.state", appId=name)["state"] == "ready"


def deploy(app, _):
    name = umbrel.folder(app)
    tell("apps.install", appId=name)
    wait_for(f"{app.name} to install", lambda: ready(name))
    tell("apps.setSettings", appId=name, appProxyAuthEnabled=False)
    wait_for(f"{app.name} without Umbrel's login", lambda: ready(name))
    secret = ask("apps.details", appId=name)["credentials"].get("password")
    settings = {s.name: secret for s in app.settings if s.required and s.password}
    return Installed(name, f"http://127.0.0.1:{umbrel.port(app)}", settings)


def update(app, installed):
    """The update button, with a label added to its copy of our store so we can tell"""
    path = f"/data/app-stores/*/{installed.id}/docker-compose.yml"
    found = subprocess.run([*INSIDE, f"cat {path}"], capture_output=True, check=True)
    changed = relabelled(found.stdout, app).encode()
    command = f'for file in {path}; do cat > "$file"; done'
    subprocess.run([*INSIDE, command], input=changed, check=True)
    tell("apps.update", appId=installed.id)
