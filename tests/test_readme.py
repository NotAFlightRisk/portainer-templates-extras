import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import DETAILS, AppsTest
from readme import apps_table, fill_in, platforms_table
from stores import arcane, compose, runtipi

README = "# Hi\n\n<!-- apps -->\nold\n<!-- /apps -->\n\nBye\n"


class ReadmeTest(AppsTest):
    def test_only_the_table_changes(self):
        app = self.load(DETAILS | {"tagline": "Does this | that"})
        self.assertEqual(
            fill_in(README, {"apps": apps_table([app], [arcane])}),
            "# Hi\n\n<!-- apps -->\n"
            "| App | What it does | Not on |\n"
            "| --- | --- | --- |\n"
            '| <img src="https://example.com/logo.png" width="16" alt="" />'
            " [Thing](https://github.com/you/thing) | Does this \\| that |  |\n"
            "<!-- /apps -->\n\nBye\n",
        )

    def test_it_says_where_an_app_wont_run(self):
        app = self.load(DETAILS | {"skip": {"folders": "it needs a real volume"}})
        self.assertIn("| Runtipi |\n", apps_table([app], [arcane, runtipi]))
        self.assertIn(") | 0 | ", platforms_table([runtipi], [app]))

    def test_a_missing_table_is_caught(self):
        with self.assertRaises(SystemExit):
            fill_in("# Hi\n", {"apps": ""})

    def test_platforms_you_cant_paste_a_url_into_arent_in_the_table(self):
        self.assertEqual(
            platforms_table([arcane, compose], [self.load()]),
            "| Platform | Apps | Where to go | What to paste |\n"
            "| --- | --- | --- | --- |\n"
            "| [Arcane](https://selfhosted-templates.peng.ly/arcane) | 1"
            " | Templates --> Registries --> Add Registry"
            " | `https://selfhosted-templates.peng.ly/arcane.json` |\n",
        )


if __name__ == "__main__":
    unittest.main()
