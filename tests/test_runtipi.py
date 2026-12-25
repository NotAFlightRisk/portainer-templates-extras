import sys
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import COMPOSE, DETAILS, AppsTest, with_env, with_settings
from stores import runtipi, takes

VOLUME = """    volumes:
      - thing-data:/data
volumes:
  thing-data:
"""


class RuntipiTest(AppsTest):
    def field(self, setting, line="A: ${KEY:?}", note="Open {url}"):
        details = with_settings(KEY={"label": "Key"} | setting) | {"note": note}
        fields = runtipi.config(self.load(details, with_env(line)))["form_fields"]
        return next((f for f in fields if f["env_variable"] == "KEY"), None)

    def compose(self, *app):
        return yaml.safe_load(runtipi.compose_file(self.load(*app)))

    def test_it_only_asks_for_the_secrets_that_it_cant_make(self):
        for setting, line, expected in (
            ({"secret": "hex 32"}, "A: ${KEY:?}", ("random", 64)),
            ({"secret": "base64 32"}, "A: ${KEY:?}", ("random", 32)),
            ({"secret": "hex 64"}, "A: ${KEY:?}", ("password", None)),
            ({"secret": "hex 32"}, "KEY:", ("password", None)),
            ({"password": "hex 16"}, "A: ${KEY:?}", ("password", None)),
        ):
            with self.subTest(setting=setting, line=line):
                field = self.field(setting, line)
                self.assertEqual((field["type"], field.get("min")), expected)

    def test_it_fills_in_the_address_itself(self):
        self.assertIsNone(self.field({"url": "full"}))
        details = with_settings(KEY={"label": "Key", "url": "full"})
        app = self.compose(details, with_env("A: ${KEY:?}"))["services"]["app"]
        self.assertEqual(app["environment"]["A"], "${APP_PROTOCOL}://${APP_DOMAIN}")

    def test_a_setting_says_so_if_the_notes_call_it_by_its_name(self):
        hint = self.field({"help": "Handy."}, note="Set `KEY`")["hint"]
        self.assertEqual(hint, "Handy. This is KEY in the notes.")

    def test_it_opens_the_port_itself(self):
        app = self.compose()["services"]["app"]
        self.assertNotIn("ports", app)
        self.assertEqual(app["x-runtipi"], {"is_main": True, "internal_port": 8080})

    def test_data_goes_in_a_folder_that_comes_with_the_app(self):
        app = self.load(DETAILS, COMPOSE + VOLUME)
        made = runtipi.files([app])
        self.assertIn("apps/thing/data/thing-data/.gitkeep", made)
        compose = yaml.safe_load(made["apps/thing/docker-compose.yml"])
        folder = "${APP_DATA_DIR}/data/thing-data:/data"
        self.assertEqual(compose["services"]["app"]["volumes"], [folder])
        self.assertNotIn("volumes", compose)

    def test_an_app_that_cant_use_a_folder_is_left_out(self):
        reason = {"skip": {"folders": "it needs a real volume"}}
        app = self.load(DETAILS | reason, COMPOSE + VOLUME)
        self.assertEqual(takes(runtipi, [app]), [])


if __name__ == "__main__":
    unittest.main()
