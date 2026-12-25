"""Coolify from its own install script, which wants a whole machine to itself"""

import base64
import re
import subprocess

from browser import Browser, password, wait_for
from online import fetch
from stores.coolify import path

from platforms import Installed, relabelled

SCRIPT = "https://cdn.coollabs.io/coolify/install.sh"
API = Browser("http://127.0.0.1:8000/api", Accept="application/json")
SET_UP = r"""
App\Models\InstanceSettings::updateOrCreate(['id' => 0], ['is_api_enabled' => true]);
$server = App\Models\Server::find(0);
$proxy = App\Actions\Proxy\GetProxyConfiguration::run($server);
$proxy = preg_replace('/\b443:/', '8443:', $proxy);
App\Actions\Proxy\SaveProxyConfiguration::run($server, $proxy);
App\Actions\Proxy\StartProxy::run($server, async: false);
echo App\Models\User::find(0)->createToken('smoke', ['root'], null, 0)->plainTextToken;
"""
WHERE = {"environment_name": "production"}


def token():
    """One for the API, once HTTPS is off 443, as some of GitHub's runners are using that"""
    tinker = ["docker", "exec", "coolify", "php", "artisan", "tinker", "--execute"]
    done = subprocess.run(
        [*tinker, SET_UP], check=False, capture_output=True, text=True
    )
    found = re.search(r"\d+\|\w+", done.stdout)
    return found and found[0]


def usable(server):
    return API.ask(f"/v1/servers/{server}")["settings"]["is_usable"]


def install():
    account = {
        "ROOT_USERNAME": "smoke",
        "ROOT_USER_EMAIL": "smoke@example.com",
        "ROOT_USER_PASSWORD": password(),
        "AUTOUPDATE": "false",
    }
    given = [f"{name}={value}" for name, value in account.items()]
    command = ["sudo", "env", *given, "bash"]
    subprocess.run(command, input=fetch(SCRIPT)[1], check=True)
    wait_for("Coolify", lambda: API.open("/health"))
    API.headers["Authorization"] = f"Bearer {wait_for('a token', token)}"
    server = API.ask("/v1/servers")[0]["uuid"]
    API.ask(f"/v1/servers/{server}/validate", method="POST")
    wait_for("its server", lambda: usable(server))
    project = API.ask("/v1/projects", {"name": "Smoke"})["uuid"]
    WHERE.update(server_uuid=server, project_uuid=project)


def encoded(compose):
    return {"docker_compose_raw": base64.b64encode(compose.encode()).decode()}


def paste(app, store, **options):
    """A new service, from the same file that somebody would copy off the site"""
    compose = fetch(f"{store}/{path(app)}")[1].decode()
    return API.ask(
        "/v1/services", WHERE | encoded(compose) | {"name": app.slug} | options
    )


def listed(apps, store):
    """There's no list to add, so this is how many of the files it'll take"""
    return len([paste(app, store) for app in apps])


def settings(service):
    """Every variable, with the ones that only point at another looked up"""
    found = {e["key"]: e["value"] for e in API.ask(f"/v1/services/{service}/envs")}
    return {
        name: found.get((value or "")[2:-1], value) for name, value in found.items()
    }


def deploy(app, store):
    made = paste(app, store, instant_deploy=True)
    return Installed(made["uuid"], made["domains"][0], settings(made["uuid"]))


def update(app, installed):
    service = f"/v1/services/{installed.id}"
    compose = API.ask(service)["docker_compose_raw"]
    API.ask(service, encoded(relabelled(compose, app)), method="PATCH")
    API.ask(f"{service}/restart?latest=true", method="POST")
