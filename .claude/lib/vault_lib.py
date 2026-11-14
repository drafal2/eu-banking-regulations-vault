"""Shared helpers for every skill script that works on this vault.

READ THIS FIRST (for agents and people editing skill scripts)
-------------------------------------------------------------
This module is the single home of the conventions that more than one skill
script relies on: where the vault is, how article files are named and sorted,
how a note's frontmatter is parsed, how links are found in a note. It lives in
``.claude/lib/`` on purpose, outside every skill folder, so that no skill
imports from another skill.

Rules
~~~~~
1. **Skills never import from each other.** A skill's scripts may import from
   their own ``scripts/`` folder and from this module, nothing else in the repo.
2. **Shared code goes here, not into a skill.** If a second skill needs a
   helper that lives in one skill's script, move the helper here and make both
   scripts import it. Do not copy it, and do not add a ``sys.path`` entry that
   points into another skill's folder.
3. **Skill-specific code stays in the skill.** Only put something here when it
   encodes a vault-wide convention or is used by two or more skills.
4. **Changing this module affects every skill.** Before you edit a public name
   (anything in ``__all__``), grep ``.claude/skills`` for its users, keep the
   behaviour backward compatible or update every caller, and rerun the checks
   listed under "Verifying a change" below.
5. **Standard library only.** Importing this module must stay cheap and must
   not need PyMuPDF, Pillow or any other package.
6. ``.claude/lib/`` holds only shared modules. Never give a file there the name
   of a standard library module or of a skill script, because the folder is put
   at the front of ``sys.path``.

How a skill script imports it
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
Skill scripts live at ``.claude/skills/<skill>/scripts/<script>.py``, so this
folder is three levels above the script's folder::

    import sys
    from pathlib import Path

    # Shared vault helpers live in .claude/lib/ (see vault_lib.py docstring).
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "lib"))
    from vault_lib import VAULT_ROOT, read_frontmatter

Current users
~~~~~~~~~~~~~
* ``onboard-regulation``: ``extract_regulation_articles.py``,
  ``build_sources_index.py``, ``verify_regulation_output.py``,
  ``make_formula_sheets.py``, ``audit_formula_detection.py``,
  ``audit_formula_markdown.py``
* ``create-concepts``: ``build_concept_backlog.py``, ``concept_coverage.py``,
  ``lint_concepts.py``

Keep this list up to date when a script starts or stops importing the module.

Verifying a change
~~~~~~~~~~~~~~~~~~
Run from the repo root:

    python .claude/skills/onboard-regulation/scripts/verify_regulation_output.py banking-regulations-graph/sources/<regulation>
    python .claude/skills/onboard-regulation/scripts/build_sources_index.py
    python .claude/skills/create-concepts/scripts/lint_concepts.py
    python .claude/skills/create-concepts/scripts/concept_coverage.py
    python .claude/skills/create-concepts/scripts/build_concept_backlog.py

If the change touches a helper the extractor uses (``article_stem``,
``kebab``, ``utf8_stdout``), also run its dry run. It parses the whole PDF and
writes nothing:

    python .claude/skills/onboard-regulation/scripts/extract_regulation_articles.py raw-files/<pdf> <outdir> --dry-run --regulation "<full name>" --short <SHORT> --formulas formulas/<pdf-stem>.formulas.txt

What is in here
~~~~~~~~~~~~~~~
* Paths: ``REPO_ROOT``, ``VAULT_ROOT``, ``CONCEPTS_DIR``, ``SOURCES_DIR``.
* Article files: ``ARTICLE_FILE``, ``article_stem``, ``article_key``,
  ``regulation_articles``, ``article_files``.
* Concept files: ``concept_files``.
* Frontmatter: ``parse_frontmatter``, ``read_frontmatter``,
  ``split_frontmatter``, ``body_of``.
* Note text: ``md_links``, ``wikilinks``, ``section``, ``kebab``.
* Console: ``utf8_stdout``.
"""

# --- What this module does, in plain words -------------------------------
# Several scripts in different skills need the same small jobs: "where is the
# vault?", "read the header of this note", "put these articles in legal
# order", "which links does this note contain?". They are written once here
# and imported by every script that needs them.
# -------------------------------------------------------------------------

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

__all__ = [
    "REPO_ROOT", "VAULT_ROOT", "CONCEPTS_DIR", "SOURCES_DIR",
    "ARTICLE_FILE", "article_stem", "article_key", "regulation_articles", "article_files", "concept_files",
    "parse_frontmatter", "read_frontmatter", "split_frontmatter", "body_of",
    "md_links", "wikilinks", "section", "kebab",
    "utf8_stdout",
]

# ---- Paths ----------------------------------------------------------------
# This file is <repo>/.claude/lib/vault_lib.py, so the repo root is two
# folders up. The Obsidian vault (concepts/, sources/ and log.md) is the
# banking-regulations-graph/ folder inside it.
REPO_ROOT = Path(__file__).resolve().parents[2]
VAULT_ROOT = REPO_ROOT / "banking-regulations-graph"
CONCEPTS_DIR = VAULT_ROOT / "concepts"
SOURCES_DIR = VAULT_ROOT / "sources"

# ---- Article files ----------------------------------------------------------
# Article file names, e.g. "crr-article-104a.md". Groups:
#   1 = article number ("104"), 2 = letter suffix ("a" or ""),
#   3 = duplicate number ("2" for "crr-article-104a-2.md", else None).
# A duplicate number means the extractor produced the same article twice.
ARTICLE_FILE = re.compile(r"-article-(\d+)([a-z]*)(?:-(\d+))?\.md$")


def article_stem(short: str, number: str, duplicate: int = 1) -> str:
    """File name (without ".md") of an article: ("CRR", "104a") -> "crr-article-104a".
    A second copy of the same article gets "-2", a third "-3" (see ARTICLE_FILE).
    The result always matches ARTICLE_FILE once ".md" is added."""
    return f"{kebab(short)}-article-{number}" + (f"-{duplicate}" if duplicate > 1 else "")


def article_key(path: Path) -> tuple[int, int, str, int]:
    """Sort key that puts article files in legal order:
    92, 92a, 92b, 93 ... instead of alphabetical order (1, 10, 100, 2 ...).
    Names that are not article files go to the very end."""
    m = ARTICLE_FILE.search(path.name)
    if not m:
        return (10 ** 9, 0, "", 0)
    # (number, length of letter suffix, letter suffix, duplicate number)
    return (int(m.group(1)), len(m.group(2)), m.group(2), int(m.group(3) or 0))


def regulation_articles(folder: Path) -> list[Path]:
    """Article files of one regulation folder, in legal order.
    Other files in the folder (index.md, ...) are left out."""
    return sorted((f for f in folder.glob("*.md") if ARTICLE_FILE.search(f.name)), key=article_key)


def article_files(vault: Path = VAULT_ROOT) -> dict[str, list[Path]]:
    """Article files of every regulation in the vault, in legal order:
    {"capital-requirements-regulation": [crr-article-1.md, ...]}.
    Folders without article files are left out."""
    out = {}
    for folder in sorted(p for p in (vault / "sources").iterdir() if p.is_dir()):
        files = regulation_articles(folder)
        if files:
            out[folder.name] = files
    return out


def concept_files(vault: Path = VAULT_ROOT) -> list[Path]:
    """All concept notes, without the reserved concepts/index.md."""
    folder = vault / "concepts"
    if not folder.is_dir():
        return []
    return sorted(p for p in folder.glob("*.md") if p.name != "index.md")


# ---- Frontmatter ----------------------------------------------------------
# The vault writes frontmatter as one "key: value" per line, with JSON-style
# values: `title: "Market risk"`, `tags: ["concept", "tier-1"]`. Values that
# are not valid JSON (e.g. `timestamp: 2026-11-07`) are kept as raw text.
# Multi-line YAML (block lists, folded strings) is NOT supported: a key whose
# value continues on the next lines is read as "". Keep frontmatter on one
# line per key.

def split_frontmatter(text: str) -> tuple[str, str]:
    """Split a note into (header block, body).
    Returns ("", text) when there is no header block or it is never closed."""
    if not text.startswith("---\n"):
        return "", text
    end = text.find("\n---", 4)
    if end == -1:
        return "", text
    # Skip the closing "---" line itself.
    after = text.find("\n", end + 4)
    return text[4:end], text[after + 1:] if after != -1 else ""


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Split a note into (header as a dictionary, body). Never raises:
    a missing or unclosed header gives an empty dictionary."""
    block, body = split_frontmatter(text)
    meta = {}
    for line in block.splitlines():
        # Split each line "key: value" at the first colon.
        key, sep, value = line.partition(":")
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
    Empty dictionary when the file has no (closed) header."""
    return parse_frontmatter(path.read_text(encoding="utf-8"))[0]


def body_of(path: Path) -> str:
    """The note's text without its header block."""
    return split_frontmatter(path.read_text(encoding="utf-8"))[1]


# ---- Note text --------------------------------------------------------------
# [label](target) - a standard markdown link. Images (![...]) are skipped.
MD_LINK = re.compile(r"(?<!!)\[([^\]]*)\]\(([^)\s]+)\)")
# [[target]] or [[target|label]] - an Obsidian wikilink.
WIKILINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")


def md_links(text: str) -> list[tuple[str, str]]:
    """(label, target) of every markdown link, links inside code spans excluded."""
    return [(m.group(1), m.group(2)) for m in MD_LINK.finditer(_strip_code(text))]


def wikilinks(text: str) -> list[str]:
    """Target of every wikilink, e.g. "sources/capital-requirements-regulation/crr-article-1.md"."""
    return [m.group(1).strip() for m in WIKILINK.finditer(_strip_code(text))]


def section(text: str, heading: str) -> str:
    """Text of the "## <heading>" section (up to the next "## " heading), or ""."""
    m = re.search(rf"^## {re.escape(heading)}[ \t]*$", text, re.M)
    if not m:
        return ""
    nxt = re.search(r"^## ", text[m.end():], re.M)
    return text[m.end(): m.end() + nxt.start()] if nxt else text[m.end():]


def kebab(term: str) -> str:
    """File-name form of a term or short name, used for concept file stems and
    tags: "Gross jump-to-default amount" -> "gross-jump-to-default-amount", "CRR" -> "crr"."""
    term = term.lower().replace("’", "").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", term).strip("-")


def _strip_code(text: str) -> str:
    """Blank out ``` fenced blocks and `code spans`, which hold example links, not real ones."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


# ---- Console ----------------------------------------------------------------
def utf8_stdout() -> None:
    """Print Greek letters and math symbols on Windows without crashing."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:  # a replaced stream object such as StringIO has no reconfigure
            pass
