import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import DETAILS, AppsTest, with_env, with_settings
from stores import caprover, coolify, dokploy, portainer, runtipi, truenas, umbrel
from website import files

STORES = [portainer, dokploy, coolify, caprover, truenas, runtipi, umbrel]


class WebsiteTest(AppsTest):
    def on(self, *app):
        output = json.loads(files([self.load(*app)], STORES)["apps.json"])
        return output["apps"][0]["on"]

    def test_platforms_only_ask_for_what_they_cant_do_themselves(self):
        details = with_settings(
            KEY={"label": "Key", "secret": "hex 32"},
            TOKEN={"label": "Token", "password": "chosen"},
            THING_URL={"label": "Address", "url": "full"},
        )
        env = with_env("A: ${KEY:?}", "B: ${TOKEN:?}", "C: ${THING_URL:?}")
        found = {name: about["asks"] for name, about in self.on(details, env).items()}
        everything = ["KEY", "TOKEN", "THING_URL"]
        self.assertEqual(
            found,
            {
                "portainer": everything,
                "dokploy": ["TOKEN"],
                "coolify": ["TOKEN"],
                "caprover": ["TOKEN"],
                "truenas": everything,
                "runtipi": ["TOKEN"],
                "umbrel": [],
            },
        )

    def test_an_app_that_wont_run_somewhere_says_why(self):
        reason = "it needs a real volume"
        on = self.on(DETAILS | {"skip": {"folders": reason}})
        self.assertEqual((on["runtipi"]["skip"], on["runtipi"]["guide"]), (reason, []))
        self.assertIsNone(on["portainer"]["skip"])

    def test_only_lists_the_settings_that_a_platform_has(self):
        found = {name: about["settings"] for name, about in self.on().items()}
        port = {"THING_PORT": {"name": "THING_PORT", "default": "8080"}}
        self.assertEqual(
            found,
            {
                "portainer": port,
                "dokploy": {},
                "coolify": {},
                "caprover": {},
                "truenas": {},
                "runtipi": {},
                "umbrel": {},
            },
        )

    def test_it_says_if_an_app_ends_up_on_another_port(self):
        on = self.on()
        self.assertIsNone(on["portainer"]["address"])
        self.assertEqual(on["umbrel"]["address"], "http://umbrel.local:28080")

    def test_settings_are_what_you_would_find_on_that_platform(self):
        details = with_settings(
            KEY={"label": "Key", "secret": "hex 32"},
            PROXY={"label": "Behind a proxy?", "proxied": "true"},
            THING_URL={"label": "Address", "url": "full"},
        )
        env = with_env("A: ${KEY:?}", "B: ${PROXY:-false}", "C: ${THING_URL:?}")
        on = self.on(details, env)
        self.assertEqual(on["portainer"]["settings"]["PROXY"]["default"], "false")
        self.assertEqual(on["dokploy"]["settings"]["PROXY"]["default"], "true")
        self.assertEqual(
            on["coolify"]["settings"],
            {
                "KEY": {"name": "SERVICE_HEX_64_KEY", "default": ""},
                "PROXY": {"name": "PROXY", "default": "true"},
            },
        )

    def test_notes_can_go_on_the_page_as_they_are(self):
        found = self.on(DETAILS | {"note": "Open {url}/a, **not** <i>that</i>"})
        address = "<code>http://&lt;your-host&gt;:8080/a</code>"
        self.assertEqual(
            found["portainer"]["guide"],
            [f"Open {address}, <b>not</b> &lt;i&gt;that&lt;/i&gt;"],
        )


if __name__ == "__main__":
    unittest.main()
