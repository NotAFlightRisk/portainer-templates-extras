"""Dokploy from its own install script, which wants a whole machine to itself"""

import json
import subprocess
from urllib.parse import urlencode

from browser import Browser, password, wait_for
from online import fetch

from platforms import Installed, relabelled

SCRIPT = "https://dokploy.com/install.sh"
PANEL = Browser("http://127.0.0.1:3000", Origin="http://127.0.0.1:3000")


def call(procedure, **data):
    answer = PANEL.ask(f"/api/trpc/{procedure}", {"json": data})
    return answer["result"]["data"]["json"]


def look_up(procedure, **data):
    query = urlencode({"input": json.dumps({"json": data})})
    answer = PANEL.ask(f"/api/trpc/{procedure}?{query}")
    return answer["result"]["data"]["json"]


def install():
    # Some of GitHub's runners are using 443, and nothing here needs HTTPS
    script = fetch(SCRIPT)[1].replace(b"443", b"8443")
    subprocess.run(["sudo", "bash"], input=script, check=True)
    wait_for("Dokploy", lambda: PANEL.open("/"))
    name = {"name": "Smoke", "lastName": "Test"}
    account = {"email": "smoke@example.com", "password": password()}
    PANEL.ask("/api/auth/sign-up/email", name | account)


def listed(_, store):
    return len(look_up("compose.templates", baseUrl=f"{store}/dokploy"))


def finished(compose):
    """The app once Dokploy says it's up, or whatever went wrong"""
    found = look_up("compose.one", composeId=compose)
    if found["composeStatus"] == "error":
        raise RuntimeError(f"Dokploy couldn't start {found['name']}")
    return found if found["composeStatus"] == "done" else None


def deploy(app, store):
    project = call("project.create", name=app.name)
    made = call(
        "compose.deployTemplate",
        environmentId=project["environment"]["environmentId"],
        id=app.slug,
        baseUrl=f"{store}/dokploy",
    )
    call("compose.deploy", composeId=made["composeId"])
    found = wait_for(app.name, lambda: finished(made["composeId"]), 600)
    host = look_up("domain.byComposeId", composeId=made["composeId"])[0]["host"]
    lines = [line.split("=", 1) for line in found["env"].splitlines() if "=" in line]
    settings = {name: value.strip("'") for name, value in lines}
    return Installed(made["composeId"], f"http://{host}", settings)


def update(app, installed):
    compose = look_up("compose.one", composeId=installed.id)["composeFile"]
    changed = relabelled(compose, app)
    call("compose.update", composeId=installed.id, composeFile=changed, pullImages=True)
    call("compose.redeploy", composeId=installed.id)
