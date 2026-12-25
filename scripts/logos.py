"""Downloads the logos that Dokploy wants next to each template, into a folder from build.py"""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import URLError

from build import checked_apps, report
from model import SITE
from online import fetch
from stores import dokploy


def save(app, folder):
    """The app's own logo, or the copy we've already got online if that won't load"""
    path = f"{dokploy.folder(app)}/{dokploy.logo(app)}"
    for url in (app.logo, f"{SITE}/{path}"):
        try:
            (folder / path).write_bytes(fetch(url)[1])
            return
        except (URLError, TimeoutError) as err:
            report(f"apps/{app.slug}/app.yml", f"{url} won't load ({err})", "warning")


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: logos.py <the folder build.py wrote to>")
    apps, folder = checked_apps(), Path(sys.argv[1])
    with ThreadPoolExecutor() as pool:
        list(pool.map(lambda app: save(app, folder), apps))


if __name__ == "__main__":
    main()
