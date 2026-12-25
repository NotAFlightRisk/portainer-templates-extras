import sys
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import COMPOSE, with_env
from names import lost

VOLUMES = "    volumes: [thing-data:/data]\nvolumes:\n  thing-data:\n"


class LostTest(unittest.TestCase):
    def lost(self, old, new):
        return lost(yaml.safe_load(old), yaml.safe_load(new))

    def test_anything_renamed_counts_as_gone(self):
        renamed = COMPOSE.replace("app:", "web:").replace("THING_PORT", "PORT")
        self.assertEqual(
            self.lost(COMPOSE + VOLUMES, renamed + VOLUMES.replace("thing-", "")),
            [
                "service app",
                "volume thing-data",
                "variable THING_PORT",
                "default port 8080 on app",
            ],
        )

    def test_a_volume_nothing_uses_any_more_counts_as_gone(self):
        self.assertEqual(
            self.lost(COMPOSE + VOLUMES, COMPOSE + "volumes:\n  thing-data:\n"),
            ["volume thing-data"],
        )

    def test_a_variable_thats_passed_straight_through_counts(self):
        self.assertEqual(
            self.lost(with_env("JWT_SECRET:"), COMPOSE), ["variable JWT_SECRET"]
        )

    def test_a_different_default_port_counts_as_gone(self):
        moved = COMPOSE.replace("8080}", "9090}")
        self.assertEqual(self.lost(COMPOSE, moved), ["default port 8080 on app"])

    def test_two_services_that_swap_ports_have_both_lost_theirs(self):
        api = '  api:\n    ports: ["9090:9090"]\n'
        swapped = COMPOSE.replace("8080}", "9090}") + api.replace("9090:", "8080:")
        self.assertEqual(
            self.lost(COMPOSE + api, swapped),
            ["default port 8080 on app", "default port 9090 on api"],
        )

    def test_new_names_and_different_values_are_fine(self):
        old, new = (with_env(f"MODE: ${{THING_MODE:-{mode}}}") for mode in "ab")
        self.assertEqual(self.lost(old, new + VOLUMES), [])


if __name__ == "__main__":
    unittest.main()
