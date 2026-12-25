"""One file per platform, with its NAME, its URL if it has one, and what makes its files"""


def slug(store):
    return store.NAME.lower().replace(" ", "-")


def skips(store, app):
    """Why an app can't go on a platform, or None if it can"""
    return store.skips(app) if hasattr(store, "skips") else None


def takes(store, apps):
    return [app for app in apps if not skips(store, app)]
