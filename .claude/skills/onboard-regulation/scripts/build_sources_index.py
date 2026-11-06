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

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from pathlib import Path

LEVELS = ["part", "title", "chapter", "section", "sub_section"]
ARTICLE_FILE = re.compile(r"-article-(\d+)([a-z]*)(?:-(\d+))?\.md$")


def read_frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}
    block = text[4:text.index("\n---", 4)]
    meta = {}
    for line in block.splitlines():
        key, sep, value = line.partition(":")
        if not sep:
            continue
        value = value.strip()
        try:
            meta[key.strip()] = json.loads(value)
        except json.JSONDecodeError:
            meta[key.strip()] = value
    return meta


def article_key(path: Path):
    m = ARTICLE_FILE.search(path.name)
    if not m:
        return (10 ** 9, 0, "", 0)
    return (int(m.group(1)), len(m.group(2)), m.group(2), int(m.group(3) or 0))


def heading(meta: dict, level: str) -> str:
    value, name = meta.get(level), meta.get(f"{level}_name")
    return f"{value} - {name}" if name else str(value)


def build_regulation_index(folder: Path, today: str) -> dict | None:
    files = sorted((f for f in folder.glob("*.md") if ARTICLE_FILE.search(f.name)), key=article_key)
    if not files:
        return None
    metas = [(f, read_frontmatter(f)) for f in files]
    first = metas[0][1]
    reg, short = first.get("regulation", folder.name), first.get("regulation_short", "")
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
    current = {lv: None for lv in LEVELS}
    for f, meta in metas:
        for depth, lv in enumerate(LEVELS):
            value = meta.get(lv)
            if value != current[lv]:
                current[lv] = value
                for deeper in LEVELS[depth + 1:]:
                    current[deeper] = None
                if value:
                    if lines[-1] != "":
                        lines.append("")
                    lines += ["#" * (depth + 2) + " " + heading(meta, lv), ""]
        title = meta.get("article_title", "")
        label = f"Article {meta.get('article', '?')}" + (f" - {title}" if title else "")
        lines.append(f"- [{label}]({f.name})")
    (folder / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"folder": folder.name, "regulation": reg, "short": short,
            "celex": first.get("celex", ""), "version": first.get("consolidated_version", ""),
            "source_file": first.get("source_file", ""), "articles": len(files)}


def build_sources_index(sources: Path, entries: list[dict], today: str) -> None:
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
    for e in sorted(entries, key=lambda e: e["regulation"]):
        lines.append(f"| [{e['regulation']}]({e['folder']}/index.md) | {e['short']} | {e['celex']} "
                     f"| {e['version']} | {e['articles']} | {e['source_file']} |")
    (sources / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sources", type=Path, help="the vault's sources folder")
    ap.add_argument("--only", help="rebuild only this regulation folder's index")
    args = ap.parse_args(argv)
    today = dt.date.today().isoformat()

    entries = []
    for folder in sorted(p for p in args.sources.iterdir() if p.is_dir()):
        if args.only and folder.name != args.only:
            # keep it in sources/index.md without rebuilding its own index
            idx = folder / "index.md"
            if idx.exists():
                meta = read_frontmatter(idx)
                entries.append({"folder": folder.name, "regulation": meta.get("regulation", folder.name),
                                "short": meta.get("regulation_short", ""), "celex": meta.get("celex", ""),
                                "version": meta.get("consolidated_version", ""),
                                "source_file": meta.get("source_file", ""),
                                "articles": meta.get("articles", "")})
            continue
        entry = build_regulation_index(folder, today)
        if entry:
            entries.append(entry)
            print(f"{folder.name}/index.md: {entry['articles']} articles")
    build_sources_index(args.sources, entries, today)
    print(f"sources/index.md: {len(entries)} regulations")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
