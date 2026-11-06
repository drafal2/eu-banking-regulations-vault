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

from __future__ import annotations

import argparse
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

MAX_W = 1100
MAX_H = 1800
LABEL_H = 30


def sort_key(p: Path):
    m = re.match(r"p(\d+)-(formula|symbol|text)-(\d+)", p.stem)
    return (int(m.group(1)), m.group(2), int(m.group(3))) if m else (0, "", 0)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("crops", type=Path)
    ap.add_argument("sheets", type=Path)
    ap.add_argument("--formulas", type=Path, help="formulas file (ids with LaTeX are skipped)")
    ap.add_argument("--all", action="store_true", help="also tile ids that already have LaTeX")
    ap.add_argument("--match", help="only ids matching this regex, e.g. 'text' or 'p23[0-9]-'")
    ap.add_argument("--kind", choices=["display", "inline"], help="only display or md: entries")
    ap.add_argument("--list", action="store_true", help="print the LaTeX of each tiled id")
    ap.add_argument("--max-per-sheet", type=int, default=8)
    args = ap.parse_args(argv)

    done = {}
    if args.formulas and args.formulas.exists():
        import sys
        sys.path.insert(0, str(Path(__file__).parent))
        from extract_regulation_articles import load_formulas
        done = load_formulas(args.formulas)
    def wanted(p: Path) -> bool:
        if not args.all and p.stem in done:
            return False
        if args.match and not re.search(args.match, p.stem):
            return False
        if args.kind:
            val = done.get(p.stem, "")
            if (args.kind == "inline") != val.startswith("md:"):
                return False
        return True

    crops = sorted((p for p in args.crops.glob("*.png") if wanted(p)), key=sort_key)
    args.sheets.mkdir(parents=True, exist_ok=True)
    for old in args.sheets.glob("sheet-*.png"):
        old.unlink()
    try:
        font = ImageFont.truetype("arial.ttf", 22)
    except OSError:
        font = ImageFont.load_default()

    sheets, cur, h = [], [], 0
    for p in crops:
        im = Image.open(p).convert("RGB")
        if im.width > MAX_W:
            im = im.resize((MAX_W, int(im.height * MAX_W / im.width)))
        need = im.height + LABEL_H + 10
        if cur and (h + need > MAX_H or len(cur) >= args.max_per_sheet):
            sheets.append(cur)
            cur, h = [], 0
        cur.append((p.stem, im))
        h += need
    if cur:
        sheets.append(cur)

    for n, items in enumerate(sheets, 1):
        height = sum(im.height + LABEL_H + 10 for _, im in items)
        sheet = Image.new("RGB", (MAX_W, height), "white")
        d = ImageDraw.Draw(sheet)
        y = 0
        for fid, im in items:
            d.rectangle([0, y, MAX_W, y + LABEL_H], fill=(230, 230, 250))
            d.text((6, y + 3), fid, fill=(0, 0, 160), font=font)
            sheet.paste(im, (0, y + LABEL_H))
            y += im.height + LABEL_H + 10
            d.line([0, y - 5, MAX_W, y - 5], fill=(180, 180, 180), width=1)
        sheet.save(args.sheets / f"sheet-{n:03d}.png")
        print(f"sheet-{n:03d}.png: " + ", ".join(fid for fid, _ in items))
        if args.list:
            for fid, _ in items:
                print(f"    {fid} | {done.get(fid, '(no LaTeX)')}")
    print(f"{len(crops)} crops on {len(sheets)} sheets")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
