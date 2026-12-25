"""Installs apps on a real platform, updates them, and checks that they kept their data"""

import argparse
import subprocess
import sys
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from importlib import import_module
from pathlib import Path

import keepsakes
from browser import Browser, wait_for
from build import build, checked_apps, write
from model import SITE
from platforms import replaced

# Nobody has this one, and some platforms won't load a list from a private address
SPARE_IP = "192.88.99.1"
FOLDER = Path(__file__).parent
PLATFORMS = sorted(path.stem for path in FOLDER.glob("platforms/[a-z]*.py"))


def serve(apps):
    """Everything the site would have on it, but from here"""
    command = ["sudo", "ip", "address", "replace", f"{SPARE_IP}/32", "dev", "lo"]
    subprocess.run(command, check=True)
    folder, address = tempfile.mkdtemp(), f"http://{SPARE_IP}:8765"
    files = build(apps).items()
    write({path: text.replace(SITE, address) for path, text in files}, Path(folder))
    handler = partial(SimpleHTTPRequestHandler, directory=folder)
    server = ThreadingHTTPServer(("", 8765), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return address


def try_out(platform, app, store):
    installed = platform.deploy(app, store)
    print(f"✓ {app.name} is installed on {installed.address}", flush=True)
    wait_for(f"{app.name} to answer", lambda: Browser(installed.address).open("/"))
    keepsakes.leave(app, installed)
    platform.update(app, installed)
    wait_for(f"{app.name}'s new containers", lambda: replaced(app))
    wait_for(f"{app.name}'s data", lambda: keepsakes.still_there(app, installed))
    print(f"✓ {app.name} kept its data through an update", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("platform", choices=PLATFORMS)
    picks = {"choices": keepsakes.APPS, "default": [*keepsakes.APPS]}
    parser.add_argument("apps", nargs="*", **picks, help="default: all of them")
    parser.add_argument(
        "--live", action="store_true", help=f"use {SITE}, not this folder"
    )
    args = parser.parse_args()
    platform = import_module(f"platforms.{args.platform}")
    apps = checked_apps()
    store = SITE if args.live else serve(apps)
    platform.install()
    if (found := platform.listed(apps, store)) != len(apps):
        sys.exit(f"✗ {args.platform} takes {found} apps, and there are {len(apps)}")
    print(f"✓ {args.platform} takes all {found} apps", flush=True)
    for app in apps:
        if app.slug in args.apps:
            try_out(platform, app, store)


if __name__ == "__main__":
    main()
