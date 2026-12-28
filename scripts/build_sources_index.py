"""Build the source indexes of the vault from the article frontmatter.

* ``sources/<regulation>/index.md``: the articles of one regulation, grouped
  by part, title, chapter, section and sub-section, in article order.
* ``sources/index.md``: every onboarded regulation with its CELEX number,
  consolidated version, number of articles and a link to its index.

Both files are generated: do not edit them by hand, rerun this script after
(re)extracting a regulation.

Usage
-----
.venv/Scripts/python -m scripts.build_sources_index            # all regulations
.venv/Scripts/python -m scripts.build_sources_index --only <regulation-folder>

The sources folder defaults to the vault's (``SOURCES_DIR`` in vault_lib/vault.py);
pass a path as the first argument to index another folder.
"""

# --- What this script does, in plain words -------------------------------
# Every article file (e.g. crr-article-92.md) starts with a small "header"
# block between two "---" lines (the frontmatter). That header says which
# part, title, chapter and section the article belongs to.
# This script reads those headers and writes two table-of-contents pages:
#   1. one per regulation, listing its articles under their headings;
#   2. one overall page listing every regulation in the vault.
# -------------------------------------------------------------------------

from __future__ import annotations

import argparse
from pathlib import Path

from vault_lib.sources_index import rebuild_indexes
from vault_lib.vault import SOURCES_DIR


def main(argv: list[str] | None = None) -> int:
    """Rebuild the source indexes and print how many articles each lists.

    Args:
        argv: Command-line arguments. None reads them from ``sys.argv``.

    Returns:
        The exit code, always 0.
    """
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        'sources',
        type=Path,
        nargs='?',
        default=SOURCES_DIR,
        help="the vault's sources folder (default: banking-regulations-graph/sources)",
    )
    ap.add_argument('--only', help="rebuild only this regulation folder's index")
    args = ap.parse_args(argv)

    entries, rebuilt = rebuild_indexes(args.sources, args.only)
    for entry in rebuilt:
        print(f'{entry["folder"]}/index.md: {entry["articles"]} articles')
    print(f'sources/index.md: {len(entries)} regulations')
    return 0  # 0 means "finished without problems"


# This runs main() only when the file is started as a script
# (not when another script imports functions from it).
if __name__ == '__main__':
    raise SystemExit(main())
