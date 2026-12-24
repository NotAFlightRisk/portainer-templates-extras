"""The README's list of apps"""

import re
import sys

from model import ROOT

README = ROOT / ".github" / "README.md"
APPS_TABLE = re.compile(r"(<!-- apps -->\n).*?(<!-- /apps -->)", re.DOTALL)


def apps_table(apps):
    rows = ["| App | What it does |", "| --- | --- |"]
    for app in apps:
        icon = f'<img src="{app.logo}" width="16" alt="" />'
        tagline = app.tagline.replace("|", "\\|")
        rows.append(f"| {icon} [{app.name}]({app.source}) | {tagline} |")
    return "\n".join(rows) + "\n"


def fill_in(readme, apps):
    """The README with its table redone, everything else is left alone"""
    table = apps_table(apps)
    filled, found = APPS_TABLE.subn(lambda match: match[1] + table + match[2], readme)
    if found != 1:
        sys.exit(f"found {found} <!-- apps --> tables in the README, wanted one")
    return filled
