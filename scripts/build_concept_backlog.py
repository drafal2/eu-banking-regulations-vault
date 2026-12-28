"""Build ``concept-backlog.md``: the defined terms of the onboarded regulations.

The terms are ranked by how many articles mention them, with the concept note that
covers each one (if any).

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
.venv/Scripts/python -m scripts.build_concept_backlog
.venv/Scripts/python -m scripts.build_concept_backlog --top 50   # also print the top 50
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
from pathlib import Path

from vault_lib.concept_backlog import backlog_page, backlog_rows
from vault_lib.vault import REPO_ROOT, VAULT_ROOT


def main(argv: list[str] | None = None) -> int:
    """Write the concept backlog and print its numbers.

    Args:
        argv: Command-line arguments. None reads them from ``sys.argv``.

    Returns:
        The exit code, always 0.
    """
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        '--vault',
        type=Path,
        default=VAULT_ROOT,
        help='vault root (default: this vault)',
    )
    ap.add_argument(
        '--out',
        type=Path,
        help='output file (default: concept-backlog.md in the repo root)',
    )
    ap.add_argument(
        '--top', type=int, default=0, help='also print the N most-mentioned terms'
    )
    args = ap.parse_args(argv)
    vault, out = args.vault, args.out or REPO_ROOT / 'concept-backlog.md'

    rows = backlog_rows(vault)
    out.write_text(backlog_page(rows), encoding='utf-8')

    n_cov = sum(1 for r in rows if r['concept'])
    multi = [r for r in rows if len(r['where']) > 1]
    print(
        f'{out.relative_to(REPO_ROOT) if out.is_relative_to(REPO_ROOT) else out}: {len(rows)} terms, '
        f'{n_cov} covered, {len(multi)} defined in more than one place'
    )
    for r in rows[: args.top]:
        print(f'{r["mentions"]:4d}  {r["term"]}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
