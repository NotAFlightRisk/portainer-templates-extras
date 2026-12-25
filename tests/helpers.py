"""A small app that's fine as it is, and a test case for breaking it in different ways"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from checks import check
from model import load_all

DETAILS = {
    "name": "Thing",
    "tagline": "Does a thing",
    "description": "Does a thing, and does it well.",
    "categories": ["Tools"],
    "source": "https://github.com/you/thing",
    "logo": "https://example.com/logo.png",
    "web": {"service": "app", "port": 8080},
    "settings": {"THING_PORT": {"label": "Port"}},
    "note": "Open {url}",
}

COMPOSE = """services:
  app:
    image: you/thing:1
    restart: unless-stopped
    ports:
      - "${THING_PORT:-8080}:8080"
"""
DB = """  db:
    image: postgres:17
    restart: unless-stopped
"""


def with_settings(**settings):
    return DETAILS | {"settings": DETAILS["settings"] | settings}


def with_env(*lines):
    return COMPOSE + "    environment:\n" + "".join(f"      {line}\n" for line in lines)


class AppsTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def add(self, details=DETAILS, compose=COMPOSE, slug="thing"):
        app = self.folder / slug
        app.mkdir(exist_ok=True)
        text = details if isinstance(details, str) else json.dumps(details)
        (app / "app.yml").write_text(text)
        (app / "compose.yml").write_text(compose)

    def load(self, *app):
        self.add(*app)
        apps, problems = load_all(self.folder)
        self.assertEqual(problems, [])
        return apps[0]

    def problems(self):
        apps, problems = load_all(self.folder)
        return [message for _, message in problems + check(apps)]
