"""Checks every app, then builds each platform's files and the README's lists from them"""

import argparse
import json
import os
import sys
from dataclasses import replace
from functools import partial
from pathlib import Path
from urllib.parse import urlsplit

import git_server
import website
from checks import check
from model import ROOT, load_all, validator
from readme import README, apps_table, fill_in, platforms_table
from stores import (
    arcane,
    caprover,
    casaos,
    compose,
    coolify,
    dockhand,
    dokploy,
    portainer,
    runtipi,
    takes,
    truenas,
    umbrel,
    zimaos,
)
from versions import recount

STORES = [
    portainer,
    dockhand,
    arcane,
    dokploy,
    coolify,
    caprover,
    truenas,
    runtipi,
    umbrel,
    zimaos,
    casaos,
    compose,
]
CLONED = [runtipi, umbrel]
IN_GIT = [*CLONED, casaos]
ON_THE_SITE = [store for store in STORES if store not in CLONED]


def report(where, message, level="error"):
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::{level} file={where}::{message}")
    else:
        print(f"{'✗' if level == 'error' else '⚠'} {where}: {message}")


def checked_apps():
    """Every app, or a list of what needs fixing and a non-zero exit"""
    apps, problems = load_all()
    problems += check(apps)
    for where, message in problems:
        report(where, message)
    if problems:
        sys.exit(f"{len(problems)} problems to fix first")
    return apps


def made_by(stores, apps):
    """{path: contents} for the apps that each platform can take"""
    return {
        path: text
        for store in stores
        for path, text in store.files(takes(store, apps)).items()
    }


def build(apps):
    """{path: text} for the website and every platform, if Portainer would take its list"""
    files = made_by(ON_THE_SITE, apps) | website.files(apps, STORES)
    output = json.loads(files["templates.json"])
    errors = [*validator("portainer.json").iter_errors(output)]
    for error in errors:
        report("templates.json", f"{error.json_path}: {error.message}")
    if errors:
        sys.exit("Portainer would refuse this list")
    return files


def with_versions(apps, path):
    """The apps with their version filled in, and the ones that changed put up by one"""
    before = json.loads(path.read_text()) if path.exists() else {}
    after = recount(apps, before, partial(made_by, [arcane, runtipi]))
    path.write_text(json.dumps(after, indent=2, sort_keys=True) + "\n")
    return [replace(app, version=after[app.slug]["version"]) for app in apps]


def on_github(commit):
    """{path: text} for the site to send people to that commit with, whether or not they're git"""
    addresses = [urlsplit(store.URL).path.lstrip("/") for store in CLONED]
    refs = {f"{path}/info/refs": git_server.refs(commit) for path in addresses}
    return refs | {"_redirects": casaos.redirect(commit)}


def write(files, folder):
    for path, contents in files.items():
        data = contents.encode() if isinstance(contents, str) else contents
        (folder / path).parent.mkdir(parents=True, exist_ok=True)
        (folder / path).write_bytes(data)
        if data.startswith(b"#!"):
            (folder / path).chmod(0o755)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    where = parser.add_mutually_exclusive_group()
    where.add_argument(
        "--check", action="store_true", help="check it all, but don't write anything"
    )
    where.add_argument(
        "--out", type=Path, help="write it to this folder instead of the repo"
    )
    where.add_argument(
        "--git", type=Path, help="write what's in refs/stores/latest to this folder"
    )
    parser.add_argument("--commit", help="the one that refs/stores/latest is on")
    parser.add_argument(
        "--versions", type=Path, help="put changed apps up a version in this file"
    )
    parser.add_argument(
        "--digests", type=Path, help="what each image's tag is on, from digests.py"
    )
    args = parser.parse_args()
    apps = checked_apps()
    if args.versions:
        apps = with_versions(apps, args.versions)
    if args.digests:
        digests = json.loads(args.digests.read_text())
        apps = [replace(app, digests=digests) for app in apps]
    files, in_git = build(apps), made_by(IN_GIT, apps)
    if args.out:
        write(files | (on_github(args.commit) if args.commit else {}), args.out)
    elif args.git:
        write(in_git, args.git)
    elif not args.check:
        write(portainer.files(apps), ROOT)
        tables = {
            "platforms": platforms_table(STORES, apps),
            "apps": apps_table(apps, STORES),
        }
        README.write_text(fill_in(README.read_text(), tables))
        print("Leave templates.json and the README out of your PR, a bot updates them")
    print(f"✓ {len(apps)} apps, all fine")


if __name__ == "__main__":
    main()
