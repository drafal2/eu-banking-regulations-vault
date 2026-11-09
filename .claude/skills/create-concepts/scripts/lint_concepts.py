"""Check the concept notes against the vault rules. Exit code 1 when there is at least one error.

Errors
------
* frontmatter missing or without ``title``, ``description``, ``tags`` or ``timestamp``;
* a markdown link to a ``.md`` file that does not exist;
* a wikilink (e.g. a ``resource: "[[sources/...]]"`` entry) to a file that does not exist;
* no ``## Source articles`` section, or one without any wikilink to ``sources/``;
* links to other concepts but no ``## Related`` section;
* a ``## Related`` link that is not returned: A lists B, but B does not list A;
* a concept that ``concepts/index.md`` does not link to;
* an em dash;
* an odd number of ``$$`` or of inline ``$`` (unbalanced LaTeX);
* no tier tag, or more than one (exactly one of ``tier-1``, ``tier-2``, ``tier-3``).

Warnings (do not fail the run)
------------------------------
* en dash in the text.

Usage
-----
python .claude/skills/create-concepts/scripts/lint_concepts.py
python .claude/skills/create-concepts/scripts/lint_concepts.py --concepts <folder>   # e.g. a test folder
"""

# --- What this script does, in plain words -------------------------------
# It reads every note in concepts/ and lists everything that breaks the
# vault rules: broken links, missing sections, one-way "Related" links,
# notes missing from the index, em dashes and unbalanced formulas.
# -------------------------------------------------------------------------

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote

# Shared vault helpers live in .claude/lib/vault_lib.py (read its docstring before changing them).
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "lib"))
from vault_lib import (
    VAULT_ROOT, md_links, read_frontmatter, section, split_frontmatter,
    utf8_stdout, wikilinks)

REQUIRED = ["title", "description", "tags", "timestamp"]
TIERS = {"tier-1", "tier-2", "tier-3"}


def link_target(src: Path, target: str) -> Path | None:
    """File a relative markdown link points to, or None for web links and anchors."""
    if re.match(r"^[a-z]+:", target) or target.startswith("#"):
        return None
    target = unquote(target.split("#", 1)[0])
    return (src.parent / target).resolve() if target else None


def wiki_target(vault: Path, target: str) -> Path:
    """File a wikilink points to; wikilinks here are full paths from the vault root."""
    p = vault / target
    return p if p.suffix else p.with_suffix(".md")


def unbalanced_dollars(body: str) -> str:
    """'' when LaTeX delimiters are balanced, else a short reason."""
    text = re.sub(r"```.*?```", "", body, flags=re.S).replace("\\$", "")
    if text.count("$$") % 2:
        return "odd number of $$"
    if text.replace("$$", "").count("$") % 2:
        return "odd number of inline $"
    return ""


def main(argv=None) -> int:
    utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vault", type=Path, default=VAULT_ROOT, help="vault root, for wikilinks (default: this vault)")
    ap.add_argument("--concepts", type=Path, help="concepts folder (default: <vault>/concepts)")
    args = ap.parse_args(argv)
    vault = args.vault.resolve()
    folder = (args.concepts or vault / "concepts").resolve()

    index = folder / "index.md"
    notes = sorted(p for p in folder.glob("*.md") if p.name != "index.md")
    errors, warnings = [], []

    def err(p: Path, msg: str):
        errors.append(f"{p.name}: {msg}")

    # Related links per note, for the two-way check: {note: {linked notes}}.
    related: dict[Path, set[Path]] = {}

    for p in notes + ([index] if index.exists() else []):
        text = p.read_text(encoding="utf-8")
        _, body = split_frontmatter(text)

        # Broken links (checked for index.md too).
        for _, target in md_links(body):
            t = link_target(p, target)
            if t is not None and t.suffix == ".md" and not t.exists():
                err(p, f"broken link -> {target}")
        for target in wikilinks(text):
            if not wiki_target(vault, target).exists():
                err(p, f"broken wikilink -> [[{target}]]")
        if p == index:
            continue

        meta = read_frontmatter(p)
        if not meta:
            err(p, "no frontmatter")
        for key in REQUIRED:
            if meta and not meta.get(key):
                err(p, f"frontmatter field '{key}' missing or empty")
        tags = meta.get("tags", []) if isinstance(meta.get("tags"), list) else []
        if meta:
            tiers = sorted(TIERS & set(tags))
            if not tiers:
                err(p, "no tier tag (tier-1/tier-2/tier-3)")
            elif len(tiers) > 1:
                err(p, f"several tier tags: {', '.join(tiers)}")

        sources = [w for w in wikilinks(section(body, "Source articles")) if w.startswith("sources/")]
        if not section(body, "Source articles").strip():
            err(p, "no '## Source articles' section")
        elif not sources:
            err(p, "'## Source articles' has no [[sources/...]] wikilink")

        concept_links = {t for _, target in md_links(body)
                         if (t := link_target(p, target)) is not None and t.parent == folder
                         and t.suffix == ".md" and t != p and t != index}
        rel = section(body, "Related")
        if concept_links and not rel.strip():
            err(p, "links other concepts but has no '## Related' section")
        related[p] = {t for _, target in md_links(rel)
                      if (t := link_target(p, target)) is not None and t.parent == folder and t != index}

        if "—" in text:
            err(p, "em dash found (use plain punctuation)")
        if "–" in body:
            warnings.append(f"{p.name}: en dash found")
        if (why := unbalanced_dollars(body)):
            err(p, f"unbalanced LaTeX: {why}")

    # Two-way Related links.
    for a, targets in related.items():
        for b in sorted(targets):
            if b.exists() and a not in related.get(b, set()):
                err(a, f"Related link to {b.name} is not returned ({b.name} does not list {a.name} in Related)")

    # Every concept reachable from the index.
    if notes:
        if not index.exists():
            errors.append("concepts/index.md is missing")
        else:
            linked = {t for _, target in md_links(split_frontmatter(index.read_text(encoding="utf-8"))[1])
                      if (t := link_target(index, target)) is not None}
            for p in notes:
                if p not in linked:
                    err(p, "not linked from concepts/index.md")

    for w in warnings:
        print(f"WARNING {w}")
    for e in errors:
        print(f"ERROR   {e}")
    print(f"{len(notes)} concepts checked: {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
