"""Every app's compose.yml as it is, with an example.env for its settings"""

import re
from textwrap import TextWrapper

from model import SITE
from notes import to_text

NAME = "Docker Compose"
COMMENT = TextWrapper(
    width=88,
    initial_indent="# ",
    subsequent_indent="# ",
    break_long_words=False,
    break_on_hyphens=False,
)
NO_QUOTES_NEEDED = re.compile(r"[\w./:@,+-]*")


def comment(text):
    """Text as # lines, without splitting a command over two of them"""
    glued = re.sub("`[^`]+`", lambda code: code[0].replace(" ", "\0"), text)
    return COMMENT.fill(glued).replace("\0", " ")


def quoted(value):
    """Spaces, # and $ all mean something in a .env, unless they're in single quotes"""
    return value if NO_QUOTES_NEEDED.fullmatch(value) else f"'{value}'"


def about(setting):
    needed = " (required)" if setting.required else ""
    choices = [f"{value} ({text})" for value, text in setting.options.items()]
    lines = [
        setting.label + needed,
        setting.help,
        f"One of: {', '.join(choices)}" if choices else "",
        setting.how_to_make,
    ]
    return "\n".join(comment(line) for line in lines if line)


def line(setting):
    """A setting at its default, commented out if hardly anyone needs it"""
    off = "#" if setting.advanced else ""
    return f"{about(setting)}\n{off}{setting.name}={quoted(setting.default)}"


def note(app):
    """The note's paragraphs as somebody editing the .env would need them"""
    address = f"http://<your-host>:{app.web_port}"
    for paragraph in app.paragraphs:
        text = to_text(paragraph).replace("{url}", address)
        yield text.replace("the stack's environment variables", "this file")
    if app.docs:
        yield f"Docs: {app.docs}"


def example_env(app):
    top = [f"{app.name}, from {SITE}/{app.slug}", *note(app)]
    settings = sorted(app.settings, key=lambda setting: setting.advanced)
    blocks = ["\n#\n".join(comment(part) for part in top), *map(line, settings)]
    return "\n\n".join(blocks) + "\n"


def files(apps):
    return {
        path: text
        for app in apps
        for path, text in (
            (f"{app.slug}/compose.yml", app.compose_text),
            (f"{app.slug}/example.env", example_env(app)),
        )
    }
