"""Checks every app, then builds templates.json and the README's list from them"""

import argparse
import json
import os
import sys
from pathlib import Path

from checks import check
from model import ROOT, load_all, validator
from readme import README, fill_in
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


def write(files, folder):
    for path, text in files.items():
        (folder / path).parent.mkdir(parents=True, exist_ok=True)
        (folder / path).write_text(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    where = parser.add_mutually_exclusive_group()
    where.add_argument(
        "--check", action="store_true", help="check it all, but don't write anything"
    )
    where.add_argument(
        "--out", type=Path, help="write it to this folder instead of the repo"
    )
    args = parser.parse_args()
    apps = checked_apps()
    files = build(apps)
    if args.out:
        write(files, args.out)
    elif not args.check:
        write(files, ROOT)
        README.write_text(fill_in(README.read_text(), apps))
        print("Leave templates.json and the README out of your PR, a bot updates them")
    print(f"✓ {len(apps)} apps, all fine")


if __name__ == "__main__":
    main()
