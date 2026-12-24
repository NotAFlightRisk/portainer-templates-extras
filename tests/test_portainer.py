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

    def test_the_first_address_says_the_port_might_be_different(self):
        self.assertEqual(
            self.note("Open {url}/admin, then `curl {url}` and {url}."),
            "Open <code>http://&lt;your-host&gt;:8080/admin</code> (or whichever port you"
            " picked), then <code>curl http://&lt;your-host&gt;:8080</code> and"
            " <code>http://&lt;your-host&gt;:8080</code>.",
        )

    def test_the_note_says_what_to_fill_in_and_links_the_docs(self):
        details = with_settings(
            THING_KEY={"label": "Admin password", "password": "hex 16"},
            THING_SALT={"label": "JWT secret", "secret": "hex 32"},
        )
        docs = {
            "docs": "https://www.github.com/you/thing/blob/main/a.md",
            "note": "Hi.",
        }
        compose = with_env("KEY: ${THING_KEY:?}", "SALT: ${THING_SALT:?}")
        found = templates([self.load(details | docs, compose)])[0]
        self.assertEqual(
            found["note"],
            "Fill in the <b>admin password</b> and <b>JWT secret</b> before you deploy,"
            " since the stack won't start without them. Hi. Docs:"
            ' <a href="https://www.github.com/you/thing/blob/main/a.md" target="_blank">'
            "github.com/you/thing</a>",
        )

    def test_fields_say_how_to_make_a_secret(self):
        cases = {
            (
                "secret",
                "base64 32",
            ): "Keep it. Generate one with: openssl rand -base64 32",
            ("password", "hex 16"): (
                "Keep it. Pick a long one, or generate it with: openssl rand -hex 16"
            ),
            ("password", "chosen"): "Keep it.",
        }
        for (kind, recipe), expected in cases.items():
            with self.subTest(recipe=recipe):
                key = {"label": "Key", "help": "Keep it.", kind: recipe}
                app = self.load(with_settings(KEY=key), with_env("KEY: ${KEY:?}"))
                self.assertEqual(templates([app])[0]["env"][1]["description"], expected)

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
