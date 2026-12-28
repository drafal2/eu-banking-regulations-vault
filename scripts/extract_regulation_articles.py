"""Extract articles from an EUR-Lex consolidated regulation PDF into markdown.

One markdown file is written per article. Each file starts with YAML
frontmatter describing where the article sits in the regulation (part,
title, chapter, section, sub-section) followed by the article text.

The script relies on the layout of EUR-Lex consolidated texts:

* Article headings are centred italic lines such as ``Article 92a``.
* Part / Title / Chapter / Section / Sub-section headings are centred
  lines, with the heading name on the following bold line(s).
* Footnotes are small-font lines at the bottom of the page starting with a
  superscript number in brackets.
* Amendment markers (``▼M8``, ``►C2``, ``◄``) are printed in the left
  margin or inline. They are removed from the text and the amending act
  codes are recorded in the frontmatter (``amended_by``).
* The page header ``02013R0575 — EN — 01.01.2027 — ...`` is dropped.
* Tables are detected with PyMuPDF and written as markdown tables.
* Formulas (typeset in TeX math fonts or embedded as raster images) cannot
  be extracted as text. Each formula line (band) gets an id such as
  ``p232-formula-1`` and is cropped to PNG in ``--crops-dir``. The LaTeX
  for each id is read from the ``--formulas`` file (transcribed from the
  crops) and written as a ``$$...$$`` block. A value starting with ``md:``
  is a line of words with inline ``$...$`` math and is merged into the
  surrounding paragraph. Ids without LaTeX are left as an HTML comment and
  listed at the end of the run. ``make_formula_sheets.py`` tiles the crops
  into contact sheets for transcription.
* Two more kinds of id are used in the same way. Small embedded images that
  are single symbols inside a line of text get ``p<page>-symbol-<n>``.
  Formulas printed in ordinary text fonts (standalone lines, ``where:``
  definitions, symbols with subscripts in running text) get
  ``p<page>-text-<n>``, with an automatic LaTeX draft built from the spans.
  A draft is used in the article when the formulas file has no entry for the
  id. ``--draft-text-formulas`` appends the drafts to the ``--formulas``
  file so they can be corrected there. Each draft gets a ``# row: <text>``
  comment line with the plain text of its row (a fingerprint). On every run
  the fingerprints are compared with the rows the ids point at now, and a
  warning lists ids that shifted because ids are positional (a new text
  formula on a page renumbers the later ones).
* ``--review PATH`` writes a markdown page that renders every formula of the
  formulas file, grouped by article with a link to its PDF page, for
  validation against the PDF.
* Extraction stops at the first ``ANNEX`` heading.

Usage
-----
.venv/Scripts/python -m scripts.extract_regulation_articles PDF OUTDIR \
    --regulation "Regulation (EU) No 575/2013" --short CRR
    [--formulas FILE] [--crops-dir DIR] [--draft-text-formulas] [--review PATH]
    [--dry-run]

Requires PyMuPDF (``.venv/Scripts/python -m pip install --group run``).
"""

from __future__ import annotations

import argparse
from pathlib import Path

from vault_lib.extraction import extract


def main(argv: list[str] | None = None) -> int:
    """Extract the articles of the PDF and print what still needs attention.

    Args:
        argv: Command-line arguments. None reads them from ``sys.argv``.

    Returns:
        The exit code of ``extract``.
    """
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        'pdf',
        type=Path,
        help='EUR-Lex consolidated PDF',
    )
    ap.add_argument(
        'outdir',
        type=Path,
        help='output folder for article files',
    )
    ap.add_argument(
        '--regulation',
        required=True,
        help='full name, e.g. "Regulation (EU) No 575/2013"',
    )
    ap.add_argument(
        '--short',
        required=True,
        help='short name, e.g. CRR',
    )
    ap.add_argument(
        '--celex',
        help='CELEX number of the consolidated text',
    )
    ap.add_argument(
        '--version-date',
        help='consolidated version date, YYYY-MM-DD',
    )
    ap.add_argument(
        '--first-page',
        type=int,
        default=1,
        help='first PDF page to read, 1-based (default: 1), to skip a cover or contents',
    )
    ap.add_argument(
        '--dry-run',
        action='store_true',
        help='do not write article files (crops, drafts and the review page are still written)',
    )
    ap.add_argument(
        '--formulas',
        type=Path,
        help='file mapping formula ids (e.g. p232-formula-1) to LaTeX',
    )
    ap.add_argument(
        '--crops-dir',
        type=Path,
        help='folder where formula crops (PNG) are saved for transcription',
    )
    ap.add_argument(
        '--draft-text-formulas',
        action='store_true',
        help='append automatic LaTeX drafts of formulas written in ordinary '
        'fonts (ids p<page>-text-<n>) to the --formulas file, each '
        "with a '# row:' fingerprint used to warn about shifted ids",
    )
    ap.add_argument(
        '--review',
        type=Path,
        help='write a markdown page rendering every transcribed formula, '
        'grouped by article, for visual validation',
    )
    args = ap.parse_args(argv)
    return extract(args)


if __name__ == '__main__':
    raise SystemExit(main())
