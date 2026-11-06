"""Build the source indexes of the vault from the article frontmatter.

* ``sources/<regulation>/index.md``: the articles of one regulation, grouped
  by part, title, chapter, section and sub-section, in article order.
* ``sources/index.md``: every onboarded regulation with its CELEX number,
  consolidated version, number of articles and a link to its index.

Both files are generated: do not edit them by hand, rerun this script after
(re)extracting a regulation.

Usage
-----
python .claude/skills/onboard-regulation/scripts/build_sources_index.py sources            # all regulations
python .claude/skills/onboard-regulation/scripts/build_sources_index.py sources --only capital-requirements-regulation
"""

# --- What this script does, in plain words -------------------------------
# Every article file (e.g. crr-article-92.md) starts with a small "header"
# block between two "---" lines (the frontmatter). That header says which
# part, title, chapter and section the article belongs to.
# This script reads those headers and writes two table-of-contents pages:
#   1. one per regulation, listing its articles under their headings;
#   2. one overall page listing every regulation in the vault.
# -------------------------------------------------------------------------

# "import" lines load ready-made tools that come with Python:
from __future__ import annotations  # lets newer type hints work on older Python

import argparse          # reads the options typed on the command line
import datetime as dt    # gives today's date
import json              # reads/writes values like "text" or ["a", "b"]
import re                # "regular expressions": pattern matching on text
from pathlib import Path  # convenient handling of file and folder paths

# The levels of the regulation's structure, from biggest to smallest.
LEVELS = ["part", "title", "chapter", "section", "sub_section"]

# A text pattern that recognises article file names and pulls out the number.
# For "crr-article-104a.md" it captures 104 (number) and "a" (letter suffix).
# A trailing "-2" would mean a duplicate article (see the verify script).
ARTICLE_FILE = re.compile(r"-article-(\d+)([a-z]*)(?:-(\d+))?\.md$")


def read_frontmatter(path: Path) -> dict:
    """Read the header block of a markdown file into a dictionary
    (a list of "name -> value" pairs, e.g. "article" -> "92")."""
    text = path.read_text(encoding="utf-8")
    # No header block at the top: return an empty result.
    if not text.startswith("---\n"):
        return {}
    # Take the text between the opening "---" and the closing "---".
    block = text[4:text.index("\n---", 4)]
    meta = {}
    for line in block.splitlines():
        # Split each line "key: value" at the first colon.
        key, sep, value = line.partition(":")
        if not sep:  # line has no colon, skip it
            continue
        value = value.strip()
        # Values are stored in JSON style ("text", [list]); try to decode them,
        # and if that fails keep the raw text as it is.
        try:
            meta[key.strip()] = json.loads(value)
        except json.JSONDecodeError:
            meta[key.strip()] = value
    return meta


def article_key(path: Path):
    """Sorting key so that articles come out in legal order:
    92, 92a, 92b, 93 ... instead of alphabetical order (1, 10, 100, 2 ...)."""
    m = ARTICLE_FILE.search(path.name)
    if not m:
        return (10 ** 9, 0, "", 0)  # unknown names go to the very end
    # (number, length of letter suffix, letter suffix, duplicate number)
    return (int(m.group(1)), len(m.group(2)), m.group(2), int(m.group(3) or 0))


def heading(meta: dict, level: str) -> str:
    """Text of a heading, e.g. "TITLE I - General provisions"."""
    value, name = meta.get(level), meta.get(f"{level}_name")
    return f"{value} - {name}" if name else str(value)


def build_regulation_index(folder: Path, today: str) -> dict | None:
    """Write sources/<regulation>/index.md and return a short summary of the
    regulation (used later for the overall sources/index.md table)."""
    # Find all article files in the folder and put them in legal order.
    files = sorted((f for f in folder.glob("*.md") if ARTICLE_FILE.search(f.name)), key=article_key)
    if not files:
        return None  # not a regulation folder (no articles)
    # Read the header of every article once.
    metas = [(f, read_frontmatter(f)) for f in files]
    # General data (name, CELEX, ...) is the same in all articles: take it from the first.
    first = metas[0][1]
    reg, short = first.get("regulation", folder.name), first.get("regulation_short", "")
    # Start building the index page line by line: first its own header block.
    lines = [
        "---",
        f"title: {json.dumps(f'{short} articles index' if short else f'{reg} articles index')}",
        f"description: {json.dumps(f'Articles of {reg} grouped by part, title, chapter and section')}",
        f"regulation: {json.dumps(reg)}",
        f"regulation_short: {json.dumps(short)}",
        f"celex: {json.dumps(first.get('celex', ''))}",
        f"consolidated_version: {json.dumps(first.get('consolidated_version', ''))}",
        f"source_file: {json.dumps(first.get('source_file', ''))}",
        f"articles: {len(files)}",
        f"tags: {json.dumps(['index', short.lower()] if short else ['index'])}",
        f"timestamp: {today}",
        "---",
        "",
        f"# {reg}" + (f" ({short})" if short else ""),
        "",
    ]
    # Remember which part/title/chapter/... we are currently in.
    current = {lv: None for lv in LEVELS}
    for f, meta in metas:
        # Walk the levels from biggest to smallest. When a level changes
        # (e.g. a new chapter starts), write a heading for it.
        for depth, lv in enumerate(LEVELS):
            value = meta.get(lv)
            if value != current[lv]:
                current[lv] = value
                # A new chapter means a new section too, so reset smaller levels.
                for deeper in LEVELS[depth + 1:]:
                    current[deeper] = None
                if value:
                    if lines[-1] != "":
                        lines.append("")
                    # "##" for part, "###" for title, and so on.
                    lines += ["#" * (depth + 2) + " " + heading(meta, lv), ""]
        # Then add the article itself as a link, e.g. "- [Article 1 - Scope](crr-article-1.md)".
        title = meta.get("article_title", "")
        label = f"Article {meta.get('article', '?')}" + (f" - {title}" if title else "")
        lines.append(f"- [{label}]({f.name})")
    # Save the page.
    (folder / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # Return the summary for the overall table.
    return {"folder": folder.name, "regulation": reg, "short": short,
            "celex": first.get("celex", ""), "version": first.get("consolidated_version", ""),
            "source_file": first.get("source_file", ""), "articles": len(files)}


def build_sources_index(sources: Path, entries: list[dict], today: str) -> None:
    """Write sources/index.md: one table row per regulation."""
    lines = [
        "---",
        'title: "Sources index"',
        'description: "Regulations onboarded into the vault, one folder per regulation"',
        'tags: ["index", "sources"]',
        f"timestamp: {today}",
        "---",
        "",
        "# Sources",
        "",
        "| Regulation | Short name | CELEX | Consolidated version | Articles | Source file |",
        "|---|---|---|---|---|---|",
    ]
    # One row per regulation, sorted alphabetically by name.
    for e in sorted(entries, key=lambda e: e["regulation"]):
        lines.append(f"| [{e['regulation']}]({e['folder']}/index.md) | {e['short']} | {e['celex']} "
                     f"| {e['version']} | {e['articles']} | {e['source_file']} |")
    (sources / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    """Starting point: read the command-line options and run everything."""
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sources", type=Path, help="the vault's sources folder")
    ap.add_argument("--only", help="rebuild only this regulation folder's index")
    args = ap.parse_args(argv)
    today = dt.date.today().isoformat()  # e.g. "2026-11-06"

    entries = []
    # Go through every sub-folder of sources/ (one per regulation).
    for folder in sorted(p for p in args.sources.iterdir() if p.is_dir()):
        if args.only and folder.name != args.only:
            # With --only, other regulations are not rebuilt, but they must
            # still appear in sources/index.md: read their existing index header.
            idx = folder / "index.md"
            if idx.exists():
                meta = read_frontmatter(idx)
                entries.append({"folder": folder.name, "regulation": meta.get("regulation", folder.name),
                                "short": meta.get("regulation_short", ""), "celex": meta.get("celex", ""),
                                "version": meta.get("consolidated_version", ""),
                                "source_file": meta.get("source_file", ""),
                                "articles": meta.get("articles", "")})
            continue
        # Rebuild this regulation's own index page.
        entry = build_regulation_index(folder, today)
        if entry:
            entries.append(entry)
            print(f"{folder.name}/index.md: {entry['articles']} articles")
    # Finally write the overall table.
    build_sources_index(args.sources, entries, today)
    print(f"sources/index.md: {len(entries)} regulations")
    return 0  # 0 means "finished without problems"


# This runs main() only when the file is started as a script
# (not when another script imports functions from it).
if __name__ == "__main__":
    raise SystemExit(main())
