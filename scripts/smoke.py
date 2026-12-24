"""Starts apps the way Portainer would, with the form left at its defaults, and checks they answer"""

import argparse
import base64
import os
import secrets
import subprocess
import sys
import time
import urllib.request
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit

from build import checked_apps
from model import APPS

STAND_IN = "smoke-test-only".ljust(32, "0")  # some apps want keys exactly 32 long


def docker(*args, **kwargs):
    return subprocess.run(
        ["docker", *args], check=True, text=True, capture_output=True, **kwargs
    )


def stand_in(setting):
    """What somebody would've filled in, made the way the field asks for it"""
    if not setting.recipe:
        return STAND_IN
    kind, size = setting.recipe
    key = secrets.token_bytes(int(size))
    return key.hex() if kind == "hex" else base64.b64encode(key).decode()


def form_value(setting, address):
    if not setting.required:
        return setting.default
    if setting.url:
        return address if setting.url == "full" else urlsplit(address).hostname
    return stand_in(setting)


def form_values(app, address):
    """What a deploy with the form left alone sends, standing in for required fields"""
    return {s.name: form_value(s, address) for s in app.settings if not s.advanced}


def start(app, name, address):
    """docker compose up with the form's values, the way Portainer deploys a stack"""
    path = str(APPS / app.slug / "compose.yml")
    env = os.environ | form_values(app, address)
    docker("compose", "-p", name, "-f", path, "up", "-d", env=env)


def answers(url, name, timeout):
    """True once anything answers there, False if the app dies or time runs out"""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            urllib.request.urlopen(url, timeout=5)
            return True
        except HTTPError as err:
            if err.code < 500:
                return True
        except (URLError, ConnectionError, TimeoutError):
            pass
        running = docker(
            "ps", "-q", "--filter", f"name={name}", "--filter", "status=running"
        )
        if not running.stdout.strip():
            return False
        time.sleep(3)
    return False


def logs(name):
    return subprocess.run(
        ["docker", "compose", "-p", name, "logs", "--tail", "40"],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    ).stdout


def tidy(name, prune):
    subprocess.run(
        ["docker", "compose", "-p", name, "down", "-v"],
        capture_output=True,
        check=False,
    )
    if prune:
        subprocess.run(
            ["docker", "image", "prune", "-af"], capture_output=True, check=False
        )


def smoke(app, timeout, prune):
    name, address = f"smoke-{app.slug}", f"http://127.0.0.1:{app.web_port}"
    try:
        start(app, name, address)
        if not app.web:
            print(f"✓ {app.name} started, no web page to check")
            return True
        url = address + app.web.get("path", "/")
        if answers(url, name, timeout):
            print(f"✓ {app.name} answers on {url}")
            return True
        print(f"✗ {app.name} never answered on {url}\n{logs(name)}")
        return False
    except subprocess.CalledProcessError as err:
        print(f"✗ {app.name} wouldn't start\n{err.stderr}")
        return False
    finally:
        tidy(name, prune)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "apps", nargs="*", help="folder names under apps/ (default: all)"
    )
    parser.add_argument("--timeout", type=int, default=240, help="seconds per app")
    parser.add_argument(
        "--prune",
        action="store_true",
        help="delete every unused Docker image after each app, so a full run fits on CI",
    )
    args = parser.parse_args()
    picked = [app for app in checked_apps() if not args.apps or app.slug in args.apps]
    unknown = set(args.apps) - {app.slug for app in picked}
    if unknown:
        sys.exit(f"no such app: {', '.join(sorted(unknown))}")
    failed = [app.name for app in picked if not smoke(app, args.timeout, args.prune)]
    if failed:
        sys.exit(f"{len(failed)} didn't come up: {', '.join(failed)}")


if __name__ == "__main__":
    main()
