"""The bits of Markdown a note can have in it, turned into whatever a platform can show"""

import re

MARKDOWN = re.compile(
    r"`([^`]+)`|(\{url\}(?:/[\w/?=-]*)?)|\[([^\]]+)\]\((https?://[^)\s\"]+)\)"
    r"|\*\*(.+?)\*\*|(?<!\w)_(.+?)_(?!\w)"
)
SETTINGS = "the stack's environment variables"


def filled_in(app, address, settings):
    """The note's paragraphs as Markdown, with where to find the app and its settings"""

    def shown(match):
        return f"`{match[2]}`" if match[2] else match[0]

    return [
        MARKDOWN.sub(shown, text).replace("{url}", address).replace(SETTINGS, settings)
        for text in app.paragraphs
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
