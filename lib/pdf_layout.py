"""Where text and formulas sit on a PDF page.

Reads the lines and spans of a page, tells math fonts from ordinary text,
splits a row into normal, subscript and superscript parts, finds the formula
regions and gives every formula and symbol region its id. Needs PyMuPDF. The
rules for everything in ``lib/`` are in the docstring of ``lib/__init__.py``.
"""

from __future__ import annotations

import re

import fitz  # PyMuPDF

__all__ = [
    'MARGIN_X',
    'span_text',
    'chars_text',
    'is_formula_font',
    'span_roles',
    'formula_regions',
    'page_lines',
    'number_regions',
]

MARGIN_X = 100  # text left of this x is the amendment-marker margin


def span_text(spans: list[dict]) -> str:
    """Join spans, turning bracketed superscript numbers into [^n] refs.

    Args:
        spans: The spans of one line, left to right.

    Returns:
        The text of the line. Any other superscript is written as "^" and its text.
    """
    out = ''
    prev_x1 = None
    for s in spans:
        t = s['text']
        if prev_x1 is not None and s['bbox'][0] - prev_x1 > 1.0:
            if out and not out.endswith(' ') and not t.startswith(' '):
                out += ' '
        if s['flags'] & 1 and t.strip():  # superscript
            t = '\x00' + t.strip() + '\x00'
        out += t
        prev_x1 = s['bbox'][2]
    out = re.sub(r'\(\s*\x00(\d+)\x00\s*\)', r'[^\1]', out)
    out = re.sub(r'\x00([^\x00]*)\x00', r'^\1', out)
    return out


LETTER_SPACED_RE = re.compile(r'^\s*(\S ){2,}\S\s*$')


def chars_text(span: dict) -> str:
    """Text of a rawdict span, collapsing letter-spaced headings.

    ``S e c t i o n  2`` is printed as letters separated by spaces; real word
    breaks are recognisable as wider gaps between characters.

    Args:
        span: The rawdict span, with its ``chars``.

    Returns:
        The text of the span.
    """
    chars = span['chars']
    text = ''.join(c['c'] for c in chars)
    if not LETTER_SPACED_RE.match(text):
        return text
    gaps = []
    for a, b in zip(chars, chars[1:], strict=False):
        if a['c'] == ' ':
            gaps.append(b['bbox'][0] - a['bbox'][0])
    if not gaps:
        return text
    base = sorted(gaps)[len(gaps) // 2]
    out = ''
    for a, b in zip(chars, chars[1:] + [None], strict=True):
        if a['c'] != ' ':
            out += a['c']
        elif b is not None and b['bbox'][0] - a['bbox'][0] > base * 1.6:
            out += ' '
    return out


def is_formula_font(font: str) -> bool:
    """Whether text in this font is math that cannot be read as normal text.

    Args:
        font: Name of the font.

    Returns:
        True for the math fonts of the EUR-Lex PDFs.
    """
    return font.startswith(('TeX_', 'EUAlbertina'))


def span_roles(spans: list[dict]) -> list[tuple[str, str]]:
    """Split a row into (role, text) parts: norm, sub or sup.

    A script span clearly smaller than the script span before it is a nested
    level, with role sub2 or sup2: S with subscript t and sub-subscript k
    (three font sizes) becomes S_{t_{k}}, not S_{t k}. Callers that only ask
    whether a part is "norm" are not affected.

    Args:
        spans: The spans of the row, in any order.

    Returns:
        The parts, left to right. Empty when the row has no text.
    """
    spans = [s for s in spans if s['text'].strip()]
    if not spans:
        return []
    main = max(s['size'] for s in spans)
    base = sorted(s['bbox'][3] for s in spans if s['size'] >= main * 0.8)
    base_y1 = base[len(base) // 2]
    parts: list[tuple[str, str]] = []
    last_script = 0.0  # size of the previous script span
    for s in sorted(spans, key=lambda s: s['bbox'][0]):
        role = 'norm'
        if s['size'] < main * 0.8:
            role = 'sup' if s['bbox'][3] < base_y1 - 2 else 'sub'
        prev = parts[-1][0] if parts else ''
        if role != 'norm' and prev.rstrip('2') == role:
            if prev == role and s['size'] < last_script * 0.8:
                parts.append((role + '2', s['text']))  # nested level
            else:
                parts[-1] = (prev, parts[-1][1] + s['text'])
        else:
            parts.append((role, s['text']))
        if role != 'norm':
            last_script = s['size']
    return parts


def formula_regions(lines: list) -> list[fitz.Rect]:
    """Group the lines typeset with math fonts into formula regions.

    In plain words: find the lines printed in math fonts, then draw a box
    around each formula (including any normal-font lines that overlap it
    vertically), so the box can later be saved as a picture. Regions that mostly
    overlap (one formula split into two bands) are merged.

    Args:
        lines: The lines of the page, as ``page_lines`` returns them.

    Returns:
        One rectangle per formula.
    """
    # lines that contain at least some math-font text
    seeds = [
        box
        for box, spans in lines
        if any(is_formula_font(s['font']) and s['text'].strip() for s in spans)
    ]
    if not seeds:
        return []
    bands = []  # vertical bands [y0, y1]
    for box in sorted(seeds, key=lambda b: b.y0):
        if bands and box.y0 <= bands[-1][1] + 2:
            bands[-1][1] = max(bands[-1][1], box.y1)
        else:
            bands.append([box.y0, box.y1])
    regions = []
    for y0, y1 in bands:
        changed = True
        while changed:  # absorb lines overlapping the band
            changed = False
            for box, _ in lines:
                if box.y0 < y1 - 1 and box.y1 > y0 + 1 and (box.y0 < y0 or box.y1 > y1):
                    if box.x0 >= MARGIN_X:
                        y0, y1 = min(y0, box.y0), max(y1, box.y1)
                        changed = True
        band = [
            (b, sp)
            for b, sp in lines
            if b.y0 >= y0 - 0.5 and b.y1 <= y1 + 0.5 and b.x0 >= MARGIN_X
        ]
        xs = [b for b, _ in band]
        x0 = min(b.x0 for b in xs)
        x1 = max(b.x1 for b in xs)
        regions.append(fitz.Rect(x0 - 4, y0 - 3, x1 + 4, y1 + 3))
    # A fraction can give two bands (numerator and denominator more than 2 pt
    # apart) that absorb the same lines and grow into one rectangle: merge
    # regions that mostly overlap, so one formula gets one id. Neighbouring
    # formulas only touch through their padding and stay apart.
    merged = True
    while merged:
        merged = False
        for i, a in enumerate(regions):
            for j in range(i + 1, len(regions)):
                b = regions[j]
                inter = a & b
                if not inter.is_empty and inter.get_area() > 0.5 * min(
                    a.get_area(), b.get_area()
                ):
                    regions[i] = a | b
                    del regions[j]
                    merged = True
                    break
            if merged:
                break
    return regions


def page_lines(page: fitz.Page) -> list[tuple[fitz.Rect, list[dict]]]:
    """All text lines of a page, each as (box on the page, text pieces).

    A line without text is left out, and so is a piece with no characters.
    The text of a piece is read with ``chars_text``.

    Args:
        page: The page.

    Returns:
        One ``(rectangle, spans)`` pair per line.
    """
    lines = []
    for block in page.get_text('rawdict')['blocks']:
        for line in block.get('lines', []):
            spans = []
            for s in line['spans']:
                s = dict(s)
                s['text'] = chars_text(s)
                if s['text']:
                    spans.append(s)
            if not any(s['text'].strip() for s in spans):
                continue
            lines.append((fitz.Rect(line['bbox']), spans))
    return lines


def number_regions(
    page: fitz.Page,
    pno: int,
    lines: list,
) -> tuple[list[tuple[str, fitz.Rect]], list]:
    """The formula and symbol regions of a page with their ids, and the images it drops.

    Args:
        page: The page.
        pno: Page number, used in the ids.
        lines: ``page_lines(page)``.

    Returns:
        ``(ids, dropped)``. ``ids`` is a list of ``(id, rectangle)``: first the
        formula regions (``p<page>-formula-<n>``: math-font areas plus embedded
        pictures), top to bottom, then the symbol regions (``p<page>-symbol-<n>``:
        tiny images inside a line of text). ``dropped`` lists ``(image box, share
        of the image inside the region, region)`` for every image skipped because
        its centre lies inside a region although most of the image lies outside it.
    """
    fregions = formula_regions(lines)
    dropped = []
    # embedded raster images (in EUR-Lex texts these are mostly formulas); an
    # image already covered by a region is skipped only when its centre lies
    # inside that region (the padded regions touch images on the next line)
    for info in page.get_image_info():
        box = fitz.Rect(info['bbox']) & page.rect
        centre = fitz.Point((box.x0 + box.x1) / 2, (box.y0 + box.y1) / 2)
        if box.width > 15 and box.height > 6 and box.x0 >= MARGIN_X - 10:
            hit = [f for f in fregions if f.contains(centre)]
            if not hit:
                fregions.append(box + (-2, -2, 2, 2))
            else:
                inside = max((box & f).get_area() for f in hit) / box.get_area()
                if inside < 0.5:
                    dropped.append((box, inside, hit[0]))
    fregions.sort(key=lambda r: r.y0)
    # very small embedded images are single symbols inside a line of text;
    # they get their own ids so that the formula numbering above is kept
    sregions = []
    for info in page.get_image_info():
        box = fitz.Rect(info['bbox']) & page.rect
        if (
            not (box.width > 15 and box.height > 6)
            and box.width > 3
            and box.height > 3
            and box.x0 >= MARGIN_X - 10
            and not any(box.intersects(f) for f in fregions)
        ):
            sregions.append(box + (-1, -1, 1, 1))
    sregions.sort(key=lambda r: r.y0)
    ids = [(f'p{pno}-formula-{k}', fr) for k, fr in enumerate(fregions, 1)] + [
        (f'p{pno}-symbol-{k}', sr) for k, sr in enumerate(sregions, 1)
    ]
    return ids, dropped
