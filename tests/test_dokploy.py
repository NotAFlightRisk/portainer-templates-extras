import json
import sys
import tomllib
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import COMPOSE, DETAILS, AppsTest, with_env, with_settings
from stores.dokploy import files


class DokployTest(AppsTest):
    def made(self, *app):
        built = files([self.load(*app)])
        folder = "dokploy/blueprints/thing"
        return built[f"{folder}/template.toml"], built[f"{folder}/docker-compose.yml"]

    def value(self, setting, variable):
        """What KEY is set to in the environment tab"""
        details = with_settings(KEY={"label": "Key"} | setting)
        template, _ = self.made(details, with_env(f"A: {variable}"))
        env = "\n".join(tomllib.loads(template)["config"]["env"]).splitlines()
        return next(
            line.removeprefix("KEY=") for line in env if line.startswith("KEY=")
        )

    def test_secrets_are_made_at_the_exact_size_the_app_wants(self):
        for setting, expected in (
            ({"secret": "hex 32"}, "${hash:64}"),
            ({"secret": "base64 32"}, "${base64:32}"),
            ({"password": "hex 16"}, "${hash:32}"),
        ):
            with self.subTest(setting=setting):
                self.assertEqual(self.value(setting, "${KEY:?}"), expected)

    def test_optional_secrets_are_made_too_but_passwords_are_up_to_you(self):
        extra = {"secret": "hex 32", "advanced": True}
        self.assertEqual(self.value(extra, "${KEY:-}"), "${hash:64}")
        self.assertEqual(self.value({"password": "hex 16"}, "${KEY:-}"), "")

    def test_addresses_are_the_domain_it_picks(self):
        for kind, default, expected in (
            ("full", "", "http://${main_domain}"),
            ("full", "http://localhost:80/", "http://${main_domain}/"),
            ("host", "", "${main_domain}"),
        ):
            with self.subTest(kind=kind, default=default):
                found = self.value({"url": kind}, f"${{KEY:-{default}}}")
                self.assertEqual(found, expected)

    def test_an_address_you_only_need_for_https_is_left_for_you_to_add(self):
        details = with_settings(KEY={"label": "Key", "url": "full", "advanced": True})
        template, _ = self.made(details, with_env("A: ${KEY:-}"))
        self.assertIn("\n#KEY=\n", template)

    def test_apps_are_told_about_the_proxy(self):
        self.assertEqual(self.value({"proxied": "true"}, "${KEY:-false}"), "true")

    def test_the_proxy_gets_the_web_port_and_it_isnt_published(self):
        template, compose = self.made()
        self.assertEqual(
            tomllib.loads(template)["config"]["domains"],
            [{"serviceName": "app", "port": 8080, "host": "${main_domain}"}],
        )
        self.assertNotIn("ports", yaml.safe_load(compose)["services"]["app"])
        self.assertNotIn("THING_PORT", template)

    def test_a_second_port_says_its_meant_to_be_there(self):
        _, compose = self.made(DETAILS, COMPOSE + '      - "2222:22"\n')
        self.assertTrue(compose.startswith("# dokploy: allow-host-ports\n"))
        self.assertEqual(
            yaml.safe_load(compose)["services"]["app"]["ports"], ["2222:22"]
        )

    def test_logos_are_files_next_to_the_template(self):
        for logo, expected in {
            "https://a.b/icon.svg?raw=true": "logo.svg",
            "https://avatars.githubusercontent.com/u/1?s=256": "logo.png",
        }.items():
            with self.subTest(logo=logo):
                listed = files([self.load(DETAILS | {"logo": logo})])[
                    "dokploy/meta.json"
                ]
                self.assertEqual(json.loads(listed)[0]["logo"], expected)


if __name__ == "__main__":
    unittest.main()
