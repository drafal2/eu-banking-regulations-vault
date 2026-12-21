"""Paths, article and concept files, article names, heading levels.

The conventions of this vault that more than one script relies on: where the
vault is, how article files are named and sorted, which heading levels an
article has. Standard library only. The rules for everything in ``lib/`` are
in the docstring of ``lib/__init__.py``.
"""

from __future__ import annotations

import re
from pathlib import Path

from lib.notes import kebab

__all__ = [
    'REPO_ROOT',
    'VAULT_ROOT',
    'CONCEPTS_DIR',
    'SOURCES_DIR',
    'HEADING_LEVELS',
    'ARTICLE_FILE',
    'article_stem',
    'article_key',
    'regulation_articles',
    'article_files',
    'concept_files',
]

# ---- Paths ----------------------------------------------------------------
# This file is <repo>/lib/vault.py, so the repo root is one
# folder up. The Obsidian vault (concepts/, sources/ and log.md) is the
# banking-regulations-graph/ folder inside it.
REPO_ROOT = Path(__file__).resolve().parents[1]
VAULT_ROOT = REPO_ROOT / 'banking-regulations-graph'
CONCEPTS_DIR = VAULT_ROOT / 'concepts'
SOURCES_DIR = VAULT_ROOT / 'sources'

# ---- Heading levels -----------------------------------------------------------
# The structure levels an article can sit under, from the outermost down. They
# are the frontmatter keys of an article file.
HEADING_LEVELS = ['part', 'title', 'chapter', 'section', 'sub_section']

# ---- Article files ----------------------------------------------------------
# Article file names, e.g. "crr-article-104a.md". Groups:
#   1 = article number ("104"), 2 = letter suffix ("a" or ""),
#   3 = duplicate number ("2" for "crr-article-104a-2.md", else None).
# A duplicate number means the extractor produced the same article twice.
ARTICLE_FILE = re.compile(r'-article-(\d+)([a-z]*)(?:-(\d+))?\.md$')


def article_stem(
    short: str,
    number: str,
    duplicate: int = 1,
) -> str:
    """File name (without ".md") of an article: ("CRR", "104a") -> "crr-article-104a".

    The result always matches ``ARTICLE_FILE`` once ".md" is added.

    Args:
        short: Short name of the regulation.
        number: The article number, with its letter suffix.
        duplicate: Which copy of the same article it is. The second one gets "-2", a
            third "-3".

    Returns:
        The file name.
    """
    return f'{kebab(short)}-article-{number}' + (
        f'-{duplicate}' if duplicate > 1 else ''
    )


def article_key(path: Path) -> tuple[int, int, str, int]:
    """Sort key that puts article files in legal order.

    The order is 92, 92a, 92b, 93 ... instead of alphabetical (1, 10, 100, 2 ...).

    Args:
        path: The file.

    Returns:
        The key. Names that are not article files go to the very end.
    """
    m = ARTICLE_FILE.search(path.name)
    if not m:
        return (10**9, 0, '', 0)
    # (number, length of letter suffix, letter suffix, duplicate number)
    return (int(m.group(1)), len(m.group(2)), m.group(2), int(m.group(3) or 0))


def regulation_articles(folder: Path) -> list[Path]:
    """Article files of one regulation folder, in legal order.

    Args:
        folder: The regulation folder.

    Returns:
        The article files. Other files in the folder (index.md, ...) are left out.
    """
    return sorted(
        (f for f in folder.glob('*.md') if ARTICLE_FILE.search(f.name)), key=article_key
    )


def article_files(vault: Path = VAULT_ROOT) -> dict[str, list[Path]]:
    """Article files of every regulation in the vault, in legal order.

    Args:
        vault: Root of the vault.

    Returns:
        Folder name -> article files, for example
        {"capital-requirements-regulation": [crr-article-1.md, ...]}. Folders without
        article files are left out.
    """
    out = {}
    for folder in sorted(p for p in (vault / 'sources').iterdir() if p.is_dir()):
        files = regulation_articles(folder)
        if files:
            out[folder.name] = files
    return out


def concept_files(vault: Path = VAULT_ROOT) -> list[Path]:
    """All concept notes, without the reserved concepts/index.md.

    Args:
        vault: Root of the vault.

    Returns:
        The notes, sorted by name. Empty when there is no concepts folder.
    """
    folder = vault / 'concepts'
    if not folder.is_dir():
        return []
    return sorted(p for p in folder.glob('*.md') if p.name != 'index.md')
