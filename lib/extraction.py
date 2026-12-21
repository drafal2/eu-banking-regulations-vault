"""The extraction of a EUR-Lex consolidated PDF into article files.

Rows of a page, tables, footnotes, headings, the parse of the whole PDF into
articles, the rendering of an article, the formula review page and the run
that ``scripts/extract_regulation_articles.py`` drives. Needs PyMuPDF. The
rules for everything in ``lib/`` are in the docstring of ``lib/__init__.py``.
"""

# --- What this script does, in plain words -------------------------------
# A PDF does not "know" about articles or paragraphs. Inside, it is only a
# list of small pieces of text ("spans"), each with a position on the page,
# a font and a size. This script rebuilds the structure from those clues:
#
#   1. Read every page and group the text pieces into visual lines ("rows").
#   2. Throw away things that are not content: page headers, amendment
#      arrows in the margin, footnotes (kept separately).
#   3. Spot formulas. Formulas cannot be read as text, so each one gets an
#      id (e.g. p232-formula-1), is saved as a picture, and its LaTeX is
#      taken from the formulas file instead.
#   4. Walk through all rows in order: a centred heading such as "TITLE I"
#      or "Article 92" starts a new title / article; other rows are joined
#      into paragraphs of the current article.
#   5. Write one markdown file per article with a header block (frontmatter)
#      saying where the article sits in the regulation.
#
# Positions are measured in "points" from the top-left corner of the page
# (x = distance from the left edge, y = distance from the top).
# -------------------------------------------------------------------------

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import fitz  # PyMuPDF
from pymupdf.table import Table, extract_cells

from lib.formulas_file import fid_key, load_formulas, report_drift
from lib.notes import kebab
from lib.pdf_layout import MARGIN_X, number_regions, page_lines, span_text
from lib.texify import cell_with_scripts, inline_fragment, math_in_prose, text_formula
from lib.vault import HEADING_LEVELS, article_stem

# --------------------------------------------------------------------------
# Patterns
# --------------------------------------------------------------------------
# "Regular expressions" (the re.compile(...) lines) are text patterns used to
# recognise things, e.g. "a line that says CHAPTER followed by a number".

# the page header line, e.g. "02013R0575 — EN — 01.01.2027 — ..."
HEADER_RE = re.compile(r'^\d{5}[A-Z]\d{4}\s+—\s+[A-Z]{2}\s+—')
# amendment markers: "▼M8" = text below was changed by amending act M8,
# "◄" = end of the changed text
MARKER_RE = re.compile(r'[▼►]\s*([A-Z]\d*)')
# a marker that is a bold span of its own in a table cell ("**►M17** "), removed with
# its asterisks
BOLD_MARKER_RE = re.compile(r'\*\*\s*[▼►]\s*[A-Z]\d*\s*\*\*\s*')
MARKER_END_RE = re.compile(r'\s*◄')
CENTRED_MIN_X = 150  # centred headings start right of this x

# Patterns for the structural headings: PART ONE, TITLE II, CHAPTER 3,
# Section 1, Sub-section 2, Article 92a, and ANNEX I (where reading stops).
ORDINALS = 'ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE TEN ELEVEN TWELVE'.split()
PART_RE = re.compile(rf'^PART\s+((?:{"|".join(ORDINALS)})(?:\s?[A-Z])?)$')
TITLE_RE = re.compile(r'^TITLE\s+([IVXL]+[A-Za-z]?)$')
CHAPTER_RE = re.compile(r'^CHAPTER\s+(\d+[a-z]?)$')
# Section headings are often letter-spaced ("S e c t i o n 1"), so they are
# matched on text with all whitespace removed.
SECTION_RE = re.compile(r'^Section(\d+[a-z]?)$')
SUBSECTION_RE = re.compile(r'^Sub-?[Ss]ection(\d+[a-z]?)$')
ARTICLE_RE = re.compile(r'^Article(\d+[a-z]*)$')
ANNEX_RE = re.compile(r'^ANNEX\s*[IVXL]+$')


# --------------------------------------------------------------------------
# Data structures
# --------------------------------------------------------------------------
# A "dataclass" is a simple container that groups related values together,
# like a row in a spreadsheet with named columns.


@dataclass
class Row:
    """One visual line of a page (spans sharing a baseline)."""

    page: int  # page number
    y: float  # vertical position on the page
    x0: float  # where the line starts horizontally
    size: float  # font size (small size = footnote, for example)
    text: str  # the text of the line
    bold: bool  # all bold? (heading names are bold)
    italic: bool  # all italic? ("Article 12" headings are italic)
    markers: list[str] = field(
        default_factory=list
    )  # amendment codes found on the line
    is_table: bool = (
        False  # True for tables and standalone formulas (kept as separate blocks)
    )
    y_end: float | None = None  # bottom baseline for multi-line rows
    fid: str | None = None  # formula id when the row is a transcribed formula
    numbered: bool = False  # starts with a paragraph number printed as its own span, set apart from the text

    @property
    def compact(self) -> str:
        """The text with all spaces removed ("S e c t i o n 1" -> "Section1")."""
        return re.sub(r'\s+', '', self.text)

    @property
    def centred(self) -> bool:
        """Whether the row starts far from the left edge, as headings do."""
        return self.x0 > CENTRED_MIN_X


@dataclass
class Article:
    """Everything collected for one article while reading the PDF."""

    number: str  # e.g. "92a"
    # heading = article title; context = the part/title/chapter it sits in;
    # blocks = its paragraphs, tables and formulas, in order
    heading: str = ''
    context: dict = field(default_factory=dict)
    blocks: list[str] = field(default_factory=list)
    markers: list[str] = field(default_factory=list)
    footnote_keys: list[tuple[int, str]] = field(default_factory=list)
    first_page: int = 0
    last_page: int = 0


# --------------------------------------------------------------------------
# Page -> rows
# --------------------------------------------------------------------------
# Helpers that turn the raw text pieces of a page into readable lines.


def _starts_numbered(spans: list[dict]) -> bool:
    """Whether the line opens with a paragraph number set apart from its text.

    The number ("6.") is printed as its own span, about 20 pt before the text.

    Args:
        spans: The spans of the line.

    Returns:
        True when the first span is such a number.
    """
    sp = sorted((s for s in spans if s['text'].strip()), key=lambda s: s['bbox'][0])
    if len(sp) < 2 or not re.fullmatch(r'\d+\.', sp[0]['text'].strip()):
        return False
    return sp[1]['bbox'][0] - sp[0]['bbox'][0] > 15


@dataclass
class ExtractionRun:
    """What one extraction fills in while it runs, used for the final report.

    Made by the caller and passed to ``parse()``, which passes it on, so a run
    never shares state with another.
    """

    # formula id -> LaTeX, loaded from --formulas; ids are "p<page>-formula-<n>"
    formulas: dict[str, str] = field(default_factory=dict)
    missing: list[str] = field(default_factory=list)  # ids without LaTeX
    formula_article: dict[str, str] = field(
        default_factory=dict
    )  # formula id -> article it was placed in
    auto: set[str] = field(
        default_factory=set
    )  # text-formula ids that used the automatic draft
    seen: set[str] = field(
        default_factory=set
    )  # formula ids found in the PDF during this run
    file_ids: set[str] = field(
        default_factory=set
    )  # formula ids read from the --formulas file
    drafts: dict[str, str] = field(
        default_factory=dict
    )  # text-formula id -> automatic LaTeX draft
    row_text: dict[str, str] = field(
        default_factory=dict
    )  # text-formula id -> plain text of its row(s), the fingerprint


class ExtractionObserver:
    """Watches an extraction without changing it.

    ``parse()`` and ``page_rows()`` call these methods when given an observer. The
    base class does nothing; a subclass overrides what it needs (the detection audit
    records what the extractor decided).
    """

    def row(
        self,
        pno: int,
        spans: list[dict],
        text: str,
        classified: bool,
        result: tuple[str, str] | None,
    ) -> None:
        """Called for every body row of a page.

        Args:
            pno: Page number.
            spans: The spans of the row.
            text: Text of the row, before the amendment markers are removed.
            classified: Whether the text-formula classifier ran on the row.
            result: The ``(kind, text)`` pair of the classifier, or None.
        """

    def tables(
        self,
        page: fitz.Page,
        pno: int,
        tables: list,
    ) -> None:
        """Called once per page with the tables found on it.

        Args:
            page: The page.
            pno: Page number.
            tables: The tables PyMuPDF found, with at least one row and two columns.
        """


def latex_display(
    run: ExtractionRun,
    fid: str,
) -> str:
    """What to put in the article for a formula, noting the id in the run.

    Args:
        run: The extraction run. The id is added to its ``seen``, and to its
            ``missing`` when it has no LaTeX.
        fid: The formula id.

    Returns:
        The LaTeX from the formulas file as markdown, a "not transcribed yet" comment
        when there is none, or an empty string for a piece of a neighbouring formula.
    """
    run.seen.add(fid)
    tex = run.formulas.get(fid)
    if tex is None:
        run.missing.append(fid)
        return f'<!-- formula {fid}: LaTeX not transcribed yet -->'
    if tex == '-':  # piece of a formula transcribed under a neighbouring id
        return ''
    if tex.startswith('md:'):  # formula mixed with words: markdown with $...$
        return tex[3:].strip()
    return f'$$\n{tex.strip()}\n$$'


def table_markdown(
    t: Table,
    all_lines: list[tuple[fitz.Rect, list[dict]]],
) -> str:
    """A table as markdown, with its sub- and superscripts as inline math.

    The cells that hold sub- or superscripts are rebuilt by ``cell_with_scripts``. The
    other cells stay as ``to_markdown()`` of PyMuPDF wrote them.

    Args:
        t: The table.
        all_lines: The lines of the page, as ``page_lines`` returns them.

    Returns:
        The markdown table.
    """
    md = t.to_markdown().strip()
    for row in t.rows:
        for cell in row.cells:
            if cell is None:
                continue
            box = fitz.Rect(cell)
            cell_lines = [
                [
                    s
                    for s in ss
                    if box.contains(
                        fitz.Point(
                            (s['bbox'][0] + s['bbox'][2]) / 2,
                            (s['bbox'][1] + s['bbox'][3]) / 2,
                        )
                    )
                ]
                for _, ss in all_lines
            ]
            new = cell_with_scripts(cell_lines)
            if new is None or '|' in new:
                continue
            old = extract_cells(t.textpage, cell, markdown=True)
            if not old:
                continue
            md = re.sub(
                r'(?<=\|)' + re.escape(old) + r'(?=\|)', lambda _m, new=new: new, md
            )
            old_header = old.replace('\n', '<br>')
            if old_header != old:
                md = re.sub(
                    r'(?<=\|)' + re.escape(old_header) + r'(?=\|)',
                    lambda _m, new=new: new,
                    md,
                )
    return md


def page_rows(
    page: fitz.Page,
    pno: int,
    run: ExtractionRun,
    image_dir: Path | None = None,
    image_prefix: str = 'img',
    observer: ExtractionObserver | None = None,
) -> list[Row]:
    """Turn one PDF page into a list of rows (lines), top to bottom.

    This is the heart of the script. Steps:
      1. find tables;
      2. read all text lines with their position and font;
      3. find formula areas (math fonts and pictures) and give them ids;
      4. group text pieces on the same height into one row;
      5. remove page headers and margin markers;
      6. detect formulas written in normal fonts;
      7. add tables and formulas as their own rows;
      8. small clean-ups of symbols that ended up on the wrong line.

    Args:
        page: The page.
        pno: Page number, 1-based.
        run: The extraction run. Its formulas are read, and what is found is added.
        image_dir: Folder where a crop of every formula is saved. None: not saved.
        image_prefix: Not used.
        observer: Told about every table and body row, when given.

    Returns:
        The rows of the page.
    """
    # 1. Tables (PyMuPDF guesses them from the drawn lines).
    tables = []
    try:
        for t in page.find_tables().tables:
            if t.row_count >= 1 and t.col_count >= 2:
                tables.append(t)
    except Exception:  # table detection is best effort
        tables = []
    if observer is not None:
        observer.tables(page, pno, tables)
    tboxes = [fitz.Rect(t.bbox) for t in tables]

    # 2. All text lines of the page, each as (box on the page, text pieces).
    all_lines = page_lines(page)

    # 3. Formula areas: math-font areas plus embedded pictures, and tiny
    #    symbol images, each with its id.
    region_ids, _ = number_regions(page, pno, all_lines)
    fregions = [fr for fid, fr in region_ids if '-formula-' in fid]

    def inside(
        box: fitz.Rect,
        rects: list[fitz.Rect],
    ) -> bool:
        c = fitz.Point((box.x0 + box.x1) / 2, (box.y0 + box.y1) / 2)
        return any(r.contains(c) for r in rects)

    # keep only ordinary text: lines inside tables or formulas are handled separately
    raw_lines = [
        (b, s)
        for b, s in all_lines
        if not inside(b, tboxes) and not inside(b, fregions)
    ]

    # a math-font symbol inside a line of ordinary text (transcribed as an
    # "md:" value) is put back into that line, at its horizontal position
    embedded: set[str] = set()  # ids of formulas put back into a text line
    for fid, fr in region_ids:
        val = run.formulas.get(fid, '')
        if not val.startswith('md:') or '$$' in val or fr.height > 26:
            continue
        hosts = [
            b
            for b, _ in raw_lines
            if b.y0 < fr.y1 - 2
            and b.y1 > fr.y0 + 2
            and (b.x1 <= fr.x0 + 2 or b.x0 >= fr.x1 - 2)
        ]
        if not hosts:
            continue
        host = min(hosts, key=lambda b: abs((b.y0 + b.y1) / 2 - (fr.y0 + fr.y1) / 2))
        span = {
            'text': ' ' + val[3:].strip() + ' ',
            'bbox': (fr.x0, host.y0, fr.x1, host.y1),
            'flags': 0,
            'size': 9.5,
            'font': 'Formula',
            'formula_id': fid,
        }
        raw_lines.append((fitz.Rect(fr.x0, host.y0, fr.x1, host.y1), [span]))
        embedded.add(fid)
        run.seen.add(fid)

    # 4. group lines sharing a baseline into rows
    #    (pieces less than 3.5 points apart vertically count as the same line)
    raw_lines.sort(key=lambda it: (round(it[0].y1), it[0].x0))
    groups: list[list] = []
    for box, spans in raw_lines:
        if groups and abs(groups[-1][0][0].y1 - box.y1) < 3.5:
            groups[-1].append((box, spans))
        else:
            groups.append([(box, spans)])

    # raised superscripts (and lowered subscripts) can come out as separate
    # short lines in small print: attach them to the line they overlap
    def _small_fragment(g: list[tuple[fitz.Rect, list[dict]]]) -> bool:
        sp = [s for _, ss in g for s in ss if s['text'].strip()]
        txt = ''.join(s['text'] for s in sp).strip()
        return (
            bool(sp)
            and max(s['size'] for s in sp) < 8
            and len(txt) <= 15
            and all(b.x0 >= MARGIN_X for b, _ in g)
        )

    def _band(g: list[tuple[fitz.Rect, list[dict]]]) -> tuple[float, float]:
        return min(b.y0 for b, _ in g), max(b.y1 for b, _ in g)

    k = 0
    while k < len(groups):
        g = groups[k]
        if _small_fragment(g):
            y0, y1 = _band(g)
            for j in (k + 1, k - 1):
                if 0 <= j < len(groups) and not _small_fragment(groups[j]):
                    o0, o1 = _band(groups[j])
                    if y1 > o0 + 0.5 and y0 < o1 - 0.5:
                        groups[j].extend(g)
                        del groups[k]
                        k -= 1
                        break
        k += 1

    # 5./6. Build the rows: drop page headers, take out amendment markers,
    # and set aside lines that look like formulas in normal fonts.
    rows: list[Row] = []
    text_units: list[list] = []  # [y, kind, draft, box, markers, size, bold]
    for g in groups:
        row_y = g[0][0].y1  # baseline of the line (fragments were appended)
        row_box = fitz.Rect(g[0][0])
        g.sort(key=lambda it: it[0].x0)
        spans = [s for _, sp in g for s in sp]
        # an embedded value that ends with the mark that the next piece of
        # text starts with (the crop shows it, the PDF text has it too): keep one
        for i, s in enumerate(spans):
            if 'formula_id' not in s:
                continue
            nxt = next((t for t in spans[i + 1 :] if t['text'].strip()), None)
            if nxt is not None and 'formula_id' not in nxt:
                val, after = s['text'].rstrip(), nxt['text'].lstrip()
                if val and after and val[-1] in ',;.:=' and after[0] == val[-1]:
                    s['text'] = val[:-1].rstrip() + ' '
        text_spans = [s for s in spans if s['text'].strip()]
        full = ''.join(s['text'] for s in text_spans).strip()
        if HEADER_RE.match(full):
            continue
        # strip margin markers (left of MARGIN_X)
        markers: list[str] = []
        body_spans = []
        for s in spans:
            if s['bbox'][0] < MARGIN_X:
                markers += [m for m in re.findall(r'[A-Z]\d*', s['text'])]
                continue
            body_spans.append(s)
        text = span_text(body_spans)
        raw_text = text
        markers += MARKER_RE.findall(text)
        text = MARKER_RE.sub('', text)
        text = MARKER_END_RE.sub('', text)
        text = text.replace('◄', '').strip()
        main = [s for s in body_spans if s['text'].strip() and not s['flags'] & 1]
        if not text:
            if observer is not None:
                observer.row(pno, body_spans, raw_text, False, None)
            if markers:
                rows.append(Row(pno, row_y, MARGIN_X, 0, '', False, False, markers))
            continue
        size = max(s['size'] for s in main) if main else 0
        host_fids = [sp['formula_id'] for sp in body_spans if 'formula_id' in sp]
        tf = text_formula(body_spans, text, size)
        if observer is not None:
            observer.row(pno, body_spans, raw_text, True, tf)
        if tf and host_fids:
            # a row hosting an embedded formula only gets the sub/superscripts
            # printed in ordinary fonts turned into inline math; the embedded
            # spans (their LaTeX) are kept as they are
            top = max(s['size'] for s in body_spans if s['text'].strip())
            has_script = any(
                s['size'] < top * 0.8
                for s in body_spans
                if s['text'].strip() and 'formula_id' not in s
            )
            if tf[0] != 'inline' or not has_script:
                tf = None
        if tf:
            markers += [m for m in MARKER_RE.findall(tf[1]) if m not in markers]
            draft = MARKER_RE.sub('', tf[1]).replace('◄', '')
            tf = (tf[0], re.sub(r'[ \t]{2,}', ' ', draft).strip())
            box = fitz.Rect(row_box)
            for bx, _ in g:
                if bx.x0 >= MARGIN_X:
                    box |= bx
            bold = bool(main) and all('Bold' in s['font'] for s in main)  # e.g. a title
            text_units.append(
                [row_y, tf[0], tf[1], box, markers, size, bold, ' '.join(text.split())]
            )
            continue
        rows.append(
            Row(
                page=pno,
                y=row_y,
                x0=min(s['bbox'][0] for s in main) if main else g[0][0].x0,
                size=max(s['size'] for s in main) if main else 0,
                text=text,
                bold=bool(main) and all('Bold' in s['font'] for s in main),
                italic=bool(main) and all('Italic' in s['font'] for s in main),
                markers=markers,
                fid=host_fids[0] if host_fids else None,
                numbered=_starts_numbered(main),
            )
        )

    # 7. Tables become markdown tables ("| a | b |").
    for t, tb in zip(tables, tboxes, strict=True):
        md = table_markdown(t, all_lines)
        # the codes go to amended_by; a marker set in bold is removed with
        # its "**" pair so no empty "****" stays in the cell
        tmarkers = MARKER_RE.findall(md)
        md = BOLD_MARKER_RE.sub('', md)
        md = MARKER_RE.sub('', md).replace('◄', '')
        md = md.replace('\xad<br>', '').replace('\xad', '')
        rows.append(
            Row(pno, tb.y0, tb.x0, 9.5, md, False, False, tmarkers, is_table=True)
        )

    # formulas typeset in math fonts (or embedded as images) cannot be
    # extracted as text; their LaTeX comes from the formulas file
    for fid, fr in region_ids:
        if image_dir is not None and fid in embedded:
            image_dir.mkdir(parents=True, exist_ok=True)
            page.get_pixmap(clip=fr, dpi=200).save(image_dir / f'{fid}.png')
        if fid in embedded:
            continue
        if image_dir is not None:
            image_dir.mkdir(parents=True, exist_ok=True)
            page.get_pixmap(clip=fr, dpi=200).save(image_dir / f'{fid}.png')
        md = latex_display(run, fid)
        if not md:
            continue
        val = run.formulas.get(fid, '')
        inline = val.startswith('md:') and '$$' not in val
        rows.append(
            Row(
                pno,
                fr.y0 + 8,
                fr.x0,
                9.5,
                md,
                False,
                False,
                is_table=not inline,
                y_end=fr.y1 - 3,
                fid=fid,
            )
        )

    # formulas written in ordinary fonts: merge display lines that belong
    # to one formula, then look up the LaTeX (or use the automatic draft)
    merged: list[list] = []
    for u in text_units:
        prev = merged[-1] if merged else None
        if u[1] == 'cont' and not (
            prev and prev[1] == 'display' and u[0] - prev[8] < max(u[5], 8) * 1.6
        ):
            u = [u[0], 'inline', 'md:' + inline_fragment(u[2])] + u[3:]
        if (
            prev
            and prev[1] == 'display'
            and u[1] in ('display', 'cont')
            and u[0] - prev[8] < max(u[5], 8) * 1.6
        ):
            prev[2] += ' ' + u[2]
            prev[3] |= u[3]
            prev[4] += u[4]
            prev[7] += ' ' + u[7]
            prev[8] = u[0]
        else:
            merged.append(u + [u[0]])
    for k, (y, _kind, draft, box, markers, size, bold, plain, y_last) in enumerate(
        merged, 1
    ):
        fid = f'p{pno}-text-{k}'
        run.drafts[fid] = draft
        run.row_text[fid] = plain
        if image_dir is not None:
            image_dir.mkdir(parents=True, exist_ok=True)
            page.get_pixmap(clip=box + (-4, -3, 4, 3), dpi=200).save(
                image_dir / f'{fid}.png'
            )
        if fid not in run.formulas:
            run.formulas[fid] = draft
            run.auto.add(fid)
        md = latex_display(run, fid)
        if not md:
            continue
        val = run.formulas[fid]
        inline = val.startswith('md:') and '$$' not in val
        rows.append(
            Row(
                pno,
                y,
                box.x0,
                size,
                md,
                bold and inline,
                False,
                markers,
                is_table=not inline,
                y_end=y_last,
                fid=fid,
            )
        )

    # 8. Put all rows in top-to-bottom order and tidy up.
    rows.sort(key=lambda r: r.y)
    # an inline formula row that ends with the mark that the next text row
    # starts with: keep one (the crop shows it, the PDF text has it too)
    for r, nxt in zip(rows, rows[1:], strict=False):
        if r.fid and not r.is_table and not nxt.is_table and not nxt.fid:
            val, after = r.text.rstrip(), nxt.text.lstrip()
            if val and after and val[-1] in ',;.:=' and after[0] == val[-1]:
                r.text = val[:-1].rstrip()
    # drop a tiny leftover (1-3 characters) right above a formula: it is
    # usually a stray piece of that formula
    k = 0
    while k < len(rows) - 1:
        r, nxt = rows[k], rows[k + 1]
        if (
            not r.is_table
            and not r.fid
            and 0 < len(r.text.strip()) <= 3
            and nxt.fid
            and nxt.is_table
            and 0 <= nxt.y - r.y < 14
        ):
            del rows[k]
            continue
        k += 1
    # a lone symbol printed slightly below the "= definition" line it
    # belongs to: move it in front of that line
    k = 1
    while k < len(rows):
        r, prev = rows[k], rows[k - 1]
        if (
            not r.is_table
            and not prev.is_table
            and re.fullmatch(r'\$[^$]+\$', r.text.strip())
            and prev.text.startswith('= ')
            and 0 <= r.y - prev.y < 8
        ):
            prev.text = r.text.strip() + ' ' + prev.text
            prev.fid = prev.fid or r.fid
            prev.markers += r.markers
            del rows[k]
            continue
        # a sub/superscript without base, just below a line that starts with
        # a symbol: attach it to that symbol
        m = re.match(r'^\$([_^]\{[^$]*\})\$\s*(.*)$', r.text.strip())
        if (
            m
            and not prev.is_table
            and 0 <= r.y - prev.y < 10
            and re.match(r'^\$[^$]+\$', prev.text)
        ):
            close = prev.text.index('$', 1)
            script = m.group(1)
            if script.startswith('^') and re.search(
                r'\^\{[^{}]*(\{[^{}]*\})?[^{}]*\}$', prev.text[:close]
            ):
                script = '_' + script[1:]  # the symbol already has its superscript
            prev.text = prev.text[:close] + script + prev.text[close:]
            r.text = m.group(2)
            if not r.text:
                del rows[k]
                continue
        k += 1
    return rows


# --------------------------------------------------------------------------
# Footnotes
# --------------------------------------------------------------------------


def split_footnotes(
    rows: list[Row],
    footnotes: dict,
) -> list[Row]:
    """Remove page-bottom footnotes from rows and store them in footnotes.

    A footnote is recognised as a small-font line near the left edge that
    starts with "[^n]". Following small lines are its continuation.

    Args:
        rows: The rows of one page.
        footnotes: ``(page, number)`` -> footnote text. The footnotes are added to it.

    Returns:
        The rows that are not part of a footnote.
    """
    body: list[Row] = []
    current = None
    in_notes = False
    for r in rows:
        m = re.match(r'^\[\^(\d+)\]\s*(.*)', r.text)
        if m and r.size < 9 and r.x0 < 125 and not r.is_table:
            in_notes = True
            current = (r.page, m.group(1))
            footnotes[current] = m.group(2)
            continue
        if in_notes and (r.size < 9 or not r.text):
            if r.text and current:
                footnotes[current] = join_lines(footnotes[current], r.text)
            continue
        in_notes = False
        body.append(r)
    return body


# --------------------------------------------------------------------------
# Text helpers
# --------------------------------------------------------------------------


def join_lines(
    a: str,
    b: str,
) -> str:
    """Glue two lines of one paragraph.

    A word broken by a hyphen at the end of a line ("capi-" + "tal") is joined without
    a space.

    Args:
        a: The text so far.
        b: The next line.

    Returns:
        The joined text.
    """
    if not a:
        return b
    if a.endswith('\xad'):
        return a[:-1] + b
    if a.endswith('-') and len(a) > 1 and a[-2].isalpha():
        return a + b
    return a + ' ' + b


def clean(text: str) -> str:
    """Tidy the spacing of a text.

    Removes invisible hyphens, double spaces and spaces before punctuation.

    Args:
        text: The text.

    Returns:
        The tidied text.
    """
    text = text.replace('\xad', '')
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r' +([,;.)])', r'\1', text)
    text = re.sub(r'\( +', '(', text)
    return text.strip()


def heading_kind(r: Row) -> tuple[str, str] | None:
    """Whether a row is a heading, and which one.

    Args:
        r: The row.

    Returns:
        The kind ("article", "chapter", ...) and the label of the heading, or None for
        a normal line of text.
    """
    if r.is_table or not r.centred:
        return None
    t = r.text.strip()
    c = r.compact
    if r.italic and r.size >= 9 and (m := ARTICLE_RE.match(c)):
        return ('article', m.group(1))
    if ANNEX_RE.match(t.replace(' ', '')) or ANNEX_RE.match(t):
        return ('annex', t)
    if m := PART_RE.match(t):
        return ('part', 'PART ' + m.group(1))
    if m := TITLE_RE.match(t):
        return ('title', 'TITLE ' + m.group(1))
    if m := CHAPTER_RE.match(t):
        return ('chapter', 'CHAPTER ' + m.group(1))
    if m := SUBSECTION_RE.match(c):
        return ('sub_section', 'Sub-section ' + m.group(1))
    if m := SECTION_RE.match(c):
        return ('section', 'Section ' + m.group(1))
    return None


# --------------------------------------------------------------------------
# Main parse
# --------------------------------------------------------------------------


def parse(
    pdf: Path,
    run: ExtractionRun,
    first_page: int = 1,
    image_dir: Path | None = None,
    image_prefix: str = 'img',
    observer: ExtractionObserver | None = None,
) -> tuple[list[Article], dict]:
    """Read the whole PDF and return the list of articles and the footnotes.

    First every page is turned into rows. Then the rows are read in order,
    like a person reading the document: headings update "where we are"
    (part, title, chapter...), "Article n" opens a new article, and the
    other rows are joined into paragraphs of the current article.

    Args:
        pdf: The PDF.
        run: The extraction run. Its formulas are read, and what is found is added.
        first_page: The first page to read, 1-based.
        image_dir: Folder where a crop of every formula is saved. None: not saved.
        image_prefix: Passed on to ``page_rows``.
        observer: Told about every table and body row, when given.

    Returns:
        The articles in document order, and the footnotes as ``(page, number)`` ->
        text.
    """
    doc = fitz.open(pdf)
    footnotes: dict = {}
    rows: list[Row] = []
    for pno in range(first_page - 1, doc.page_count):
        page_r = split_footnotes(
            page_rows(doc[pno], pno + 1, run, image_dir, image_prefix, observer),
            footnotes,
        )
        rows.extend(page_r)

    # "where we are" in the regulation: e.g. part = "PART THREE", names = its heading
    # text
    context = {k: None for k in HEADING_LEVELS}
    names = {k: None for k in HEADING_LEVELS}
    articles: list[Article] = []
    art: Article | None = None
    para = ''  # paragraph being built
    prev: Row | None = None
    pending_markers: list[str] = []

    def flush() -> None:
        # the current paragraph is finished: store it in the article
        nonlocal para
        if art is not None and para.strip():
            art.blocks.append(clean(para))
        para = ''

    i = 0
    while i < len(rows):
        r = rows[i]
        i += 1
        if not r.text:  # marker-only row
            pending_markers += r.markers
            continue

        kind = heading_kind(r)
        if kind:
            flush()
            k, val = kind
            if k == 'annex':
                break
            # gather the bold name lines that follow the heading, skipping
            # amendment-marker rows that may sit between heading and name
            name_parts = []
            heading_markers = list(r.markers)
            while i < len(rows):
                nxt = rows[i]
                if not nxt.text:
                    heading_markers += nxt.markers
                    i += 1
                    continue
                same_or_next = nxt.page == r.page or (
                    not name_parts and nxt.page == r.page + 1
                )
                if (
                    nxt.bold
                    and same_or_next
                    and not heading_kind(nxt)
                    and not nxt.is_table
                ):
                    name_parts.append(nxt.text)
                    heading_markers += nxt.markers
                    i += 1
                    continue
                break
            name = clean(' '.join(name_parts))
            # residue of letter-spacing in names: "o f the" -> "of the"
            name = re.sub(r'\b([a-z]) ([a-z])\b', r'\1\2', name)
            if k == 'article':
                art = Article(
                    number=val,
                    heading=name,
                    context={lv: (context[lv], names[lv]) for lv in HEADING_LEVELS},
                    first_page=r.page,
                    last_page=r.page,
                )
                art.markers += pending_markers + heading_markers
                articles.append(art)
            else:
                idx = HEADING_LEVELS.index(k)
                context[k], names[k] = val, name
                for lv in HEADING_LEVELS[idx + 1 :]:
                    context[lv] = names[lv] = None
            pending_markers = []
            prev = None
            continue

        # text before the first article (cover page, recitals) is skipped
        if art is None:
            continue

        art.markers += pending_markers + r.markers
        pending_markers = []
        art.last_page = r.page
        if r.fid:
            run.formula_article[r.fid] = art.number
        # footnote numbers restart on every page: make refs page-unique
        art.footnote_keys += [(r.page, n) for n in re.findall(r'\[\^(\d+)\]', r.text)]
        if not r.is_table:
            r.text = re.sub(r'\[\^(\d+)\]', rf'[^p{r.page}_\1]', r.text)
            r.text = math_in_prose(r.text)

        if r.is_table:
            flush()
            art.blocks.append(r.text)
            prev = r
            continue

        # Decide: does this row continue the current paragraph, or start a new one?
        #  - after a table/formula: new paragraph
        #  - on a new page: new paragraph if the row starts with a paragraph number
        #    set apart from its text, or if the previous one ended a sentence
        #  - a large vertical gap from the previous row: new paragraph
        #  - otherwise: same paragraph, glue the line on
        if not para:
            para = r.text
        elif prev is None or prev.is_table:
            flush()
            para = r.text
        elif r.page != prev.page:
            ends = para.rstrip()[-1:]
            if r.numbered or (ends in '.;:' and not r.text[:1].islower()):
                flush()
                para = r.text
            else:
                para = join_lines(para, r.text)
        elif (gap := r.y - (prev.y_end or prev.y)) > max(
            prev.size, r.size, 8
        ) * 1.45 and not (
            re.search(r'[a-z,]$', para) and gap < max(prev.size, 8) * 2.6
        ):
            flush()
            para = r.text
        else:
            para = join_lines(para, r.text)
        prev = r
    flush()
    return articles, footnotes


# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------


def yaml_str(s: str) -> str:
    """A value as a double-quoted YAML string.

    Args:
        s: The value.

    Returns:
        The value in JSON form, which YAML reads the same way.
    """
    return json.dumps(s, ensure_ascii=False)


def render(
    art: Article,
    footnotes: dict,
    args: argparse.Namespace,
) -> str:
    """Build the full text of one article's markdown file.

    It holds the header block, "# Article n - title", the paragraphs, and the
    footnotes at the end.

    Args:
        art: The article.
        footnotes: The footnotes of the PDF, as ``parse`` returns them.
        args: The command line, as ``extract`` takes it.

    Returns:
        The text of the file.
    """
    # fm = frontmatter, the header block between "---" lines
    fm = [
        '---',
        f'regulation: {yaml_str(args.regulation)}',
        f'regulation_short: {yaml_str(args.short)}',
    ]
    if args.celex:
        fm.append(f'celex: {yaml_str(args.celex)}')
    if args.version_date:
        fm.append(f'consolidated_version: {yaml_str(args.version_date)}')
    tags = [kebab(args.short), 'article']
    for lv in HEADING_LEVELS:
        val, name = art.context[lv]
        if val:
            fm.append(f'{lv}: {yaml_str(val)}')
            if name:
                fm.append(f'{lv}_name: {yaml_str(name)}')
            tags.append(kebab(val))
    fm.append(f'article: {yaml_str(art.number)}')
    fm.append(f'article_title: {yaml_str(art.heading)}')
    desc = f'{args.short} Article {art.number}'
    if art.heading:
        desc += f': {art.heading}'
    fm.append(f'description: {yaml_str(desc)}')
    fm.append('tags: [' + ', '.join(yaml_str(t) for t in tags) + ']')
    amended = sorted(
        {m for m in art.markers if m != 'B'}, key=lambda m: (m[0], int(m[1:] or 0))
    )
    if amended:
        fm.append('amended_by: [' + ', '.join(yaml_str(m) for m in amended) + ']')
    fm.append(f'source_file: {yaml_str(args.pdf.name)}')
    fm.append(f'pages: {yaml_str(f"{art.first_page}-{art.last_page}")}')
    fm.append('---')

    title = f'# Article {art.number}'
    if art.heading:
        title += f' - {art.heading}'
    body = '\n\n'.join(art.blocks) if art.blocks else '_No text in source._'

    # Footnotes: renumber them 1, 2, 3 ... within the article
    # (in the PDF the numbering restarts on every page).
    notes = []
    labels: dict = {}
    for key in art.footnote_keys:
        if key in footnotes and key not in labels:
            labels[key] = str(len(labels) + 1)
            notes.append(f'[^{labels[key]}]: {clean(footnotes[key])}')

    def relabel(m: re.Match) -> str:
        key = (int(m.group(1)), m.group(2))
        return f'[^{labels[key]}]' if key in labels else f'({m.group(2)})'

    body = re.sub(r'\[\^p(\d+)_(\d+)\]', relabel, body)
    out = '\n'.join(fm) + '\n\n' + title + '\n\n' + body + '\n'
    if notes:
        out += '\n' + '\n'.join(notes) + '\n'
    return out


def write_review(
    path: Path,
    run: ExtractionRun,
    args: argparse.Namespace,
) -> None:
    """Write a markdown page that renders every formula of the formula file.

    Formulas are grouped by the article they were placed in, in page order.
    Each entry shows the formula id, a link to the article and to the PDF
    page, the rendered formula and its LaTeX source, so that the rendering
    can be compared with the PDF.

    Args:
        path: The page to write. Its folder is created when missing.
        run: The finished extraction run.
        args: The command line, as ``extract`` takes it.
    """
    import os

    path.parent.mkdir(parents=True, exist_ok=True)
    rel_out = Path(os.path.relpath(args.outdir, path.parent)).as_posix()
    rel_pdf = Path(os.path.relpath(args.pdf, path.parent)).as_posix()
    ids = sorted(run.formulas, key=fid_key)

    # merged pieces ("-") are never placed: they belong to the previous id
    article_of: dict[str, str] = {}
    last = '?'
    for fid in ids:
        last = run.formula_article.get(fid, last)
        article_of[fid] = last

    lines = [
        '---',
        f'title: {yaml_str(args.short + " formula review")}',
        f'description: {yaml_str("Rendered LaTeX of every formula in " + args.pdf.name + ", for validation against the PDF")}',
        f'source_file: {yaml_str(args.pdf.name)}',
        f'formulas_file: {yaml_str(args.formulas.name if args.formulas else "")}',
        '---',
        '',
        f'# {args.short} formula review',
        '',
        'Generated by `scripts/extract_regulation_articles.py --review`. Do not edit: '
        'fix a formula in the formulas file and rerun the script.',
        '',
        'For each formula: compare the rendering with the PDF page, then correct the '
        'LaTeX under the same id in the formulas file if needed.',
        '',
        f'Formulas: {len(ids)}, articles: {len(set(article_of.values()))}.',
        '',
    ]
    current = None
    for fid in ids:
        art = article_of[fid]
        if art != current:
            current = art
            stem = article_stem(args.short, art)
            lines += [f'## Article {art}', '', f'[{stem}]({rel_out}/{stem}.md)', '']
        page = fid_key(fid)[0]
        tex = run.formulas[fid].strip()
        lines += [f'### {fid}', '', f'[PDF page {page}]({rel_pdf}#page={page})', '']
        if tex == '-':
            lines += [
                '_Part of the previous formula (transcribed under the previous id)._',
                '',
            ]
            continue
        if tex.startswith('md:'):
            body = tex[3:].strip()
            lines += ['Text with math:', '', body, '']
        else:
            lines += ['$$', tex, '$$', '']
            body = tex
        lines += ['```latex', body, '```', '']
    path.write_text('\n'.join(lines), encoding='utf-8', newline='\n')


def extract(args: argparse.Namespace) -> int:
    """Run one extraction and print a summary of what still needs attention.

    Parses the PDF and writes the article files (unless ``--dry-run``).

    Args:
        args: The parsed command line of ``scripts/extract_regulation_articles.py``
            (``pdf``, ``outdir``, ``regulation``, ``short``, ``celex``,
            ``version_date``, ``first_page``, ``dry_run``, ``formulas``,
            ``crops_dir``, ``draft_text_formulas``, ``review``). ``celex`` and
            ``version_date`` are filled in from the PDF file name when not given.

    Returns:
        The exit code, 0.
    """
    # infer CELEX / version date from the EUR-Lex file name when not given
    m = re.match(r'CELEX_(\d{5}[A-Z]\d{4})-(\d{4})(\d{2})(\d{2})', args.pdf.name)
    if m:
        args.celex = args.celex or m.group(1)
        args.version_date = (
            args.version_date or f'{m.group(2)}-{m.group(3)}-{m.group(4)}'
        )

    run = ExtractionRun()
    if args.formulas and args.formulas.exists():
        run.formulas.update(load_formulas(args.formulas))
        run.file_ids.update(run.formulas)
    articles, footnotes = parse(
        args.pdf, run, args.first_page, args.crops_dir, kebab(args.short)
    )
    today = dt.date.today().isoformat()

    # Write one file per article. If the same article number shows up twice,
    # the second one gets "-2" in its name (the verify script flags this).
    seen: dict[str, int] = {}
    if not args.dry_run:
        args.outdir.mkdir(parents=True, exist_ok=True)
    for art in articles:
        n = seen.get(art.number, 0) + 1
        seen[art.number] = n
        name = article_stem(args.short, art.number, n)
        if n > 1:
            print(
                f'warning: duplicate Article {art.number} (page {art.first_page}) '
                f'written as {name}.md',
                file=sys.stderr,
            )
        if not args.dry_run:
            (args.outdir / f'{name}.md').write_text(
                render(art, footnotes, args), encoding='utf-8', newline='\n'
            )
    # Final report: formula ids in the file that no longer match the PDF,
    # automatic drafts, the review page, and formulas still without LaTeX.
    report_drift(args.formulas, run.row_text)
    stale = sorted(run.file_ids - run.seen, key=fid_key)
    if stale:
        print(
            f'WARNING: {len(stale)} ids in the formulas file were not found in the PDF '
            '(ids renumbered or detection changed?): '
            + ', '.join(stale[:20])
            + (' ...' if len(stale) > 20 else '')
        )
    if run.auto:
        if args.draft_text_formulas and args.formulas:
            ids = sorted(run.auto, key=fid_key)
            with args.formulas.open('a', encoding='utf-8') as fh:
                fh.write(
                    '\n# Formulas written in ordinary fonts: automatic drafts '
                    f'added {today}, review against the PDF\n'
                )
                for fid in ids:
                    fh.write(
                        f'\n=== {fid}\n# row: {run.row_text[fid]}\n{run.drafts[fid]}\n'
                    )
            print(f'{len(ids)} text-formula drafts appended to {args.formulas}')
        else:
            print(
                f'{len(run.auto)} text formulas use automatic drafts '
                '(add --draft-text-formulas to store them in the formulas file)'
            )
    if args.review:
        write_review(args.review, run, args)
        print(f'formula review written to {args.review}')
    if run.missing:
        print(
            f'{len(set(run.missing))} formulas without LaTeX (see --crops-dir images): '
            + ', '.join(sorted(set(run.missing))[:20])
            + (' ...' if len(set(run.missing)) > 20 else '')
        )
    empty = [a.number for a in articles if not a.blocks]
    print(
        f'{len(articles)} articles parsed, {len(footnotes)} footnotes'
        + ('' if args.dry_run else f', written to {args.outdir}')
    )
    if empty:
        print(f'articles with no body text: {", ".join(empty)}')
    return 0
