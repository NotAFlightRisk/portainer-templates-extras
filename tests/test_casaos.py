import json
import sys
import unittest
from dataclasses import replace
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import COMPOSE, DETAILS, AppsTest, with_env, with_settings
from stores import casaos, takes, zimaos


class CasaOSTest(AppsTest):
    def service(self, *app, **changes):
        app = replace(self.load(*app), **changes)
        return yaml.safe_load(casaos.compose_file(app))["services"]["app"]

    def test_only_its_own_variables_are_left(self):
        details = with_settings(
            MODE={"label": "Mode"},
            HOST={"label": "Mail server"},
            KEY={"label": "Key", "advanced": True},
            THING_TZ={"label": "Timezone"},
        )
        lines = ["A: ${MODE:-dark}", "B: ${HOST:+smtp}", "TZ: ${THING_TZ:-UTC}", "KEY:"]
        found = self.service(details, with_env(*lines))["environment"]
        self.assertEqual(found, {"A": "dark", "B": "", "TZ": "$TZ"})

    def test_an_image_has_its_digest_so_that_it_notices_updates(self):
        self.assertEqual(self.service()["image"], "you/thing:1")
        found = self.service(digests={"you/thing:1": "sha256:abc"})
        self.assertEqual(found["image"], "you/thing:1@sha256:abc")

    def test_nothing_that_you_have_to_fill_in_can_go_on(self):
        key = {"label": "Key", "secret": "hex 32"}
        address = {"label": "Address", "url": "full"}
        for setting, why in ((key, "a password or a key"), (address, "own address")):
            app = self.load(with_settings(THING=setting), with_env("A: ${THING:?}"))
            self.assertEqual(takes(casaos, [app]) + takes(zimaos, [app]), [])
            self.assertIn(why, casaos.skips(app))

    def test_the_zip_is_a_new_size_if_anything_changes(self):
        before, same, after = (casaos.archive({"a": text}) for text in "112")
        self.assertEqual(before, same)
        self.assertNotEqual(len(before), len(after))


class ZimaOSTest(AppsTest):
    def files(self, compose=COMPOSE):
        return zimaos.files([self.load(DETAILS, compose)])

    def listed(self, *compose):
        [app] = json.loads(self.files(*compose)["zimaos/index.json"])["apps"]
        return app

    def test_everything_that_it_lists_is_there_to_download(self):
        files, app = self.files(), self.listed()
        for key in ("compose_url", "meta_url"):
            self.assertIn(f"zimaos{app[key]}", files)

    def test_its_a_new_version_if_the_app_runs_any_differently(self):
        before = self.listed()["version"]
        after = self.listed(COMPOSE.replace("thing:1", "thing:2"))["version"]
        self.assertRegex(before, r"^1\.0\.\d+\+[0-9a-f]{8}$")
        self.assertNotEqual(before, after)


if __name__ == "__main__":
    unittest.main()
