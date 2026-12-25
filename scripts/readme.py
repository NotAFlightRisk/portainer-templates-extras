"""The README's lists of platforms and apps"""

import re
import sys

from model import ROOT, SITE
from stores import skips, slug, takes

README = ROOT / ".github" / "README.md"


def platforms_table(stores, apps):
    """Only the ones that take a URL, as the rest need more than a row to explain"""
    rows = [
        "| Platform | Apps | Where to go | What to paste |",
        "| --- | --- | --- | --- |",
    ]
    rows += [
        f"| [{store.NAME}]({SITE}/{slug(store)}) | {len(takes(store, apps))}"
        f" | {store.HOW_TO_ADD} | `{store.URL}` |"
        for store in stores
        if hasattr(store, "URL")
    ]
    return "\n".join(rows) + "\n"


def apps_table(apps, stores):
    rows = ["| App | What it does | Not on |", "| --- | --- | --- |"]
    for app in apps:
        icon = f'<img src="{app.logo}" width="16" alt="" />'
        tagline = app.tagline.replace("|", "\\|")
        missing = ", ".join(store.NAME for store in stores if skips(store, app))
        rows.append(f"| {icon} [{app.name}]({app.source}) | {tagline} | {missing} |")
    return "\n".join(rows) + "\n"


def fill_in(readme, tables):
    """The README with each <!-- name --> table redone, everything else is left alone"""
    for name, table in tables.items():
        marked = re.compile(rf"(<!-- {name} -->\n).*?(<!-- /{name} -->)", re.DOTALL)
        readme, found = marked.subn(lambda m, new=table: m[1] + new + m[2], readme)
        if found != 1:
            sys.exit(f"found {found} <!-- {name} --> tables in the README, wanted one")
    return readme
