"""Contact sheets of formula crops: tiling and labels.

Selects the crops to transcribe or review, stacks several of them vertically
on a sheet, each under a label with its formula id, and saves the sheets as
PNG files. Needs Pillow. The rules for everything in ``lib/`` are in the
docstring of ``lib/__init__.py``.
"""

from __future__ import annotations

import re
from pathlib import Path

# PIL (Pillow) is an image library: open, resize, draw on and save pictures.
from PIL import Image, ImageDraw, ImageFont

from lib.formulas_file import fid_key

MAX_W = 1100  # width of a sheet in pixels; wider crops are shrunk to fit
MAX_H = 1800  # a sheet is not made taller than this (roughly)
LABEL_H = 30  # height of the coloured strip with the formula id


def select_crops(
    crops_dir: Path,
    done: dict[str, str],
    include_done: bool = False,
    match: str | None = None,
    kind: str | None = None,
) -> list[Path]:
    """The crops that should go on sheets, in id order.

    Args:
        crops_dir: Folder with the crops, one PNG file per formula id.
        done: Formula id -> LaTeX, for the ids that already have it. Their crops are
            normally skipped.
        include_done: Keep the crops of the ids in ``done`` too.
        match: Keep only the ids that fit this regex.
        kind: Keep only standalone formulas (``display``) or text-with-math lines
            (``inline``, stored with an ``md:`` prefix).

    Returns:
        The PNG files.
    """

    def wanted(p: Path) -> bool:
        """Decide whether a crop should go on a sheet, based on the options.

        Args:
            p: The crop.

        Returns:
            True when the crop is wanted.
        """
        # Normally skip formulas that are already transcribed.
        if not include_done and p.stem in done:
            return False
        # match: keep only ids that fit the given pattern.
        if match and not re.search(match, p.stem):
            return False
        # kind: keep only standalone formulas ("display") or
        # text-with-math lines ("inline", stored with an "md:" prefix).
        if kind:
            val = done.get(p.stem, '')
            if (kind == 'inline') != val.startswith('md:'):
                return False
        return True

    return sorted(
        (p for p in crops_dir.glob('*.png') if wanted(p)), key=lambda p: fid_key(p.stem)
    )


def make_sheets(
    crops: list[Path],
    sheets_dir: Path,
    max_per_sheet: int = 8,
) -> list[list[str]]:
    """Tile the crops into ``sheet-001.png``, ``sheet-002.png`` and so on.

    Args:
        crops: The crops, in the order they are tiled.
        sheets_dir: Folder for the sheets, created when missing. The sheets of a
            previous run are deleted from it.
        max_per_sheet: The most crops on one sheet.

    Returns:
        The formula ids on each sheet.
    """
    # Make the sheets folder and delete sheets from a previous run.
    sheets_dir.mkdir(parents=True, exist_ok=True)
    for old in sheets_dir.glob('sheet-*.png'):
        old.unlink()
    # Font for the id labels (Arial if available, otherwise a basic one).
    try:
        font = ImageFont.truetype('arial.ttf', 22)
    except OSError:
        font = ImageFont.load_default()

    # Step 1: decide which crops go on which sheet.
    # A new sheet starts when the current one would get too tall or too full.
    sheets, cur, h = [], [], 0
    for p in crops:
        im = Image.open(p).convert('RGB')
        if im.width > MAX_W:  # shrink wide pictures, keeping proportions
            im = im.resize((MAX_W, int(im.height * MAX_W / im.width)))
        need = im.height + LABEL_H + 10  # picture + label + small gap
        if cur and (h + need > MAX_H or len(cur) >= max_per_sheet):
            sheets.append(cur)
            cur, h = [], 0
        cur.append((p.stem, im))
        h += need
    if cur:
        sheets.append(cur)

    # Step 2: draw each sheet and save it as sheet-001.png, sheet-002.png ...
    for n, items in enumerate(sheets, 1):
        height = sum(im.height + LABEL_H + 10 for _, im in items)
        sheet = Image.new('RGB', (MAX_W, height), 'white')  # blank white canvas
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
        sheet.save(sheets_dir / f'sheet-{n:03d}.png')
    return [[fid for fid, _ in items] for items in sheets]
