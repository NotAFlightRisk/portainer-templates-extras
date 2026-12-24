import json
import sys
import unittest
from pathlib import Path
from unittest import mock
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import online


class SplitImageTest(unittest.TestCase):
    def test_docker_hub_shorthand_and_registries_resolve(self):
        cases = {
            "postgres:17-alpine": (
                "registry-1.docker.io",
                "library/postgres",
                "17-alpine",
            ),
            "docker.io/you/app:1": ("registry-1.docker.io", "you/app", "1"),
            "ghcr.io/you/app:latest": ("ghcr.io", "you/app", "latest"),
            "host:5000/app:2": ("host:5000", "app", "2"),
            "you/app": ("registry-1.docker.io", "you/app", "latest"),
        }
        for image, expected in cases.items():
            with self.subTest(image=image):
                self.assertEqual(online.split_image(image), expected)


class StackImagesTest(unittest.TestCase):
    def test_tag_defaults_are_filled_in(self):
        self.assertIn("chrisvel/tududi:latest", online.stack_images("tududi"))


class LogoTest(unittest.TestCase):
    def problems(self, kind, size):
        answer = ({"Content-Type": kind}, b"x" * size)
        with mock.patch.object(online, "fetch", return_value=answer):
            return online.logo_problems("https://example.com/logo.png")

    def test_big_logos_warn_and_pages_fail(self):
        self.assertEqual(self.problems("image/png", online.LOGO_BYTES), ([], []))
        self.assertEqual(len(self.problems("image/png", 60_000)[1]), 1)
        self.assertEqual(len(self.problems("text/html", 100)[0]), 1)


class HostErrorTest(unittest.TestCase):
    def counts(self, code):
        error = HTTPError("https://example.com", code, "nope", {}, None)
        with mock.patch.object(online, "fetch", side_effect=error):
            found = [
                online.logo_problems("https://example.com/logo.png"),
                online.image_problems("ghcr.io/you/app:1"),
            ]
        return [(len(errors), len(warnings)) for errors, warnings in found]

    def test_a_struggling_host_warns_and_a_missing_file_fails(self):
        self.assertEqual(self.counts(503), [(0, 1), (0, 1)])
        self.assertEqual(self.counts(429), [(0, 1), (0, 1)])
        self.assertEqual(self.counts(404), [(1, 0), (1, 0)])


class MainListTest(unittest.TestCase):
    def test_suffixes_are_ignored_and_our_own_copies_are_skipped(self):
        ours = "https://github.com/NotAFlightRisk"
        main_list = {
            "templates": [
                {"title": "Ad-Guard Home (container)"},
                {
                    "title": "Wallos",
                    "maintainer": f"{ours}/portainer-templates-extras/",
                },
                {"title": "Etherpad", "maintainer": f"{ours}/selfhosted-templates/"},
            ]
        }
        with mock.patch.object(
            online, "fetch", return_value=({}, json.dumps(main_list))
        ):
            self.assertEqual(online.main_list_titles(), {"adguardhome"})


if __name__ == "__main__":
    unittest.main()
