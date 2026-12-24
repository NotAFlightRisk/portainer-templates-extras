import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from checks import RULES
from helpers import COMPOSE, DETAILS, AppsTest, with_env, with_settings

KEY = {"label": "Key"}

BREAKS = {
    "notes": (
        {"note": "Set the <b>key</b> first"},
        COMPOSE,
        "note can only have **bold**, _italics_, `code` and [links](https://...) in it",
    ),
    "options": (
        with_settings(MODE={"label": "Mode", "options": {"a": "A", "b": "B"}}),
        with_env("MODE: ${MODE:-c}"),
        "MODE defaults to 'c', which isn't one of its options",
    ),
    "secrets": (
        with_settings(ACCESS_AUTH_CODE=KEY),
        with_env("CODE: ${ACCESS_AUTH_CODE:-letmein}"),
        "ACCESS_AUTH_CODE looks like a secret, so it can't have a default",
    ),
    "form": (
        with_settings(MODE=KEY),
        with_env("MODE: ${MODE-a}"),
        "write MODE as ${MODE:-default} or ${MODE:?} in compose.yml",
    ),
    "version": ({}, 'version: "3"\n' + COMPOSE, "has a top-level version key, drop it"),
    "images": (
        {},
        COMPOSE.replace("thing:1", "thing@sha256:abc"),
        "app needs an image with a tag",
    ),
    "names": (
        {},
        COMPOSE + "    container_name: thing\n",
        "app sets container_name, so the stack could only run once",
    ),
    "restarts": (
        {},
        COMPOSE.replace("unless-stopped", "always"),
        "app needs restart: unless-stopped",
    ),
    "host_access": (
        {},
        COMPOSE + "    privileged: true\n    network_mode: host\n",
        "app asks for host access (privileged, network_mode)",
    ),
    "host_paths": (
        {},
        COMPOSE + "    volumes: [./data:/data]\n",
        "app binds a host path, use a named volume",
    ),
    "ports": (
        {},
        COMPOSE.replace(":-8080", ":-99999"),
        "app port ${THING_PORT:-99999}:8080 is out of range",
    ),
}


class RulesTest(AppsTest):
    def test_every_rule_catches_what_its_there_for(self):
        for rule, (details, compose, message) in BREAKS.items():
            with self.subTest(rule=rule):
                self.add(DETAILS | details, compose)
                self.assertEqual(self.problems(), [message])

    def test_every_rule_has_been_seen_to_fail(self):
        rules = {rule.__name__ for rules in RULES.values() for rule in rules}
        self.assertEqual(rules - {"slugs"}, BREAKS.keys())

    def test_a_good_app_has_nothing_wrong_with_it(self):
        self.add()
        self.assertEqual(self.problems(), [])

    def test_folders_are_lowercase_with_dashes(self):
        self.add(slug="My_App")
        self.assertIn("rename the folder, My_App isn't", self.problems()[0])

    def test_names_that_only_differ_by_case_and_punctuation_clash(self):
        self.add()
        self.add(DETAILS | {"name": "THING!"}, slug="thing-two")
        self.assertEqual(self.problems(), ["same name as apps/thing"])

    def test_every_image_needs_a_tag(self):
        for image in ("you/thing", "localhost:5000/thing"):
            with self.subTest(image=image):
                self.add(compose=COMPOSE.replace("you/thing:1", image))
                self.assertEqual(self.problems(), ["app needs an image with a tag"])

    def test_a_note_can_have_angle_brackets_in_code(self):
        self.add(DETAILS | {"note": "Open `http://<your-host>:8080`"})
        self.assertEqual(self.problems(), [])

    def test_compose_only_settings_cant_be_required(self):
        advanced = with_settings(MODE=KEY | {"advanced": True})
        self.add(advanced, with_env("MODE: ${MODE:?}"))
        self.assertEqual(
            self.problems(),
            ["MODE is required, so it has to be on the form rather than advanced"],
        )

    def test_settings_that_have_to_stay_unset_are_kept_off_the_form(self):
        self.add(with_settings(MODE=KEY), with_env("MODE:"))
        self.assertEqual(
            self.problems(),
            ["MODE has to stay unset, so mark it advanced to keep it off the form"],
        )
        self.add(with_settings(MODE=KEY | {"advanced": True}), with_env("MODE:"))
        self.assertEqual(self.problems(), [])

    def test_ports_are_written_the_short_way(self):
        self.add(compose=COMPOSE + "      - { target: 80, published: 8081 }\n")
        self.assertEqual(
            self.problems(), ['app spells a port out, write it like "8080:80"']
        )

    def test_a_default_cant_be_another_variable(self):
        settings = with_settings(MODE=KEY, OTHER=KEY)
        self.add(settings, with_env("A: ${MODE:-$OTHER}", "B: ${OTHER:-}"))
        self.assertEqual(
            self.problems(),
            ["MODE has another variable in its default, so give it a plain one"],
        )

    def test_a_setting_only_gets_one_default(self):
        self.add(with_settings(MODE=KEY), with_env("A: ${MODE:-a}", "B: ${MODE:-b}"))
        self.assertEqual(
            self.problems(), ["MODE has more than one default in compose.yml"]
        )


if __name__ == "__main__":
    unittest.main()
