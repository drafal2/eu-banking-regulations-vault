"""Frontmatter, links, sections and file-name forms of the notes of the vault.

How a note's frontmatter is parsed, how links are found in a note, how a term
becomes a file name. Standard library only. The rules for everything in
``lib/`` are in the docstring of ``lib/__init__.py``.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

__all__ = [
    'parse_frontmatter',
    'read_frontmatter',
    'split_frontmatter',
    'body_of',
    'md_links',
    'wikilinks',
    'section',
    'kebab',
]

# ---- Frontmatter ----------------------------------------------------------
# The vault writes frontmatter as one "key: value" per line, with JSON-style
# values: `title: "Market risk"`, `tags: ["concept", "tier-1"]`. Values that
# are not valid JSON (e.g. `timestamp: 2026-11-07`) are kept as raw text.
# Multi-line YAML (block lists, folded strings) is NOT supported: a key whose
# value continues on the next lines is read as "". Keep frontmatter on one
# line per key.


def split_frontmatter(text: str) -> tuple[str, str]:
    """Split a note into its header block and its body.

    Args:
        text: Text of the note.

    Returns:
        The header block without its "---" lines, and the body. The header is empty
        and the body the whole text when there is no header or it is never closed.
    """
    if not text.startswith('---\n'):
        return '', text
    end = text.find('\n---', 4)
    if end == -1:
        return '', text
    # Skip the closing "---" line itself.
    after = text.find('\n', end + 4)
    return text[4:end], text[after + 1 :] if after != -1 else ''


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Split a note into its header as a dictionary and its body. Never raises.

    Args:
        text: Text of the note.

    Returns:
        The header and the body. A missing or unclosed header gives an empty
        dictionary.
    """
    block, body = split_frontmatter(text)
    meta = {}
    for line in block.splitlines():
        # Split each line "key: value" at the first colon.
        key, sep, value = line.partition(':')
        if not sep:  # line has no colon, skip it
            continue
        value = value.strip()
        try:
            meta[key.strip()] = json.loads(value)
        except json.JSONDecodeError:
            meta[key.strip()] = value
    return meta, body


def read_frontmatter(path: Path) -> dict:
    """Header of a markdown file as a dictionary, e.g. {"article": "92", ...}.

    Args:
        path: The markdown file.

    Returns:
        The header, empty when the file has no (closed) header.
    """
    return parse_frontmatter(path.read_text(encoding='utf-8'))[0]


def body_of(path: Path) -> str:
    """The note's text without its header block.

    Args:
        path: The note.

    Returns:
        The body.
    """
    return split_frontmatter(path.read_text(encoding='utf-8'))[1]


# ---- Note text --------------------------------------------------------------
# [label](target) - a standard markdown link. Images (![...]) are skipped.
MD_LINK = re.compile(r'(?<!!)\[([^\]]*)\]\(([^)\s]+)\)')
# [[target]] or [[target|label]] - an Obsidian wikilink.
WIKILINK = re.compile(r'\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]')


def md_links(text: str) -> list[tuple[str, str]]:
    """Every markdown link of a text, links inside code excluded.

    Args:
        text: The text.

    Returns:
        ``(label, target)`` of each link.
    """
    return [(m.group(1), m.group(2)) for m in MD_LINK.finditer(_strip_code(text))]


def wikilinks(text: str) -> list[str]:
    """Target of every wikilink of a text, links inside code excluded.

    Args:
        text: The text.

    Returns:
        The targets without heading or label, for example
        "sources/capital-requirements-regulation/crr-article-1.md".
    """
    return [m.group(1).strip() for m in WIKILINK.finditer(_strip_code(text))]


def section(
    text: str,
    heading: str,
) -> str:
    """Text of the "## <heading>" section, up to the next "## " heading.

    Args:
        text: Body of the note.
        heading: The heading, without its "## ".

    Returns:
        The text below the heading, or an empty string when there is no such section.
    """
    m = re.search(rf'^## {re.escape(heading)}[ \t]*$', text, re.M)
    if not m:
        return ''
    nxt = re.search(r'^## ', text[m.end() :], re.M)
    return text[m.end() : m.end() + nxt.start()] if nxt else text[m.end() :]


def kebab(term: str) -> str:
    """File-name form of a term or short name, for concept file stems and tags.

    "Gross jump-to-default amount" -> "gross-jump-to-default-amount", "CRR" -> "crr".

    Args:
        term: The term or short name.

    Returns:
        The lower-case words, joined by hyphens.
    """
    term = term.lower().replace('’', '').replace("'", '')
    return re.sub(r'[^a-z0-9]+', '-', term).strip('-')


def _strip_code(text: str) -> str:
    """Remove fenced code blocks and code spans, whose links are only examples.

    Args:
        text: The text.

    Returns:
        The text without its code.
    """
    text = re.sub(r'```.*?```', '', text, flags=re.S)
    return re.sub(r'`[^`\n]*`', '', text)
