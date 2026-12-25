"""An app store for CasaOS, with the apps that work without a password or a key from anybody"""

import hashlib
import io
import zipfile
from dataclasses import replace
from urllib.parse import urlsplit

from inside import names
from model import SITE, split_port
from notes import cant_change, filled_in
from rewrite import each_variable, in_folders, off_its_port, to_yaml

NAME = "CasaOS"
URL = f"{SITE}/casaos.zip"
HOW_TO_ADD = "App Store --> number of apps (top right) --> More apps"
SETTINGS = "its environment variables"
AUTHOR = "Selfhosted Templates"
ID = "ly.peng.selfhosted"
ENGLISH = "en_us"
DATA = "/DATA/AppData/$AppID"
REPO = "NotAFlightRisk/selfhosted-templates"
ISSUES = f"https://github.com/{REPO}/issues"
OLDEST = (1980, 1, 1, 0, 0, 0)
CATEGORIES = {
    "AI": "AI",
    "Automation": "Home",
    "Books": "Media",
    "Chat": "Social",
    "Database": "Developer",
    "Development": "Developer",
    "Documents": "Productivity",
    "Finance": "Finance",
    "Home Automation": "Home",
    "Media": "Media",
    "Music": "Media",
    "Networking": "Networking",
    "Notes": "Productivity",
    "Productivity": "Productivity",
    "Social": "Social",
    "Video": "Media",
}


def skips(app, platform=NAME):
    needed = [setting for setting in app.settings if setting.required]
    if any(setting.url for setting in needed):
        return f"it has to know its own address, and {platform} can't tell it"
    if needed:
        return f"it needs a password or a key, and {platform} can't ask for one or make it up"
    return app.skip.get("folders")


def identity(app):
    return f"{ID}.{app.slug}"


def project(app):
    """What it's installed as, which can't be the same as anybody else's"""
    return f"selfhosted-{app.slug}"


def changeable(app):
    """What's in a container's own variables, as there's nothing to fill in before that"""
    found = names(app)
    return {
        setting.name: replace(setting, name=found[setting.name])
        for setting in off_its_port(app).settings
        if setting.name in found
    }


def asks(_):
    return []


def guide(app, platform=NAME):
    found = names(app)
    address = f"http://<your-host>:{app.web_port}"
    notes = filled_in(app, address, SETTINGS, found, kept_in="folder")
    return [*notes, *cant_change(off_its_port(app), platform, found)]


def resolved(app):
    """The app with no variables left in it, as anything that CasaOS hasn't heard of ends up wrong"""
    values = {setting.name: setting.default for setting in app.settings}

    def value(match):
        found = values[match[1] or match[4]]
        return (match[3] if found else "") if match[2] == ":+" else found

    return replace(app, compose=each_variable(app.compose, value))


def port(text):
    published, target = split_port(text)
    protocol = "udp" if text.endswith("/udp") else "tcp"
    return {"target": int(target), "published": published, "protocol": protocol}


def mount(text):
    source, target, *options = text.split(":")
    read_only = {"read_only": True} if "ro" in options else {}
    return {"type": "bind", "source": source, "target": target} | read_only


def service(app, spec):
    """The long way of writing everything, which is what CasaOS turns it into"""
    environment = {
        k: v for k, v in (spec.get("environment") or {}).items() if v is not None
    }
    timezone = {"TZ": "$TZ"} if "TZ" in environment else {}
    image = spec["image"]
    pinned = f"{image}@{app.digests[image]}" if image in app.digests else image
    written = {
        "environment": environment | timezone,
        "ports": [port(str(text)) for text in spec.get("ports") or []],
        "volumes": [mount(text) for text in spec.get("volumes") or []],
    }
    return spec | {"image": pinned} | {k: v for k, v in written.items() if k in spec}


def about(app, platform=NAME):
    """Everything that people see in the store, which ZimaOS wants to know as well"""
    docs = [f"Docs: {app.docs}"] if app.docs else []
    category = next(
        (CATEGORIES[c] for c in app.categories if c in CATEGORIES), "Others"
    )
    return {
        "id": identity(app),
        "main": app.web["service"],
        "index": app.web.get("path", "/"),
        "port_map": app.web_port,
        "scheme": "http",
        "icon": app.logo,
        "title": app.name,
        "version": f"1.0.{app.version}",
        "tagline": app.tagline,
        "description": app.description,
        "tips": {"before_install": "\n\n".join([*guide(app, platform), *docs])},
        "thumbnail": "",
        "screenshot_link": [],
        "author": AUTHOR,
        "developer": app.source.split("/")[3],
        "category": category,
        "architectures": app.architectures,
        "website": f"{SITE}/{app.slug}",
        "repo": app.source,
        "support": ISSUES,
        "docs": app.docs or app.source,
    }


def compose(app):
    app = in_folders(resolved(app), DATA)
    services = {name: service(app, spec) for name, spec in app.services.items()}
    return {"name": project(app), "services": services}


def translated(details):
    """The same, with anything that could be in other languages marked as being in English"""
    words = {
        key: {ENGLISH: details[key]} for key in ("title", "tagline", "description")
    }
    tips = {when: {ENGLISH: text} for when, text in details["tips"].items()}
    return details | words | {"tips": tips}


def compose_file(app):
    return to_yaml(compose(app) | {"x-casaos": translated(about(app))})


def archive(files):
    """A zip that's (nearly) always a new size once anything's changed, as CasaOS looks at that"""
    made = io.BytesIO()
    with zipfile.ZipFile(made, "w") as folder:
        for path, text in files.items():
            entry = zipfile.ZipInfo(path, OLDEST)
            folder.writestr(entry, text, compress_type=zipfile.ZIP_DEFLATED)
        size = int(hashlib.sha256(repr(files).encode()).hexdigest()[:3], 16)
        folder.comment = b" " * size
    return made.getvalue()


def redirect(commit):
    """GitHub says how big the zip is without sending it, and Cloudflare never does"""
    path = urlsplit(URL).path
    return f"{path} https://raw.githubusercontent.com/{REPO}/{commit}{path} 302\n"


def files(apps):
    folders = {f"Apps/{app.slug}/docker-compose.yml": compose_file(app) for app in apps}
    return {"casaos.zip": archive(folders)}
