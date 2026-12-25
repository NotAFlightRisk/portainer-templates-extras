import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import DETAILS, AppsTest, with_env, with_settings
from stores import coolify, dokploy, portainer, truenas
from website import files

STORES = [portainer, dokploy, coolify, truenas]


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
                "truenas": everything,
            },
        )

    def test_only_lists_the_settings_that_a_platform_has(self):
        found = {name: about["settings"] for name, about in self.on().items()}
        self.assertEqual(
            found,
            {"portainer": ["THING_PORT"], "dokploy": [], "coolify": [], "truenas": []},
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
