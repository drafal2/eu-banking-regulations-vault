"""Report which source articles are cited by at least one concept note.

The articles are grouped by part, title or chapter. Use it to see progress and to
pick the next batch.

An article counts as cited when any concept note contains a wikilink
(``[[sources/...]]``) or a markdown link to its file.

By default the procedural articles are left out: those whose part or title
name starts with DELEGATED, TRANSITIONAL or FINAL PROVISIONS (for CRR, parts
nine to eleven). ``--all`` includes them.

Usage
-----
.venv/Scripts/python -m scripts.concept_coverage                      # per title
.venv/Scripts/python -m scripts.concept_coverage --level chapter
.venv/Scripts/python -m scripts.concept_coverage --uncited
    --filter "PART THREE/TITLE IV"
"""

# --- What this script does, in plain words -------------------------------
# 1. Collects every source article that a concept note links to.
# 2. Walks all article files and groups them under their part/title/chapter.
# 3. Prints, per group, how many articles are cited and the percentage.
# 4. With --uncited, lists the articles of the chosen groups nobody cites yet.
# -------------------------------------------------------------------------

from __future__ import annotations

import argparse
from pathlib import Path

from vault_lib.concept_coverage import coverage
from vault_lib.vault import HEADING_LEVELS, VAULT_ROOT


def main(argv: list[str] | None = None) -> int:
    """Print the citation coverage of the source articles.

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
        '--level',
        choices=HEADING_LEVELS[:3],
        default='title',
        help='grouping depth (default: title)',
    )
    ap.add_argument(
        '--filter',
        default='',
        help='only groups starting with this, e.g. "PART THREE/TITLE IV"',
    )
    ap.add_argument(
        '--uncited',
        action='store_true',
        help='list the uncited articles of the shown groups',
    )
    ap.add_argument(
        '--all',
        action='store_true',
        help='include the procedural articles (delegated acts, transitional and final provisions)',
    )
    args = ap.parse_args(argv)
    vault = args.vault.resolve()

    total_all = cited_all = 0
    for folder, groups in coverage(vault, args.level, args.filter, args.all):
        print(f'# {folder}\n')
        print(f'{"cited":>9}  {"%":>4}  group')
        for g in groups:
            total_all += g.total
            cited_all += g.cited
            print(
                f'{g.cited:4d}/{g.total:<4d} {100 * g.cited / g.total:4.0f}%  {g.key} - {g.name}'
            )
            if args.uncited:
                for meta in g.uncited:
                    print(
                        f'{"":17}- Art. {meta.get("article", "?")} {meta.get("article_title", "")}'
                    )
        print()
    if total_all:
        print(
            f'Total: {cited_all}/{total_all} articles cited ({100 * cited_all / total_all:.1f}%)'
        )
    else:
        print('No articles matched.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
