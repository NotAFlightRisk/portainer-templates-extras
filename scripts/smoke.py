"""Starts apps the way a platform would, with everything left alone, and checks they answer"""

import argparse
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from urllib.error import HTTPError, URLError

import pretend
from build import checked_apps


def docker(*args, **kwargs):
    return subprocess.run(
        ["docker", *args], check=True, text=True, capture_output=True, **kwargs
    )


def start(app, name, address, platform):
    with tempfile.TemporaryDirectory() as folder:
        pretend.write(app, platform, address, Path(folder))
        docker("compose", "-p", name, "--project-directory", folder, "up", "-d")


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


def smoke(app, platform, timeout, prune):
    name, address = f"smoke-{app.slug}", f"http://127.0.0.1:{app.web_port}"
    try:
        start(app, name, address, platform)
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
    parser.add_argument(
        "--as",
        dest="platform",
        choices=pretend.PLATFORMS,
        default="portainer",
        help="start what we build for this one (default: portainer)",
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
    failed = [
        app.name
        for app in picked
        if not smoke(app, args.platform, args.timeout, args.prune)
    ]
    if failed:
        sys.exit(f"{len(failed)} didn't come up: {', '.join(failed)}")


if __name__ == "__main__":
    main()
