"""Build ``concept-backlog.md``: the defined terms of the onboarded regulations,
ranked by how many articles mention them, with the concept note that covers
each one (if any).

The backlog is a to-do list of concept candidates, not concepts. Terms become
notes on demand, when a batch needs them or when they rank high.

How it works
------------
* Definitions articles are the ones whose text says "the following definitions
  (shall) apply" (CRR: Art. 4, 5, 5a, 142, 192, 242, ...).
* In them, every line like ``(12) ‘term’ means ...`` (or with “double” quotes)
  is a definition. Extra quoted names on the same line before "means"/"has the
  same meaning", e.g. ``(hereinafter referred to as ‘EE’)``, are aliases.
* Centrality = number of articles (other than the defining one) whose text
  contains the term or an alias, case-insensitive, whole words, plural "s"/"es"
  allowed. A heuristic, good enough for ranking.
* A term is "covered" when a concept note's file name, title or alias matches
  the term or one of its aliases.

The file is generated: do not edit it by hand, rerun the script.

Usage
-----
python .claude/skills/create-concepts/scripts/build_concept_backlog.py
python .claude/skills/create-concepts/scripts/build_concept_backlog.py --top 50   # also print the top 50
"""

# --- What this script does, in plain words -------------------------------
# 1. Finds the articles that list definitions.
# 2. Pulls out every defined term, e.g. 'sensitivity' from Article 325d.
# 3. Counts in how many other articles each term appears.
# 4. Checks whether a concept note for the term already exists.
# 5. Writes one table, most-mentioned terms first, to concept-backlog.md.
# -------------------------------------------------------------------------

from __future__ import annotations

import argparse
import collections
import datetime as dt
import re
import sys
from pathlib import Path

# Shared vault helpers live in .claude/lib/vault_lib.py (read its docstring before changing them).
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "lib"))
from vault_lib import (
    REPO_ROOT, VAULT_ROOT, article_files, body_of, concept_files, kebab,
    read_frontmatter, utf8_stdout)

# The sentence that opens a list of definitions.
DEFINITIONS_INTRO = re.compile(r"following definitions (?:shall )?apply", re.I)
# "(12) ‘term’ ..." or "(a) “term” ..." at the start of a line.
DEFINITION_LINE = re.compile(r"^\(([0-9]+[a-z]*|[a-z]{1,4})\)\s+[‘“]")
# Any quoted name: ‘...’ or “...”.
QUOTED = re.compile(r"[‘“]([^’”]{1,120})[’”]")
# Where the definition text starts; aliases are only taken before this.
MEANS = re.compile(r"\b(?:means?|has the same meaning|have the same meaning)\b")


def parse_definitions(path: Path) -> list[dict]:
    """All definitions in one article: [{term, aliases, point}, ...]."""
    body = body_of(path)
    if not DEFINITIONS_INTRO.search(body):
        return []
    out = []
    for line in body.splitlines():
        if not DEFINITION_LINE.match(line):
            continue
        point = line[1:line.index(")")]
        # Only quoted names before "means" count; quotes after it are part of the definition text.
        m = MEANS.search(line)
        head = line[:m.start()] if m else line
        names = [n.strip() for n in QUOTED.findall(head) if n.strip()]
        if not names:
            continue
        # "gross jump-to-default (gross JTD) amount" is also known as "gross jump-to-default amount".
        for n in list(names):
            plain = re.sub(r"\s*\([^)]*\)", "", n).strip()
            if plain != n and plain not in names:
                names.append(plain)
        out.append({"term": names[0], "aliases": names[1:], "point": point})
    return out


def term_pattern(names: list[str]) -> re.Pattern:
    """Whole-word, case-insensitive match of any of the names, plural allowed."""
    alts = "|".join(re.escape(n.lower()) for n in sorted(names, key=len, reverse=True))
    return re.compile(rf"(?<![a-z0-9])(?:{alts})(?:s|es)?(?![a-z0-9])")


def concept_keys(vault: Path) -> dict[str, str]:
    """Lower-case name -> concept file stem, from file names, titles and aliases."""
    keys = {}
    for f in concept_files(vault):
        meta = read_frontmatter(f)
        names = [f.stem, meta.get("title", "")] + list(meta.get("aliases", []) or [])
        for n in names:
            if isinstance(n, str) and n:
                keys[n.lower()] = f.stem
                keys[kebab(n)] = f.stem
    return keys


def main(argv=None) -> int:
    utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vault", type=Path, default=VAULT_ROOT, help="vault root (default: this vault)")
    ap.add_argument("--out", type=Path, help="output file (default: concept-backlog.md in the repo root)")
    ap.add_argument("--top", type=int, default=0, help="also print the N most-mentioned terms")
    args = ap.parse_args(argv)
    vault, out = args.vault, args.out or REPO_ROOT / "concept-backlog.md"

    # Read every article once, lower-cased, for the mention counts.
    regs = article_files(vault)
    texts = {f: body_of(f).lower() for files in regs.values() for f in files}

    # Collect the definitions, grouped by lower-case term (one term can be defined
    # in several articles, e.g. 'risk class' for market risk and for CVA risk).
    defs = collections.defaultdict(lambda: {"term": "", "aliases": [], "where": []})
    for folder, files in regs.items():
        for f in files:
            meta = read_frontmatter(f)
            for d in parse_definitions(f):
                entry = defs[d["term"].lower()]
                entry["term"] = entry["term"] or d["term"]
                entry["aliases"] += [a for a in d["aliases"] if a not in entry["aliases"]]
                entry["where"].append((meta.get("regulation_short", folder), meta.get("article", "?"),
                                       d["point"], f))

    concepts = concept_keys(vault)
    rows = []
    for key, e in defs.items():
        names = [e["term"]] + e["aliases"]
        pat = term_pattern(names)
        defining = {w[3] for w in e["where"]}
        lowered = [n.lower() for n in names]
        # Cheap substring test first, the slower whole-word pattern only on hits.
        mentions = sum(1 for f, t in texts.items()
                       if f not in defining and any(n in t for n in lowered) and pat.search(t))
        covered = next((concepts[k] for n in names for k in (n.lower(), kebab(n)) if k in concepts), "")
        rows.append({**e, "mentions": mentions, "concept": covered})
    rows.sort(key=lambda r: (-r["mentions"], r["term"].lower()))

    today = dt.date.today().isoformat()
    n_cov = sum(1 for r in rows if r["concept"])
    lines = [
        "---",
        'title: "Concept backlog"',
        'description: "Defined terms of the onboarded regulations, ranked by number of articles that mention them"',
        'tags: ["backlog", "generated"]',
        f"timestamp: {today}",
        "---",
        "",
        "# Concept backlog",
        "",
        "Generated by `.claude/skills/create-concepts/scripts/build_concept_backlog.py`, do not edit by hand.",
        "Mentions counts the articles, other than the defining one, whose text contains the term or an alias.",
        "",
        f"Defined terms: {len(rows)}. Covered by a concept: {n_cov}.",
        "",
        "| # | Term | Aliases | Defined in | Mentions | Concept |",
        "|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(rows, 1):
        where = "; ".join(f"{s} Art. {a}({p})" for s, a, p, _ in r["where"])
        aliases = ", ".join(r["aliases"])
        concept = f"`{r['concept']}`" if r["concept"] else ""
        term = r["term"].replace("|", "\\|")
        lines.append(f"| {i} | {term} | {aliases} | {where} | {r['mentions']} | {concept} |")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")

    multi = [r for r in rows if len(r["where"]) > 1]
    print(f"{out.relative_to(REPO_ROOT) if out.is_relative_to(REPO_ROOT) else out}: {len(rows)} terms, "
          f"{n_cov} covered, {len(multi)} defined in more than one place")
    for r in rows[:args.top]:
        print(f"{r['mentions']:4d}  {r['term']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
