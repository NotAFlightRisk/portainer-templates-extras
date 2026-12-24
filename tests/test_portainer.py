import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import DETAILS, AppsTest, with_env, with_settings
from model import load_all, validator
from stores.portainer import files

SAMPLES = Path(__file__).parent / "samples"


def templates(apps):
    return json.loads(files(apps)["templates.json"])["templates"]


class SamplesTest(unittest.TestCase):
    maxDiff = None

    def test_samples_come_out_as_saved(self):
        apps, problems = load_all(SAMPLES)
        self.assertEqual(problems, [])
        saved = json.loads((SAMPLES / "portainer.json").read_text())
        self.assertEqual(templates(apps), saved["templates"])


class TemplateTest(AppsTest):
    def note(self, text):
        return templates([self.load(DETAILS | {"note": text})])[0]["note"]

    def test_apps_are_numbered_by_name(self):
        self.add(DETAILS | {"name": "Zed"}, slug="a")
        self.add(DETAILS | {"name": "able"}, slug="z")
        found = templates(load_all(self.folder)[0])
        self.assertEqual(
            [(t["id"], t["title"]) for t in found], [(1, "able"), (2, "Zed")]
        )

    def test_portainer_would_take_it(self):
        output = json.loads(files([self.load()])["templates.json"])
        self.assertEqual([*validator("portainer.json").iter_errors(output)], [])

    def test_compose_only_settings_stay_off_the_form(self):
        details = with_settings(MODE={"label": "Mode", "advanced": True})
        found = templates([self.load(details, with_env("MODE: ${MODE:-a}"))])[0]
        self.assertEqual([field["name"] for field in found["env"]], ["THING_PORT"])

    def test_options_become_a_select_with_one_default(self):
        details = with_settings(MODE={"label": "Mode", "options": {"a": "A", "b": "B"}})
        found = templates([self.load(details, with_env("MODE: ${MODE:-b}"))])[0]
        self.assertEqual(
            found["env"][1],
            {
                "name": "MODE",
                "label": "Mode",
                "select": [
                    {"text": "A", "value": "a"},
                    {"text": "B", "value": "b", "default": True},
                ],
            },
        )

    def test_notes_turn_into_html(self):
        cases = {
            "Open `http://<host>:80`": "Open <code>http://&lt;host&gt;:80</code>",
            "**Set `KEY`** & go": "<b>Set <code>KEY</code></b> &amp; go",
            "_Local_ or SOME_LONG_NAME": "<i>Local</i> or SOME_LONG_NAME",
            "`a**b` and `c**d`": "<code>a**b</code> and <code>c**d</code>",
            "[the **docs**](https://a.b/c_d_e)": (
                '<a href="https://a.b/c_d_e" target="_blank">the <b>docs</b></a>'
            ),
            "<script>alert(1)</script>": "&lt;script&gt;alert(1)&lt;/script&gt;",
            "One.\n\nTwo\nlines.": "One.<br><br>Two lines.",
        }
        for markdown, expected in cases.items():
            with self.subTest(markdown=markdown):
                self.assertEqual(self.note(markdown), expected)


if __name__ == "__main__":
    unittest.main()
