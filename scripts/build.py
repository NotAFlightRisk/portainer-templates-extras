"""Checks every app, then writes templates.json from them"""

import argparse
import json
import os
import sys

from checks import check
from model import ROOT, load_all, validator
from stores import portainer


def report(where, message):
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::error file={where}::{message}")
    else:
        print(f"✗ {where}: {message}")


def checked_apps():
    """Every app, or a list of what needs fixing and a non-zero exit"""
    apps, problems = load_all()
    problems += check(apps)
    for where, message in problems:
        report(where, message)
    if problems:
        sys.exit(f"{len(problems)} problems to fix first")
    return apps


def build(apps):
    """{path: text} for everything we generate, as long as Portainer would take it"""
    files = portainer.files(apps)
    output = json.loads(files["templates.json"])
    errors = [*validator("portainer.json").iter_errors(output)]
    for error in errors:
        report("templates.json", f"{error.json_path}: {error.message}")
    if errors:
        sys.exit("Portainer would refuse this list")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="fail if anything is stale"
    )
    args = parser.parse_args()
    apps = checked_apps()
    files = build(apps)
    if not args.check:
        for path, text in files.items():
            (ROOT / path).write_text(text)
        print(f"✓ wrote {len(apps)} apps to {', '.join(files)}")
        return
    stale = [
        path
        for path, text in files.items()
        if not (ROOT / path).exists() or (ROOT / path).read_text() != text
    ]
    for path in stale:
        report(path, "out of date, run python3 scripts/build.py and commit it")
    if stale:
        sys.exit(1)
    print(f"✓ {len(apps)} apps, all valid, and templates.json is up to date")


if __name__ == "__main__":
    main()
