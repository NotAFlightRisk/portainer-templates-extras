import base64
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import AppsTest, with_env, with_settings
from pretend import STAND_IN, as_dokploy, form_values


class FormValuesTest(AppsTest):
    def values(self, name, setting, compose):
        app = self.load(with_settings(**{name: setting}), with_env(f"A: {compose}"))
        return form_values(app, "http://127.0.0.1:8080")

    def test_optional_fields_are_left_at_their_defaults(self):
        values = self.values("KEY", {"label": "Key"}, "${KEY:-}")
        self.assertEqual(values, {"THING_PORT": "8080", "KEY": ""})

    def test_required_addresses_are_where_it_really_is(self):
        for kind, expected in {
            "full": "http://127.0.0.1:8080",
            "host": "127.0.0.1",
        }.items():
            with self.subTest(kind=kind):
                setting = {"label": "Address", "url": kind}
                values = self.values("THING_URL", setting, "${THING_URL:?}")
                self.assertEqual(values["THING_URL"], expected)

    def test_required_secrets_follow_their_recipe(self):
        decoders = {
            "hex 32": bytes.fromhex,
            "base64 32": lambda value: base64.b64decode(value, validate=True),
        }
        for recipe, decode in decoders.items():
            with self.subTest(recipe=recipe):
                values = self.values(
                    "KEY", {"label": "Key", "secret": recipe}, "${KEY:?}"
                )
                self.assertEqual(len(decode(values["KEY"])), 32)

    def test_required_passwords_only_you_know_get_the_stand_in(self):
        setting = {"label": "Key", "password": "chosen"}
        self.assertEqual(self.values("KEY", setting, "${KEY:?}")["KEY"], STAND_IN)

    def test_compose_only_settings_arent_sent(self):
        advanced = {"label": "Key", "advanced": True}
        self.assertNotIn("KEY", self.values("KEY", advanced, "${KEY:-a}"))


class DokployTest(AppsTest):
    def test_everything_it_fills_in_is_filled_in(self):
        recipes = {"HEX": "hex 32", "BASE64": "base64 32"}
        settings = {k: {"label": k, "secret": v} for k, v in recipes.items()}
        settings |= {k: {"label": k, "url": k.lower()} for k in ("FULL", "HOST")}
        lines = [f"{name}: ${{{name}:?}}" for name in settings]
        app = self.load(with_settings(**settings), with_env(*lines))
        _, env = as_dokploy(app, "http://127.0.0.1:8080")
        values = dict(line.split("=", 1) for line in env.splitlines() if "=" in line)
        self.assertEqual(len(bytes.fromhex(values["HEX"])), 32)
        self.assertEqual(len(base64.b64decode(values["BASE64"], validate=True)), 32)
        self.assertEqual(values["FULL"], "http://127.0.0.1:8080")
        self.assertEqual(values["HOST"], "127.0.0.1")
        self.assertNotIn("$", env)


if __name__ == "__main__":
    unittest.main()
