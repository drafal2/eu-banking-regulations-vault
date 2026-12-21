"""The checks of ``lint_concepts.py`` on the concept notes.

Checks every note of the concepts folder against the vault rules: frontmatter,
links, required sections, two-way ``## Related`` links, the index, dashes,
balanced LaTeX and the tier tag. It returns what it found. Standard library
only. The rules for everything in ``lib/`` are in the docstring of
``lib/__init__.py``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote

from lib.mathtext import unbalanced_dollars
from lib.notes import md_links, read_frontmatter, section, split_frontmatter, wikilinks

REQUIRED = ['title', 'description', 'tags', 'timestamp']
TIERS = {'tier-1', 'tier-2', 'tier-3'}


def link_target(
    src: Path,
    target: str,
) -> Path | None:
    """File that a relative markdown link points to.

    Args:
        src: The note that holds the link.
        target: The link target as written in the note.

    Returns:
        The resolved path, or None for web links and anchors.
    """
    if re.match(r'^[a-z]+:', target) or target.startswith('#'):
        return None
    target = unquote(target.split('#', 1)[0])
    return (src.parent / target).resolve() if target else None


def wiki_target(
    vault: Path,
    target: str,
) -> Path:
    """File that a wikilink points to.

    Args:
        vault: Root of the vault. Wikilinks here are full paths from it.
        target: The wikilink target as written in the note.

    Returns:
        The path, with ``.md`` added when the target has no suffix.
    """
    p = vault / target
    return p if p.suffix else p.with_suffix('.md')


@dataclass
class LintReport:
    """What ``lint_concepts`` found.

    Attributes:
        errors: One line per error.
        warnings: One line per warning.
        checked: How many notes were checked.
    """

    errors: list[str]
    warnings: list[str]
    checked: int


def lint_concepts(
    vault: Path,
    folder: Path,
) -> LintReport:
    """Check the concept notes of a folder against the vault rules.

    Args:
        vault: Root of the vault, that wikilinks start from.
        folder: Folder with the concept notes and their ``index.md``.

    Returns:
        The errors and warnings found, and the number of notes checked.
    """
    index = folder / 'index.md'
    notes = sorted(p for p in folder.glob('*.md') if p.name != 'index.md')
    errors, warnings = [], []

    def err(
        p: Path,
        msg: str,
    ) -> None:
        errors.append(f'{p.name}: {msg}')

    # Related links per note, for the two-way check: {note: {linked notes}}.
    related: dict[Path, set[Path]] = {}

    for p in notes + ([index] if index.exists() else []):
        text = p.read_text(encoding='utf-8')
        _, body = split_frontmatter(text)

        # Broken links (checked for index.md too).
        for _, target in md_links(body):
            t = link_target(p, target)
            if t is not None and t.suffix == '.md' and not t.exists():
                err(p, f'broken link -> {target}')
        for target in wikilinks(text):
            if not wiki_target(vault, target).exists():
                err(p, f'broken wikilink -> [[{target}]]')
        if p == index:
            continue

        meta = read_frontmatter(p)
        if not meta:
            err(p, 'no frontmatter')
        for key in REQUIRED:
            if meta and not meta.get(key):
                err(p, f"frontmatter field '{key}' missing or empty")
        tags = meta.get('tags', []) if isinstance(meta.get('tags'), list) else []
        if meta:
            tiers = sorted(TIERS & set(tags))
            if not tiers:
                err(p, 'no tier tag (tier-1/tier-2/tier-3)')
            elif len(tiers) > 1:
                err(p, f'several tier tags: {", ".join(tiers)}')

        sources = [
            w
            for w in wikilinks(section(body, 'Source articles'))
            if w.startswith('sources/')
        ]
        if not section(body, 'Source articles').strip():
            err(p, "no '## Source articles' section")
        elif not sources:
            err(p, "'## Source articles' has no [[sources/...]] wikilink")

        concept_links = {
            t
            for _, target in md_links(body)
            if (t := link_target(p, target)) is not None
            and t.parent == folder
            and t.suffix == '.md'
            and t != p
            and t != index
        }
        rel = section(body, 'Related')
        if concept_links and not rel.strip():
            err(p, "links other concepts but has no '## Related' section")
        related[p] = {
            t
            for _, target in md_links(rel)
            if (t := link_target(p, target)) is not None
            and t.parent == folder
            and t != index
        }

        if '—' in text:
            err(p, 'em dash found (use plain punctuation)')
        if '–' in body:
            warnings.append(f'{p.name}: en dash found')
        if why := unbalanced_dollars(re.sub(r'```.*?```', '', body, flags=re.S)):
            err(p, f'unbalanced LaTeX: {why}')

    # Two-way Related links.
    for a, targets in related.items():
        for b in sorted(targets):
            if b.exists() and a not in related.get(b, set()):
                err(
                    a,
                    f'Related link to {b.name} is not returned ({b.name} does not list {a.name} in Related)',
                )

    # Every concept reachable from the index.
    if notes:
        if not index.exists():
            errors.append('concepts/index.md is missing')
        else:
            linked = {
                t
                for _, target in md_links(
                    split_frontmatter(index.read_text(encoding='utf-8'))[1]
                )
                if (t := link_target(index, target)) is not None
            }
            for p in notes:
                if p not in linked:
                    err(p, 'not linked from concepts/index.md')

    return LintReport(errors, warnings, len(notes))
