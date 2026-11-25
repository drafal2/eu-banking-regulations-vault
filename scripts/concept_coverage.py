"""Report which source articles are cited by at least one concept note,
grouped by part, title or chapter. Use it to see progress and to pick the
next batch.

An article counts as cited when any concept note contains a wikilink
(``[[sources/...]]``) or a markdown link to its file.

By default the procedural articles are left out: those whose part or title
name starts with DELEGATED, TRANSITIONAL or FINAL PROVISIONS (for CRR, parts
nine to eleven). ``--all`` includes them.

Usage
-----
python -m scripts.concept_coverage                      # per title
python -m scripts.concept_coverage --level chapter
python -m scripts.concept_coverage --filter "PART THREE/TITLE IV" --uncited
"""

# --- What this script does, in plain words -------------------------------
# 1. Collects every source article that a concept note links to.
# 2. Walks all article files and groups them under their part/title/chapter.
# 3. Prints, per group, how many articles are cited and the percentage.
# 4. With --uncited, lists the articles of the chosen groups nobody cites yet.
# -------------------------------------------------------------------------

from __future__ import annotations

import argparse
import collections
from pathlib import Path

from lib.vault import HEADING_LEVELS, VAULT_ROOT, article_files, concept_files, utf8_stdout
from lib.notes import md_links, read_frontmatter, wikilinks

SKIPPED_NAME_PREFIXES = ("DELEGATED", "TRANSITIONAL", "FINAL PROVISIONS")


def is_procedural(meta: dict) -> bool:
    """True when the article's part or title name marks it as procedural."""
    return any(str(meta.get(k, "")).upper().startswith(SKIPPED_NAME_PREFIXES)
               for k in ("part_name", "title_name"))


def cited_articles(vault: Path) -> set[Path]:
    """Resolved paths of every source file linked from a concept note."""
    cited = set()
    for note in concept_files(vault):
        text = note.read_text(encoding="utf-8")
        for target in wikilinks(text):
            p = vault / target
            cited.add((p if p.suffix else p.with_suffix(".md")).resolve())
        for _, target in md_links(text):
            if "sources/" in target:
                cited.add((note.parent / target).resolve())
    return cited


def main(argv=None) -> int:
    utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vault", type=Path, default=VAULT_ROOT, help="vault root (default: this vault)")
    ap.add_argument("--level", choices=HEADING_LEVELS[:3], default="title", help="grouping depth (default: title)")
    ap.add_argument("--filter", default="", help='only groups starting with this, e.g. "PART THREE/TITLE IV"')
    ap.add_argument("--uncited", action="store_true", help="list the uncited articles of the shown groups")
    ap.add_argument("--all", action="store_true", help="include the procedural articles (delegated acts, transitional and final provisions)")
    args = ap.parse_args(argv)
    vault = args.vault.resolve()
    depth = HEADING_LEVELS[:3].index(args.level) + 1

    cited = cited_articles(vault)
    total_all = cited_all = 0
    for folder, files in article_files(vault).items():
        groups: dict[str, list[tuple[Path, dict]]] = collections.OrderedDict()
        names: dict[str, str] = {}
        for f in files:
            meta = read_frontmatter(f)
            if not args.all and is_procedural(meta):
                continue
            keys = [meta.get(lv) for lv in HEADING_LEVELS[:depth] if meta.get(lv)]
            key = "/".join(keys) or "(no part)"
            if args.filter and not key.startswith(args.filter):
                continue
            groups.setdefault(key, []).append((f, meta))
            deepest = next((lv for lv in reversed(HEADING_LEVELS[:depth]) if meta.get(lv)), None)
            names.setdefault(key, meta.get(f"{deepest}_name", "") if deepest else "")

        if not groups:
            continue
        print(f"# {folder}\n")
        print(f"{'cited':>9}  {'%':>4}  group")
        for key, items in groups.items():
            n = len(items)
            c = sum(1 for f, _ in items if f.resolve() in cited)
            total_all += n
            cited_all += c
            print(f"{c:4d}/{n:<4d} {100 * c / n:4.0f}%  {key} - {names[key]}")
            if args.uncited:
                for f, meta in items:
                    if f.resolve() not in cited:
                        print(f"{'':17}- Art. {meta.get('article', '?')} {meta.get('article_title', '')}")
        print()
    if total_all:
        print(f"Total: {cited_all}/{total_all} articles cited ({100 * cited_all / total_all:.1f}%)")
    else:
        print("No articles matched.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
