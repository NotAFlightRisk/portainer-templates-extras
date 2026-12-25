"""Starts apps the way a platform would, with everything left alone, and checks they answer"""

import argparse
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from urllib.error import HTTPError, URLError

import pretend
from build import checked_apps
from containers import access, docker, in_busybox, locked_out


def start(app, name, address, platform, folder):
    pretend.write(app, platform, address, folder)
    docker("compose", "-p", name, "--project-directory", folder, "up", "-d")


def as_volumes(app, name, address, folder):
    """{volume: its owner and mode} when it's Docker that makes them"""
    pretend.write(app, "portainer", address, folder)
    compose = ["compose", "-p", name, "--project-directory", folder]
    docker(*compose, "create")
    made = {volume: access(f"{name}_{volume}") for volume in app.volumes}
    docker(*compose, "down", "-v")
    return made


def make_folders(app, folder):
    """An empty folder for each volume, which is root's unless app.yml says otherwise"""
    for volume in app.volumes:
        owner = app.owner.get(volume, "0:0")
        in_busybox(folder / "data" / volume, f"chown {owner} .")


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


def tidy(name, prune, folder):
    subprocess.run(
        ["docker", "compose", "-p", name, "down", "-v"],
        capture_output=True,
        check=False,
    )
    if (folder / "data").exists():
        in_busybox(folder, "rm -rf data")
    shutil.rmtree(folder)
    if prune:
        subprocess.run(
            ["docker", "image", "prune", "-af"], capture_output=True, check=False
        )


def smoke(app, platform, timeout, prune):
    if reason := app.skip.get(platform):
        print(f"- {app.name} can't run that way, as {reason}")
        return True
    name, address = f"smoke-{app.slug}", f"http://127.0.0.1:{app.web_port}"
    folder, volumes = Path(tempfile.mkdtemp()), {}
    try:
        if platform == "folders":
            volumes = as_volumes(app, name, address, folder)
            make_folders(app, folder)
        start(app, name, address, platform, folder)
        if not app.web:
            print(f"✓ {app.name} started, no web page to check")
            return True
        url = address + app.web.get("path", "/")
        if not answers(url, name, timeout):
            print(f"✗ {app.name} never answered on {url}\n{logs(name)}")
            for volume, (uid, gid, _) in volumes.items():
                print(f"  Docker would give {volume} to {uid}:{gid}")
            return False
        if stuck := locked_out(name, volumes):
            print(f"✗ {app.name} can't save anything, so app.yml needs owner: {stuck}")
            return False
        print(f"✓ {app.name} answers on {url}")
        return True
    except subprocess.CalledProcessError as err:
        print(f"✗ {app.name} wouldn't start\n{err.stderr}")
        return False
    finally:
        tidy(name, prune, folder)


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
        help="start what we build for this one, or keep its data in folders (default: portainer)",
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
