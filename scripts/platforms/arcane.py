"""Arcane, with our list as one of its template registries"""

import json
import os
import re
import secrets
import tempfile

from browser import Browser, password, wait_for
from pretend import form_values

from platforms import Installed, on_its_port, relabelled, start

API = Browser("http://127.0.0.1:3552/api")
SOURCE = "Selfhosted Templates"
PROJECTS = "/agents/0/projects"
FOLDER = tempfile.mkdtemp()
EDGE = "a-line-that-is-not-in-any-of-it"


def install():
    key = f"arc_{secrets.token_hex(32)}"
    env = {
        "PUID": os.getuid(),
        "PGID": os.getgid(),
        "ARCANE_ENCRYPTION_KEY": secrets.token_hex(16),
        "ARCANE_PROJECTS_DIRECTORY": FOLDER,
        "ARCANE_DEFAULT_ADMIN_PASSWORD": password(),
        "ARCANE_ADMIN_STATIC_API_KEY": key,
    }
    options = [f"--env={name}={value}" for name, value in env.items()]
    options.append(f"--volume={FOLDER}:{FOLDER}")
    start("ghcr.io/getarcaneapp/manager:latest", 3552, options=options)
    API.headers["X-Api-Key"] = key
    wait_for("Arcane", lambda: API.open("/health"))


def templates():
    found = API.ask("/templates/all")["data"]
    return [t for t in found if (t.get("registry") or {}).get("name") == SOURCE]


def listed(_, store):
    ours = {"name": SOURCE, "url": f"{store}/arcane.json"}
    API.ask("/templates/registries", ours | {"description": "", "enabled": True})
    return len(wait_for("our templates", templates))


def as_parts(**parts):
    """A form with some JSON in each field"""
    start = f'--{EDGE}\r\nContent-Disposition: form-data; name="'
    fields = [f'{start}{name}"\r\n\r\n{json.dumps(parts[name])}' for name in parts]
    return "\r\n".join([*fields, f"--{EDGE}--", ""])


def filled_in(env, settings):
    """Our example.env, once somebody's been through the blanks"""
    return re.sub(
        r"^(\w+)=$",
        lambda m: f"{m[1]}={settings.get(m[1], '')}",
        env,
        flags=re.MULTILINE,
    )


def up(project, action):
    """It answers with a line for each bit of progress, then says it's done or what broke"""
    said = API.open(f"{PROJECTS}/{project}/deploy?action={action}", {}).split("\n")
    *_, last = filter(None, said)
    if not json.loads(last).get("done"):
        raise RuntimeError(f"Arcane couldn't start it: {last}")


def deploy(app, _):
    template = next(t for t in templates() if t["name"] == app.name)
    found = API.ask(f"/templates/{template['id']}/content")["data"]
    address = on_its_port(app)
    settings = form_values(app, address)
    project = {
        "name": app.slug,
        "composeContent": found["content"],
        "envContent": filled_in(found["envContent"], settings),
    }
    form = {"Content-Type": f"multipart/form-data; boundary={EDGE}"}
    parts = as_parts(project=project, manifest={"fileChanges": []})
    made = Browser(API.address, **API.headers, **form).ask(PROJECTS, parts)["data"]
    up(made["id"], "up")
    return Installed(made["id"], address, settings)


def update(app, installed):
    project = f"{PROJECTS}/{installed.id}"
    compose = API.ask(f"{project}/compose")["data"]["composeContent"]
    changed = {"composeContent": relabelled(compose, app)}
    API.ask(project, changed, method="PATCH")
    up(installed.id, "redeploy")
