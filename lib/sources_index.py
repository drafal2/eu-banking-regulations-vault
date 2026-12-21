"""The source indexes of the vault, built from the article frontmatter.

Writes ``sources/<regulation>/index.md`` (the articles of one regulation grouped by
part, title, chapter, section and sub-section) and ``sources/index.md`` (one table
row per regulation). Standard library only. The rules for everything in ``lib/``
are in the docstring of ``lib/__init__.py``.
"""

from __future__ import annotations

import json
from pathlib import Path

from lib.notes import read_frontmatter
from lib.vault import HEADING_LEVELS, regulation_articles


def heading(
    meta: dict,
    level: str,
) -> str:
    """Text of a heading, e.g. "TITLE I - General provisions".

    Args:
        meta: Frontmatter of an article.
        level: The heading level, one of ``HEADING_LEVELS``.

    Returns:
        The label, followed by the name when the heading has one.
    """
    value, name = meta.get(level), meta.get(f'{level}_name')
    return f'{value} - {name}' if name else str(value)


def build_regulation_index(folder: Path) -> dict | None:
    """Write ``sources/<regulation>/index.md``.

    Args:
        folder: The regulation folder.

    Returns:
        A short summary of the regulation, used for the table of ``sources/index.md``,
        or None when the folder has no article files.
    """
    # Find all article files in the folder and put them in legal order.
    files = regulation_articles(folder)
    if not files:
        return None  # not a regulation folder (no articles)
    # Read the header of every article once.
    metas = [(f, read_frontmatter(f)) for f in files]
    # General data (name, CELEX, ...) is the same in all articles: take it from the
    # first.
    first = metas[0][1]
    reg, short = first.get('regulation', folder.name), first.get('regulation_short', '')
    # Start building the index page line by line: first its own header block.
    lines = [
        '---',
        f'title: {json.dumps(f"{short} articles index" if short else f"{reg} articles index")}',
        f'description: {json.dumps(f"Articles of {reg} grouped by part, title, chapter and section")}',
        f'regulation: {json.dumps(reg)}',
        f'regulation_short: {json.dumps(short)}',
        f'celex: {json.dumps(first.get("celex", ""))}',
        f'consolidated_version: {json.dumps(first.get("consolidated_version", ""))}',
        f'source_file: {json.dumps(first.get("source_file", ""))}',
        f'articles: {len(files)}',
        f'tags: {json.dumps(["index", short.lower()] if short else ["index"])}',
        '---',
        '',
        f'# {reg}' + (f' ({short})' if short else ''),
        '',
    ]
    # Remember which part/title/chapter/... we are currently in.
    current = {lv: None for lv in HEADING_LEVELS}
    for f, meta in metas:
        # Walk the levels from biggest to smallest. When a level changes
        # (e.g. a new chapter starts), write a heading for it.
        for depth, lv in enumerate(HEADING_LEVELS):
            value = meta.get(lv)
            if value != current[lv]:
                current[lv] = value
                # A new chapter means a new section too, so reset smaller levels.
                for deeper in HEADING_LEVELS[depth + 1 :]:
                    current[deeper] = None
                if value:
                    if lines[-1] != '':
                        lines.append('')
                    # "##" for part, "###" for title, and so on.
                    lines += ['#' * (depth + 2) + ' ' + heading(meta, lv), '']
        # Then add the article itself as a link, e.g.
        # "- [Article 1 - Scope](crr-article-1.md)".
        title = meta.get('article_title', '')
        label = f'Article {meta.get("article", "?")}' + (f' - {title}' if title else '')
        lines.append(f'- [{label}]({f.name})')
    # Save the page.
    (folder / 'index.md').write_text(
        '\n'.join(lines) + '\n', encoding='utf-8', newline='\n'
    )
    # Return the summary for the overall table.
    return {
        'folder': folder.name,
        'regulation': reg,
        'short': short,
        'celex': first.get('celex', ''),
        'version': first.get('consolidated_version', ''),
        'source_file': first.get('source_file', ''),
        'articles': len(files),
    }


def build_sources_index(
    sources: Path,
    entries: list[dict],
) -> None:
    """Write sources/index.md: one table row per regulation.

    Args:
        sources: The sources folder.
        entries: The summaries of the regulations, as ``build_regulation_index``
            returns them.
    """
    lines = [
        '---',
        'title: "Sources index"',
        'description: "Regulations onboarded into the vault, one folder per regulation"',
        'tags: ["index", "sources"]',
        '---',
        '',
        '# Sources',
        '',
        '| Regulation | Short name | CELEX | Consolidated version | Articles | Source file |',
        '|---|---|---|---|---|---|',
    ]
    # One row per regulation, sorted alphabetically by name.
    for e in sorted(entries, key=lambda e: e['regulation']):
        lines.append(
            f'| [{e["regulation"]}]({e["folder"]}/index.md) | {e["short"]} | {e["celex"]} '
            f'| {e["version"]} | {e["articles"]} | {e["source_file"]} |'
        )
    (sources / 'index.md').write_text(
        '\n'.join(lines) + '\n', encoding='utf-8', newline='\n'
    )


def rebuild_indexes(
    sources: Path,
    only: str | None = None,
) -> tuple[list[dict], list[dict]]:
    """Rebuild the index of the regulation folders and ``sources/index.md``.

    Args:
        sources: The sources folder.
        only: Name of the one regulation folder whose index is rebuilt. None rebuilds
            them all.

    Returns:
        ``(entries, rebuilt)``: the summary of every regulation in the overall
        table, and the summaries of the regulations whose own index was rebuilt.
    """
    entries = []
    rebuilt = []
    # Go through every sub-folder of sources/ (one per regulation).
    for folder in sorted(p for p in sources.iterdir() if p.is_dir()):
        if only and folder.name != only:
            # With --only, other regulations are not rebuilt, but they must
            # still appear in sources/index.md: read their existing index header.
            idx = folder / 'index.md'
            if idx.exists():
                meta = read_frontmatter(idx)
                entries.append(
                    {
                        'folder': folder.name,
                        'regulation': meta.get('regulation', folder.name),
                        'short': meta.get('regulation_short', ''),
                        'celex': meta.get('celex', ''),
                        'version': meta.get('consolidated_version', ''),
                        'source_file': meta.get('source_file', ''),
                        'articles': meta.get('articles', ''),
                    }
                )
            continue
        # Rebuild this regulation's own index page.
        entry = build_regulation_index(folder)
        if entry:
            entries.append(entry)
            rebuilt.append(entry)
    # Finally write the overall table.
    build_sources_index(sources, entries)
    return entries, rebuilt
