"""Check the article files produced by extract_regulation_articles.py.

Run it after every extraction, before the files replace anything in
``sources/``. It reports:

ERRORS (exit code 1)
  * missing frontmatter fields (regulation, article, timestamp)
  * duplicate articles (files named ``...-article-<n>-2.md``)
  * formulas without LaTeX (``<!-- formula ... not transcribed -->``)
  * garbage glyphs from TeX math fonts (e.g. ``¼``, ``Ä``, ``þ``)
  * leftovers of the PDF layout: page headers, amendment markers, soft hyphens
  * definition lines that lost their symbol (lines starting with ``= ``)
  * unbalanced ``$`` or braces in LaTeX

WARNINGS (to look at, may be legitimate)
  * math characters left in plain text (Greek letters, operators)
  * articles without a title or without text
  * gaps in the article numbering (deleted articles are normal)
  * paragraphs starting with a lowercase letter (possibly a wrong split)
  * articles missing structural fields that most articles have

Usage
-----
python .claude/skills/onboard-regulation/scripts/verify_regulation_output.py sources/<regulation-folder>
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

ARTICLE_FILE = re.compile(r"-article-(\d+)([a-z]*)(-\d+)?\.md$")
TEX_GARBAGE = re.compile(r"[¼½ÄÍÎþðÞâ]")
LAYOUT = re.compile(r"\d{5}[A-Z]\d{4} — [A-Z]{2} —|[▼►◄]|\xad")
MATH_LEFT = re.compile(r"[αβγδεθλμρσψΔΣ√≤≥∈×··]")
REQUIRED = ["regulation", "article", "timestamp"]
STRUCTURE = ["part", "title", "chapter"]


def split(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n") or "\n---" not in text[4:]:
        return {}, text
    end = text.index("\n---", 4)
    meta = {}
    for line in text[4:end].splitlines():
        key, sep, value = line.partition(":")
        if sep:
            try:
                meta[key.strip()] = json.loads(value.strip())
            except json.JSONDecodeError:
                meta[key.strip()] = value.strip()
    return meta, text[end + 4:]


def braces_ok(tex: str) -> bool:
    depth = 0
    i = 0
    while i < len(tex):
        c = tex[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth < 0:
                return False
        i += 1
    return depth == 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path, help="folder with the article files")
    ap.add_argument("--examples", type=int, default=5, help="examples shown per check")
    args = ap.parse_args(argv)

    files = sorted(f for f in args.folder.glob("*.md") if ARTICLE_FILE.search(f.name))
    if not files:
        print(f"ERROR: no article files in {args.folder}")
        return 1

    errors: dict[str, list[str]] = collections.defaultdict(list)
    warnings: dict[str, list[str]] = collections.defaultdict(list)
    numbers = []
    structure_count = collections.Counter()
    metas = {}

    for f in files:
        meta, body = split(f)
        metas[f] = meta
        m = ARTICLE_FILE.search(f.name)
        numbers.append(int(m.group(1)))
        if m.group(3):
            errors["duplicate article"].append(f.name)
        for key in REQUIRED:
            if not meta.get(key):
                errors[f"missing frontmatter field '{key}'"].append(f.name)
        for key in STRUCTURE:
            if meta.get(key):
                structure_count[key] += 1
        if not meta.get("article_title"):
            warnings["article without title"].append(f.name)
        if "_No text in source._" in body:
            warnings["article without text"].append(f.name)

        display = re.findall(r"\$\$\n(.*?)\n\$\$", body, flags=re.S)
        for tex in display:
            if not braces_ok(tex):
                errors["unbalanced braces in $$ block"].append(f"{f.name}: {tex[:60]}")
        text = re.sub(r"\$\$\n.*?\n\$\$", "", body, flags=re.S)

        for n, line in enumerate(text.split("\n"), 1):
            where = f"{f.name}:{n}: {line[:90]}"
            if "LaTeX not transcribed" in line:
                errors["formula without LaTeX"].append(where)
            if TEX_GARBAGE.search(line) and not line.startswith("|"):
                errors["TeX font garbage glyph"].append(where)
            if LAYOUT.search(line):
                errors["PDF layout leftover (header, marker, soft hyphen)"].append(where)
            if line.startswith("= "):
                errors["definition without symbol"].append(where)
            if line.startswith("|") or line.startswith("[^"):
                continue
            if line.count("$") % 2:
                errors["odd number of $ on a line"].append(where)
            for tex in re.findall(r"\$([^$]+)\$", line):
                if not braces_ok(tex):
                    errors["unbalanced braces in inline math"].append(where)
            plain = re.sub(r"\$[^$]*\$", "", line)
            if MATH_LEFT.search(plain):
                warnings["math character in plain text"].append(where)
            if re.match(r"^[a-z]", line) and not line.startswith(("http", "where", "and ", "or ")):
                warnings["paragraph starts lowercase (possible wrong split)"].append(where)

    for key in STRUCTURE:
        if 0 < structure_count[key] and structure_count[key] >= len(files) * 0.8:
            for f, meta in metas.items():
                if not meta.get(key):
                    warnings[f"no '{key}' although most articles have one"].append(f.name)

    present = set(numbers)
    gaps = [n for n in range(min(present), max(present) + 1) if n not in present]
    if gaps:
        warnings["gaps in article numbering (deleted articles are normal)"].append(
            ", ".join(map(str, gaps)))

    print(f"{len(files)} article files in {args.folder}, articles {min(present)} to {max(present)}")
    for title, bucket in (("ERRORS", errors), ("WARNINGS", warnings)):
        print(f"\n{title}: {sum(len(v) for v in bucket.values())}")
        for check, items in bucket.items():
            print(f"  {check}: {len(items)}")
            for item in items[:args.examples]:
                print(f"      {item}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
