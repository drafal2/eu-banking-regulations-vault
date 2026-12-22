"""Which source articles are cited by the concept notes.

An article counts as cited when any concept note contains a wikilink
(``[[sources/...]]``) or a markdown link to its file. The articles are grouped
by part, title or chapter. Standard library only. The rules for everything in
``lib/`` are in the docstring of ``lib/__init__.py``.
"""

from __future__ import annotations

import collections
from dataclasses import dataclass
from pathlib import Path

from lib.notes import md_links, read_frontmatter, wikilinks
from lib.vault import HEADING_LEVELS, article_files, concept_files

SKIPPED_NAME_PREFIXES = ('DELEGATED', 'TRANSITIONAL', 'FINAL PROVISIONS')


def is_procedural(meta: dict) -> bool:
    """Whether the article's part or title name marks it as procedural.

    Args:
        meta: Frontmatter of the article.

    Returns:
        True when the part or title name starts with one of ``SKIPPED_NAME_PREFIXES``.
    """
    return any(
        str(meta.get(k, '')).upper().startswith(SKIPPED_NAME_PREFIXES)
        for k in ('part_name', 'title_name')
    )


def cited_articles(vault: Path) -> set[Path]:
    """The source files that the concept notes link to.

    Args:
        vault: Root of the vault.

    Returns:
        Resolved paths of every source file linked from a concept note.
    """
    cited = set()
    for note in concept_files(vault):
        text = note.read_text(encoding='utf-8')
        for target in wikilinks(text):
            p = vault / target
            cited.add((p if p.suffix else p.with_suffix('.md')).resolve())
        for _, target in md_links(text):
            if 'sources/' in target:
                cited.add((note.parent / target).resolve())
    return cited


@dataclass
class Group:
    """One group of articles of a regulation, with how many of them are cited.

    Attributes:
        key: The group's headings, for example ``PART THREE/TITLE IV``.
        name: Name of the group's deepest heading.
        total: Number of articles in the group.
        cited: Number of articles that a concept note links to.
        uncited: Frontmatter of the articles that no concept note links to.
    """

    key: str
    name: str
    total: int
    cited: int
    uncited: list[dict]


def coverage(
    vault: Path,
    level: str = 'title',
    prefix: str = '',
    include_procedural: bool = False,
) -> list[tuple[str, list[Group]]]:
    """The citation coverage per regulation folder, grouped by heading.

    Regulations without a matching group are left out.

    Args:
        vault: Root of the vault.
        level: Grouping depth: ``part``, ``title`` or ``chapter``.
        prefix: Keep only the groups whose key starts with it. Empty keeps every group.
        include_procedural: Keep the procedural articles (see ``is_procedural``).

    Returns:
        One ``(folder, [Group, ...])`` pair per regulation folder.
    """
    depth = HEADING_LEVELS[:3].index(level) + 1
    cited = cited_articles(vault)
    out = []
    for folder, files in article_files(vault).items():
        groups: dict[str, list[tuple[Path, dict]]] = collections.OrderedDict()
        names: dict[str, str] = {}
        for f in files:
            meta = read_frontmatter(f)
            if not include_procedural and is_procedural(meta):
                continue
            keys = [meta.get(lv) for lv in HEADING_LEVELS[:depth] if meta.get(lv)]
            key = '/'.join(keys) or '(no part)'
            if prefix and not key.startswith(prefix):
                continue
            groups.setdefault(key, []).append((f, meta))
            deepest = next(
                (lv for lv in reversed(HEADING_LEVELS[:depth]) if meta.get(lv)), None
            )
            names.setdefault(key, meta.get(f'{deepest}_name', '') if deepest else '')
        if not groups:
            continue
        out.append(
            (
                folder,
                [
                    Group(
                        key,
                        names[key],
                        len(items),
                        sum(1 for f, _ in items if f.resolve() in cited),
                        [meta for f, meta in items if f.resolve() not in cited],
                    )
                    for key, items in groups.items()
                ],
            )
        )
    return out
