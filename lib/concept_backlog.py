"""The concept backlog: defined terms of the regulations, ranked by mentions.

Finds the definitions articles, pulls out every defined term, counts the
articles that mention it, checks which concept note covers it, and builds the
text of ``concept-backlog.md``. Standard library only. The rules for
everything in ``lib/`` are in the docstring of ``lib/__init__.py``.
"""

from __future__ import annotations

import collections
import re
from pathlib import Path

from lib.notes import body_of, kebab, read_frontmatter
from lib.vault import article_files, concept_files

# The sentence that opens a list of definitions.
DEFINITIONS_INTRO = re.compile(r'following definitions (?:shall )?apply', re.I)
# "(12) ‘term’ ..." or "(a) “term” ..." at the start of a line.
DEFINITION_LINE = re.compile(r'^\(([0-9]+[a-z]*|[a-z]{1,4})\)\s+[‘“]')
# Any quoted name: ‘...’ or “...”.
QUOTED = re.compile(r'[‘“]([^’”]{1,120})[’”]')
# Where the definition text starts; aliases are only taken before this.
MEANS = re.compile(r'\b(?:means?|has the same meaning|have the same meaning)\b')


def parse_definitions(path: Path) -> list[dict]:
    """All definitions in one article.

    Args:
        path: The article file.

    Returns:
        One ``{term, aliases, point}`` dictionary per definition, in text order. Empty
        when the article does not list definitions.
    """
    body = body_of(path)
    if not DEFINITIONS_INTRO.search(body):
        return []
    out = []
    for line in body.splitlines():
        if not DEFINITION_LINE.match(line):
            continue
        point = line[1 : line.index(')')]
        # Only quoted names before "means" count; quotes after it are part of the
        # definition text.
        m = MEANS.search(line)
        head = line[: m.start()] if m else line
        names = [n.strip() for n in QUOTED.findall(head) if n.strip()]
        if not names:
            continue
        # "gross jump-to-default (gross JTD) amount" is also known as
        # "gross jump-to-default amount".
        for n in list(names):
            plain = re.sub(r'\s*\([^)]*\)', '', n).strip()
            if plain != n and plain not in names:
                names.append(plain)
        out.append({'term': names[0], 'aliases': names[1:], 'point': point})
    return out


def term_pattern(names: list[str]) -> re.Pattern:
    """Whole-word, case-insensitive match of any of the names, plural allowed.

    Args:
        names: The names of one term, in any case.

    Returns:
        A pattern to search in text that is already lower-cased.
    """
    alts = '|'.join(re.escape(n.lower()) for n in sorted(names, key=len, reverse=True))
    return re.compile(rf'(?<![a-z0-9])(?:{alts})(?:s|es)?(?![a-z0-9])')


def concept_keys(vault: Path) -> dict[str, str]:
    """The names each concept note goes by, from file names, titles and aliases.

    Args:
        vault: Root of the vault.

    Returns:
        Lower-case name, and its kebab-case form, -> concept file stem.
    """
    keys = {}
    for f in concept_files(vault):
        meta = read_frontmatter(f)
        names = [f.stem, meta.get('title', '')] + list(meta.get('aliases', []) or [])
        for n in names:
            if isinstance(n, str) and n:
                keys[n.lower()] = f.stem
                keys[kebab(n)] = f.stem
    return keys


def backlog_rows(vault: Path) -> list[dict]:
    """One row per defined term of the regulations, most-mentioned first.

    Args:
        vault: Root of the vault.

    Returns:
        Dictionaries with ``term``, ``aliases``, ``where`` (one ``(regulation short
        name, article, point, file)`` tuple per definition), ``mentions`` and
        ``concept`` (stem of the covering concept note, or an empty string).
    """
    # Read every article once, lower-cased, for the mention counts.
    regs = article_files(vault)
    texts = {f: body_of(f).lower() for files in regs.values() for f in files}

    # Collect the definitions, grouped by lower-case term (one term can be defined
    # in several articles, e.g. 'risk class' for market risk and for CVA risk).
    defs = collections.defaultdict(lambda: {'term': '', 'aliases': [], 'where': []})
    for folder, files in regs.items():
        for f in files:
            meta = read_frontmatter(f)
            for d in parse_definitions(f):
                entry = defs[d['term'].lower()]
                entry['term'] = entry['term'] or d['term']
                entry['aliases'] += [
                    a for a in d['aliases'] if a not in entry['aliases']
                ]
                entry['where'].append(
                    (
                        meta.get('regulation_short', folder),
                        meta.get('article', '?'),
                        d['point'],
                        f,
                    )
                )

    concepts = concept_keys(vault)
    rows = []
    for e in defs.values():
        names = [e['term']] + e['aliases']
        pat = term_pattern(names)
        defining = {w[3] for w in e['where']}
        lowered = [n.lower() for n in names]
        # Cheap substring test first, the slower whole-word pattern only on hits.
        mentions = sum(
            1
            for f, t in texts.items()
            if f not in defining and any(n in t for n in lowered) and pat.search(t)
        )
        covered = next(
            (
                concepts[k]
                for n in names
                for k in (n.lower(), kebab(n))
                if k in concepts
            ),
            '',
        )
        rows.append({**e, 'mentions': mentions, 'concept': covered})
    rows.sort(key=lambda r: (-r['mentions'], r['term'].lower()))
    return rows


def backlog_page(rows: list[dict]) -> str:
    """The text of ``concept-backlog.md``.

    Args:
        rows: The rows of ``backlog_rows``.

    Returns:
        The whole page, frontmatter included.
    """
    n_cov = sum(1 for r in rows if r['concept'])
    lines = [
        '---',
        'title: "Concept backlog"',
        'description: "Defined terms of the onboarded regulations, ranked by number of articles that mention them"',
        'tags: ["backlog", "generated"]',
        '---',
        '',
        '# Concept backlog',
        '',
        'Generated by `scripts/build_concept_backlog.py`, do not edit by hand.',
        'Mentions counts the articles, other than the defining one, whose text contains the term or an alias.',
        '',
        f'Defined terms: {len(rows)}. Covered by a concept: {n_cov}.',
        '',
        '| # | Term | Aliases | Defined in | Mentions | Concept |',
        '|---|---|---|---|---|---|',
    ]
    for i, r in enumerate(rows, 1):
        where = '; '.join(f'{s} Art. {a}({p})' for s, a, p, _ in r['where'])
        aliases = ', '.join(r['aliases'])
        concept = f'`{r["concept"]}`' if r['concept'] else ''
        term = r['term'].replace('|', '\\|')
        lines.append(
            f'| {i} | {term} | {aliases} | {where} | {r["mentions"]} | {concept} |'
        )
    return '\n'.join(lines) + '\n'
