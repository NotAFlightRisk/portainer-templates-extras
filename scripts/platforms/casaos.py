"""CasaOS from its own install script, which goes straight onto this machine"""

import subprocess
import sys
from urllib.parse import quote

from browser import Browser, password, wait_for
from online import fetch
from stores import casaos

from platforms import Installed, on_its_port, relabelled

SCRIPT = "https://get.casaos.io"
API = Browser("http://127.0.0.1")
YAML = Browser(
    API.address, **{"Accept": "application/yaml", "Content-Type": "application/yaml"}
)
APPS = "/v2/app_management"


def install():
    subprocess.run(["sudo", "bash"], input=fetch(SCRIPT)[1], check=True)
    key = wait_for("CasaOS", lambda: API.ask("/v1/users/status")["data"]["key"])
    login = {"username": "smoke", "password": password()}
    API.ask("/v1/users/register", login | {"key": key})
    token = API.ask("/v1/users/login", login)["data"]["token"]["access_token"]
    for browser in (API, YAML):
        browser.headers["Authorization"] = token


def ours():
    """How many it's found in our store, as its own one's always in there too"""
    found = API.ask(f"{APPS}/apps")["data"]["list"].values()
    return sum(app["author"] == casaos.AUTHOR for app in found)


def listed(_, store):
    url = f"{store}/casaos.zip"
    if not fetch(url, method="HEAD")[0]["Content-Length"]:
        sys.exit("✗ CasaOS won't see any updates, as it can't tell how big the zip is")
    API.ask(f"{APPS}/appstore?url={quote(url)}", method="POST")
    return wait_for("our store to load", ours)


def deploy(app, _):
    name = casaos.project(app)
    YAML.open(f"{APPS}/compose", YAML.open(f"{APPS}/apps/{name}/compose"))
    wait_for(f"{app.name} to install", lambda: YAML.open(f"{APPS}/compose/{name}"))
    return Installed(name, on_its_port(app), {})


def settled():
    """It isn't done with an app until every container's healthy"""
    starting = ["docker", "ps", "-q", "--filter", "health=starting"]
    return not subprocess.run(starting, capture_output=True, check=True).stdout


def update(app, installed):
    """What it does when you save an app's settings, with a label added so we can tell"""
    wait_for(f"{app.name} to settle", settled)
    where = f"{APPS}/compose/{installed.id}"
    YAML.open(where, relabelled(YAML.open(where), app), method="PUT")
