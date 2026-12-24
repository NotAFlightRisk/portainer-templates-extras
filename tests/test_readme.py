import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import DETAILS, AppsTest
from readme import fill_in

README = "# Hi\n\n<!-- apps -->\nold\n<!-- /apps -->\n\nBye\n"


class ReadmeTest(AppsTest):
    def test_only_the_table_changes(self):
        app = self.load(DETAILS | {"tagline": "Does this | that"})
        self.assertEqual(
            fill_in(README, [app]),
            "# Hi\n\n<!-- apps -->\n"
            "| App | What it does |\n"
            "| --- | --- |\n"
            '| <img src="https://example.com/logo.png" width="16" alt="" />'
            " [Thing](https://github.com/you/thing) | Does this \\| that |\n"
            "<!-- /apps -->\n\nBye\n",
        )

    def test_a_missing_table_is_caught(self):
        with self.assertRaises(SystemExit):
            fill_in("# Hi\n", [self.load()])


if __name__ == "__main__":
    unittest.main()
