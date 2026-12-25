import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from build import IN_GIT, build, made_by, write
from model import load_all

TESTS = Path(__file__).parent
SAVED = TESTS / "saved"


def built():
    """What platforms get for the sample apps, bar the compose files that we don't touch"""
    apps, _ = load_all(TESTS / "samples")
    skipped = re.compile(r"apps\.json|.*/compose\.yml")
    files = build(apps) | made_by(IN_GIT, apps)
    return {path: files[path] for path in files if not skipped.fullmatch(path)}


class SamplesTest(unittest.TestCase):
    maxDiff = None

    def test_every_platform_gets_what_we_saved_for_it(self):
        saved = {path for path in SAVED.rglob("*") if path.is_file()}
        self.assertEqual({SAVED / path for path in built()}, saved)
        for path, text in built().items():
            with self.subTest(path=path):
                self.assertEqual(text, (SAVED / path).read_text())


if __name__ == "__main__":
    write(built(), SAVED)
