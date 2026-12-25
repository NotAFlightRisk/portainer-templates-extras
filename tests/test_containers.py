import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from containers import can_write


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


if __name__ == "__main__":
    unittest.main()
