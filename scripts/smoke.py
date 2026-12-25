"""Starts apps the way a platform would, with everything left alone, and checks they answer"""

import argparse
import json
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from urllib.error import HTTPError, URLError

import pretend
import yaml
from build import STORES, checked_apps
from containers import access, containers, docker, in_busybox, locked_out, trouble
from stores import caprover, skips, slug, umbrel

BY_NAME = {slug(store): store for store in STORES}
FOLDERS = {
    "runtipi": "chmod 777 .",
    "umbrel": f"chown {umbrel.OWNER} .",
    "casaos": "chmod 777 .",
}


def start(name, folder):
    compose = ["compose", "-p", name, "--project-directory", folder]
    docker(*compose, "up", "-d", "--force-recreate")


def as_volumes(app, name, address, folder):
    """{volume: its owner and mode} when it's Docker that makes them"""
    pretend.write(app, "portainer", address, folder)
    compose = ["compose", "-p", name, "--project-directory", folder]
    docker(*compose, "create")
    made = {volume: access(f"{name}_{volume}") for volume in app.volumes}
    docker(*compose, "down", "-v")
    return made


def make_folders(app, folder, platform):
    """An empty folder for each volume, the way that the platform leaves them"""
    for volume in app.volumes:
        in_busybox(folder / "data" / volume, FOLDERS[platform])
    if platform == "umbrel" and (hook := umbrel.hook(app)):
        in_busybox(folder, f"APP_DATA_ROOT=/it/data sh -c {shlex.quote(hook)}")


def try_commands(name, folder):
    """CapRover runs them on an empty app first, as root and with the volumes attached"""
    services = yaml.safe_load((folder / "compose.yml").read_text())["services"]
    ours = [each for each in services if {"command", "entrypoint"} & {*services[each]}]
    if not ours:
        return
    override = folder / "compose.override.yml"
    empty = {each: {"image": "busybox"} for each in ours}
    override.write_text(json.dumps({"services": empty}))
    compose = ["docker", "compose", "-p", name, "--project-directory", folder]
    command = [*compose, "up", "-d", "--no-deps", *ours]
    subprocess.run(command, capture_output=True, check=False)
    override.unlink()


def restart(name, folder):
    """Runtipi lets everyone into every file each time that it starts an app"""
    in_busybox(folder / "data", "chmod -R 777 .")
    start(name, folder)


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


def unwell(name, timeout):
    """What's still wrong after a while, as the web page can answer without some containers"""
    deadline = time.monotonic() + timeout
    while True:
        found = [
            f"{each['Config']['Labels']['com.docker.compose.service']} is {problem}"
            for each in containers(name)
            if (problem := trouble(each["State"]))
        ]
        if not found or time.monotonic() > deadline:
            return found
        time.sleep(3)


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
    if reason := skips(BY_NAME[platform], app):
        print(f"- {app.name} can't go on {BY_NAME[platform].NAME}, as {reason}")
        return True
    name, address = f"smoke-{app.slug}", f"http://127.0.0.1:{app.web_port}"
    folder, volumes = Path(tempfile.mkdtemp()), {}
    try:
        if platform == "umbrel":
            volumes = as_volumes(app, name, address, folder)
        if platform in FOLDERS:
            make_folders(app, folder, platform)
        pretend.write(app, platform, address, folder)
        if platform == "caprover":
            try_commands(name, folder)
        start(name, folder)
        if not app.web:
            print(f"✓ {app.name} started, no web page to check")
            return True
        url = address + app.web.get("path", "/")
        up = answers(url, name, timeout)
        if up and platform == "runtipi":
            restart(name, folder)
            up = answers(url, name, timeout)
        if not up:
            print(f"✗ {app.name} never answered on {url}\n{logs(name)}")
            for volume, (uid, gid, _) in volumes.items():
                print(f"  Docker would give {volume} to {uid}:{gid}")
            return False
        waits = platform == "caprover" and caprover.slow(app)
        if problems := unwell(name, timeout * 2 if waits else timeout):
            print(f"✗ {app.name} answers, but {', '.join(problems)}\n{logs(name)}")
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
        help="start what we build for this one (default: portainer)",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=240,
        help="seconds to wait for each app to answer, then again for it to settle",
    )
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
