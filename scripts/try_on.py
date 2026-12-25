"""Installs apps on a real platform, updates them, and checks that they kept their data"""

import argparse
import gzip
import subprocess
import sys
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from importlib import import_module
from pathlib import Path

import git_server
import keepsakes
from browser import Browser, wait_for
from build import IN_GIT, STORES, build, checked_apps, made_by, on_github, write
from model import SITE
from platforms import replaced
from stores import slug, takes

# Nobody has this one, and some platforms won't load a list from a private address
SPARE_IP = "192.88.99.1"
FOLDER = Path(__file__).parent
PLATFORMS = sorted(path.stem for path in FOLDER.glob("platforms/[a-z]*.py"))


class Site(SimpleHTTPRequestHandler):
    """A folder of files, that hands git downloads over to a real git like the website does"""

    def __init__(self, *args, repo, **options):
        self.repo = repo
        super().__init__(*args, **options)

    def guess_type(self, path):
        asked = path.endswith("/info/refs")
        return git_server.TYPE + "advertisement" if asked else super().guess_type(path)

    def do_POST(self):
        wanted = self.rfile.read(int(self.headers["Content-Length"]))
        if self.headers["Content-Encoding"] == "gzip":
            wanted = gzip.decompress(wanted)
        command = ["git", "upload-pack", "--stateless-rpc", self.repo]
        found = subprocess.run(command, input=wanted, capture_output=True, check=True)
        self.send_response(200)
        self.send_header("Content-Type", git_server.TYPE + "result")
        self.end_headers()
        self.wfile.write(found.stdout)


def serve(apps):
    """Everything the site would have on it, but from here"""
    command = ["sudo", "ip", "address", "replace", f"{SPARE_IP}/32", "dev", "lo"]
    subprocess.run(command, check=True)
    address = f"http://{SPARE_IP}:8765"
    folder, repo = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp())
    for where, files in ((folder, build(apps)), (repo, made_by(IN_GIT, apps))):
        moved = {
            path: text.replace(SITE, address) if isinstance(text, str) else text
            for path, text in files.items()
        }
        write(moved, where)
    write(on_github(git_server.commit(repo)), folder)
    handler = partial(Site, directory=folder, repo=repo)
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
    ours = next(store for store in STORES if slug(store) == args.platform)
    every = checked_apps()
    apps, store = takes(ours, every), SITE if args.live else serve(every)
    platform.install()
    if (found := platform.listed(apps, store)) != len(apps):
        sys.exit(f"✗ {args.platform} takes {found} apps, and there are {len(apps)}")
    print(f"✓ {args.platform} takes all {found} apps", flush=True)
    for app in apps:
        if app.slug in args.apps:
            try_out(platform, app, store)


if __name__ == "__main__":
    main()
