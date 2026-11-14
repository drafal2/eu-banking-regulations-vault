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
  D6 self-check: pages where this script numbers the formula regions
     differently from the extractor (then D2 and D3 are not reliable)

Stale ids and ids without LaTeX are left out: the extractor prints both in
its own summary, and ``verify_regulation_output.py`` fails on the second.

Usage
-----
python .claude/skills/onboard-regulation/scripts/audit_formula_detection.py PDF --formulas FORMULAS --out <scratch-dir>
    [--crops] [--show 592:520-600 ...]

  --crops   also save the extractor's crop of every id to <out>/crops/<id>.png
  --show    save a strip of a page (page:y0-y1 in PDF points) with every
            formula region outlined in red, to <out>/show/; use it to look at
            a D2/D3 finding or any position in the PDF

Requires PyMuPDF. Exit code 0 always: the findings are for a person to judge.
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

# Shared vault helpers live in .claude/lib/ (see vault_lib.py docstring).
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "lib"))
from vault_lib import REPO_ROOT, utf8_stdout  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitz  # noqa: E402
import extract_regulation_articles as E  # noqa: E402

MATH_SIGNS = re.compile(r"[=±×·∙≤≥≠<>∑Σ√∈∞αβγδεθλμρσψΔ–−]")
SMALL_PRINT = 8.5  # _text_formula() never classifies rows below this size


# --- instrumentation: wrap extractor functions, record, return unchanged ----

class Recorder:
    def __init__(self) -> None:
        self.page = 0
        self.rows: list[dict] = []
        self.by_spans: dict[int, dict] = {}
        self.tables: list[dict] = []
        self.page_tables = None

    def install(self) -> None:
        orig_span_text, orig_tf, orig_rows = E._span_text, E.text_formula, E.page_rows
        orig_find = fitz.Page.find_tables
        rec = self

        def span_text(spans):
            text = orig_span_text(spans)
            sp = [s for s in spans if s["text"].strip()]
            entry = {"page": rec.page, "text": text,
                     "size": max((s["size"] for s in sp), default=0),
                     "roles": E._span_roles(spans) if sp else [],
                     "embedded": any("formula_id" in s for s in spans),
                     "tf_called": False, "tf": None}
            rec.rows.append(entry)
            rec.by_spans[id(spans)] = entry
            return text

        def text_formula(spans, text, size):
            res = orig_tf(spans, text, size)
            e = rec.by_spans.get(id(spans))
            if e is not None:
                e["tf_called"], e["tf"] = True, (list(res) if res else None)
            return res

        def find_tables(self_, *a, **k):
            rec.page_tables = orig_find(self_, *a, **k)
            return rec.page_tables

        def page_rows(page, pno, *a, **k):
            rec.page, rec.page_tables = pno, None
            rec.by_spans.clear()
            rows = orig_rows(page, pno, *a, **k)
            rec.record_tables(page, pno)
            return rows

        E._span_text, E.text_formula, E.page_rows = span_text, text_formula, page_rows
        fitz.Page.find_tables = find_tables

    def record_tables(self, page, pno) -> None:
        if self.page_tables is None:
            return
        raw = page.get_text("rawdict")["blocks"]
        for t in self.page_tables.tables:
            if not (t.row_count >= 1 and t.col_count >= 2):
                continue
            box = fitz.Rect(t.bbox)
            spans = []
            for b in raw:
                for ln in b.get("lines", []):
                    for s in ln["spans"]:
                        txt = "".join(c["c"] for c in s["chars"])
                        if txt.strip() and box.contains(fitz.Rect(s["bbox"]).tl + (1, 1)):
                            spans.append((s["size"], s["font"], txt))
            if not spans:
                continue
            main = max(sz for sz, _, _ in spans)
            small = [txt.strip() for sz, _, txt in spans if sz < main * 0.8 and not re.fullmatch(r"\(\d+\)", txt.strip())]
            texf = [txt.strip() for _, f, txt in spans if E._is_formula_font(f)]
            signs = [txt.strip() for _, _, txt in spans if MATH_SIGNS.search(txt)]
            if small or texf or signs:
                self.tables.append({"page": pno, "y": round(box.y0), "small": small[:12],
                                    "math_font": texf[:12], "math_signs": signs[:8]})


# --- formula regions, numbered exactly like page_rows() step 3 --------------

def page_lines(page):
    lines = []
    for b in page.get_text("rawdict")["blocks"]:
        for ln in b.get("lines", []):
            sp = [dict(s, text=E._chars_text(s)) for s in ln["spans"]]
            if any(s["text"].strip() for s in sp):
                lines.append((fitz.Rect(ln["bbox"]), sp))
    return lines


def regions(page, pno):
    """(id -> rect, dropped images) for one page; mirrors page_rows() step 3.

    An image is skipped (dropped) when its centre lies inside a region.

    Keep in step with page_rows(): the D6 self-check reports pages where the
    ids found here differ from the ids the extractor saw.
    """
    fr = E.formula_regions(page_lines(page))
    infos = [fitz.Rect(i["bbox"]) & page.rect for i in page.get_image_info()]
    dropped = []
    for box in infos:
        if box.width > 15 and box.height > 6 and box.x0 >= E.MARGIN_X - 10:
            centre = fitz.Point((box.x0 + box.x1) / 2, (box.y0 + box.y1) / 2)
            hit = [f for f in fr if f.contains(centre)]
            if not hit:
                fr.append(box + (-2, -2, 2, 2))
            else:
                inside = max((box & f).get_area() for f in hit) / box.get_area()
                if inside < 0.5:
                    dropped.append((box, inside, hit[0]))
    fr.sort(key=lambda r: r.y0)
    sr = []
    for box in infos:
        if not (box.width > 15 and box.height > 6) and box.width > 3 and box.height > 3 \
                and box.x0 >= E.MARGIN_X - 10 and not any(box.intersects(f) for f in fr):
            sr.append(box + (-1, -1, 1, 1))
    sr.sort(key=lambda r: r.y0)
    ids = {f"p{pno}-formula-{k}": r for k, r in enumerate(fr, 1)}
    ids.update({f"p{pno}-symbol-{k}": r for k, r in enumerate(sr, 1)})
    return ids, dropped


# --- report -----------------------------------------------------------------

def main(argv=None) -> int:
    utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--formulas", type=Path, required=True, help="formulas/<pdf-stem>.formulas.txt")
    ap.add_argument("--out", type=Path, required=True, help="scratch folder, outside the repository")
    ap.add_argument("--first-page", type=int, default=1)
    ap.add_argument("--crops", action="store_true", help="save the extractor's crop of every id")
    ap.add_argument("--show", nargs="*", default=[], metavar="PAGE:Y0-Y1",
                    help="save page strips with formula regions outlined")
    ap.add_argument("--examples", type=int, default=5, help="examples per code printed to the console")
    args = ap.parse_args(argv)

    out = args.out.resolve()
    if out == REPO_ROOT or REPO_ROOT in out.parents:
        ap.error("--out must be outside the repository (use the scratchpad)")
    out.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(args.pdf)

    if args.show:
        (out / "show").mkdir(exist_ok=True)
        for spec in args.show:
            m = re.fullmatch(r"(\d+):(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)", spec)
            if not m:
                ap.error(f"--show {spec}: expected PAGE:Y0-Y1")
            pno, y0, y1 = int(m.group(1)), float(m.group(2)), float(m.group(3))
            page = doc[pno - 1]
            ids, dropped = regions(page, pno)
            shape = page.new_shape()  # drawn on the in-memory page only; the PDF file is not saved
            for fid, r in ids.items():
                shape.draw_rect(r)
            shape.finish(color=(1, 0, 0), width=0.6)
            for box, _, _ in dropped:
                shape.draw_rect(box)
            shape.finish(color=(0, 0, 1), width=0.6)
            shape.commit()
            path = out / "show" / f"p{pno}-{int(y0)}-{int(y1)}.png"
            page.get_pixmap(clip=fitz.Rect(60, y0, page.rect.x1 - 30, y1), dpi=140).save(path)
            inside = [f for f, r in ids.items() if r.y1 > y0 and r.y0 < y1]
            print(f"{path}  regions (red): {', '.join(inside) or 'none'}; dropped images (blue): "
                  f"{sum(1 for b, _, _ in dropped if b.y1 > y0 and b.y0 < y1)}")
        return 0

    E.FORMULAS.update(E.load_formulas(args.formulas))
    E.FILE_IDS.update(E.FORMULAS)
    file_values = dict(E.FORMULAS)
    rec = Recorder()
    rec.install()
    articles, _ = E.parse(args.pdf, args.first_page, out / "crops" if args.crops else None)
    spans = [(a.number, a.first_page, a.last_page) for a in articles]
    first = min((f for _, f, _ in spans), default=1)
    last = max((l for _, _, l in spans), default=doc.page_count)

    def art(pno: int) -> str:
        return "/".join(n for n, f, l in spans if f <= pno <= l) or "?"

    F: dict[str, list[str]] = collections.defaultdict(list)

    # D1 rows with sub/superscripts left as plain text
    for r in rec.rows:
        if not first <= r["page"] <= last:
            continue
        refs = set(re.findall(r"\[\^(\d+)\]", r["text"]))
        scripts = [(ro, t.strip()) for ro, t in r["roles"] if ro != "norm" and t.strip()
                   and not (ro == "sup" and t.strip() in refs) and not re.search(r"[▼►◄]", t)]
        if not scripts or (r["tf_called"] and r["tf"]):
            continue
        if r["size"] < SMALL_PRINT:
            why = f"small print (< {SMALL_PRINT} pt), never classified"
        elif not r["tf_called"]:
            why = "row hosts an embedded formula, classifier not run"
        elif "[^" in r["text"]:
            why = "row has a footnote reference, classifier returns None"
        else:
            why = "classified as prose"
        F[f"D1 sub/superscripts left as plain text: {why}"].append(
            f"p{r['page']} Art. {art(r['page'])}: {r['text'].strip()[:150]}  scripts={scripts[:5]}")

    # D2 dropped images, D3 overlapping regions, D6 numbering self-check
    seen_by_page = collections.defaultdict(set)
    for fid in E.SEEN:
        m = re.match(r"p(\d+)-(formula|symbol)-", fid)
        if m:
            seen_by_page[int(m.group(1))].add(fid)
    for pno in range(max(first, args.first_page), last + 1):
        page = doc[pno - 1]
        ids, dropped = regions(page, pno)
        for box, inside, hit in dropped:
            F["D2 image dropped: centre inside a formula region, mostly outside it"].append(
                f"p{pno} Art. {art(pno)}: image {[round(v) for v in box]} only {inside:.0%} inside "
                f"region {[round(v) for v in hit]}  (look: --show {pno}:{int(box.y0) - 30}-{int(box.y1) + 30})")
        rects = sorted(ids.items(), key=lambda kv: kv[1].y0)
        for i, (a, ra) in enumerate(rects):
            for b, rb in rects[i + 1:]:
                inter = ra & rb
                small = min(ra.get_area(), rb.get_area())
                if inter.is_empty or not small or inter.get_area() / small <= 0.5:
                    continue
                va, vb = file_values.get(a, "(no LaTeX)"), file_values.get(b, "(no LaTeX)")
                verdict = ("same LaTeX, shown twice" if va == vb
                           else "one is '-'" if "-" in (va, vb) else "different LaTeX")
                F["D3 overlapping formula regions"].append(
                    f"{a} / {b} [Art. {E.FORMULA_ARTICLE.get(a, art(pno))}] {verdict}: {va[:80]!r} | {vb[:80]!r}")
        if seen_by_page[pno] - set(ids):
            F["D6 self-check: extractor ids this script did not number (update regions())"].append(
                f"p{pno}: {sorted(seen_by_page[pno] - set(ids))}")

    # D4 tables
    for t in rec.tables:
        if t["small"] or t["math_font"]:
            F["D4 table with sub/superscript spans or math fonts"].append(
                f"p{t['page']} y={t['y']} Art. {art(t['page'])}: small={t['small']} math_font={t['math_font']}")
        else:
            F["D4 table with math signs only (usually renders fine)"].append(
                f"p{t['page']} y={t['y']} Art. {art(t['page'])}: {t['math_signs']}")

    # D5 unreviewed drafts
    for fid in sorted(E.DRAFTS, key=E.fid_key):
        if fid in E.AUTO:
            F["D5 text formula without a formulas-file entry (uses the automatic draft)"].append(
                f"{fid} [Art. {E.FORMULA_ARTICLE.get(fid, '?')}]: {E.DRAFTS[fid][:120]}")
        elif file_values.get(fid) == E.DRAFTS[fid]:
            F["D5 text formula identical to its automatic draft (never reviewed?)"].append(
                f"{fid} [Art. {E.FORMULA_ARTICLE.get(fid, '?')}]: {E.DRAFTS[fid][:120]}")

    head = (f"{len(articles)} articles (pages {first}-{last}), {len(rec.rows)} rows, "
            f"{len(E.SEEN)} ids seen, {len(E.DRAFTS)} text-formula drafts")
    with (out / "detection.txt").open("w", encoding="utf-8") as fh:
        fh.write(head + "\n")
        for cat in sorted(F):
            fh.write(f"\n## {cat}: {len(F[cat])}\n")
            fh.writelines(f"  {x}\n" for x in F[cat])
    (out / "detection.json").write_text(json.dumps({
        "findings": F, "file_values": file_values, "drafts": E.DRAFTS,
        "formula_article": E.FORMULA_ARTICLE}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(head)
    for cat in sorted(F):
        print(f"{len(F[cat]):5d}  {cat}")
        for x in F[cat][: args.examples]:
            print(f"         {x[:150]}")
    if args.crops:
        print(f"crops: {out / 'crops'}")
    print(f"full report: {out / 'detection.txt'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
