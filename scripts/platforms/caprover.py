"""CapRover on a made-up domain, which turns this machine into a swarm of its own"""

import json
import subprocess
from urllib.parse import urlencode

import yaml
from browser import Browser, wait_for
from pretend import caprover_form
from stores import caprover

from platforms import LABEL, Installed

PANEL = Browser("http://127.0.0.1:3000/api/v2", **{"x-namespace": "captain"})
DOMAIN = "127-0-0-1.sslip.io"
CONFIG = json.dumps({"skipVerifyingDomains": True})
ENVIRONMENT = {
    "ACCEPTED_TERMS": "true",
    "BY_PASS_PROXY_CHECK": "true",
    "MAIN_NODE_IP_ADDRESS": "127.0.0.1",
}


def call(path, data=None):
    """What it answers with, as it says 200 OK to everything and puts the bad news inside"""
    answer = PANEL.ask(path, data)
    if answer["status"] not in (100, 101):
        raise RuntimeError(f"CapRover said no to {path}: {answer['description']}")
    return answer.get("data")


def signed_in():
    """Nothing until it's ready, as it restarts itself a few times first"""
    return PANEL.ask("/login", {"password": "captain42"}).get("data")


def install():
    config = "/captain/data/config-override.json"
    prepare = f"mkdir -p /captain/data && echo '{CONFIG}' > {config}"
    subprocess.run(["sudo", "sh", "-c", prepare], check=True)
    socket = "/var/run/docker.sock"
    options = [f"-v={path}:{path}" for path in (socket, "/captain")]
    options += [f"-e={name}={value}" for name, value in ENVIRONMENT.items()]
    # Some of GitHub's runners are using 443, and nothing here needs HTTPS
    options += ["-e=CAPTAIN_HOST_HTTPS_PORT=8443", "-p=80:80", "-p=3000:3000"]
    command = ["docker", "run", "--name=platform", *options, "caprover/caprover"]
    subprocess.run(command, check=True)
    PANEL.headers["x-captain-auth"] = wait_for("CapRover", signed_in)["token"]
    call("/user/system/changerootdomain", {"rootDomain": DOMAIN})


def listed(_, store):
    ours = f"{store}/caprover"
    call("/user/oneclick/repositories/insert", {"repositoryUrl": ours})
    found = call("/user/oneclick/template/list")["oneClickApps"]
    return len([app for app in found if app["baseUrl"] == ours])


def finished(job):
    """Whether every step's done, or a stop if one went wrong"""
    query = urlencode({"jobId": job})
    state = call(f"/user/oneclick/deploy/progress?{query}")
    if state["error"]:
        raise RuntimeError(f"CapRover couldn't deploy it: {state['error']}")
    return state["currentStep"] >= len(state["steps"])


def deploy(app, store):
    query = urlencode({"baseDomain": f"{store}/caprover", "appName": app.slug})
    found = call(f"/user/oneclick/template/app?{query}")["appTemplate"]
    template, values = caprover_form(json.dumps(found), app.slug)
    template["caproverOneClickApp"]["variables"].append({"id": caprover.ROOT})
    given = [
        {"key": k, "value": v} for k, v in (values | {caprover.ROOT: DOMAIN}).items()
    ]
    job = call("/user/oneclick/deploy", {"template": template, "values": given})[
        "jobId"
    ]
    wait_for(f"{app.name} to deploy", lambda: finished(job), 600)
    settings = {s.name: values.get(caprover.blank(s.name)) for s in app.settings}
    return Installed(app.slug, f"http://{app.slug}.{DOMAIN}", settings)


def update(app, installed):
    """Its own button for that, with a label added to each part so we can tell"""
    names = {
        caprover.called(app, s).replace(caprover.APP, app.slug) for s in app.services
    }
    for found in call("/user/apps/appDefinitions")["appDefinitions"]:
        if found["appName"] not in names:
            continue
        override = yaml.safe_load(found.get("serviceUpdateOverride") or "{}")
        task = override.setdefault("TaskTemplate", {}).setdefault("ContainerSpec", {})
        task["Labels"] = {LABEL: app.slug}
        changed = found | {"serviceUpdateOverride": yaml.safe_dump(override)}
        call("/user/apps/appDefinitions/update", changed)
