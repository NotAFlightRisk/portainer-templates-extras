"""The bits of Markdown a note can have in it, turned into whatever a platform can show"""

import re

from model import NAME

MARKDOWN = re.compile(
    r"`([^`]+)`|(\{url\}(?:/[\w/?=-]*)?)|\[([^\]]+)\]\((https?://[^)\s\"]+)\)"
    r"|\*\*(.+?)\*\*|(?<!\w)_(.+?)_(?!\w)"
)
SETTINGS = "the stack's environment variables"


def filled_in(app, address, settings, names=None, kept_in="volume"):
    """The note's paragraphs as Markdown, with where to find the app, its settings and its data"""

    def shown(match):
        return f"`{match[2]}`" if match[2] else match[0]

    def called(match):
        return (names or {}).get(match[0], match[0])

    return [
        re.sub(NAME, called, MARKDOWN.sub(shown, text).replace(SETTINGS, settings))
        .replace("{url}", address)
        .replace("volume", kept_in)
        for text in app.paragraphs
    ]


def cant_change(app, platform, names):
    """A line for each setting in the note that a platform has nowhere to change"""
    return [
        f"`{setting.name}` can't be changed on {platform}, so skip that bit."
        for setting in app.settings
        if not setting.required
        and setting.name not in names
        and f"`{setting.name}`" in app.note
    ]


def to_html(text):
    """Already escaped Markdown as HTML"""

    def tag(match):
        code, url, words, link, bold, italics = match.groups()
        if code or url:
            return f"<code>{code or url}</code>"
        if link:
            return f'<a href="{link}" target="_blank">{to_html(words)}</a>'
        return f"<b>{to_html(bold)}</b>" if bold else f"<i>{to_html(italics)}</i>"

    return MARKDOWN.sub(tag, text)


def to_text(text):
    """Markdown with only the code left as it was, for places that don't render any of it"""

    def plain(match):
        code, url, words, link, bold, italics = match.groups()
        if code or url:
            return match[0]
        return f"{to_text(words)} ({link})" if link else to_text(bold or italics)

    return MARKDOWN.sub(plain, text)
