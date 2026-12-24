import base64
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import AppsTest, with_env, with_settings
from smoke import STAND_IN, form_values


class FormValuesTest(AppsTest):
    def values(self, name, setting, compose):
        app = self.load(with_settings(**{name: setting}), with_env(f"A: {compose}"))
        return form_values(app, "http://127.0.0.1:8080")

    def test_optional_fields_are_left_at_their_defaults(self):
        values = self.values("KEY", {"label": "Key"}, "${KEY:-}")
        self.assertEqual(values, {"THING_PORT": "8080", "KEY": ""})

    def test_required_address_gets_a_real_address_not_the_stand_in(self):
        values = self.values("THING_URL", {"label": "Address"}, "${THING_URL:?}")
        self.assertEqual(values["THING_URL"], "http://127.0.0.1:8080")

    def test_required_secret_follows_its_openssl_hint(self):
        hints = {
            "openssl rand -hex 32": lambda value: bytes.fromhex(value),
            "openssl rand -base64 32": lambda value: base64.b64decode(
                value, validate=True
            ),
        }
        for hint, decode in hints.items():
            with self.subTest(hint=hint):
                values = self.values("KEY", {"label": "Key", "help": hint}, "${KEY:?}")
                self.assertEqual(len(decode(values["KEY"])), 32)

    def test_required_password_without_a_hint_gets_the_stand_in(self):
        values = self.values("KEY", {"label": "Key"}, "${KEY:?}")
        self.assertEqual(values["KEY"], STAND_IN)

    def test_compose_only_settings_arent_sent(self):
        advanced = {"label": "Key", "advanced": True}
        self.assertNotIn("KEY", self.values("KEY", advanced, "${KEY:-a}"))


if __name__ == "__main__":
    unittest.main()
