"""Checks no compose file has lost a name that people's stacks already rely on"""

import argparse
import subprocess
import sys

import yaml
from build import checked_apps, report
from checks import volume_source
from model import ROOT, Loader, variables


def names(compose):
    services = compose["services"]
    mounts = [mount for s in services.values() for mount in s.get("volumes") or []]
    return {
        "service": set(services),
        "volume": {volume_source(mount) for mount in mounts} - {""},
        "variable": set(variables(compose)),
    }


def lost(old, new):
    """What was in the old compose file and isn't in the new one, like 'volume wallos-db'"""
    kept = names(new)
    return [
        f"{kind} {name}"
        for kind, had in names(old).items()
        for name in sorted(had - kept[kind])
    ]


def git(*args):
    return subprocess.run(
        ["git", *args], cwd=ROOT, check=True, text=True, stdout=subprocess.PIPE
    ).stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "base", nargs="?", default="origin/main", help="what to compare with"
    )
    base = parser.parse_args().base
    apps = {f"apps/{app.slug}/compose.yml": app.compose for app in checked_apps()}
    options = ["--name-only", "--no-renames", "--diff-filter=MD"]
    changed = git("diff", *options, base, "--", "apps/*/compose.yml").splitlines()
    gone = []
    for path in changed:
        if path in apps:
            old = yaml.load(git("show", f"{base}:{path}"), Loader)
            gone += [(path, name) for name in lost(old, apps[path])]
        else:
            print(f"⚠ {path} is gone, so anyone who's deployed it can't update it")
    for path, name in gone:
        report(path, f"{name} is gone, which breaks everyone's next update")
    if gone:
        sys.exit(1)
    print(f"✓ {len(changed)} compose files changed, and no names are missing")


if __name__ == "__main__":
    main()
