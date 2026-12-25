"""Downloads the logos that some platforms want next to each app, into a folder from build.py"""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import URLError

import pyvips
from build import checked_apps, report
from model import SITE
from online import fetch
from stores import dokploy, runtipi, zimaos

SIZE, WHITE = 512, [255, 255, 255]


def as_jpg(logo):
    """Whatever the logo is as a square JPEG, on white as those can't be see-through"""
    image = pyvips.Image.thumbnail_buffer(logo, SIZE, height=SIZE).colourspace("srgb")
    if image.hasalpha():
        image = image.flatten(background=WHITE)
    square = image.gravity("centre", SIZE, SIZE, extend="background", background=WHITE)
    return square.jpegsave_buffer(Q=90, strip=True)


def save(app, folder):
    """The app's own logo, or the copy we've already got online if that won't load"""
    original = dokploy.logo(app)
    wanted = {
        dokploy.folder(app): (original, bytes),
        f"{zimaos.FOLDER}{zimaos.where(app, '')}": (f"assets/{original}", bytes),
        runtipi.folder(app): ("metadata/logo.jpg", as_jpg),
    }
    for url in (app.logo, f"{SITE}/{dokploy.folder(app)}/{original}"):
        try:
            logo = fetch(url)[1]
            for place, (name, convert) in wanted.items():
                if (folder / place).exists():
                    path = folder / place / name
                    path.parent.mkdir(exist_ok=True)
                    path.write_bytes(convert(logo))
            return
        except (URLError, pyvips.Error) as err:
            report(f"apps/{app.slug}/app.yml", f"{url} won't load ({err})", "warning")


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: logos.py <the folder build.py wrote to>")
    apps, folder = checked_apps(), Path(sys.argv[1])
    with ThreadPoolExecutor() as pool:
        list(pool.map(lambda app: save(app, folder), apps))


if __name__ == "__main__":
    main()
