"""Check the concept notes against the vault rules.

Exit code 1 when there is at least one error.

Errors
------
* frontmatter missing or without ``title``, ``description``, ``tags`` or ``timestamp``;
* a markdown link to a ``.md`` file that does not exist;
* a wikilink (e.g. a ``resource: "[[sources/...]]"`` entry) to a file that does not
  exist;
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
.venv/Scripts/python -m scripts.lint_concepts
.venv/Scripts/python -m scripts.lint_concepts --concepts <folder>  # e.g. a test folder
"""

# --- What this script does, in plain words -------------------------------
# It reads every note in concepts/ and lists everything that breaks the
# vault rules: broken links, missing sections, one-way "Related" links,
# notes missing from the index, em dashes and unbalanced formulas.
# -------------------------------------------------------------------------

from __future__ import annotations

import argparse
from pathlib import Path

from vault_lib.concept_lint import lint_concepts
from vault_lib.vault import VAULT_ROOT


def main(argv: list[str] | None = None) -> int:
    """Check the concept notes and print the errors and warnings.

    Args:
        argv: Command-line arguments. None reads them from ``sys.argv``.

    Returns:
        The exit code: 1 when there is at least one error, else 0.
    """
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        '--vault',
        type=Path,
        default=VAULT_ROOT,
        help='vault root, for wikilinks (default: this vault)',
    )
    ap.add_argument(
        '--concepts',
        type=Path,
        help='concepts folder (default: <vault>/concepts)',
    )
    args = ap.parse_args(argv)
    vault = args.vault.resolve()
    folder = (args.concepts or vault / 'concepts').resolve()

    report = lint_concepts(vault, folder)
    for w in report.warnings:
        print(f'WARNING {w}')
    for e in report.errors:
        print(f'ERROR   {e}')
    print(
        f'{report.checked} concepts checked: {len(report.errors)} errors, {len(report.warnings)} warnings'
    )
    return 1 if report.errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
