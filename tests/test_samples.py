import re
import sys
import unittest
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from build import IN_GIT, build, made_by, write
from model import load_all

TESTS = Path(__file__).parent
SAVED = TESTS / "saved"


def opened(path, contents):
    """What's inside it if it's a zip, so there's something to read when it changes"""
    if isinstance(contents, str):
        return {path: contents}
    with ZipFile(BytesIO(contents)) as folder:
        inside, name = folder.namelist(), path.removesuffix(".zip")
        return {f"{name}/{file}": folder.read(file).decode() for file in inside}


def built():
    """What platforms get for the sample apps, bar the compose files that we don't touch"""
    apps, _ = load_all(TESTS / "samples")
    skipped = re.compile(r"apps\.json|.*/compose\.yml")
    files = build(apps) | made_by(IN_GIT, apps)
    return {
        path: text
        for file, contents in files.items()
        if not skipped.fullmatch(file)
        for path, text in opened(file, contents).items()
    }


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
