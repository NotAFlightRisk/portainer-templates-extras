import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import COMPOSE, DETAILS, AppsTest, with_env, with_settings
from stores.compose import files


class ExampleEnvTest(AppsTest):
    def env(self, *app):
        return files([self.load(*app)])["thing/example.env"]

    def test_compose_files_are_left_exactly_as_they_were(self):
        compose = "# Hello\n" + COMPOSE
        app = self.load(DETAILS, compose)
        self.assertEqual(files([app])["thing/compose.yml"], compose)

    def test_required_settings_are_blank_and_say_how_to_fill_them_in(self):
        key = {"label": "Key", "help": "Signs you in.", "secret": "hex 32"}
        env = self.env(with_settings(THING_KEY=key), with_env("KEY: ${THING_KEY:?}"))
        self.assertIn(
            "\n# Key (required)\n# Signs you in.\n"
            "# Generate one with: openssl rand -hex 32\nTHING_KEY=\n",
            env,
        )

    def test_extras_are_last_and_commented_out(self):
        extra = {"label": "Mode", "advanced": True, "options": {"a": "A", "b": "B"}}
        details = DETAILS | {"settings": {"MODE": extra, **DETAILS["settings"]}}
        env = self.env(details, with_env("MODE: ${MODE:-a}"))
        self.assertTrue(
            env.endswith("THING_PORT=8080\n\n# Mode\n# One of: a (A), b (B)\n#MODE=a\n")
        )

    def test_defaults_that_would_be_misread_are_quoted(self):
        for default, expected in {
            "http://a:80/b": "http://a:80/b",
            "My thing #1": "'My thing #1'",
        }.items():
            with self.subTest(default=default):
                name = with_settings(NAME={"label": "Name"})
                env = self.env(name, with_env(f"NAME: '${{NAME:-{default}}}'"))
                self.assertIn(f"\nNAME={expected}\n", env)

    def test_the_note_is_at_the_top_as_plain_text(self):
        note = (
            "**Open** {url}/admin first, see [the docs](https://a.b/c).\n\n"
            "Add `A_B_C` to the stack's environment variables."
        )
        env = self.env(DETAILS | {"note": note, "docs": "https://a.b"})
        self.assertTrue(
            env.startswith(
                "# Thing, from https://selfhosted-templates.peng.ly/thing\n#\n"
                "# Open http://<your-host>:8080/admin first, see the docs (https://a.b/c).\n"
                "#\n# Add `A_B_C` to this file.\n#\n# Docs: https://a.b\n\n"
            ),
            env,
        )

    def test_long_notes_wrap_without_splitting_a_command(self):
        env = self.env(DETAILS | {"note": "word " * 15 + "`docker compose logs`"})
        self.assertIn("\n# `docker compose logs`\n", env)


if __name__ == "__main__":
    unittest.main()
