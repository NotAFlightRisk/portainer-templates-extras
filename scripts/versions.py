"""versions.json, a number per app for the platforms that need one to spot an update"""

import hashlib
import json


def digest(files):
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def recount(apps, versions, files):
    """The same versions, one higher for each app whose files have changed since last time"""
    counted = dict(versions)
    for app in apps:
        last = versions.get(app.slug, {"version": 0, "hash": None})
        latest = digest(files([app]))
        if latest != last["hash"]:
            counted[app.slug] = {"version": last["version"] + 1, "hash": latest}
    return counted
