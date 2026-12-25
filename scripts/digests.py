"""digests.json, with what each image's tag is on, for the platforms that like to pin them"""

import argparse
import json
from pathlib import Path
from urllib.error import URLError

from build import checked_apps
from online import digest


def look_up(images, known, everything):
    """Known ones stay as they are unless you want everything, or if the registry's having none of it"""
    found = {}
    for image in sorted(images):
        found[image] = known.get(image)
        if everything or not found[image]:
            try:
                found[image] = digest(image)
            except URLError as err:
                print(f"⚠ {image}: {err}")
    return {image: value for image, value in found.items() if value}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="the digests.json to update")
    parser.add_argument(
        "--all",
        action="store_true",
        help="look every image up again, not just new ones",
    )
    args = parser.parse_args()
    images = {image for app in checked_apps() for image in app.images}
    known = json.loads(args.path.read_text()) if args.path.exists() else {}
    found = look_up(images, known, args.all)
    args.path.write_text(json.dumps(found, indent=2) + "\n")
    moved = sum(found.get(image) != known.get(image) for image in images)
    print(f"✓ {len(found)} of {len(images)} images, {moved} of them new or moved")


if __name__ == "__main__":
    main()
