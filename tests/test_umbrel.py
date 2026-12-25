import sys
import unittest
from dataclasses import replace
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import COMPOSE, DB, DETAILS, AppsTest, with_env, with_settings
from stores import takes, umbrel

VOLUME = """    volumes:
      - thing-data:/data
volumes:
  thing-data:
"""


class UmbrelTest(AppsTest):
    def made(self, *app):
        files = umbrel.files([self.load(*app)])
        return {path.removeprefix("selfhosted-thing/"): t for path, t in files.items()}

    def services(self, *app):
        return yaml.safe_load(self.made(*app)["docker-compose.yml"])["services"]

    def manifest(self, *app):
        return yaml.safe_load(self.made(*app)["umbrel-app.yml"])

    def test_services_have_the_apps_name_in_front_as_everything_shares_a_network(self):
        services = self.services(DETAILS, with_env("A: http://db:5432") + DB)
        self.assertEqual(
            services["app"]["environment"]["A"], "http://selfhosted-thing-db:5432"
        )
        for name in ("app", "db"):
            aliases = services[name]["networks"]["default"]["aliases"]
            self.assertEqual(aliases, [f"selfhosted-thing-{name}"])

    def test_umbrel_opens_the_port_with_a_2_in_front(self):
        services = self.services()
        self.assertNotIn("ports", services["app"])
        self.assertEqual(
            services["app_proxy"]["environment"],
            {"APP_HOST": "selfhosted-thing_app_1", "APP_PORT": 8080},
        )
        self.assertEqual(self.manifest()["port"], 28080)
        five = COMPOSE.replace(":-8080", ":-18080")
        self.assertEqual(self.manifest(DETAILS, five)["port"], 18080)

    def test_nobody_gets_asked_for_anything(self):
        details = with_settings(
            KEY={"label": "Key", "secret": "hex 32"},
            PASS={"label": "Password", "password": "hex 16"},
            URL={"label": "Address", "url": "full"},
            MODE={"label": "Mode"},
        )
        lines = ("A: ${KEY:?}", "B: ${PASS:?}", "C: ${URL:?}", "D: ${MODE:-dark}")
        app = (details | {"login": {"password": "PASS"}}, with_env(*lines))
        self.assertEqual(
            self.services(*app)["app"]["environment"],
            {
                "A": "${KEY}",
                "B": "${APP_PASSWORD}",
                "C": "http://${DEVICE_DOMAIN_NAME}:${APP_PROXY_PORT}",
                "D": "dark",
            },
        )
        self.assertIn('export KEY="$(secret KEY 64)"', self.made(*app)["exports.sh"])
        manifest = self.manifest(*app)
        self.assertTrue(manifest["deterministicPassword"])
        defaults = {s["name"]: s["default"] for s in manifest["environment"]}
        address = "http://umbrel.local:28080"
        expected = {"B": "made by Umbrel", "C": address, "D": "dark"}
        self.assertEqual(defaults, expected)

    def test_notes_go_by_what_the_container_calls_a_setting(self):
        details = with_settings(MODE={"label": "Mode"}, TAG={"label": "Tag"})
        details |= {"note": "Set `MODE` or `TAG` in the stack's environment variables"}
        compose = with_env("COLOUR: ${MODE:-dark}").replace(
            "thing:1", "thing:${TAG:-1}"
        )
        about = self.manifest(details, compose)["description"]
        self.assertIn("Set `COLOUR` or `TAG` in its environment variables", about)
        self.assertIn("`TAG` can't be changed on Umbrel", about)

    def test_only_folders_that_belong_to_somebody_else_get_a_hook(self):
        for owner, expected in {"1000:1000": False, "82:82": True}.items():
            with self.subTest(owner=owner):
                details = DETAILS | {"owner": {"thing-data": owner}}
                made = self.made(details, COMPOSE + VOLUME)
                self.assertIn("data/thing-data/.gitkeep", made)
                self.assertEqual("hooks/pre-start" in made, expected)
        self.assertTrue(made["hooks/pre-start"].endswith("\ngive thing-data 82:82\n"))

    def test_theres_an_update_whenever_an_image_moves(self):
        app = self.load()
        moved = replace(app, digests={"you/thing:1": "sha256:abc"})
        self.assertIn("image: you/thing:1@sha256:abc\n", umbrel.compose_file(moved))
        versions = {umbrel.manifest(a, umbrel.runs(a))["version"] for a in (app, moved)}
        self.assertEqual(len(versions), 2)

    def test_an_app_that_cant_use_a_folder_is_left_out(self):
        reason = {"skip": {"folders": "it needs a real volume"}}
        app = self.load(DETAILS | reason, COMPOSE + VOLUME)
        self.assertEqual(takes(umbrel, [app]), [])


if __name__ == "__main__":
    unittest.main()
