"""Runs everything we build past each platform's own checks"""

import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import URLError

import pretend
from build import build, checked_apps, report, write
from jsonschema import Draft7Validator
from online import fetch
from stores.dokploy import folder as blueprint

ARCANE_SCHEMA = "https://registry.getarcane.app/schema.json"
DOKPLOY_TEMPLATES = "https://github.com/Dokploy/templates"
ADDRESS = "http://192.168.1.10:8080"


def run(*command, check=False, env=None):
    command = [str(part) for part in command]
    return subprocess.run(command, capture_output=True, text=True, check=check, env=env)


def config(*args, env=None):
    """What docker compose makes of a compose file, with nothing of ours in the way"""
    env = {"PATH": os.environ["PATH"], "HOME": os.environ["HOME"], **(env or {})}
    command = ["docker", "compose", "-p", "check", *args, "config"]
    return run(*command, env=env, check=False)


def each(apps, problem):
    """[(file, problem)] for the apps that have one"""
    with ThreadPoolExecutor() as pool:
        found = zip(apps, pool.map(problem, apps), strict=True)
        return [(f"apps/{app.slug}/compose.yml", why) for app, why in found if why]


def compose(apps, folder):
    def problem(app):
        needed = {
            s.name: pretend.form_value(s, ADDRESS) for s in app.settings if s.required
        }
        file, example = ["-f", folder / app.slug / "compose.yml"], folder / app.slug
        example /= "example.env"
        if needed and not config(*file, "--env-file", example).returncode:
            return "starts without the settings that it needs"
        alone, together = (
            config(*file, "--env-file", env, env=needed)
            for env in (os.devnull, example)
        )
        if together.returncode:
            return together.stderr.strip()
        if alone.stdout != together.stdout:
            return "example.env doesn't match the defaults in compose.yml"
        return None

    return each(apps, problem)


def arcane(_, folder):
    schema = json.loads(fetch(ARCANE_SCHEMA)[1])
    registry = json.loads((folder / "arcane.json").read_text())
    return [
        ("arcane.json", f"{error.json_path}: {error.message}")
        for error in Draft7Validator(schema).iter_errors(registry)
    ]


def starts(app, platform):
    """What docker compose has to say about a platform's version of the app, if anything"""
    with tempfile.TemporaryDirectory() as folder:
        pretend.write(app, platform, ADDRESS, Path(folder))
        done = config("--project-directory", folder)
        failed = (
            f"docker compose stopped with {done.returncode}" if done.returncode else ""
        )
        return done.stderr.strip() or failed


def dokploy(apps, folder):
    theirs = folder / "dokploy-templates"
    run("git", "clone", "--depth=1", DOKPLOY_TEMPLATES, theirs, check=True)
    theirs /= "build-scripts"
    run("npm", "ci", "--ignore-scripts", "--prefix", theirs, check=True)
    tsx = theirs / "node_modules" / ".bin" / "tsx"

    def problem(app):
        ours = folder / blueprint(app)
        for script, *args in (
            ("validate-template.ts", "--dir", ours),
            ("validate-docker-compose.ts", "--file", ours / "docker-compose.yml"),
        ):
            done = run(tsx, theirs / script, *args, check=False)
            if done.returncode:
                return f"Dokploy's {script} says {done.stdout.strip()}{done.stderr}"
        return starts(app, "dokploy")

    return each(apps, problem)


def coolify(apps, _):
    return each(apps, lambda app: starts(app, "coolify"))


def truenas(apps, _):
    return each(apps, lambda app: starts(app, "truenas"))


CHECKS = {
    "Docker Compose": compose,
    "Arcane": arcane,
    "Dokploy": dokploy,
    "Coolify": coolify,
    "TrueNAS": truenas,
}


def main():
    apps = checked_apps()
    failed = []
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        write(build(apps), folder)
        for name, check in CHECKS.items():
            try:
                problems = check(apps, folder)
            except (URLError, subprocess.CalledProcessError) as err:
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
