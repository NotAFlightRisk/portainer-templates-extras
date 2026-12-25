"""Leaves something behind in an app, and has a look for it after an update"""

import json

from browser import Browser

NAME = "keepsake"
WALLOS = {"username": NAME, "password": "smoke-test-only"}


def make_a_pad(site, _):
    """Etherpad only makes a pad once somebody opens it, which its own page does like this"""
    socket = f"/socket.io/?EIO=4&transport=polling&padId={NAME}"
    socket += "&sid=" + json.loads(site.open(socket)[1:])["sid"]
    opened = {
        "component": "pad",
        "type": "CLIENT_READY",
        "padId": NAME,
        "token": "t.a-friendly-old-token",
        "userInfo": {},
    }
    for message in ("40", "42" + json.dumps(["message", opened])):
        site.open(socket, message)
        site.open(socket)


def find_the_pad(site, _):
    return site.open(f"/p/{NAME}/export/txt")


def sign_up(site, _):
    extras = {"email": "keepsake@example.com", "main_currency": "GBP"}
    again = {"confirm_password": WALLOS["password"]}
    site.open("/registration.php", form=WALLOS | again | extras)


def sign_in(site, _):
    return "logout.php" in site.open("/login.php", form=WALLOS)


def as_admin(site, settings):
    login = {"username": "admin", "password": settings["HOMELABLE_PASSWORD"]}
    token = site.ask("/api/v1/auth/login", login)["access_token"]
    site.headers["Authorization"] = f"Bearer {token}"


def add_a_server(site, settings):
    as_admin(site, settings)
    site.ask("/api/v1/nodes", {"type": "server", "label": NAME})


def find_the_server(site, settings):
    as_admin(site, settings)
    return NAME in [node["label"] for node in site.ask("/api/v1/nodes")]


APPS = {
    "etherpad": (make_a_pad, find_the_pad),
    "wallos": (sign_up, sign_in),
    "homelable": (add_a_server, find_the_server),
}


def leave(app, installed):
    APPS[app.slug][0](Browser(installed.address), installed.settings)


def still_there(app, installed):
    return APPS[app.slug][1](Browser(installed.address), installed.settings)
