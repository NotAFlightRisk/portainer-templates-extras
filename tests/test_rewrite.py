import sys
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import COMPOSE, DETAILS, AppsTest, with_settings
from model import Loader
from rewrite import behind_proxy, in_folders, swap, to_yaml


class ToYamlTest(unittest.TestCase):
    def test_nothing_changes_type_or_gets_lost(self):
        tricky = {
            "unset": None,
            "blank": "",
            "words": ["No", "on", "null", "8080", "1:30", "a: b", "${A:-b}", "it's #1"],
            "script": "one\n  two\n",
            "number": 5432,
            "flag": True,
        }
        self.assertEqual(yaml.load(to_yaml(tricky), Loader), tricky)
        self.assertIn("unset:\n", to_yaml(tricky))


class SwapTest(unittest.TestCase):
    def test_every_way_of_writing_it_is_swapped_and_nothing_else(self):
        before = {"a": ["${KEY:?Set it}", "x-$KEY-y"], "b": "$$KEY ${KEY_2:-1}", "c": 1}
        after = {"a": ["new", "x-new-y"], "b": "$$KEY ${KEY_2:-1}", "c": 1}
        self.assertEqual(swap(before, {"KEY": "new"}), after)

    def test_asking_whether_its_set_isnt_the_same_as_using_it(self):
        self.assertEqual(swap("${KEY:+smtp}", {"KEY": "new"}), "${KEY:+smtp}")


class BehindProxyTest(AppsTest):
    def test_only_the_web_port_goes(self):
        ssh = '      - "${THING_SSH:-2222}:22"\n'
        details = with_settings(THING_SSH={"label": "SSH port"})
        app = behind_proxy(self.load(details, COMPOSE + ssh))
        self.assertEqual(app.services["app"]["ports"], ["${THING_SSH:-2222}:22"])
        self.assertEqual([setting.name for setting in app.settings], ["THING_SSH"])

    def test_the_original_is_left_alone(self):
        app = self.load()
        self.assertNotIn("ports", behind_proxy(app).services["app"])
        self.assertIn("ports", app.services["app"])

    def test_shared_blocks_are_written_out_where_they_are_used(self):
        shared = COMPOSE.replace("  app:\n", "  app:\n    <<: *shared\n")
        compose = "x-shared: &shared\n  init: true\n" + shared
        made = behind_proxy(self.load(DETAILS, compose)).compose
        self.assertEqual([*made], ["services"])
        self.assertTrue(made["services"]["app"]["init"])


class InFoldersTest(AppsTest):
    def test_only_the_named_volumes_move(self):
        mounts = "    volumes: [thing-data:/data, /tmp/cache]\n"
        compose = COMPOSE + mounts + "volumes:\n  thing-data:\n"
        app = in_folders(self.load(DETAILS, compose), "./data")
        self.assertEqual(
            app.services["app"]["volumes"], ["./data/thing-data:/data", "/tmp/cache"]
        )
        self.assertNotIn("volumes", app.compose)


if __name__ == "__main__":
    unittest.main()
