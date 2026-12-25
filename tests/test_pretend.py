import base64
import sys
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import AppsTest, with_env, with_settings
from pretend import (
    STAND_IN,
    as_coolify,
    as_dokploy,
    as_truenas,
    as_umbrel,
    form_values,
)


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


class UmbrelTest(AppsTest):
    def test_the_secrets_it_makes_are_ones_the_app_can_use(self):
        recipes = {"HEX": "hex 32", "LONG": "hex 64", "BASE64": "base64 48"}
        settings = {k: {"label": k, "secret": v} for k, v in recipes.items()}
        lines = [f"{name}: ${{{name}:?}}" for name in settings]
        app = self.load(with_settings(**settings), with_env(*lines))
        _, env = as_umbrel(app, "http://127.0.0.1:8080")
        values = dict(line.split("=", 1) for line in env.splitlines())
        self.assertEqual(len(bytes.fromhex(values["HEX"])), 32)
        self.assertEqual(len(bytes.fromhex(values["LONG"])), 64)
        self.assertEqual(len(base64.b64decode(values["BASE64"], validate=True)), 48)


class CoolifyTest(AppsTest):
    def values(self, setting, compose):
        app = self.load(with_settings(KEY={"label": "Key"} | setting), compose)
        _, env = as_coolify(app, "http://127.0.0.1:8080")
        return dict(line.split("=", 1) for line in env.splitlines())

    def test_every_container_gets_everything(self):
        compose, _ = as_coolify(self.load(), "http://127.0.0.1:8080")
        self.assertIn("env_file: .env\n", compose)

    def test_only_what_it_would_notice_is_filled_in(self):
        asked = self.values({"secret": "base64 48"}, with_env("A: ${KEY:?}"))
        self.assertEqual(len(base64.b64decode(asked["KEY"].strip("'"))), 48)
        optional = self.values({"password": "hex 16"}, with_env("A: ${KEY:-}"))
        self.assertEqual(optional, {"SERVICE_URL_APP_8080": "http://127.0.0.1:8080"})


class TrueNasTest(AppsTest):
    def test_every_blank_is_filled_in(self):
        settings = {
            "KEY": {"label": "Key", "secret": "hex 32"},
            "THING_URL": {"label": "Address", "url": "full"},
        }
        env = with_env("A: ${KEY:-}", "B: ${THING_URL:-http://localhost:8080/}")
        app = self.load(with_settings(**settings), env)
        compose, _ = as_truenas(app, "http://127.0.0.1:8080")
        made = yaml.safe_load(compose)["services"]["app"]["environment"]
        self.assertEqual(len(bytes.fromhex(made["A"])), 32)
        self.assertEqual(made["B"], "http://127.0.0.1:8080/")


if __name__ == "__main__":
    unittest.main()
