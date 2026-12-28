"""Tile formula crops into labelled contact sheets for transcription.

The crops are produced by ``extract_regulation_articles.py --crops-dir``.
Each sheet stacks several crops vertically, each one labelled with its
formula id, so that the LaTeX for many formulas can be transcribed from a
single image.

By default only crops without LaTeX in the ``--formulas`` file are tiled
(the ones still to transcribe). For reviewing existing entries, use
``--all`` together with ``--match`` (regex on the id) and/or ``--kind``
(``display``: plain LaTeX values, ``inline``: ``md:`` values). With
``--list`` the current LaTeX of every tiled id is printed next to the sheet
names, so the sheets can be compared with the file.

Usage
-----
.venv/Scripts/python -m scripts.make_formula_sheets CROPS SHEETS --formulas F.txt
.venv/Scripts/python -m scripts.make_formula_sheets CROPS SHEETS --formulas F.txt
    [--all] [--match text] [--kind display] [--list]

Requires Pillow (``.venv/Scripts/python -m pip install --group run``).
"""

# --- What this script does, in plain words -------------------------------
# The extraction script saves every formula of the PDF as a small picture
# ("crop"), named after its id, e.g. p232-formula-1.png.
# Looking at hundreds of tiny pictures one by one is slow, so this script
# glues several of them, one under another, onto one bigger picture
# ("sheet"), with the id written above each formula. Claude then reads a
# sheet and writes the LaTeX for every formula on it.
# -------------------------------------------------------------------------

from __future__ import annotations

import argparse  # reads the options typed on the command line
from pathlib import Path  # handling of file and folder paths

from vault_lib.formula_sheets import make_sheets, select_crops
from vault_lib.formulas_file import load_formulas


def main(argv: list[str] | None = None) -> int:
    """Tile the crops into sheets and print which ids are on each.

    Args:
        argv: Command-line arguments. None reads them from ``sys.argv``.

    Returns:
        The exit code, always 0.
    """
    # Command-line options (see the Usage text at the top).
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        'crops',
        type=Path,
    )  # folder with the formula pictures
    ap.add_argument(
        'sheets',
        type=Path,
    )  # folder where the sheets are written
    ap.add_argument(
        '--formulas',
        type=Path,
        help='formulas file (ids with LaTeX are skipped)',
    )
    ap.add_argument(
        '--all',
        action='store_true',
        help='also tile ids that already have LaTeX',
    )
    ap.add_argument(
        '--match',
        help="only ids matching this regex, e.g. 'text' or 'p23[0-9]-'",
    )
    ap.add_argument(
        '--kind',
        choices=['display', 'inline'],
        help='only display or md: entries',
    )
    ap.add_argument(
        '--list',
        action='store_true',
        help='print the LaTeX of each tiled id',
    )
    ap.add_argument('--max-per-sheet', type=int, default=8)
    args = ap.parse_args(argv)

    # "done" = formulas that already have LaTeX in the formulas file.
    done = {}
    if args.formulas and args.formulas.exists():
        done = load_formulas(args.formulas)

    crops = select_crops(args.crops, done, args.all, args.match, args.kind)
    sheets = make_sheets(crops, args.sheets, args.max_per_sheet)
    for n, ids in enumerate(sheets, 1):
        # Report which ids are on this sheet.
        print(f'sheet-{n:03d}.png: ' + ', '.join(ids))
        # --list: also show the LaTeX currently stored for each id.
        if args.list:
            for fid in ids:
                print(f'    {fid} | {done.get(fid, "(no LaTeX)")}')
    print(f'{len(crops)} crops on {len(sheets)} sheets')
    return 0


# Run main() when the file is started as a script.
if __name__ == '__main__':
    raise SystemExit(main())
