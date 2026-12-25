"""What an app's own containers call its settings, for platforms where that's what you change"""

from model import VARIABLE


def environments(app):
    """(service, variable, what's in it) for every container"""
    for service, spec in app.services.items():
        for name, text in (spec.get("environment") or {}).items():
            yield service, name, f"${name}" if text is None else str(text)


def found_in(app):
    """{setting: {variable: [service]}} for the ones that are all there is in a variable"""
    settings, found = {setting.name for setting in app.settings}, {}
    for service, name, text in environments(app):
        match = VARIABLE.fullmatch(text)
        setting = match and (match[1] or match[4])
        if setting in settings and match[2] != ":+":
            found.setdefault(setting, {}).setdefault(name, []).append(service)
    return found


def names(app):
    """{setting: variable}, with the first one if there's a few"""
    return {setting: next(iter(found)) for setting, found in found_in(app).items()}


def switches(app):
    """(service, variable, setting, word) for a variable that waits for a setting to be filled in"""
    for service, name, text in environments(app):
        match = VARIABLE.fullmatch(text)
        if match and match[2] == ":+":
            yield service, name, match[1], match[3]
