r"""Check the article files produced by extract_regulation_articles.py.

Run it after every extraction, before the files replace anything in
``sources/``. It reports:

ERRORS (exit code 1)
  * missing frontmatter fields (regulation, article)
  * duplicate articles (files named ``...-article-<n>-2.md``)
  * formulas without LaTeX (``<!-- formula ... not transcribed -->``)
  * garbage glyphs from TeX math fonts (e.g. ``¼``, ``Ä``, ``þ``)
  * leftovers of the PDF layout: page headers, amendment markers, soft hyphens
  * an empty bold pair ``****``, left when an amendment marker set in bold is
    removed from a table cell
  * definition lines that lost their symbol (lines starting with ``= ``)
  * a definition sign that lost its symbol inside a line (``; = ``, ``: = ``,
    ``, = `` in plain text) and empty brackets ``()`` outside math
  * unbalanced ``$`` or braces in LaTeX
  * the same ``$$`` block twice in a row, with only blank lines between (one
    formula cropped twice)
  * a ``,`` ``;`` ``.`` ``:`` or ``=`` doubled at inline math (``$,,``, ``$ = =``)
  * brackets doubled around inline math (``($\left(...\right)$)``)
  * body lines starting with ``#`` other than the ``# Article`` title (also
    inside ``$$`` blocks), e.g. a formulas-file comment that leaked in

WARNINGS (to look at, may be legitimate)
  * math characters left in plain text (Greek letters, operators)
  * articles without a title or without text
  * gaps in the article numbering (deleted articles are normal)
  * paragraphs starting with a lowercase letter (possibly a wrong split)
  * articles missing structural fields that most articles have
  * a paragraph number ("6.") missing at the start of every line of an article
    but found inside a line (two paragraphs merged across a page break)

Usage
-----
.venv/Scripts/python -m scripts.verify_regulation_output \
    banking-regulations-graph/sources/<regulation-folder>
"""

# --- What this script does, in plain words -------------------------------
# It is a quality check. It opens every article file of one regulation and
# looks for typical signs that the PDF-to-markdown conversion went wrong.
# It changes nothing; it only prints a report.
#   ERRORS   = almost certainly wrong, must be fixed.
#   WARNINGS = suspicious, worth a look, but may be fine.
# -------------------------------------------------------------------------

from __future__ import annotations

import argparse
from pathlib import Path

from vault_lib.article_checks import check_articles


def main(argv: list[str] | None = None) -> int:
    """Check the article files of a regulation and print the report.

    Args:
        argv: Command-line arguments. None reads them from ``sys.argv``.

    Returns:
        The exit code: 1 when there are errors or no article files, else 0.
    """
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        'folder',
        type=Path,
        help='folder with the article files',
    )
    ap.add_argument(
        '--examples',
        type=int,
        default=5,
        help='examples shown per check',
    )
    args = ap.parse_args(argv)

    report = check_articles(args.folder)
    if not report.files:
        print(f'ERROR: no article files in {args.folder}')
        return 1

    # ---- Print the report ----
    print(
        f'{len(report.files)} article files in {args.folder}, articles {report.first} to {report.last}'
    )
    for title, bucket in (('ERRORS', report.errors), ('WARNINGS', report.warnings)):
        print(f'\n{title}: {sum(len(v) for v in bucket.values())}')
        for check, items in bucket.items():
            print(f'  {check}: {len(items)}')
            for item in items[: args.examples]:  # show only the first few examples
                print(f'      {item}')
    # Exit code 1 signals "errors found", 0 means "all good".
    return 1 if report.errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
