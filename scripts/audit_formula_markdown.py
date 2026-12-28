r"""READ-ONLY scan for formulas that are not LaTeX or that will not render.

It scans the article and concept markdown. This script opens every file it checks
for reading only and never writes into the vault. Math is skipped by comparing
match positions with the positions of ``$...$`` and ``$$...$$`` spans; no text
is removed or substituted. The only files it writes are the report and the
pdflatex scratch files in ``--out``, which must lie outside the vault.

It adds to two of the checks in CLAUDE.md and leaves out what they already
report: ``verify_regulation_output.py`` (``$`` count and braces on article text
lines and table rows, ``|`` inside inline math in a table row,
article lines starting with ``= ``, the Greek and operator characters of its
``MATH_LEFT`` on article text lines, formulas without LaTeX, doubled marks and
doubled brackets at inline math) and
``lint_concepts.py`` (``$`` count in concept notes). Run those first.

What it reports (codes are stable, the audit-formulas skill explains them):

RENDER   problems that stop or break rendering in Obsidian
  R1 odd number of ``$`` in an article footnote (the verifier reports it in
     article table rows and text lines)
  R2 space after ``$`` or before closing ``$``  R6 unescaped ``%`` in math
  R3 empty math                              R7 ``$$`` in the middle of a line
  R4 sub/superscript with no base            R8 pdflatex error (needs pdflatex)
  (a ``|`` inside inline math in a table row is reported by the verifier)
LOST     a formula or symbol went missing or was doubled
  L1 definition sign that lost its symbol in a concept note (``; = ``, or a
     line starting ``= ``); the verifier reports it for articles
PLAIN    math left as plain text
  P1 definition line whose symbol is plain text (``D is the ...``)
  P2 symbol = value inside a sentence (``PD = 0``)
  P3 math characters in plain text (Greek, operators, carets, functions)
  P4 ``=`` in plain text (broad, review only)
LATEX    LaTeX that renders but says the wrong thing
  X1 dash between two words written as a minus (``\text{a} - \text{b}``,
     ``csr - \text{x}``)
  X2 space inside a subscript of single letters (``_{t k}``, flattened
     nested subscript)
  X3 function name without backslash, or written as ``\text{max}``
  X4 non-ASCII character inside math
  X5 operator inside ``\text{}``
  X6 line break or ``&`` in inline math
OTHER
  M1 ``_`` or ``*`` pair in plain text that Markdown may read as emphasis
  K1 concept formula not found verbatim in any article

Usage
-----
.venv/Scripts/python -m scripts.audit_formula_markdown --out <scratch-dir>
    [sources/<regulation> ...] [--no-concepts] [--no-latex]

Without folders it scans every regulation in ``sources/``. Exit code 0 always:
the findings are for a person to judge, not a gate.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from vault_lib.markdown_audit import compile_latex, scan_markdown, write_report
from vault_lib.vault import REPO_ROOT, SOURCES_DIR


def main(argv: list[str] | None = None) -> int:
    """Scan the markdown, write the report and print a summary.

    Args:
        argv: The command line arguments, or None for those of the process.

    Returns:
        The exit code, always 0.
    """
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        'folders',
        nargs='*',
        type=Path,
        help='regulation folders in sources/ (default: all)',
    )
    ap.add_argument(
        '--out',
        type=Path,
        required=True,
        help='scratch folder for the report, outside the vault',
    )
    ap.add_argument('--no-concepts', action='store_true', help='skip concepts/')
    ap.add_argument(
        '--no-latex', action='store_true', help='skip the pdflatex compile (R8)'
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
    folders = [f.resolve() for f in args.folders] or sorted(
        p for p in SOURCES_DIR.iterdir() if p.is_dir()
    )
    result = scan_markdown(folders, not args.no_concepts)
    scan = result.scan
    out.mkdir(parents=True, exist_ok=True)
    status = (
        'R8 skipped (--no-latex)' if args.no_latex else compile_latex(scan, out / 'tex')
    )

    head = f'{result.articles} articles, {result.concepts} concepts, {len(scan.snippets)} unique formulas; {status}'
    write_report(scan, out, head)
    print(head)
    for cat in sorted(scan.findings):
        rows = scan.findings[cat]
        print(f'{len(rows):5d}  {cat}')
        for label, n, text in rows[: args.examples]:
            print(f'         {label}:{n}: {text[:120]}')
    print(f'full report: {out / "scan.txt"}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
