"""READ-ONLY audit of how extract_regulation_articles.py detects formulas in a PDF.

It runs the extractor in memory (like ``--dry-run``, but without writing
article files, crops, drafts or the review page) and records what the
extractor decided for every row, image and formula region. It never writes
into the vault, the formulas file or ``formula-reviews/``: the only files it
writes are the report (and, on request, crops and page strips) in ``--out``,
which must lie outside the repository.

It finds defects that ``verify_regulation_output.py`` cannot see, because
they leave no trace in the article text:

  D1 rows with sub/superscripts that stayed plain text, with the reason the
     text-formula classifier did not turn them into LaTeX
  D2 embedded images skipped because their centre lies inside a formula
     region although most of the image lies outside it (no id, no crop,
     no LaTeX)
  D3 formula regions that overlap (one formula cropped twice, two ids)
  D4 tables with small (sub/superscript) spans, math fonts or math signs
     (``to_markdown()`` keeps only the characters of a cell)
  D5 text-formula ids (``p*-text-*``) whose value is still the automatic
     draft, i.e. never reviewed against the crop

Stale ids and ids without LaTeX are left out: the extractor prints both in
its own summary, and ``verify_regulation_output.py`` fails on the second.

Usage
-----
.venv/Scripts/python -m scripts.audit_formula_detection PDF --formulas FORMULAS
    --out <scratch-dir> [--crops] [--show 592:520-600 ...]

  --crops   also save the extractor's crop of every id to <out>/crops/<id>.png
  --show    save a strip of a page (page:y0-y1 in PDF points) with every
            formula region outlined in red, to <out>/show/; use it to look at
            a D2/D3 finding or any position in the PDF

Requires PyMuPDF. Exit code 0 always: the findings are for a person to judge.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from vault_lib.detection_audit import (
    audit_detection,
    show_strips,
    write_detection_report,
)
from vault_lib.vault import REPO_ROOT


def main(argv: list[str] | None = None) -> int:
    """Audit the formula detection, write the report and print a summary.

    Args:
        argv: Command-line arguments. None reads them from ``sys.argv``.

    Returns:
        The exit code, always 0.
    """
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument('pdf', type=Path)
    ap.add_argument(
        '--formulas', type=Path, required=True, help='formulas/<pdf-stem>.formulas.txt'
    )
    ap.add_argument(
        '--out', type=Path, required=True, help='scratch folder, outside the repository'
    )
    ap.add_argument('--first-page', type=int, default=1)
    ap.add_argument(
        '--crops', action='store_true', help="save the extractor's crop of every id"
    )
    ap.add_argument(
        '--show',
        nargs='*',
        default=[],
        metavar='PAGE:Y0-Y1',
        help='save page strips with formula regions outlined',
    )
    ap.add_argument(
        '--examples',
        type=int,
        default=5,
        help='examples per code printed to the console',
    )
    args = ap.parse_args(argv)

    out = args.out.resolve()
    if out == REPO_ROOT or REPO_ROOT in out.parents:
        ap.error('--out must be outside the repository (use the scratchpad)')
    out.mkdir(parents=True, exist_ok=True)

    if args.show:
        specs = []
        for spec in args.show:
            m = re.fullmatch(r'(\d+):(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)', spec)
            if not m:
                ap.error(f'--show {spec}: expected PAGE:Y0-Y1')
            specs.append((int(m.group(1)), float(m.group(2)), float(m.group(3))))
        for line in show_strips(args.pdf, specs, out):
            print(line)
        return 0

    audit = audit_detection(
        args.pdf,
        args.formulas,
        args.first_page,
        out / 'crops' if args.crops else None,
    )
    write_detection_report(audit, out)
    F = audit.findings
    print(audit.head)
    for cat in sorted(F):
        print(f'{len(F[cat]):5d}  {cat}')
        for x in F[cat][: args.examples]:
            print(f'         {x[:150]}')
    if args.crops:
        print(f'crops: {out / "crops"}')
    print(f'full report: {out / "detection.txt"}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
