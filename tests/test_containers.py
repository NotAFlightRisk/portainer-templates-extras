import sys
import unittest
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from containers import can_write, trouble


class CanWriteTest(unittest.TestCase):
    def test_it_depends_who_you_are(self):
        cases = [
            ((0, 0), (1000, 1000, 0o755), True),
            ((1000, 1000), (1000, 0, 0o755), True),
            ((1000, 1000), (0, 0, 0o755), False),
            ((1000, 1000), (0, 1000, 0o775), True),
            ((1000, 1000), (0, 0, 0o1777), True),
            ((1000, 1000), (1000, 1000, 0o555), False),
        ]
        for user, folder, expected in cases:
            with self.subTest(user=user, folder=folder):
                self.assertEqual(can_write(user, folder), expected)


class TroubleTest(unittest.TestCase):
    def test_it_wants_a_container_up_and_healthy_and_staying_that_way(self):
        ages_ago, just_now = "2026-01-01T00:00:00.123456789Z", str(datetime.now(UTC))
        starting = {"Status": "starting", "Log": []}
        refused = {
            "Status": "unhealthy",
            "Log": [{"Output": "404"}, {"Output": "refused\n"}],
        }
        cases = [
            ("running", ages_ago, None, None),
            ("running", ages_ago, {"Status": "healthy", "Log": []}, None),
            ("running", ages_ago, starting, "still waiting on its healthcheck"),
            ("running", ages_ago, refused, "unhealthy, with 'refused'"),
            ("running", just_now, None, "restarting"),
            ("exited", ages_ago, None, "exited"),
        ]
        for status, started, health, expected in cases:
            state = {"Status": status, "StartedAt": started, "Health": health}
            with self.subTest(state=state):
                self.assertEqual(trouble(state), expected)


if __name__ == "__main__":
    unittest.main()
