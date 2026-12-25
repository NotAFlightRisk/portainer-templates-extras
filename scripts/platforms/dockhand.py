"""Dockhand, with our list as one of its template sources"""

from browser import Browser, wait_for
from pretend import form_values

from platforms import Installed, on_its_port, relabelled, start

API = Browser("http://127.0.0.1:3000/api", Accept="application/json")
SOURCE = "Selfhosted Templates"


def install():
    start("fnsys/dockhand:latest", 3000)
    wait_for("Dockhand", lambda: API.open("/health"))
    API.ask("/environments", {"name": "local"})


def templates():
    return [found for found in API.ask("/templates") if found["source"] == SOURCE]


def listed(_, store):
    ours = {"name": SOURCE, "url": f"{store}/templates.json"}
    API.ask("/templates/sources", ours)
    return len(templates())


def checked(result):
    if not result["success"]:
        raise RuntimeError(f"Dockhand couldn't start it: {result}")


def deploy(app, _):
    template = next(t for t in templates() if t["title"] == app.name)
    address = on_its_port(app)
    settings = form_values(app, address)
    stack = {
        "name": app.slug,
        "compose": API.ask("/templates/compose", {"template": template})["compose"],
        "envVars": [{"key": name, "value": value} for name, value in settings.items()],
    }
    checked(API.ask("/stacks?env=1", stack))
    return Installed(app.slug, address, settings)


def update(app, installed):
    stack = f"/stacks/{installed.id}/compose?env=1"
    changed = relabelled(API.ask(stack)["content"], app)
    again = {"content": changed, "restart": True, "pull": True}
    checked(API.ask(stack, again, method="PUT"))
