import sys
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import COMPOSE, DETAILS, AppsTest, with_env, with_settings
from stores.truenas import compose_file, guide


class TrueNasTest(AppsTest):
    def made(self, *app):
        return compose_file(self.load(*app))

    def value(self, setting, line):
        """What's after A: in the YAML, quotes and all"""
        made = self.made(with_settings(KEY={"label": "Key"} | setting), with_env(line))
        found = (line for line in made.splitlines() if line.startswith("      A: "))
        return next(found).removeprefix("      A: ")

    def test_only_what_it_cant_start_without_is_left_blank(self):
        for setting, variable, expected in (
            ({}, "${KEY:-hi}", "hi"),
            ({}, "'${KEY:-5432}'", "'5432'"),
            ({"password": "hex 16"}, "${KEY:-}", "''"),
            ({"password": "hex 16"}, "${KEY:?Set one}", '"${KEY:?}"'),
            ({"secret": "hex 32"}, "${KEY:-}", '"${KEY:?}"'),
            ({"url": "full"}, "${KEY:?Set it}", '"${KEY:?}"'),
            ({"url": "full"}, "${KEY:-http://a:80/}", '"${KEY:-http://a:80/}"'),
        ):
            with self.subTest(setting=setting, variable=variable):
                self.assertEqual(self.value(setting, f"A: {variable}"), expected)

    def test_a_secret_thats_only_a_name_is_left_blank_too(self):
        details = with_settings(KEY={"label": "Key", "secret": "hex 32"})
        self.assertIn('KEY: "${KEY:?}"\n', self.made(details, with_env("KEY:")))

    def test_shared_blocks_are_written_out_where_they_are_used(self):
        shared = COMPOSE.replace("  app:\n", "  app:\n    <<: *shared\n")
        made = self.made(DETAILS, "x-shared: &shared\n  init: true\n" + shared)
        self.assertNotIn("shared", made)
        self.assertIs(yaml.safe_load(made)["services"]["app"]["init"], True)

    def test_the_button_goes_to_the_web_page(self):
        web = DETAILS["web"] | {"path": "/admin"}
        portal = yaml.safe_load(self.made(DETAILS | {"web": web}))["x-portals"][0]
        self.assertEqual((portal["port"], portal["path"]), (8080, "/admin"))

    def test_notes_call_a_setting_what_the_yaml_does(self):
        details = with_settings(KEY={"label": "Key"})
        where = "to the stack's environment variables."
        for line, note, expected in (
            ("A: ${KEY:-}", f"Add `KEY=on` {where}", "Change `A` to `on` in its YAML."),
            ("A: ${KEY:-}", f"So add `KEY` set to `on` {where}", "So change `A` to"),
            ("A: ${KEY:-}", f"Add `KEY` (say `x`) {where}", "Add `A` (say `x`) to its"),
            ("A: ${KEY:+smtp}", f"Add `KEY` {where}", "Add `A` = `smtp` to its YAML."),
        ):
            with self.subTest(line=line, note=note):
                app = self.load(details | {"note": note}, with_env(line))
                self.assertIn(expected, guide(app)[0])

    def test_notes_find_settings_that_are_only_an_image_tag(self):
        details = with_settings(TAG={"label": "Tag"}) | {"note": "Set `TAG`."}
        app = self.load(details, COMPOSE.replace("thing:1", "thing:${TAG:-1}"))
        self.assertEqual(guide(app), ["Set the tag on its `image`."])


if __name__ == "__main__":
    unittest.main()
