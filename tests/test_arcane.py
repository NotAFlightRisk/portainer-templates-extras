import json
import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import COMPOSE, DETAILS, AppsTest
from stores.arcane import files


class RegistryTest(AppsTest):
    def template(self, app):
        return json.loads(files([app])["arcane.json"])["templates"][0]

    def test_categories_become_its_own_tags_without_repeats(self):
        found = ["Cloud", "Storage", "Home Automation"]
        app = self.load(DETAILS | {"categories": found})
        self.assertEqual(self.template(app)["tags"], ["storage", "home-automation"])

    def test_the_version_is_how_many_times_its_changed(self):
        app = replace(self.load(), version=7)
        self.assertEqual(self.template(app)["version"], "1.0.7")

    def test_the_hash_follows_the_compose_file_and_its_settings(self):
        before = self.template(self.load())["content_hash"]
        for change in [
            (DETAILS, COMPOSE.replace("thing:1", "thing:2")),
            (DETAILS | {"settings": {"THING_PORT": {"label": "Host port"}}}, COMPOSE),
        ]:
            with self.subTest(change=change):
                after = self.template(self.load(*change))["content_hash"]
                self.assertNotEqual(before, after)


if __name__ == "__main__":
    unittest.main()
