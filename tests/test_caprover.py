import json
import re
import sys
import unittest
from base64 import b64decode
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import COMPOSE, DB, DETAILS, AppsTest, with_env, with_settings
from pretend import caprover_form
from stores import caprover, takes

WEB, DATABASE = "$$cap_appname", "$$cap_appname-db"


class CapRoverTest(AppsTest):
    def template(self, *app):
        return caprover.template(self.load(*app))

    def environment(self, *lines, details=DETAILS):
        return self.template(details, with_env(*lines))["services"][WEB]["environment"]

    def test_each_service_is_an_app_that_the_others_can_still_find(self):
        waits = "    depends_on:\n      db:\n        condition: service_healthy\n"
        compose = with_env("A: http://db:5432") + waits + DB
        services = self.template(DETAILS, compose)["services"]
        self.assertEqual([*services], [WEB, DATABASE])
        self.assertEqual(services[WEB]["depends_on"], [DATABASE])
        self.assertEqual(
            services[WEB]["environment"], {"A": f"http://srv-captain--{DATABASE}:5432"}
        )
        self.assertEqual(
            [service["caproverExtra"] for service in services.values()],
            [
                {"containerHttpPort": 8080, "websocketSupport": True},
                {"notExposeAsWebApp": True},
            ],
        )

    def test_no_field_gets_mixed_up_with_one_that_starts_the_same(self):
        details = with_settings(THING={"label": "One"}, THING_TWO={"label": "Two"})
        template = json.dumps(
            self.template(details, with_env("A: ${THING_TWO:-b}", "B: ${THING:-a}"))
        )
        for field in json.loads(template)["caproverOneClickApp"]["variables"]:
            template = template.replace(field["id"], field["defaultValue"])
        environment = json.loads(template)["services"][WEB]["environment"]
        self.assertEqual(environment, {"A": "b", "B": "a"})

    def test_only_its_own_dollar_signs_are_left(self):
        details = with_settings(MODE={"label": "Mode", "advanced": True})
        found = self.environment("A: $$HOME/$$", "B: ${MODE:-dark}", details=details)
        self.assertEqual(found, {"A": "$HOME/$", "B": "dark"})

    def test_something_that_cant_be_blank_is_missing_instead(self):
        details = with_settings(KEY={"label": "Key", "advanced": True})
        self.assertEqual(self.environment("KEY:", "B: b", details=details), {"B": "b"})

    def test_a_base64_secret_is_the_right_length_once_its_decoded(self):
        for size in (31, 32, 33):
            details = with_settings(KEY={"label": "Key", "secret": f"base64 {size}"})
            app = self.load(details, with_env("A: ${KEY:?}"))
            _, values = caprover_form(json.dumps(caprover.template(app)), "thing")
            key = b64decode(values["$$cap_key$$"], validate=True)
            self.assertEqual(len(key), size)

    def test_a_variable_that_waits_for_a_setting_gets_a_box_of_its_own(self):
        details = with_settings(HOST={"label": "Mail server"})
        lines = with_env("A: ${HOST:-}", "PROTOCOL: ${HOST:+smtp}")
        template = self.template(details, lines)
        environment = template["services"][WEB]["environment"]
        self.assertEqual(environment["PROTOCOL"], "$$cap_protocol$$")
        *_, field = template["caproverOneClickApp"]["variables"]
        self.assertEqual(field["id"], "$$cap_protocol$$")
        self.assertIn("`smtp`", field["description"])

    def test_older_ones_only_miss_out_on_apps_that_run_something_else(self):
        self.assertEqual(self.template()["captainVersion"], 4)
        command = COMPOSE + "    command: serve\n"
        self.assertEqual(self.template(DETAILS, command)["captainVersion"], 5)

    def test_it_says_what_to_change_for_https(self):
        details = with_settings(URL={"label": "Address", "url": "full"})
        app = self.load(details, with_env('ALLOWED: "[${URL:?}]"'))
        *_, https = caprover.guide(app)
        self.assertIn("`ALLOWED` in `<app-name>`", https)

    def test_it_says_when_an_image_takes_a_while_to_check_itself(self):
        for check, slow in (("interval: 10s", True), ("start_period: 3m", False)):
            compose = f"{COMPOSE}    healthcheck:\n      {check}\n"
            guide = caprover.guide(self.load(DETAILS, compose))
            self.assertEqual("first healthcheck" in guide[-1], slow)

    def test_an_app_that_has_to_be_root_cant_go_on(self):
        app = self.load(DETAILS, COMPOSE + "    user: root\n")
        self.assertEqual(takes(caprover, [app]), [])
        self.assertRegex(caprover.skips(app), re.compile("certain user"))


if __name__ == "__main__":
    unittest.main()
