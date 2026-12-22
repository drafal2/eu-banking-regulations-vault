"""The detection audit: what the extractor decided for rows, images and regions.

READ-ONLY. Runs the extraction in memory with an observer that records what the
extractor decided, and reports the findings D1 to D5 (sub/superscripts left as
plain text, dropped images, overlapping regions, tables with scripts, unreviewed
drafts). Needs PyMuPDF. The rules for everything in ``lib/`` are in the docstring
of ``lib/__init__.py``.
"""

from __future__ import annotations

import collections
import json
import re
from dataclasses import dataclass
from pathlib import Path

import fitz  # PyMuPDF

from lib.extraction import ExtractionObserver, ExtractionRun, parse
from lib.formulas_file import fid_key, load_formulas
from lib.pdf_layout import is_formula_font, number_regions, page_lines, span_roles

MATH_SIGNS = re.compile(r'[=±×·∙≤≥≠<>∑Σ√∈∞αβγδεθλμρσψΔ–−]')
SMALL_PRINT = 8.5  # _text_formula() never classifies rows below this size


# --- observer: records what the extractor decided, changes nothing -----------


class Recorder(ExtractionObserver):
    """Observer that records what the extractor decided and changes nothing.

    Attributes:
        rows: One dictionary per body row, with its page, text, size, span roles and
            the result of the text-formula classifier.
        tables_found: One dictionary per table that holds small spans, math fonts or
            math signs.
    """

    def __init__(self) -> None:
        """Start with nothing recorded."""
        self.rows: list[dict] = []
        self.tables_found: list[dict] = []

    def row(
        self,
        pno: int,
        spans: list[dict],
        text: str,
        classified: bool,
        result: tuple[str, str] | None,
    ) -> None:
        """Record a body row and what the classifier decided.

        Args:
            pno: Page number.
            spans: The spans of the row.
            text: Text of the row, with its amendment markers.
            classified: Whether the text-formula classifier ran on the row.
            result: The ``(kind, text)`` pair of the classifier, or None.
        """
        sp = [s for s in spans if s['text'].strip()]
        self.rows.append(
            {
                'page': pno,
                'text': text,
                'size': max((s['size'] for s in sp), default=0),
                'roles': span_roles(spans) if sp else [],
                'embedded': any('formula_id' in s for s in spans),
                'tf_called': classified,
                'tf': (list(result) if result else None) if classified else None,
            }
        )

    def tables(
        self,
        page: fitz.Page,
        pno: int,
        tables: list,
    ) -> None:
        """Record the tables with small spans, math fonts or math signs.

        Args:
            page: The page that holds the tables.
            pno: Page number.
            tables: The tables PyMuPDF found on the page.
        """
        if not tables:
            return
        raw = page.get_text('rawdict')['blocks']
        for t in tables:
            box = fitz.Rect(t.bbox)
            spans = []
            for b in raw:
                for ln in b.get('lines', []):
                    for s in ln['spans']:
                        txt = ''.join(c['c'] for c in s['chars'])
                        if txt.strip() and box.contains(
                            fitz.Rect(s['bbox']).tl + (1, 1)
                        ):
                            spans.append((s['size'], s['font'], txt))
            if not spans:
                continue
            main = max(sz for sz, _, _ in spans)
            small = [
                txt.strip()
                for sz, _, txt in spans
                if sz < main * 0.8 and not re.fullmatch(r'\(\d+\)', txt.strip())
            ]
            texf = [txt.strip() for _, f, txt in spans if is_formula_font(f)]
            signs = [txt.strip() for _, _, txt in spans if MATH_SIGNS.search(txt)]
            if small or texf or signs:
                self.tables_found.append(
                    {
                        'page': pno,
                        'y': round(box.y0),
                        'small': small[:12],
                        'math_font': texf[:12],
                        'math_signs': signs[:8],
                    }
                )


@dataclass
class DetectionAudit:
    """The result of ``audit_detection``.

    Attributes:
        findings: The findings by code, one line each.
        head: The numbers of the report head, as one line.
        file_values: Formula id -> LaTeX, as read from the formulas file.
        drafts: Text-formula id -> automatic LaTeX draft.
        formula_article: Formula id -> number of the article it was placed in.
    """

    findings: dict[str, list[str]]
    head: str
    file_values: dict[str, str]
    drafts: dict[str, str]
    formula_article: dict[str, str]


def show_strips(
    pdf: Path,
    specs: list[tuple[int, float, float]],
    out: Path,
) -> list[str]:
    """Save page strips with the formula regions and dropped images outlined.

    Every formula region is outlined in red and every dropped image in blue. The
    strips are saved to ``out/show/``.

    Args:
        pdf: The PDF.
        specs: One ``(page, y0, y1)`` per strip, with y in PDF points.
        out: Output folder, which must exist.

    Returns:
        One line per strip, with its path and what it shows.
    """
    doc = fitz.open(pdf)
    (out / 'show').mkdir(exist_ok=True)
    lines = []
    for pno, y0, y1 in specs:
        page = doc[pno - 1]
        ids, dropped = number_regions(page, pno, page_lines(page))
        ids = dict(ids)
        shape = (
            page.new_shape()
        )  # drawn on the in-memory page only; the PDF file is not saved
        for r in ids.values():
            shape.draw_rect(r)
        shape.finish(color=(1, 0, 0), width=0.6)
        for box, _, _ in dropped:
            shape.draw_rect(box)
        shape.finish(color=(0, 0, 1), width=0.6)
        shape.commit()
        path = out / 'show' / f'p{pno}-{int(y0)}-{int(y1)}.png'
        page.get_pixmap(clip=fitz.Rect(60, y0, page.rect.x1 - 30, y1), dpi=140).save(
            path
        )
        inside = [f for f, r in ids.items() if r.y1 > y0 and r.y0 < y1]
        lines.append(
            f'{path}  regions (red): {", ".join(inside) or "none"}; dropped images (blue): '
            f'{sum(1 for b, _, _ in dropped if b.y1 > y0 and b.y0 < y1)}'
        )
    return lines


def audit_detection(
    pdf: Path,
    formulas: Path,
    first_page: int = 1,
    crops_dir: Path | None = None,
) -> DetectionAudit:
    """Run the extractor on a PDF in memory and collect the findings D1 to D5.

    Args:
        pdf: The PDF.
        formulas: The formulas file.
        first_page: The first page to read, 1-based.
        crops_dir: Folder where the extractor's crop of every id is saved. None: not
            saved.

    Returns:
        The findings and the numbers of the report head.
    """
    doc = fitz.open(pdf)
    run = ExtractionRun()
    run.formulas.update(load_formulas(formulas))
    run.file_ids.update(run.formulas)
    file_values = dict(run.formulas)
    rec = Recorder()
    articles, _ = parse(pdf, run, first_page, crops_dir, observer=rec)
    spans = [(a.number, a.first_page, a.last_page) for a in articles]
    first = min((f for _, f, _ in spans), default=1)
    last = max((end for _, _, end in spans), default=doc.page_count)

    def art(pno: int) -> str:
        return '/'.join(n for n, start, end in spans if start <= pno <= end) or '?'

    F: dict[str, list[str]] = collections.defaultdict(list)

    # D1 rows with sub/superscripts left as plain text
    for r in rec.rows:
        if not first <= r['page'] <= last:
            continue
        refs = set(re.findall(r'\[\^(\d+)\]', r['text']))
        scripts = [
            (ro, t.strip())
            for ro, t in r['roles']
            if ro != 'norm'
            and t.strip()
            and not (ro == 'sup' and t.strip() in refs)
            and not re.search(r'[▼►◄]', t)
        ]
        if not scripts or (r['tf_called'] and r['tf']):
            continue
        if r['size'] < SMALL_PRINT:
            why = f'small print (< {SMALL_PRINT} pt), never classified'
        elif not r['tf_called']:
            why = 'row hosts an embedded formula, classifier not run'
        elif '[^' in r['text']:
            why = 'row has a footnote reference, classifier returns None'
        else:
            why = 'classified as prose'
        F[f'D1 sub/superscripts left as plain text: {why}'].append(
            f'p{r["page"]} Art. {art(r["page"])}: {r["text"].strip()[:150]}  scripts={scripts[:5]}'
        )

    # D2 dropped images, D3 overlapping regions
    for pno in range(max(first, first_page), last + 1):
        page = doc[pno - 1]
        ids, dropped = number_regions(page, pno, page_lines(page))
        ids = dict(ids)
        for box, inside, hit in dropped:
            F[
                'D2 image dropped: centre inside a formula region, mostly outside it'
            ].append(
                f'p{pno} Art. {art(pno)}: image {[round(v) for v in box]} only {inside:.0%} inside '
                f'region {[round(v) for v in hit]}  (look: --show {pno}:{int(box.y0) - 30}-{int(box.y1) + 30})'
            )
        rects = sorted(ids.items(), key=lambda kv: kv[1].y0)
        for i, (a, ra) in enumerate(rects):
            for b, rb in rects[i + 1 :]:
                inter = ra & rb
                small = min(ra.get_area(), rb.get_area())
                if inter.is_empty or not small or inter.get_area() / small <= 0.5:
                    continue
                va, vb = (
                    file_values.get(a, '(no LaTeX)'),
                    file_values.get(b, '(no LaTeX)'),
                )
                verdict = (
                    'same LaTeX, shown twice'
                    if va == vb
                    else "one is '-'"
                    if '-' in (va, vb)
                    else 'different LaTeX'
                )
                F['D3 overlapping formula regions'].append(
                    f'{a} / {b} [Art. {run.formula_article.get(a, art(pno))}] {verdict}: {va[:80]!r} | {vb[:80]!r}'
                )

    # D4 tables
    for t in rec.tables_found:
        if t['small'] or t['math_font']:
            F['D4 table with sub/superscript spans or math fonts'].append(
                f'p{t["page"]} y={t["y"]} Art. {art(t["page"])}: small={t["small"]} math_font={t["math_font"]}'
            )
        else:
            F['D4 table with math signs only (usually renders fine)'].append(
                f'p{t["page"]} y={t["y"]} Art. {art(t["page"])}: {t["math_signs"]}'
            )

    # D5 unreviewed drafts
    for fid in sorted(run.drafts, key=fid_key):
        if fid in run.auto:
            F[
                'D5 text formula without a formulas-file entry (uses the automatic draft)'
            ].append(
                f'{fid} [Art. {run.formula_article.get(fid, "?")}]: {run.drafts[fid][:120]}'
            )
        elif file_values.get(fid) == run.drafts[fid]:
            F[
                'D5 text formula identical to its automatic draft (never reviewed?)'
            ].append(
                f'{fid} [Art. {run.formula_article.get(fid, "?")}]: {run.drafts[fid][:120]}'
            )

    head = (
        f'{len(articles)} articles (pages {first}-{last}), {len(rec.rows)} rows, '
        f'{len(run.seen)} ids seen, {len(run.drafts)} text-formula drafts'
    )
    return DetectionAudit(F, head, file_values, run.drafts, run.formula_article)


def write_detection_report(
    audit: DetectionAudit,
    out: Path,
) -> None:
    """Write ``detection.txt`` and ``detection.json``.

    Args:
        audit: The result of ``audit_detection``.
        out: Output folder, which must exist.
    """
    F = audit.findings
    with (out / 'detection.txt').open('w', encoding='utf-8') as fh:
        fh.write(audit.head + '\n')
        for cat in sorted(F):
            fh.write(f'\n## {cat}: {len(F[cat])}\n')
            fh.writelines(f'  {x}\n' for x in F[cat])
    (out / 'detection.json').write_text(
        json.dumps(
            {
                'findings': F,
                'file_values': audit.file_values,
                'drafts': audit.drafts,
                'formula_article': audit.formula_article,
            },
            ensure_ascii=False,
            indent=1,
        ),
        encoding='utf-8',
    )
