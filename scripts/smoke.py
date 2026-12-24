"""Starts apps the way Portainer would, with the form left at its defaults, and checks they answer"""

import argparse
import base64
import json
import os
import re
import secrets
import subprocess
import sys
import time
import urllib.request
from urllib.error import HTTPError, URLError

import yaml
from build import APPS, build, compose_vars, env_default

STAND_IN = "smoke-test-only".ljust(32, "0")  # some apps want keys exactly 32 long
ADDRESS_NAME = re.compile(r"_URL$")
OPENSSL_HINT = re.compile(r"openssl rand -(hex|base64) (\d+)")


def docker(*args, **kwargs):
    return subprocess.run(
        ["docker", *args], check=True, text=True, capture_output=True, **kwargs
    )


def stand_in(var):
    """What someone following the field's own openssl hint would paste, if it has one"""
    hint = OPENSSL_HINT.search(var.get("description", ""))
    if not hint:
        return STAND_IN
    key = secrets.token_bytes(int(hint[2]))
    return key.hex() if hint[1] == "hex" else base64.b64encode(key).decode()


def required(compose):
    """Fields the stack won't start without (compose's ${VAR:?})"""
    return {name for name, op, _ in compose_vars(yaml.safe_load(compose)) if op == ":?"}


def form_value(var, needed, address):
    if var["name"] not in needed or env_default(var):
        return env_default(var)
    return address if ADDRESS_NAME.search(var["name"]) else stand_in(var)


def form_values(template, needed, address="http://localhost"):
    """What a deploy with the form left alone sends, standing in for required fields"""
    return {
        var["name"]: form_value(var, needed, address) for var in template.get("env", [])
    }


def start(template, name):
    """docker compose up with the form's values, the way Portainer deploys a stack"""
    path = APPS / template["name"] / "compose.yml"
    needed = required(path.read_text())
    env = os.environ | form_values(template, needed)
    compose = ["compose", "-p", name, "-f", str(path)]
    config = json.loads(docker(*compose, "config", "--format", "json", env=env).stdout)
    ports = [
        p for service in config["services"].values() for p in service.get("ports", [])
    ]
    port = ports[0]["published"] if ports else None
    env |= form_values(template, needed, f"http://127.0.0.1:{port}")
    docker(*compose, "up", "-d", env=env)
    return port


def answers(port, name, timeout):
    """True once anything answers on the port, False if the app dies or time runs out"""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5)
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


def smoke(template, timeout, prune):
    name = f"smoke-{template['name']}"
    try:
        port = start(template, name)
        if port is None:
            print(f"✓ {template['title']} started, no port to check")
            return True
        if answers(port, name, timeout):
            print(f"✓ {template['title']} answers on port {port}")
            return True
        print(f"✗ {template['title']} never answered on port {port}\n{logs(name)}")
        return False
    except subprocess.CalledProcessError as err:
        print(f"✗ {template['title']} wouldn't start\n{err.stderr}")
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
    output, problems = build()
    if problems:
        sys.exit("fix what python3 scripts/build.py reports first")
    picked = [t for t in output["templates"] if not args.apps or t["name"] in args.apps]
    unknown = set(args.apps) - {t["name"] for t in picked}
    if unknown:
        sys.exit(f"no such app: {', '.join(sorted(unknown))}")
    failed = [t["title"] for t in picked if not smoke(t, args.timeout, args.prune)]
    if failed:
        sys.exit(f"{len(failed)} didn't come up: {', '.join(failed)}")


if __name__ == "__main__":
    main()
