"""Checks the bits of each app that live elsewhere: logos, images and the main list"""

import json
import re
import sys
import urllib.parse
import urllib.request
from functools import cache
from urllib.error import HTTPError, URLError

from build import checked_apps, report
from checks import title_key

MAIN_LIST = "https://portainer-templates.as93.net/templates.json"
OUR_REPO = re.compile(
    r"/NotAFlightRisk/(portainer-templates-extras|selfhosted-templates)\b",
    re.IGNORECASE,
)
LOGO_BYTES = 50_000
TYPE_SUFFIX = re.compile(r"\s*\((container|stack|swarm|edge)\)$", re.IGNORECASE)
MANIFESTS = ", ".join(
    f"application/vnd.{kind}"
    for kind in (
        "oci.image.index.v1+json",
        "docker.distribution.manifest.list.v2+json",
        "oci.image.manifest.v1+json",
        "docker.distribution.manifest.v2+json",
    )
)


def fetch(url, headers=None, method="GET"):
    request = urllib.request.Request(
        url, headers={"User-Agent": "curl/8", **(headers or {})}, method=method
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.headers, response.read()
    except TimeoutError as err:
        raise URLError(err) from err


def split_image(image):
    """'ghcr.io/you/app:1' -> ('ghcr.io', 'you/app', '1'), Docker Hub's shorthand included"""
    name, _, tag = (
        image.rpartition(":") if ":" in image.split("/")[-1] else (image, "", "latest")
    )
    first, _, rest = name.partition("/")
    if first == "docker.io":
        name = rest
    elif rest and ("." in first or ":" in first):
        return first, rest, tag
    return "registry-1.docker.io", name if "/" in name else f"library/{name}", tag


def anonymous_token(err):
    """The pull token a registry's 401 challenge points at"""
    challenge = dict(
        re.findall(r'(\w+)="([^"]*)"', err.headers.get("WWW-Authenticate", ""))
    )
    query = urllib.parse.urlencode(
        {k: challenge[k] for k in ("service", "scope") if k in challenge}
    )
    token = json.loads(fetch(f"{challenge['realm']}?{query}")[1])
    return token.get("token") or token["access_token"]


def registry(image):
    """A function that asks the image's registry for things, with a token once it wants one"""
    host, repo, _ = split_image(image)
    headers = {"Accept": MANIFESTS}

    def ask(path, method="GET"):
        url = f"https://{host}/v2/{repo}/{path}"
        try:
            return fetch(url, headers, method)
        except HTTPError as err:
            if err.code != 401 or "Authorization" in headers:
                raise
            headers["Authorization"] = f"Bearer {anonymous_token(err)}"
            return fetch(url, headers, method)

    return ask


def digest(image):
    """What the tag is on right now"""
    headers, _ = registry(image)(f"manifests/{split_image(image)[2]}", "HEAD")
    return headers["Docker-Content-Digest"]


@cache
def platforms(image):
    """Linux arches the tag is built for, reading the config blob of a single-arch image"""
    ask = registry(image)

    def get(path):
        return json.loads(ask(path)[1])

    found = get(f"manifests/{split_image(image)[2]}")
    if "manifests" in found:
        return {
            m["platform"]["architecture"]
            for m in found["manifests"]
            if m.get("platform", {}).get("os") == "linux"
        }
    if "config" not in found:
        return set()
    config = get(f"blobs/{found['config']['digest']}")
    return {config["architecture"]} if config.get("os") == "linux" else set()


def image_problems(image):
    """(errors, warnings) for one image: it has to exist and run on amd64, arm64 is a bonus"""
    try:
        arches = platforms(image)
    except HTTPError as err:
        if err.code == 429:
            return [], [f"{image}: registry rate limited us, so not checked"]
        if err.code >= 500:
            return [], [f"{image}: registry answered {err.code}, so not checked"]
        return [f"{image}: registry says {err.code}, does the tag exist?"], []
    except URLError as err:
        return [], [f"{image}: registry unreachable ({err.reason})"]
    if not arches:
        return [f"{image}: no linux build that Docker can still pull"], []
    if "amd64" not in arches:
        return [f"{image}: no amd64 build, only {', '.join(sorted(arches))}"], []
    return [], [] if "arm64" in arches else [
        f"{image}: no arm64 build, so no Raspberry Pi"
    ]


def arm64_problems(app):
    """app.yml has to say when it won't run on a Raspberry Pi, as some platforms hide it there"""
    try:
        works = all("arm64" in platforms(image) for image in app.images)
    except URLError:
        return []
    if works == app.arm64:
        return []
    change = "take arm64: false out of" if works else "put arm64: false in"
    return [f"{change} app.yml, going by the images"]


def logo_problems(url):
    """(errors, warnings) for one logo: it has to be an image, and small enough for a 56px tile"""
    try:
        headers, body = fetch(url)
    except URLError as err:
        problem, code = f"logo {url} failed ({err})", getattr(err, "code", 0)
        if code == 429 or code >= 500 or isinstance(err.reason, TimeoutError):
            return [], [f"{problem}, so not checked"]
        return [problem], []
    kind = headers.get("Content-Type", "")
    if not kind.startswith("image/"):
        return [f"logo {url} is {kind}, not an image"], []
    return [], [] if len(body) <= LOGO_BYTES else [
        f"logo is {len(body) // 1000} KB, so look for a smaller one upstream"
    ]


def main_list_titles():
    """Titles already in the main list, minus the ones it got from us"""
    _, body = fetch(MAIN_LIST)
    return {
        title_key(TYPE_SUFFIX.sub("", t["title"]))
        for t in json.loads(body)["templates"]
        if not OUR_REPO.search(t.get("maintainer", ""))
    }


def main():
    apps = checked_apps()
    theirs = main_list_titles()
    errors = warnings = 0
    for app in apps:
        found, noted = logo_problems(app.logo)
        found += arm64_problems(app)
        if title_key(app.name) in theirs:
            found.append(
                f"{app.name} is already in the main list, so ours would be dropped"
            )
        for image in app.images:
            image_errors, image_warnings = image_problems(image)
            found += image_errors
            noted += image_warnings
        for message in found:
            report(f"apps/{app.slug}/app.yml", message)
        for message in noted:
            print(f"⚠ apps/{app.slug}: {message}")
        errors += len(found)
        warnings += len(noted)
        print(f"{'✗' if found else '✓'} {app.name}")
    if errors:
        sys.exit(f"{errors} problems, {warnings} warnings")
    print(f"✓ {len(apps)} apps checked, {warnings} warnings")


if __name__ == "__main__":
    main()
