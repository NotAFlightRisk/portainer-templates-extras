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
NO_QUOTES_NEEDED = re.compile(r"([\w./:@,+-]|\$\{[\w:]+\})*")


def comment(text):
    """Text as # lines, without splitting a command over two of them"""
    glued = re.sub("`[^`]+`", lambda code: code[0].replace(" ", "\0"), text)
    return COMMENT.fill(glued).replace("\0", " ")


def quoted(value):
    """Spaces, # and a lone $ mean something in a .env, unless they're in single quotes"""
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


def note(app, address, settings):
    """The note's paragraphs, with where to find the app and where to change its settings"""
    for paragraph in app.paragraphs:
        text = to_text(paragraph).replace("{url}", address)
        yield text.replace("the stack's environment variables", settings)
    if app.docs:
        yield f"Docs: {app.docs}"


def env_file(app, address):
    """The note, then every setting with what it's for"""
    top = [f"{app.name}, from {SITE}/{app.slug}", *note(app, address, "this file")]
    settings = sorted(app.settings, key=lambda setting: setting.advanced)
    blocks = ["\n#\n".join(comment(part) for part in top), *map(line, settings)]
    return "\n\n".join(blocks) + "\n"


def files(apps):
    return {
        path: text
        for app in apps
        for path, text in (
            (f"{app.slug}/compose.yml", app.compose_text),
            (
                f"{app.slug}/example.env",
                env_file(app, f"http://<your-host>:{app.web_port}"),
            ),
        )
    }
