"""Runs everything we build past each platform's own checks"""

import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import URLError

from build import build, checked_apps, report, write
from jsonschema import Draft7Validator
from online import fetch
from smoke import form_value

ARCANE_SCHEMA = "https://registry.getarcane.app/schema.json"
ADDRESS = "http://192.168.1.10:8080"


def config(folder, env_file, env):
    """What docker compose makes of a folder's compose.yml, with this .env next to it"""
    command = ["docker", "compose", "-p", "check", "--env-file", str(env_file)]
    command += ["-f", str(folder / "compose.yml"), "config"]
    env = {"PATH": os.environ["PATH"], "HOME": os.environ["HOME"], **env}
    return subprocess.run(command, capture_output=True, text=True, env=env, check=False)


def compose_problem(app, folder):
    """Why compose.yml and example.env don't work together, or None"""
    needed = {s.name: form_value(s, ADDRESS) for s in app.settings if s.required}
    example = folder / "example.env"
    if needed and not config(folder, example, {}).returncode:
        return "starts without the settings that it needs"
    alone, together = (config(folder, env, needed) for env in (os.devnull, example))
    if together.returncode:
        return together.stderr.strip()
    if alone.stdout != together.stdout:
        return "example.env doesn't match the defaults in compose.yml"
    return None


def compose(apps, folder):
    with ThreadPoolExecutor() as pool:
        found = pool.map(lambda app: compose_problem(app, folder / app.slug), apps)
        return [
            (f"apps/{app.slug}/compose.yml", problem)
            for app, problem in zip(apps, found, strict=True)
            if problem
        ]


def arcane(apps, folder):
    schema = json.loads(fetch(ARCANE_SCHEMA)[1])
    registry = json.loads((folder / "arcane.json").read_text())
    return [
        ("arcane.json", f"{error.json_path}: {error.message}")
        for error in Draft7Validator(schema).iter_errors(registry)
    ]


CHECKS = {"Docker Compose": compose, "Arcane": arcane}


def main():
    apps = checked_apps()
    failed = []
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        write(build(apps), folder)
        for name, check in CHECKS.items():
            try:
                problems = check(apps, folder)
            except URLError as err:
                skipped = f"couldn't download {name}'s checks, so skipped them ({err})"
                report("scripts/validate.py", skipped, "warning")
                continue
            for where, problem in problems:
                report(where, problem)
            print(f"{'✗' if problems else '✓'} {name}")
            failed += [name] if problems else []
    if failed:
        sys.exit(f"{' and '.join(failed)} wouldn't take what we built")


if __name__ == "__main__":
    main()
