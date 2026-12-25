import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import logos
import pyvips
from helpers import AppsTest


class LogosTest(AppsTest):
    def save(self, online):
        """Whatever ends up as the logo when only these urls load"""

        def fetch(url):
            if url not in online:
                raise URLError("nope")
            return {}, online[url]

        app = self.load()
        path = self.folder / "dokploy" / "blueprints" / "thing" / "logo.png"
        path.parent.mkdir(parents=True)
        with patch.object(logos, "fetch", fetch), patch.object(logos, "report"):
            logos.save(app, self.folder)
        return path.read_bytes() if path.exists() else None

    def test_the_last_copy_is_kept_when_the_app_moves_its_logo(self):
        ours = f"{logos.SITE}/dokploy/blueprints/thing/logo.png"
        self.assertEqual(self.save({ours: b"old"}), b"old")

    def test_the_apps_own_logo_comes_first(self):
        ours = f"{logos.SITE}/dokploy/blueprints/thing/logo.png"
        theirs = "https://example.com/logo.png"
        self.assertEqual(self.save({ours: b"old", theirs: b"new"}), b"new")

    def test_one_missing_logo_doesnt_stop_the_rest(self):
        self.assertIsNone(self.save({}))

    def test_a_see_through_logo_is_square_and_on_white_as_a_jpg(self):
        tall = pyvips.Image.black(10, 40, bands=4).copy(interpretation="srgb")
        made = pyvips.Image.new_from_buffer(logos.as_jpg(tall.pngsave_buffer()), "")
        self.assertEqual((made.width, made.height), (logos.SIZE, logos.SIZE))
        self.assertEqual(made(5, 5), logos.WHITE)
        self.assertEqual(made(logos.SIZE // 2, logos.SIZE // 2), logos.WHITE)


if __name__ == "__main__":
    unittest.main()
