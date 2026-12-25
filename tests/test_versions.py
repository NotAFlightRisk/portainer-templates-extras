import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import COMPOSE, DETAILS, AppsTest
from model import load_all
from stores.compose import files
from versions import recount


class RecountTest(AppsTest):
    def recount(self, versions):
        return recount(load_all(self.folder)[0], versions, files)

    def numbers(self, versions):
        return {slug: app["version"] for slug, app in versions.items()}

    def test_only_what_changed_goes_up(self):
        self.add()
        self.add(DETAILS | {"name": "Other"}, slug="other")
        first = self.recount({})
        self.assertEqual(self.numbers(first), {"thing": 1, "other": 1})
        self.assertEqual(self.recount(first), first)

        self.add(compose=COMPOSE.replace("thing:1", "thing:2"))
        second = self.recount(first)
        self.assertEqual(self.numbers(second), {"thing": 2, "other": 1})

    def test_an_app_thats_gone_keeps_its_number_for_if_it_comes_back(self):
        old = {"gone": {"version": 7, "hash": "a"}}
        self.add()
        self.assertEqual(self.numbers(self.recount(old)), {"gone": 7, "thing": 1})


if __name__ == "__main__":
    unittest.main()
