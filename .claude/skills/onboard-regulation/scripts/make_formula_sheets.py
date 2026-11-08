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
python .claude/skills/onboard-regulation/scripts/make_formula_sheets.py CROPS SHEETS --formulas F.txt
python .claude/skills/onboard-regulation/scripts/make_formula_sheets.py CROPS SHEETS --formulas F.txt --all --match text --kind display --list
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

import argparse          # reads the options typed on the command line
import re                # pattern matching on text
import sys               # lets us tell Python where the shared module is
from pathlib import Path  # handling of file and folder paths

# Shared vault helpers live in .claude/lib/vault_lib.py (read its docstring
# before changing them): UTF-8 console output.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "lib"))
from vault_lib import utf8_stdout

# PIL (Pillow) is an image library: open, resize, draw on and save pictures.
from PIL import Image, ImageDraw, ImageFont

MAX_W = 1100   # width of a sheet in pixels; wider crops are shrunk to fit
MAX_H = 1800   # a sheet is not made taller than this (roughly)
LABEL_H = 30   # height of the coloured strip with the formula id


def sort_key(p: Path):
    """Order crops by page, then kind, then number (p5-formula-2 before p12-...)."""
    m = re.match(r"p(\d+)-(formula|symbol|text)-(\d+)", p.stem)
    return (int(m.group(1)), m.group(2), int(m.group(3))) if m else (0, "", 0)


def main(argv=None) -> int:
    utf8_stdout()
    # Command-line options (see the Usage text at the top).
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("crops", type=Path)   # folder with the formula pictures
    ap.add_argument("sheets", type=Path)  # folder where the sheets are written
    ap.add_argument("--formulas", type=Path, help="formulas file (ids with LaTeX are skipped)")
    ap.add_argument("--all", action="store_true", help="also tile ids that already have LaTeX")
    ap.add_argument("--match", help="only ids matching this regex, e.g. 'text' or 'p23[0-9]-'")
    ap.add_argument("--kind", choices=["display", "inline"], help="only display or md: entries")
    ap.add_argument("--list", action="store_true", help="print the LaTeX of each tiled id")
    ap.add_argument("--max-per-sheet", type=int, default=8)
    args = ap.parse_args(argv)

    # "done" = formulas that already have LaTeX in the formulas file.
    # The reading function is borrowed from the extraction script.
    done = {}
    if args.formulas and args.formulas.exists():
        import sys
        sys.path.insert(0, str(Path(__file__).parent))
        from extract_regulation_articles import load_formulas
        done = load_formulas(args.formulas)

    def wanted(p: Path) -> bool:
        """Decide whether a crop should go on a sheet, based on the options."""
        # Normally skip formulas that are already transcribed.
        if not args.all and p.stem in done:
            return False
        # --match: keep only ids that fit the given pattern.
        if args.match and not re.search(args.match, p.stem):
            return False
        # --kind: keep only standalone formulas ("display") or
        # text-with-math lines ("inline", stored with an "md:" prefix).
        if args.kind:
            val = done.get(p.stem, "")
            if (args.kind == "inline") != val.startswith("md:"):
                return False
        return True

    # Pick the wanted crops and put them in order.
    crops = sorted((p for p in args.crops.glob("*.png") if wanted(p)), key=sort_key)
    # Make the sheets folder and delete sheets from a previous run.
    args.sheets.mkdir(parents=True, exist_ok=True)
    for old in args.sheets.glob("sheet-*.png"):
        old.unlink()
    # Font for the id labels (Arial if available, otherwise a basic one).
    try:
        font = ImageFont.truetype("arial.ttf", 22)
    except OSError:
        font = ImageFont.load_default()

    # Step 1: decide which crops go on which sheet.
    # A new sheet starts when the current one would get too tall or too full.
    sheets, cur, h = [], [], 0
    for p in crops:
        im = Image.open(p).convert("RGB")
        if im.width > MAX_W:  # shrink wide pictures, keeping proportions
            im = im.resize((MAX_W, int(im.height * MAX_W / im.width)))
        need = im.height + LABEL_H + 10  # picture + label + small gap
        if cur and (h + need > MAX_H or len(cur) >= args.max_per_sheet):
            sheets.append(cur)
            cur, h = [], 0
        cur.append((p.stem, im))
        h += need
    if cur:
        sheets.append(cur)

    # Step 2: draw each sheet and save it as sheet-001.png, sheet-002.png ...
    for n, items in enumerate(sheets, 1):
        height = sum(im.height + LABEL_H + 10 for _, im in items)
        sheet = Image.new("RGB", (MAX_W, height), "white")  # blank white canvas
        d = ImageDraw.Draw(sheet)
        y = 0  # vertical position where the next item goes
        for fid, im in items:
            # light purple strip with the formula id in blue
            d.rectangle([0, y, MAX_W, y + LABEL_H], fill=(230, 230, 250))
            d.text((6, y + 3), fid, fill=(0, 0, 160), font=font)
            # the formula picture just below the strip
            sheet.paste(im, (0, y + LABEL_H))
            y += im.height + LABEL_H + 10
            # thin grey separator line
            d.line([0, y - 5, MAX_W, y - 5], fill=(180, 180, 180), width=1)
        sheet.save(args.sheets / f"sheet-{n:03d}.png")
        # Report which ids are on this sheet.
        print(f"sheet-{n:03d}.png: " + ", ".join(fid for fid, _ in items))
        # --list: also show the LaTeX currently stored for each id.
        if args.list:
            for fid, _ in items:
                print(f"    {fid} | {done.get(fid, '(no LaTeX)')}")
    print(f"{len(crops)} crops on {len(sheets)} sheets")
    return 0


# Run main() when the file is started as a script.
if __name__ == "__main__":
    raise SystemExit(main())
