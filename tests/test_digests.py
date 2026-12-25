import sys
import unittest
from pathlib import Path
from unittest import mock
from urllib.error import URLError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import digests

IMAGES = {"you/thing:1", "postgres:17"}
KNOWN = {"you/thing:1": "sha256:old", "somebody/gone:1": "sha256:gone"}


class DigestsTest(unittest.TestCase):
    def look_up(self, everything, **found):
        with mock.patch.object(digests, "digest", **found) as digest:
            return digests.look_up(IMAGES, KNOWN, everything), digest.call_count

    def test_only_new_images_get_looked_up(self):
        found = {"you/thing:1": "sha256:old", "postgres:17": "sha256:new"}
        self.assertEqual(self.look_up(False, return_value="sha256:new"), (found, 1))

    def test_you_can_look_all_of_them_up_again(self):
        found = dict.fromkeys(IMAGES, "sha256:new")
        self.assertEqual(self.look_up(True, return_value="sha256:new"), (found, 2))

    def test_an_image_keeps_the_one_it_had_if_its_registry_is_down(self):
        found = {"you/thing:1": "sha256:old"}
        with mock.patch("builtins.print"):
            self.assertEqual(self.look_up(True, side_effect=URLError("no")), (found, 2))


if __name__ == "__main__":
    unittest.main()
