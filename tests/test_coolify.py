import sys
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import COMPOSE, DETAILS, AppsTest, with_env, with_settings
from stores.coolify import compose_file, files


class CoolifyTest(AppsTest):
    def made(self, *app):
        return files([self.load(*app)])["coolify/thing.yml"]

    def with_key(self, setting, variable):
        details = with_settings(THING_KEY={"label": "Key"} | setting)
        return self.made(details, with_env(f"A: {variable}"))

    def value(self, setting, variable):
        """What A is set to in the compose file"""
        services = yaml.safe_load(self.with_key(setting, variable))["services"]
        return services["app"]["environment"]["A"]

    def test_secrets_are_made_at_the_exact_size_the_app_wants(self):
        for recipe, expected in {
            "hex 16": "${SERVICE_HEX_32_THINGKEY}",
            "hex 32": "${SERVICE_HEX_64_THINGKEY}",
            "base64 32": "${SERVICE_REALBASE64_32_THINGKEY}",
        }.items():
            with self.subTest(recipe=recipe):
                found = self.value({"secret": recipe}, "${THING_KEY:?}")
                self.assertEqual(found, expected)

    def test_a_size_it_cant_do_is_asked_for_rather_than_rounded(self):
        made = self.with_key({"secret": "base64 48"}, "${THING_KEY:?Set a key}")
        self.assertIn("A: ${THING_KEY:?} # Key\n", made)
        self.assertIn("fill in THING_KEY in Environment Variables", made)
        self.assertIn("openssl rand -base64 48", made)

    def test_other_platforms_dont_get_what_it_adds_for_itself(self):
        app = self.load(
            with_settings(KEY={"label": "Key", "secret": "hex 32"}), with_env("KEY:")
        )
        compose_file(app)
        self.assertEqual(app.services["app"]["environment"], {"KEY": None})

    def test_hints_never_end_up_as_the_password(self):
        for recipe in ("hex 16", "hex 12"):
            with self.subTest(recipe=recipe):
                made = self.with_key({"password": recipe}, "${THING_KEY:?Set one}")
                self.assertNotIn("Set one", made)

    def test_the_note_says_where_to_find_passwords_but_not_secrets(self):
        where = "it's SERVICE_HEX_32_THINGKEY in Environment Variables"
        password = self.with_key({"password": "hex 16"}, "${THING_KEY:?}")
        secret = self.with_key({"secret": "hex 16"}, "${THING_KEY:?}")
        self.assertIn(where, password)
        self.assertNotIn(where, secret)

    def test_optional_secrets_are_made_too_but_passwords_are_up_to_you(self):
        extra = {"secret": "hex 32", "advanced": True}
        self.assertEqual(
            self.value(extra, "${THING_KEY:-}"), "${SERVICE_HEX_64_THINGKEY}"
        )
        self.assertEqual(
            self.value({"password": "hex 16"}, "${THING_KEY:-}"), "${THING_KEY:-}"
        )

    def test_secrets_are_always_somewhere_coolify_will_notice(self):
        for setting, compose in (
            ({"password": "hex 16"}, COMPOSE + "    command: --key=${THING_KEY:?}\n"),
            ({"secret": "hex 16", "advanced": True}, with_env("THING_KEY:")),
        ):
            with self.subTest(compose=compose):
                details = with_settings(THING_KEY={"label": "Key"} | setting)
                made = yaml.safe_load(self.made(details, compose))["services"]["app"]
                key = "${SERVICE_HEX_32_THINGKEY}"
                self.assertEqual(made["environment"]["THING_KEY"], key)
                self.assertIn(made.get("command"), (None, f"--key={key}"))

    def test_addresses_are_the_domain_it_picks(self):
        for kind, variable, expected in (
            ("full", "${THING_KEY:?}", "${SERVICE_URL_APP}"),
            ("full", "${THING_KEY:-http://localhost:80/}", "${SERVICE_URL_APP}/"),
            ("host", "${THING_KEY:?}", "${SERVICE_FQDN_APP}"),
        ):
            with self.subTest(kind=kind, variable=variable):
                self.assertEqual(self.value({"url": kind}, variable), expected)

    def test_apps_are_told_about_the_proxy(self):
        found = self.value({"proxied": "true"}, "${THING_KEY:-false}")
        self.assertEqual(found, "${THING_KEY:-true}")

    def test_the_domain_goes_to_the_web_port_and_it_isnt_published(self):
        compose = COMPOSE.replace("  app:", "  my-app:")
        details = DETAILS | {"web": {"service": "my-app", "port": 8080}}
        made = yaml.safe_load(self.made(details, compose))["services"]["my-app"]
        self.assertEqual(made["environment"], {"SERVICE_URL_MYAPP_8080": None})
        self.assertNotIn("ports", made)

    def test_labels_only_go_next_to_the_variable_they_describe(self):
        details = with_settings(THING_KEY={"label": "Key"})
        env = with_env("A: ${THING_KEY:-a}", "B: http://${THING_KEY:-a}/b")
        made = self.made(details, env)
        self.assertIn("A: ${THING_KEY:-a} # Key\n", made)
        self.assertIn("B: http://${THING_KEY:-a}/b\n", made)


if __name__ == "__main__":
    unittest.main()
