"""Runtipi from its own install script, with our store added to it"""

import subprocess
import tempfile
from pathlib import Path

from browser import Browser, password, wait_for
from online import fetch
from pretend import form_value
from rewrite import to_yaml
from stores import runtipi

from platforms import LABEL, Installed, on_its_port

SCRIPT = "https://setup.runtipi.io"
PORTS = "NGINX_PORT=8380\nNGINX_PORT_SSL=8443\nINTERNAL_IP=127.0.0.1\n"
HOME = "http://127.0.0.1:8380"
API = Browser(f"{HOME}/api", Origin=HOME)
STORE = "selfhosted"


def install():
    folder = Path(tempfile.mkdtemp())
    env = folder / "ports.env"
    env.write_text(PORTS)
    script = wait_for("its install script", lambda: fetch(SCRIPT)[1])
    command = ["bash", "-s", "--", "--env-file", env]
    subprocess.run(command, input=script, cwd=folder, check=True)
    wait_for("Runtipi", lambda: API.open("/health"))
    account = {"username": "smoke@example.com", "password": password()}
    API.ask("/auth/register", account)


def listed(_, store):
    ours = {"name": STORE, "url": f"{store}/runtipi.git"}
    API.ask("/marketplace/create", ours)
    return API.ask(f"/marketplace/apps/search?storeId={STORE}")["total"]


def status(app):
    return API.ask(f"/apps/{app}")["app"]["status"]


def deploy(app, _):
    name, address = f"{app.slug}:{STORE}", on_its_port(app)
    settings = {s.name: form_value(s, address) for s in runtipi.asks(app)}
    form = settings | {"port": int(app.web_port)}
    API.ask(f"/app-lifecycle/{name}/install", form)
    wait_for(f"{app.name} to install", lambda: status(name) == "running")
    return Installed(name, address, settings)


def update(app, installed):
    """The update button, with a label added to its own settings so we can tell"""
    label = {"labels": {LABEL: app.slug}}
    extra = to_yaml({"services": dict.fromkeys(app.services, label)})
    changed = {"dockerCompose": extra, "appEnv": ""}
    API.ask(f"/user-config/{installed.id}", changed, method="PUT")
    backup = {"performBackup": True}
    API.ask(f"/app-lifecycle/{installed.id}/update", backup, method="PATCH")
