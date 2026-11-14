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
python .claude/skills/onboard-regulation/scripts/extract_regulation_articles.py PDF OUTDIR \
    --regulation "Regulation (EU) No 575/2013" --short CRR
    [--formulas FILE] [--crops-dir DIR] [--draft-text-formulas] [--review PATH] [--dry-run]

Requires PyMuPDF (``pip install pymupdf``).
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
from pymupdf.table import extract_cells

# Shared vault helpers live in .claude/lib/vault_lib.py (read its docstring
# before changing them): the article file name convention.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "lib"))
from vault_lib import article_stem, kebab, utf8_stdout

# --------------------------------------------------------------------------
# Patterns
# --------------------------------------------------------------------------
# "Regular expressions" (the re.compile(...) lines) are text patterns used to
# recognise things, e.g. "a line that says CHAPTER followed by a number".

# the page header line, e.g. "02013R0575 — EN — 01.01.2027 — ..."
HEADER_RE = re.compile(r"^\d{5}[A-Z]\d{4}\s+—\s+[A-Z]{2}\s+—")
# amendment markers: "▼M8" = text below was changed by amending act M8,
# "◄" = end of the changed text
MARKER_RE = re.compile(r"[▼►]\s*([A-Z]\d*)")
# a marker that is a bold span of its own in a table cell ("**►M17** "), removed with its asterisks
BOLD_MARKER_RE = re.compile(r"\*\*\s*[▼►]\s*[A-Z]\d*\s*\*\*\s*")
MARKER_END_RE =re.compile(r"\s*◄")
MARGIN_X = 100  # text left of this x is the amendment-marker margin
CENTRED_MIN_X = 150  # centred headings start right of this x

# Patterns for the structural headings: PART ONE, TITLE II, CHAPTER 3,
# Section 1, Sub-section 2, Article 92a, and ANNEX I (where reading stops).
ORDINALS = (
    "ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE TEN ELEVEN TWELVE".split()
)
PART_RE = re.compile(r"^PART\s+((?:%s)(?:\s?[A-Z])?)$" % "|".join(ORDINALS))
TITLE_RE = re.compile(r"^TITLE\s+([IVXL]+[A-Za-z]?)$")
CHAPTER_RE = re.compile(r"^CHAPTER\s+(\d+[a-z]?)$")
# Section headings are often letter-spaced ("S e c t i o n 1"), so they are
# matched on text with all whitespace removed.
SECTION_RE = re.compile(r"^Section(\d+[a-z]?)$")
SUBSECTION_RE = re.compile(r"^Sub-?[Ss]ection(\d+[a-z]?)$")
ARTICLE_RE = re.compile(r"^Article(\d+[a-z]*)$")
ANNEX_RE = re.compile(r"^ANNEX\s*[IVXL]+$")

LEVELS = ["part", "title", "chapter", "section", "sub_section"]


# --------------------------------------------------------------------------
# Data structures
# --------------------------------------------------------------------------
# A "dataclass" is a simple container that groups related values together,
# like a row in a spreadsheet with named columns.


@dataclass
class Row:
    """One visual line of a page (spans sharing a baseline)."""

    page: int      # page number
    y: float       # vertical position on the page
    x0: float      # where the line starts horizontally
    size: float    # font size (small size = footnote, for example)
    text: str      # the text of the line
    bold: bool     # all bold? (heading names are bold)
    italic: bool   # all italic? ("Article 12" headings are italic)
    markers: list[str] = field(default_factory=list)  # amendment codes found on the line
    is_table: bool = False  # True for tables and standalone formulas (kept as separate blocks)
    y_end: float | None = None  # bottom baseline for multi-line rows
    fid: str | None = None  # formula id when the row is a transcribed formula
    numbered: bool = False  # starts with a paragraph number printed as its own span, set apart from the text

    @property
    def compact(self) -> str:
        # the text with all spaces removed ("S e c t i o n 1" -> "Section1")
        return re.sub(r"\s+", "", self.text)

    @property
    def centred(self) -> bool:
        # headings are centred, so they start far from the left edge
        return self.x0 > CENTRED_MIN_X


@dataclass
class Article:
    """Everything collected for one article while reading the PDF."""
    number: str  # e.g. "92a"
    # heading = article title; context = the part/title/chapter it sits in;
    # blocks = its paragraphs, tables and formulas, in order
    heading: str = ""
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
    """True when the line opens with a paragraph number ("6.") printed as its
    own span, set well apart from the text that follows (about 20 pt)."""
    sp = sorted((s for s in spans if s["text"].strip()), key=lambda s: s["bbox"][0])
    if len(sp) < 2 or not re.fullmatch(r"\d+\.", sp[0]["text"].strip()):
        return False
    return sp[1]["bbox"][0] - sp[0]["bbox"][0] > 15


def _span_text(spans: list[dict]) -> str:
    """Join spans, turning bracketed superscript numbers into [^n] refs."""
    out = ""
    prev_x1 = None
    for s in spans:
        t = s["text"]
        if prev_x1 is not None and s["bbox"][0] - prev_x1 > 1.0:
            if out and not out.endswith(" ") and not t.startswith(" "):
                out += " "
        if s["flags"] & 1 and t.strip():  # superscript
            t = "\x00" + t.strip() + "\x00"
        out += t
        prev_x1 = s["bbox"][2]
    out = re.sub(r"\(\s*\x00(\d+)\x00\s*\)", r"[^\1]", out)
    out = re.sub(r"\x00([^\x00]*)\x00", r"^\1", out)
    return out


LETTER_SPACED_RE = re.compile(r"^\s*(\S ){2,}\S\s*$")


def _chars_text(span: dict) -> str:
    """Text of a rawdict span, collapsing letter-spaced headings.

    ``S e c t i o n  2`` is printed as letters separated by spaces; real word
    breaks are recognisable as wider gaps between characters.
    """
    chars = span["chars"]
    text = "".join(c["c"] for c in chars)
    if not LETTER_SPACED_RE.match(text):
        return text
    gaps = []
    for a, b in zip(chars, chars[1:]):
        if a["c"] == " ":
            gaps.append(b["bbox"][0] - a["bbox"][0])
    if not gaps:
        return text
    base = sorted(gaps)[len(gaps) // 2]
    out = ""
    for a, b in zip(chars, chars[1:] + [None]):
        if a["c"] != " ":
            out += a["c"]
        elif b is not None and b["bbox"][0] - a["bbox"][0] > base * 1.6:
            out += " "
    return out


def _is_formula_font(font: str) -> bool:
    # text printed in these fonts is math that cannot be read as normal text
    return font.startswith(("TeX_", "EUAlbertina"))


# Shared "notebooks" filled in while the script runs, used for the final report.
# formula id -> LaTeX, loaded from --formulas; ids are "p<page>-formula-<n>"
FORMULAS: dict[str, str] = {}
MISSING: list[str] = []
FORMULA_ARTICLE: dict[str, str] = {}  # formula id -> article it was placed in
AUTO: set[str] = set()  # text-formula ids that used the automatic draft
SEEN: set[str] = set()  # formula ids found in the PDF during this run
FILE_IDS: set[str] = set()  # formula ids read from the --formulas file


def latex_display(fid: str) -> str:
    """Return what to put in the article for formula `fid`: the LaTeX from the
    formulas file, or a "not transcribed yet" note if there is none."""
    SEEN.add(fid)
    tex = FORMULAS.get(fid)
    if tex is None:
        MISSING.append(fid)
        return f"<!-- formula {fid}: LaTeX not transcribed yet -->"
    if tex == "-":  # piece of a formula transcribed under a neighbouring id
        return ""
    if tex.startswith("md:"):  # formula mixed with words: markdown with $...$
        return tex[3:].strip()
    return f"$$\n{tex.strip()}\n$$"


def load_row_fingerprints(path: Path) -> tuple[dict[str, str], int]:
    """Read the ``# row: <text>`` fingerprints of a formulas file.

    ``--draft-text-formulas`` writes the plain text of the row a text id
    (``p<page>-text-<n>``) was drafted for, as a comment directly under its
    ``=== <id>`` line. Returns ``(id -> fingerprint, number of text ids in the
    file without one)``. ``load_formulas`` ignores these lines, so values do
    not change. Not read for ``.json`` files.
    """
    if path.suffix == ".json":
        return {}, 0
    out: dict[str, str] = {}
    texts: set[str] = set()
    fid = None
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^===\s*(\S+)\s*$", line)
        if m:
            fid = m.group(1)
            if "-text-" in fid:
                texts.add(fid)
        elif fid and line.startswith("# row:"):
            out[fid] = " ".join(line[len("# row:"):].split())
    return out, len(texts - set(out))


def report_drift(path: Path | None) -> None:
    """Warn about text ids whose row changed since the formulas file was made.

    Text ids are positional, so a new text formula on a page shifts the later
    ids and their entries would silently apply to other rows. Compare each
    stored fingerprint with the row the id points at in this run.
    """
    if not path or not path.exists():
        return
    stored, nofp = load_row_fingerprints(path)
    by_row: dict[tuple[int, str], str] = {}
    for fid, row in ROW_TEXT.items():
        by_row[(int(fid.split("-")[0][1:]), row)] = fid
    moved = []
    for fid in sorted(stored, key=fid_key):
        if fid in ROW_TEXT and stored[fid] != ROW_TEXT[fid]:
            moved.append(fid)
    if moved:
        print(f"WARNING: {len(moved)} text ids now point at a different row (ids shifted?):")
        for fid in moved:
            page = int(fid.split("-")[0][1:])
            new_id = by_row.get((page, stored[fid]))
            print(f"  {fid}: file row: {stored[fid]!r}; PDF row now: {ROW_TEXT[fid]!r}"
                  + (f" -> now {new_id}" if new_id else ""))
    if nofp:
        print(f"{nofp} text ids in the formulas file have no '# row:' fingerprint "
              "(drift cannot be checked for them)")


def load_formulas(path: Path) -> dict[str, str]:
    """Read a formula file.

    Format: a line ``=== <id>`` followed by the LaTeX (one or more lines)
    for that id. A value starting with ``md:`` is markdown that mixes words
    and inline ``$...$`` math, used when a crop holds text around the math.
    A value of ``-`` means the crop is part of a formula transcribed under a
    neighbouring id (for example one case of a piecewise definition).
    Lines starting with ``#`` are comments anywhere in the file, so a value
    never starts a line with ``#``. A ``.json`` file mapping ids to LaTeX is
    also accepted.
    """
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".json":
        return json.loads(text)
    out: dict[str, str] = {}
    fid = None
    buf: list[str] = []
    for line in text.splitlines():
        m = re.match(r"^===\s*(\S+)\s*$", line)
        if m:
            if fid:
                out[fid] = "\n".join(buf).strip()
            fid, buf = m.group(1), []
        elif line.startswith("#"):
            continue
        elif fid:
            buf.append(line)
    if fid:
        out[fid] = "\n".join(buf).strip()
    return {k: v for k, v in out.items() if v}



def formula_regions(lines: list) -> list[fitz.Rect]:
    """Group lines typeset with math fonts (plus lines overlapping them
    vertically) into formula regions.

    In plain words: find the lines printed in math fonts, then draw a box
    around each formula (including any normal-font lines that stick into it),
    so the box can later be saved as a picture. Regions that mostly overlap
    (one formula split into two bands) are merged."""
    # lines that contain at least some math-font text
    seeds = [box for box, spans in lines
             if any(_is_formula_font(s["font"]) and s["text"].strip() for s in spans)]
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
        band = [(b, sp) for b, sp in lines
                if b.y0 >= y0 - 0.5 and b.y1 <= y1 + 0.5 and b.x0 >= MARGIN_X]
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
                if not inter.is_empty and inter.get_area() > 0.5 * min(a.get_area(), b.get_area()):
                    regions[i] = a | b
                    del regions[j]
                    merged = True
                    break
            if merged:
                break
    return regions


# --------------------------------------------------------------------------
# Formulas set in ordinary fonts
# --------------------------------------------------------------------------
# Some formulas are printed with the normal text font: standalone formulas
# (often in italics), "where:" definitions such as "H i = the total amount"
# (with "i" as a smaller subscript span) and symbols with subscripts inside
# running text. They are converted to LaTeX: a draft is built from the spans
# (smaller spans become sub- or superscripts) and stored under an id
# "p<page>-text-<n>" in the formulas file, where it can be corrected.

TEX_SYMBOLS = {
    "·": r"\cdot", "•": r"\cdot", "×": r"\times", "–": "-", "−": "-", "—": "-",
    "≤": r"\leq", "≥": r"\geq", "≠": r"\neq", "∈": r"\in", "√": r"\sqrt",
    "%": r"\%", "{": r"\{", "}": r"\}", "∞": r"\infty", "±": r"\pm",
    "…": r"\ldots", "α": r"\alpha", "β": r"\beta", "γ": r"\gamma",
    "δ": r"\delta", "ε": r"\varepsilon", "θ": r"\theta", "λ": r"\lambda",
    "μ": r"\mu", "ρ": r"\rho", "σ": r"\sigma", "ψ": r"\psi", "Δ": r"\Delta",
    "Σ": r"\sum", "∑": r"\sum", "&": r"\&", "#": r"\#", "_": r"\_",
    "\u0387": r"\cdot", "є": r"\epsilon", "‘": "", "’": "'",
}
TEX_FUNCS = {"max", "min", "ln", "exp", "log"}
TOKEN_RE = re.compile(r"\d+(?:[.,]\d+)*|[A-Za-z][A-Za-z'’]*(?:-[A-Za-z]+)*|\s+|.")
WORD_RE = re.compile(r"[A-Z]?[a-z]{2,}(?:-[A-Za-z]+)*|[a-z]{2,}")
INWORD_DASH_RE = re.compile(r"(?<=[A-Za-z]{2})[–—](?=[A-Za-z]{2})")  # "csr–unhedged"
DRAFTS: dict[str, str] = {}  # text-formula id -> automatic LaTeX draft
ROW_TEXT: dict[str, str] = {}  # text-formula id -> plain text of its row(s), the fingerprint


def tex_from_text(text: str, script: bool = False) -> str:
    """LaTeX for a run of plain characters: words become \text{}, symbols
    are mapped to LaTeX commands, decimal commas are protected. In sub- and
    superscripts (script=True) short lowercase tokens stay symbols.

    A dash with no space around it between two words of at least two letters
    is a hyphen inside one word ("csr–unhedged" -> \text{csr-unhedged}). A
    dash between single letters ("D–K") or with spaces stays a minus: code
    cannot tell "Risk – weighted" from "gross loss – recovery".
    """
    text = INWORD_DASH_RE.sub("-", text)
    out: list[str] = []
    words: list[str] = []

    def flush():
        if words:
            out.append(r"\text{" + " ".join(words) + "}")
            words.clear()

    for tok in TOKEN_RE.findall(text):
        if tok.isspace():
            continue
        if tok in TEX_SYMBOLS:
            flush()
            out.append(TEX_SYMBOLS[tok])
            continue
        if tok[0].isalpha():
            if tok.lower() in TEX_FUNCS:
                flush()
                out.append("\\" + tok.lower())
            elif script and tok.islower() and len(tok) <= 3:
                flush()
                out.append(tok)
            elif WORD_RE.fullmatch(tok) or "-" in tok:
                words.append(tok)
            else:
                flush()
                out.append(tok)
            continue
        flush()
        if tok[0].isdigit():
            out.append(tok.replace(",", "{,}"))
        else:
            out.append(TEX_SYMBOLS.get(tok, tok))
    flush()
    return " ".join(out)


def _span_roles(spans: list[dict]) -> list[tuple[str, str]]:
    """Split a row into (role, text) parts: norm, sub or sup.

    A script span clearly smaller than the script span before it is a nested
    level, with role sub2 or sup2: S with subscript t and sub-subscript k
    (three font sizes) becomes S_{t_{k}}, not S_{t k}. Callers that only ask
    whether a part is "norm" are not affected.
    """
    spans = [s for s in spans if s["text"].strip()]
    if not spans:
        return []
    main = max(s["size"] for s in spans)
    base = sorted(s["bbox"][3] for s in spans if s["size"] >= main * 0.8)
    base_y1 = base[len(base) // 2]
    parts: list[tuple[str, str]] = []
    last_script = 0.0  # size of the previous script span
    for s in sorted(spans, key=lambda s: s["bbox"][0]):
        role = "norm"
        if s["size"] < main * 0.8:
            role = "sup" if s["bbox"][3] < base_y1 - 2 else "sub"
        prev = parts[-1][0] if parts else ""
        if role != "norm" and prev.rstrip("2") == role:
            if prev == role and s["size"] < last_script * 0.8:
                parts.append((role + "2", s["text"]))  # nested level
            else:
                parts[-1] = (prev, parts[-1][1] + s["text"])
        else:
            parts.append((role, s["text"]))
        if role != "norm":
            last_script = s["size"]
    return parts


def _script_open(role: str) -> str:
    return "_{" if role.startswith("sub") else "^{"


def tex_from_parts(parts: list[tuple[str, str]]) -> str:
    out = ""
    for role, t in parts:
        if role == "norm":
            out += " " + tex_from_text(t)
        elif role.endswith("2") and out.endswith("}"):
            # nested level inside the script just written: S_{t} -> S_{t_{k}}
            out = out[:-1] + _script_open(role) + tex_from_text(t, True) + "}}"
        else:
            out = out.rstrip() + _script_open(role) + tex_from_text(t, True) + "}"
    out = re.sub(r"\s+", " ", out).strip()
    # a full-size star after a symbol is a superscript: "t * = 0,25"
    out = re.sub(r"(?<=[A-Za-z}])\s\*(?=\s*(?:=|$|\)|,|;))", "^{*}", out)
    return out


def md_from_parts(parts: list[tuple[str, str]]) -> str:
    """Prose with inline math: a word followed by a sub/superscript becomes
    $word_{sub}$; the rest stays plain text."""
    out = ""
    for role, t in parts:
        if role == "norm":
            out += t
            continue
        m = re.search(r"\}\$\s*$", out)
        if role.endswith("2") and m:
            # nested level inside the script just written: $S_{t}$ -> $S_{t_{k}}$
            out = out[:m.start()] + _script_open(role) + tex_from_text(t, True) + "}}$ "
            continue
        script = _script_open(role) + tex_from_text(t, True) + "}"
        if re.search(r"\$\s*$", out):  # second script on the symbol just written
            out = re.sub(r"\$\s*$", "", out) + script + "$ "
            continue
        m = re.search(r"(\S+)\s*$", out)
        base = ""
        if m:
            base, out = m.group(1), out[:m.start()]
        lead = re.match(r"^[(\[‘'“]*", base).group(0)
        base = base[len(lead):]
        sym = tex_from_text(base) + _script_open(role) + tex_from_text(t, True) + "}"
        out += lead + "$" + sym + "$ "
    out = re.sub(r"\$\s+\$", " ", out)
    out = re.sub(r"[ \t]+", " ", out).strip()
    out = re.sub(r" ([,;.:)])", r"\1", out)
    return out


def _inline_fragment(tex: str) -> str:
    """Math fragment ending a sentence: keep brackets and punctuation outside
    the $...$, e.g. "( DF_{CCP} ) ;" -> "($DF_{CCP}$);"."""
    m = re.match(r"^\s*([(\[]?)\s*(.*?)\s*([)\]]?)\s*([;,.:]*)\s*$", tex)
    return f"{m.group(1)}${m.group(2)}${m.group(3)}{m.group(4)}"


def _split_math_punct(tex: str) -> tuple[str, str]:
    m = re.match(r"^(.*?)\s*([;,.:]*)$", tex)
    return m.group(1), m.group(2)


MINUS_CHARS = "–−"
# "sign = – 1 where ..." : a worded variable set to a signed number
_SIGNED_VALUE_RE = re.compile(r"^[–−+]\s?\d+\s+where\b")


def _worded_minus_definition(plain: str) -> str | None:
    """Draft for "worded name = expression" lines whose expression uses the
    printed minus sign, e.g. "supervisory duration factor = E – S" or
    "(a) attachment point = (N – 1) / Total Names;". Also "sign = – 1 where ...".
    Narrow on purpose: lowercase words on the left, no prose words, and a
    minus sign on the right between operands or as the sign of a number."""
    m = re.fullmatch(r"\s*(\([a-z]\)\s+)?([a-z]+(?: [a-z]+){0,3})\s*=\s*(\S.*?)\s*", plain)
    if not m:
        return None
    enum, left, right = m.group(1) or "", m.group(2), m.group(3)
    if _prose_words(left):
        return None
    if _SIGNED_VALUE_RE.match(right):
        # the line may hold several definitions: "sign = – 1 where ...; sign = + 1 where ..."
        value, _, rest = right.partition(" where")
        return f"md:{enum}${tex_from_text(left)} = {tex_from_text(value)}$ where{rest}"
    if _prose_words(right) or not any(c in right for c in MINUS_CHARS):
        return None
    if not re.search(r"[\w)]\s[–−]\s[\w(]", right):
        return None
    right, punct = _split_math_punct(right)
    return f"md:{enum}${tex_from_text(left)} = {tex_from_text(right)}${punct}"


# a symbol: one letter ("D", "p") or a short capital abbreviation ("LGD", "PD")
_SYM = r"(?:[A-Za-z]|[A-Z]{2,4})"
_NUM_VALUE = r"\d+(?:[.,]\d+)*(?: %| days)?"
_SYM_IS_RE = re.compile(rf"(where )?({_SYM}) is ((?:the|set by)\b.*)")
_SYM_VALUE_RE = re.compile(rf"(?<![\w$\\.])({_SYM}) = ({_NUM_VALUE}|[a-z]/[a-z])(?=[\s,;.)]|$)")
_SYM_WORDS_RE = re.compile(rf"({_SYM}) = ([a-z][a-z' -]*[;,.:]?)")
_WORDED_LEFT = r"[a-z]+(?:[ -][a-z]+){0,7}"
_WORDED_EXPR_RE = re.compile(r"(?:[A-Z][A-Za-z]*|\d+(?:[.,]\d+)*|[()/+*·-]|\s)+")
_EL_RE = re.compile(r"(" + _WORDED_LEFT + r") = ([A-Z]{1,3}) \[([a-z ]+)\] ([a-z ]+?)\.?")


def _num_tex(value: str) -> str:
    """LaTeX for a number with an optional unit: "0,25", "5 %", "10 days"."""
    num, _, unit = value.partition(" ")
    num = num.replace(",", "{,}")
    if unit == "%":
        return num + r"\,\%"
    return num + (r"\ \text{" + unit + "}" if unit else "")


def _plain_symbol_formula(plain: str) -> str | None:
    """Draft for rows of plain letters that are formulas or symbol definitions
    but have no sub/superscript, operator or italics (issue #16):
      "D is the detachment point ..."     -> "$D$ is the detachment point ..."
      "(b) p = 1,5;", "if PD = 0, ..."    -> only symbol and value become math
      "k = a specific equity security;"   -> "$k$ = a specific equity security;"
      "capital ratio = 8 %."              -> "$\\text{capital ratio} = 8\\,\\%$."
      "(b) detachment point = N / Total Names;"
      "multiplier = the multiplication factor ..." -> "$\\text{multiplier}$ = ..."
    Narrow on purpose: the symbol is a letter or a short capital abbreviation,
    a worded left side has no prose words, so sentences like "It is ...",
    "A CCP shall ..." and "(a) it is ..." stay prose."""
    plain = " ".join(plain.split())
    m = _SYM_IS_RE.fullmatch(plain)
    if m:
        return f"md:{m.group(1) or ''}${m.group(2)}$ is {m.group(3)}"
    m = _EL_RE.fullmatch(plain)
    if m and not _prose_words(m.group(1)):
        return (f"md:$\\text{{{m.group(1)}}} = {m.group(2)}\\ \\text{{[{m.group(3)}]}}"
                f"\\ \\text{{{m.group(4)}}}$.")
    if _SYM_VALUE_RE.search(plain):
        return "md:" + _SYM_VALUE_RE.sub(
            lambda k: f"${k.group(1)} = {_num_tex(k.group(2))}$", plain)
    m = _SYM_WORDS_RE.fullmatch(plain)
    if m:
        return f"md:${m.group(1)}$ = {m.group(2)}"
    m = re.fullmatch(rf"(\([a-z]\) )?({_WORDED_LEFT}) = (\S.*?)", plain)
    if not m:
        return None
    enum, left, right = m.group(1) or "", m.group(2), m.group(3)
    # "for" is allowed in the name ("risk-weight floor for senior ... positions")
    if _prose_words(re.sub(r"\bfor\b", "", left)) or left.startswith("for "):
        return None
    body, punct = _split_math_punct(right)
    if re.fullmatch(_NUM_VALUE, body):
        return f"md:{enum}$\\text{{{left}}} = {_num_tex(body)}${punct}"
    if _WORDED_EXPR_RE.fullmatch(body) and re.search(r"[/*+·]", body):
        return f"md:{enum}${tex_from_text(left)} = {tex_from_text(body)}${punct}"
    words_left = left.split()
    if not enum and len(words_left) <= 2 and not _prose_words(left) and re.match(r"[a-z]", right) \
            and _prose_words(right) >= 1 and not re.search(r"[=$·×≤≥Σ]", right):
        return f"md:$\\text{{{left}}}$ = {right}"
    return None


def text_formula(spans: list[dict], text: str, size: float):
    """Classify a row written in ordinary fonts: the general rules first, then
    the worded minus definitions and the plain-letter rows that they leave as
    prose."""
    tf = _text_formula(spans, text, size)
    if tf is None and size >= 8.5 and "[^" not in text:
        plain = "".join(t for _, t in _span_roles(spans))
        wd = _worded_minus_definition(plain) or _plain_symbol_formula(plain)
        if wd:
            return "inline", wd
    return tf


def _text_formula(spans: list[dict], text: str, size: float):
    """Classify a row written in ordinary fonts by the general rules.

    Returns (kind, draft) with kind "display" (standalone formula, LaTeX) or
    "inline" (markdown with $...$), or None when the row is plain prose.
    """
    if "[^" in text:
        return None
    parts = _span_roles(spans)
    if not parts:
        return None
    # the CRR prints footnotes at 8.4 pt, but also some formula rows and
    # captions: below 8.5 pt only a row with a sub/superscript span counts
    # (footnote references are already excluded above, footnote lines have none)
    if size < 8.5 and all(role == "norm" for role, _ in parts):
        return None
    plain = "".join(t for _, t in parts)
    chars = [s for s in spans if s["text"].strip()]
    n = sum(len(s["text"].strip()) for s in chars) or 1
    italic = sum(len(s["text"].strip()) for s in chars if "Italic" in s["font"]) / n
    small = any(r != "norm" for r, _ in parts)
    has_eq = "=" in plain
    has_ops = any(c in "··•×≤≥Σ∑√∈≠±" for c in plain)

    words_all = [w for w in re.findall(r"[a-z]{3,}", plain) if w not in TEX_FUNCS]
    if small and not words_all:  # pure math
        # with "=" or an operator it is a formula; otherwise a fragment that
        # continues the formula above or ends a sentence ("... NICA_MA.")
        return ("display" if has_eq or has_ops else "cont"), tex_from_parts(parts)
    if has_eq and has_ops and _prose_words(plain) == 0 and len(plain.strip()) < 90:
        return "display", tex_from_parts(parts)  # e.g. "RiskPosition = δ · AdjNot · MF"

    # split the parts at the first "="
    left, right, seen = [], [], False
    for role, t in parts:
        if not seen and role == "norm" and "=" in t:
            a, _, b = t.partition("=")
            left.append((role, a))
            right.append((role, b))
            seen = True
        elif seen:
            right.append((role, t))
        else:
            left.append((role, t))
    left_norm = "".join(t for r, t in left if r == "norm").strip()
    right_text = "".join(t for _, t in right)
    words_right = [w for w in re.findall(r"[a-z]{3,}", right_text) if w not in TEX_FUNCS]

    # "symbol = definition" lines: the symbol becomes math, the words stay text
    if has_eq and 0 < len(left_norm) <= 30 and len(left_norm.split()) <= 4 \
            and not left_norm.startswith(("(", "‘", "'")) \
            and not re.search(r"\b[a-z]{4,}\b", left_norm) \
            and len(words_right) >= 2 and _prose_words(right_text) >= 1:
        rhs = md_from_parts(right) if any(r != "norm" for r, _ in right) else \
            re.sub(r"\s+", " ", right_text).strip()
        sym = re.sub(r"\s*\*\s*$", "^{*}", tex_from_parts(left))  # "E *" -> "E^{*}"
        return "inline", f"md:${sym}$ = {rhs}"

    if has_eq or has_ops:
        if _prose_words(plain) >= 2:  # a sentence containing math
            return ("inline", "md:" + md_from_parts(parts)) if small else None
        if italic > 0.6 or small:
            return "display", tex_from_parts(parts)
        if has_eq and len(words_right) < 2 and len(left_norm.split()) <= 4 \
                and not re.search(r"[a-z]{2,}", left_norm) and not left_norm.startswith("("):
            tex, punct = _split_math_punct(tex_from_parts(parts))
            return "inline", f"md:${tex}${punct}"
        return None
    if small:
        return "inline", "md:" + md_from_parts(parts)
    return None


# ("a" is left out: it is also a common variable name)
PROSE_WORDS = {"the", "of", "for", "which", "that", "with", "and", "in", "to", "an",
               "is", "as", "by", "where", "shall", "be", "are", "on", "or", "from", "at",
               "if", "its", "this", "under", "referred"}


GREEK_TEX = {"α": r"\alpha", "β": r"\beta", "γ": r"\gamma", "δ": r"\delta",
             "ε": r"\varepsilon", "θ": r"\theta", "λ": r"\lambda", "μ": r"\mu",
             "ρ": r"\rho", "σ": r"\sigma", "ψ": r"\psi", "Δ": r"\Delta"}
COMPARE_TEX = {"≤": r"\leq", "≥": r"\geq"}


def math_in_prose(text: str) -> str:
    """Wrap math left in running text in $...$: Greek letters (with a
    lowercase index, e.g. "ρkl"), square roots, "a × b" and comparisons."""
    if not re.search(r"[αβγδεθλμρσψΔ√×≤≥\u0387·]", text):
        return text
    text = re.sub(r"(\$[^$]+)\$ ?([<>≤≥]) ?(\d[\d,.]*|[A-Za-z]\b)",
                  lambda m: m.group(1) + " " + COMPARE_TEX.get(m.group(2), m.group(2))
                  + " " + m.group(3) + "$", text)
    parts = re.split(r"(\$[^$]*\$)", text)  # leave existing math alone
    for i in range(0, len(parts), 2):
        t = parts[i]
        t = re.sub(r"(?<![\w$\\])([αβγδεθλμρσψΔ])([a-z]{1,3})?(?![\w])",
                   lambda m: "$" + GREEK_TEX[m.group(1)]
                   + (f"_{{{m.group(2)}}}" if m.group(2) else "") + "$", t)
        t = re.sub(r"√(\d+)", r"$\\sqrt{\1}$", t)
        t = re.sub(r"\(\s*(\w+)\s*×\s*(\w+)\s*\)", r"$(\1 \\times \2)$", t)
        t = re.sub(r"\(\s*(\w+)\s*[·\u0387]\s*(\w+)\s*\)", r"$(\1 \\cdot \2)$", t)
        t = re.sub(r"(?<=\s)(\S+) ≤ (\S+) ≤ (?=\S)", r"\1 $\\leq \2 \\leq$ ", t)
        t = re.sub(r"(\b\w+) ([≤≥]) (\w+\b)",
                   lambda m: "$" + m.group(1) + " " + COMPARE_TEX[m.group(2)] + " " + m.group(3) + "$", t)
        parts[i] = t
    return "".join(parts)


def _prose_words(text: str) -> int:
    return sum(1 for w in re.findall(r"[A-Za-z]+", text) if w.lower() in PROSE_WORDS)


def _cell_with_scripts(lines: list[list[dict]]) -> str | None:
    """Rebuild a table cell from the spans of its PDF lines when it holds a
    sub- or superscript (a span smaller than the main size of the cell): the
    script becomes inline math on the token before it, as in text rows.
    Returns None when the cell has no such span. The PDF lines are joined with
    <br> as PyMuPDF does; a script that continues on the next line is merged."""
    lines = [[s for s in ln if s["text"].strip()] for ln in lines]
    lines = [ln for ln in lines if ln]
    if not lines:
        return None
    main = max(s["size"] for ln in lines for s in ln)
    if not any(s["size"] < main * 0.8 for ln in lines for s in ln):
        return None
    all_main = sorted(s["bbox"][3] for ln in lines for s in ln if s["size"] >= main * 0.8)
    parts: list[tuple[str, str]] = []
    for ln in lines:
        own = sorted(s["bbox"][3] for s in ln if s["size"] >= main * 0.8)
        base_y1 = (own or all_main)[len(own or all_main) // 2]
        lp: list[tuple[str, str]] = []
        for s in sorted(ln, key=lambda s: s["bbox"][0]):
            if s["size"] < main * 0.8:
                role = "sup" if s["bbox"][3] < base_y1 - 2 else "sub"
                text = s["text"].strip()
            else:
                role, text = "norm", s["text"]
            if lp and lp[-1][0] == role and role != "norm":
                lp[-1] = (role, lp[-1][1] + text)
            else:
                lp.append((role, text))
        if parts and parts[-1][0] != "norm" and parts[-1][0] == lp[0][0]:
            parts[-1] = (parts[-1][0], parts[-1][1] + lp[0][1])
            lp = lp[1:]
        elif parts:
            parts.append(("norm", "\n"))
        parts += lp
    md = md_from_parts(parts)
    return re.sub(r" ?\n ?", "<br>", md)


def table_markdown(t, all_lines) -> str:
    """t.to_markdown(), with the cells that hold sub- or superscripts rebuilt
    by _cell_with_scripts (the other cells stay as PyMuPDF wrote them)."""
    md = t.to_markdown().strip()
    for row in t.rows:
        for cell in row.cells:
            if cell is None:
                continue
            box = fitz.Rect(cell)
            cell_lines = [[s for s in ss
                           if box.contains(fitz.Point((s["bbox"][0] + s["bbox"][2]) / 2,
                                                      (s["bbox"][1] + s["bbox"][3]) / 2))]
                          for _, ss in all_lines]
            new = _cell_with_scripts(cell_lines)
            if new is None or "|" in new:
                continue
            old = extract_cells(t.textpage, cell, markdown=True)
            if not old:
                continue
            md = re.sub(r"(?<=\|)" + re.escape(old) + r"(?=\|)", lambda _m: new, md)
            old_header = old.replace("\n", "<br>")
            if old_header != old:
                md = re.sub(r"(?<=\|)" + re.escape(old_header) + r"(?=\|)", lambda _m: new, md)
    return md


def page_rows(page: fitz.Page, pno: int, image_dir: Path | None = None,
              image_prefix: str = "img") -> list[Row]:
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
    """
    # 1. Tables (PyMuPDF guesses them from the drawn lines).
    tables = []
    try:
        for t in page.find_tables().tables:
            if t.row_count >= 1 and t.col_count >= 2:
                tables.append(t)
    except Exception:  # table detection is best effort
        tables = []
    tboxes = [fitz.Rect(t.bbox) for t in tables]

    # 2. All text lines of the page, each as (box on the page, text pieces).
    all_lines = []
    for block in page.get_text("rawdict")["blocks"]:
        for line in block.get("lines", []):
            spans = []
            for s in line["spans"]:
                s = dict(s)
                s["text"] = _chars_text(s)
                if s["text"]:
                    spans.append(s)
            if not any(s["text"].strip() for s in spans):
                continue
            all_lines.append((fitz.Rect(line["bbox"]), spans))

    # 3. Formula areas: math-font areas plus embedded pictures.
    fregions = formula_regions(all_lines)
    # embedded raster images (in EUR-Lex texts these are mostly formulas); an
    # image already covered by a region is skipped only when its centre lies
    # inside that region (the padded regions touch images on the next line)
    for info in page.get_image_info():
        box = fitz.Rect(info["bbox"]) & page.rect
        centre = fitz.Point((box.x0 + box.x1) / 2, (box.y0 + box.y1) / 2)
        if box.width > 15 and box.height > 6 and box.x0 >= MARGIN_X - 10 \
                and not any(f.contains(centre) for f in fregions):
            fregions.append(box + (-2, -2, 2, 2))
    fregions.sort(key=lambda r: r.y0)
    # very small embedded images are single symbols inside a line of text;
    # they get their own ids so that the formula numbering above is kept
    sregions = []
    for info in page.get_image_info():
        box = fitz.Rect(info["bbox"]) & page.rect
        if not (box.width > 15 and box.height > 6) and box.width > 3 and box.height > 3 \
                and box.x0 >= MARGIN_X - 10 and not any(box.intersects(f) for f in fregions):
            sregions.append(box + (-1, -1, 1, 1))
    sregions.sort(key=lambda r: r.y0)
    region_ids = [(f"p{pno}-formula-{k}", fr) for k, fr in enumerate(fregions, 1)] + \
                 [(f"p{pno}-symbol-{k}", sr) for k, sr in enumerate(sregions, 1)]

    def inside(box: fitz.Rect, rects) -> bool:
        c = fitz.Point((box.x0 + box.x1) / 2, (box.y0 + box.y1) / 2)
        return any(r.contains(c) for r in rects)

    # keep only ordinary text: lines inside tables or formulas are handled separately
    raw_lines = [(b, s) for b, s in all_lines if not inside(b, tboxes) and not inside(b, fregions)]

    # a math-font symbol inside a line of ordinary text (transcribed as an
    # "md:" value) is put back into that line, at its horizontal position
    embedded: set[str] = set()  # ids of formulas put back into a text line
    for fid, fr in region_ids:
        val = FORMULAS.get(fid, "")
        if not val.startswith("md:") or "$$" in val or fr.height > 26:
            continue
        hosts = [b for b, _ in raw_lines
                 if b.y0 < fr.y1 - 2 and b.y1 > fr.y0 + 2 and (b.x1 <= fr.x0 + 2 or b.x0 >= fr.x1 - 2)]
        if not hosts:
            continue
        host = min(hosts, key=lambda b: abs((b.y0 + b.y1) / 2 - (fr.y0 + fr.y1) / 2))
        span = {"text": " " + val[3:].strip() + " ", "bbox": (fr.x0, host.y0, fr.x1, host.y1),
                "flags": 0, "size": 9.5, "font": "Formula", "formula_id": fid}
        raw_lines.append((fitz.Rect(fr.x0, host.y0, fr.x1, host.y1), [span]))
        embedded.add(fid)
        SEEN.add(fid)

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
    def _small_fragment(g) -> bool:
        sp = [s for _, ss in g for s in ss if s["text"].strip()]
        txt = "".join(s["text"] for s in sp).strip()
        return bool(sp) and max(s["size"] for s in sp) < 8 and len(txt) <= 15 \
            and all(b.x0 >= MARGIN_X for b, _ in g)

    def _band(g):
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
            if "formula_id" not in s:
                continue
            nxt = next((t for t in spans[i + 1:] if t["text"].strip()), None)
            if nxt is not None and "formula_id" not in nxt:
                val, after = s["text"].rstrip(), nxt["text"].lstrip()
                if val and after and val[-1] in ",;.:=" and after[0] == val[-1]:
                    s["text"] = val[:-1].rstrip() + " "
        text_spans = [s for s in spans if s["text"].strip()]
        full = "".join(s["text"] for s in text_spans).strip()
        if HEADER_RE.match(full):
            continue
        # strip margin markers (left of MARGIN_X)
        markers: list[str] = []
        body_spans = []
        for s in spans:
            if s["bbox"][0] < MARGIN_X:
                markers += [m for m in re.findall(r"[A-Z]\d*", s["text"])]
                continue
            body_spans.append(s)
        text = _span_text(body_spans)
        markers += MARKER_RE.findall(text)
        text = MARKER_RE.sub("", text)
        text = MARKER_END_RE.sub("", text)
        text = text.replace("◄", "").strip()
        main = [s for s in body_spans if s["text"].strip() and not s["flags"] & 1]
        if not text:
            if markers:
                rows.append(Row(pno, row_y, MARGIN_X, 0, "", False, False, markers))
            continue
        size = max(s["size"] for s in main) if main else 0
        host_fids = [sp['formula_id'] for sp in body_spans if 'formula_id' in sp]
        tf = text_formula(body_spans, text, size)
        if tf and host_fids:
            # a row hosting an embedded formula only gets the sub/superscripts
            # printed in ordinary fonts turned into inline math; the embedded
            # spans (their LaTeX) are kept as they are
            top = max(s["size"] for s in body_spans if s["text"].strip())
            has_script = any(s["size"] < top * 0.8 for s in body_spans
                             if s["text"].strip() and "formula_id" not in s)
            if tf[0] != "inline" or not has_script:
                tf = None
        if tf:
            markers += [m for m in MARKER_RE.findall(tf[1]) if m not in markers]
            draft = MARKER_RE.sub("", tf[1]).replace("◄", "")
            tf = (tf[0], re.sub(r"[ \t]{2,}", " ", draft).strip())
            box = fitz.Rect(row_box)
            for bx, _ in g:
                if bx.x0 >= MARGIN_X:
                    box |= bx
            bold = bool(main) and all("Bold" in s["font"] for s in main)  # e.g. a title
            text_units.append([row_y, tf[0], tf[1], box, markers, size, bold,
                               " ".join(text.split())])
            continue
        rows.append(Row(
            page=pno,
            y=row_y,
            x0=min(s["bbox"][0] for s in main) if main else g[0][0].x0,
            size=max(s["size"] for s in main) if main else 0,
            text=text,
            bold=bool(main) and all("Bold" in s["font"] for s in main),
            italic=bool(main) and all("Italic" in s["font"] for s in main),
            markers=markers,
            fid=host_fids[0] if host_fids else None,
            numbered=_starts_numbered(main),
        ))

    # 7. Tables become markdown tables ("| a | b |").
    for t, tb in zip(tables, tboxes):
        md = table_markdown(t, all_lines)
        # the codes go to amended_by; a marker set in bold is removed with
        # its "**" pair so no empty "****" stays in the cell
        tmarkers = MARKER_RE.findall(md)
        md = BOLD_MARKER_RE.sub("", md)
        md = MARKER_RE.sub("", md).replace("◄", "")
        md = md.replace("\xad<br>", "").replace("\xad", "")
        rows.append(Row(pno, tb.y0, tb.x0, 9.5, md, False, False, tmarkers,
                        is_table=True))

    # formulas typeset in math fonts (or embedded as images) cannot be
    # extracted as text; their LaTeX comes from the formulas file
    for fid, fr in region_ids:
        if image_dir is not None and fid in embedded:
            image_dir.mkdir(parents=True, exist_ok=True)
            page.get_pixmap(clip=fr, dpi=200).save(image_dir / f"{fid}.png")
        if fid in embedded:
            continue
        if image_dir is not None:
            image_dir.mkdir(parents=True, exist_ok=True)
            page.get_pixmap(clip=fr, dpi=200).save(image_dir / f"{fid}.png")
        md = latex_display(fid)
        if not md:
            continue
        val = FORMULAS.get(fid, "")
        inline = val.startswith("md:") and "$$" not in val
        rows.append(Row(pno, fr.y0 + 8, fr.x0, 9.5, md, False, False,
                        is_table=not inline, y_end=fr.y1 - 3, fid=fid))

    # formulas written in ordinary fonts: merge display lines that belong
    # to one formula, then look up the LaTeX (or use the automatic draft)
    merged: list[list] = []
    for u in text_units:
        prev = merged[-1] if merged else None
        if u[1] == "cont" and not (prev and prev[1] == "display"
                                   and u[0] - prev[8] < max(u[5], 8) * 1.6):
            u = [u[0], "inline", "md:" + _inline_fragment(u[2])] + u[3:]
        if prev and prev[1] == "display" and u[1] in ("display", "cont") \
                and u[0] - prev[8] < max(u[5], 8) * 1.6:
            prev[2] += " " + u[2]
            prev[3] |= u[3]
            prev[4] += u[4]
            prev[7] += " " + u[7]
            prev[8] = u[0]
        else:
            merged.append(u + [u[0]])
    for k, (y, kind, draft, box, markers, size, bold, plain, y_last) in enumerate(merged, 1):
        fid = f"p{pno}-text-{k}"
        DRAFTS[fid] = draft
        ROW_TEXT[fid] = plain
        if image_dir is not None:
            image_dir.mkdir(parents=True, exist_ok=True)
            page.get_pixmap(clip=box + (-4, -3, 4, 3), dpi=200).save(image_dir / f"{fid}.png")
        if fid not in FORMULAS:
            FORMULAS[fid] = draft
            AUTO.add(fid)
        md = latex_display(fid)
        if not md:
            continue
        val = FORMULAS[fid]
        inline = val.startswith("md:") and "$$" not in val
        rows.append(Row(pno, y, box.x0, size, md, bold and inline, False, markers,
                        is_table=not inline, y_end=y_last, fid=fid))

    # 8. Put all rows in top-to-bottom order and tidy up.
    rows.sort(key=lambda r: r.y)
    # an inline formula row that ends with the mark that the next text row
    # starts with: keep one (the crop shows it, the PDF text has it too)
    for r, nxt in zip(rows, rows[1:]):
        if r.fid and not r.is_table and not nxt.is_table and not nxt.fid:
            val, after = r.text.rstrip(), nxt.text.lstrip()
            if val and after and val[-1] in ",;.:=" and after[0] == val[-1]:
                r.text = val[:-1].rstrip()
    # drop a tiny leftover (1-3 characters) right above a formula: it is
    # usually a stray piece of that formula
    k = 0
    while k < len(rows) - 1:
        r, nxt = rows[k], rows[k + 1]
        if not r.is_table and not r.fid and 0 < len(r.text.strip()) <= 3 \
                and nxt.fid and nxt.is_table and 0 <= nxt.y - r.y < 14:
            del rows[k]
            continue
        k += 1
    # a lone symbol printed slightly below the "= definition" line it
    # belongs to: move it in front of that line
    k = 1
    while k < len(rows):
        r, prev = rows[k], rows[k - 1]
        if not r.is_table and not prev.is_table and re.fullmatch(r"\$[^$]+\$", r.text.strip()) \
                and prev.text.startswith("= ") and 0 <= r.y - prev.y < 8:
            prev.text = r.text.strip() + " " + prev.text
            prev.fid = prev.fid or r.fid
            prev.markers += r.markers
            del rows[k]
            continue
        # a sub/superscript without base, just below a line that starts with
        # a symbol: attach it to that symbol
        m = re.match(r"^\$([_^]\{[^$]*\})\$\s*(.*)$", r.text.strip())
        if m and not prev.is_table and 0 <= r.y - prev.y < 10 \
                and re.match(r"^\$[^$]+\$", prev.text):
            close = prev.text.index("$", 1)
            script = m.group(1)
            if script.startswith("^") and re.search(r"\^\{[^{}]*(\{[^{}]*\})?[^{}]*\}$", prev.text[:close]):
                script = "_" + script[1:]  # the symbol already has its superscript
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


def split_footnotes(rows: list[Row], footnotes: dict) -> list[Row]:
    """Remove page-bottom footnotes from rows and store them in footnotes.

    A footnote is recognised as a small-font line near the left edge that
    starts with "[^n]". Following small lines are its continuation."""
    body: list[Row] = []
    current = None
    in_notes = False
    for r in rows:
        m = re.match(r"^\[\^(\d+)\]\s*(.*)", r.text)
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


def join_lines(a: str, b: str) -> str:
    """Glue two lines of one paragraph. A word broken by a hyphen at the end
    of a line ("capi-" + "tal") is joined without a space."""
    if not a:
        return b
    if a.endswith("\xad"):
        return a[:-1] + b
    if a.endswith("-") and len(a) > 1 and a[-2].isalpha():
        return a + b
    return a + " " + b


def clean(text: str) -> str:
    """Tidy spacing: remove invisible hyphens, double spaces and spaces
    before punctuation."""
    text = text.replace("\xad", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" +([,;.)])", r"\1", text)
    text = re.sub(r"\( +", "(", text)
    return text.strip()


def heading_kind(r: Row):
    """If the row is a heading, say which kind ("article", "chapter", ...)
    and its label; otherwise return None (a normal line of text)."""
    if r.is_table or not r.centred:
        return None
    t = r.text.strip()
    c = r.compact
    if r.italic and r.size >= 9 and (m := ARTICLE_RE.match(c)):
        return ("article", m.group(1))
    if ANNEX_RE.match(t.replace(" ", "")) or ANNEX_RE.match(t):
        return ("annex", t)
    if m := PART_RE.match(t):
        return ("part", "PART " + m.group(1))
    if m := TITLE_RE.match(t):
        return ("title", "TITLE " + m.group(1))
    if m := CHAPTER_RE.match(t):
        return ("chapter", "CHAPTER " + m.group(1))
    if m := SUBSECTION_RE.match(c):
        return ("sub_section", "Sub-section " + m.group(1))
    if m := SECTION_RE.match(c):
        return ("section", "Section " + m.group(1))
    return None


# --------------------------------------------------------------------------
# Main parse
# --------------------------------------------------------------------------


def parse(pdf: Path, first_page: int = 1, image_dir: Path | None = None,
          image_prefix: str = "img") -> tuple[list[Article], dict]:
    """Read the whole PDF and return the list of articles and the footnotes.

    First every page is turned into rows. Then the rows are read in order,
    like a person reading the document: headings update "where we are"
    (part, title, chapter...), "Article n" opens a new article, and the
    other rows are joined into paragraphs of the current article."""
    doc = fitz.open(pdf)
    footnotes: dict = {}
    rows: list[Row] = []
    for pno in range(first_page - 1, doc.page_count):
        page_r = split_footnotes(
            page_rows(doc[pno], pno + 1, image_dir, image_prefix), footnotes)
        rows.extend(page_r)

    # "where we are" in the regulation: e.g. part = "PART THREE", names = its heading text
    context = {k: None for k in LEVELS}
    names = {k: None for k in LEVELS}
    articles: list[Article] = []
    art: Article | None = None
    para = ""  # paragraph being built
    prev: Row | None = None
    pending_markers: list[str] = []

    def flush():
        # the current paragraph is finished: store it in the article
        nonlocal para
        if art is not None and para.strip():
            art.blocks.append(clean(para))
        para = ""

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
            if k == "annex":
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
                same_or_next = nxt.page == r.page or (not name_parts and nxt.page == r.page + 1)
                if nxt.bold and same_or_next and not heading_kind(nxt) and not nxt.is_table:
                    name_parts.append(nxt.text)
                    heading_markers += nxt.markers
                    i += 1
                    continue
                break
            name = clean(" ".join(name_parts))
            # residue of letter-spacing in names: "o f the" -> "of the"
            name = re.sub(r"\b([a-z]) ([a-z])\b", r"\1\2", name)
            if k == "article":
                art = Article(number=val, heading=name,
                              context={lv: (context[lv], names[lv]) for lv in LEVELS},
                              first_page=r.page, last_page=r.page)
                art.markers += pending_markers + heading_markers
                articles.append(art)
            else:
                idx = LEVELS.index(k)
                context[k], names[k] = val, name
                for lv in LEVELS[idx + 1:]:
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
            FORMULA_ARTICLE[r.fid] = art.number
        # footnote numbers restart on every page: make refs page-unique
        art.footnote_keys += [(r.page, n) for n in re.findall(r"\[\^(\d+)\]", r.text)]
        if not r.is_table:
            r.text = re.sub(r"\[\^(\d+)\]", rf"[^p{r.page}_\1]", r.text)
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
            if r.numbered or (ends in ".;:" and not r.text[:1].islower()):
                flush()
                para = r.text
            else:
                para = join_lines(para, r.text)
        elif (gap := r.y - (prev.y_end or prev.y)) > max(prev.size, r.size, 8) * 1.45 and not (
                re.search(r"[a-z,]$", para) and gap < max(prev.size, 8) * 2.6):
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


def yaml_str(s) -> str:
    return json.dumps(s, ensure_ascii=False)


def render(art: Article, footnotes: dict, args) -> str:
    """Build the full text of one article's markdown file: header block,
    "# Article n - title", the paragraphs, and the footnotes at the end."""
    # fm = frontmatter, the header block between "---" lines
    fm = [
        "---",
        f"regulation: {yaml_str(args.regulation)}",
        f"regulation_short: {yaml_str(args.short)}",
    ]
    if args.celex:
        fm.append(f"celex: {yaml_str(args.celex)}")
    if args.version_date:
        fm.append(f"consolidated_version: {yaml_str(args.version_date)}")
    tags = [kebab(args.short), "article"]
    for lv in LEVELS:
        val, name = art.context[lv]
        if val:
            fm.append(f"{lv}: {yaml_str(val)}")
            if name:
                fm.append(f"{lv}_name: {yaml_str(name)}")
            tags.append(kebab(val))
    fm.append(f"article: {yaml_str(art.number)}")
    fm.append(f"article_title: {yaml_str(art.heading)}")
    desc = f"{args.short} Article {art.number}"
    if art.heading:
        desc += f": {art.heading}"
    fm.append(f"description: {yaml_str(desc)}")
    fm.append("tags: [" + ", ".join(yaml_str(t) for t in tags) + "]")
    amended = sorted({m for m in art.markers if m != "B"},
                     key=lambda m: (m[0], int(m[1:] or 0)))
    if amended:
        fm.append("amended_by: [" + ", ".join(yaml_str(m) for m in amended) + "]")
    fm.append(f"source_file: {yaml_str(args.pdf.name)}")
    fm.append(f"pages: {yaml_str(f'{art.first_page}-{art.last_page}')}")
    fm.append("---")

    title = f"# Article {art.number}"
    if art.heading:
        title += f" - {art.heading}"
    body = "\n\n".join(art.blocks) if art.blocks else "_No text in source._"

    # Footnotes: renumber them 1, 2, 3 ... within the article
    # (in the PDF the numbering restarts on every page).
    notes = []
    labels: dict = {}
    for key in art.footnote_keys:
        if key in footnotes and key not in labels:
            labels[key] = str(len(labels) + 1)
            notes.append(f"[^{labels[key]}]: {clean(footnotes[key])}")

    def relabel(m):
        key = (int(m.group(1)), m.group(2))
        return f"[^{labels[key]}]" if key in labels else f"({m.group(2)})"
    body = re.sub(r"\[\^p(\d+)_(\d+)\]", relabel, body)
    out = "\n".join(fm) + "\n\n" + title + "\n\n" + body + "\n"
    if notes:
        out += "\n" + "\n".join(notes) + "\n"
    return out


def fid_key(fid: str):
    """Sort key for formula ids: page, then kind, then number (p5-formula-2 before p12-...)."""
    m = re.match(r"p(\d+)-(formula|symbol|text)-(\d+)$", fid)
    return (int(m.group(1)), m.group(2), int(m.group(3))) if m else (0, "", 0)


def write_review(path: Path, args) -> None:
    """Write a markdown page that renders every formula of the formula file.

    Formulas are grouped by the article they were placed in, in page order.
    Each entry shows the formula id, a link to the article and to the PDF
    page, the rendered formula and its LaTeX source, so that the rendering
    can be compared with the PDF.
    """
    import os

    path.parent.mkdir(parents=True, exist_ok=True)
    rel_out = Path(os.path.relpath(args.outdir, path.parent)).as_posix()
    rel_pdf = Path(os.path.relpath(args.pdf, path.parent)).as_posix()
    ids = sorted(FORMULAS, key=fid_key)

    # merged pieces ("-") are never placed: they belong to the previous id
    article_of: dict[str, str] = {}
    last = "?"
    for fid in ids:
        last = FORMULA_ARTICLE.get(fid, last)
        article_of[fid] = last

    lines = [
        "---",
        f"title: {yaml_str(args.short + ' formula review')}",
        f"description: {yaml_str('Rendered LaTeX of every formula in ' + args.pdf.name + ', for validation against the PDF')}",
        f"source_file: {yaml_str(args.pdf.name)}",
        f"formulas_file: {yaml_str(args.formulas.name if args.formulas else '')}",
        "---",
        "",
        f"# {args.short} formula review",
        "",
        "Generated by `.claude/skills/onboard-regulation/scripts/extract_regulation_articles.py --review`. Do not edit: "
        "fix a formula in the formulas file and rerun the script.",
        "",
        "For each formula: compare the rendering with the PDF page, then correct the "
        "LaTeX under the same id in the formulas file if needed.",
        "",
        f"Formulas: {len(ids)}, articles: {len(set(article_of.values()))}.",
        "",
    ]
    current = None
    for fid in ids:
        art = article_of[fid]
        if art != current:
            current = art
            stem = article_stem(args.short, art)
            lines += [f"## Article {art}", "", f"[{stem}]({rel_out}/{stem}.md)", ""]
        page = fid_key(fid)[0]
        tex = FORMULAS[fid].strip()
        lines += [f"### {fid}", "", f"[PDF page {page}]({rel_pdf}#page={page})", ""]
        if tex == "-":
            lines += ["_Part of the previous formula (transcribed under the previous id)._", ""]
            continue
        if tex.startswith("md:"):
            body = tex[3:].strip()
            lines += ["Text with math:", "", body, ""]
        else:
            lines += ["$$", tex, "$$", ""]
            body = tex
        lines += ["```latex", body, "```", ""]
    path.write_text("\n".join(lines), encoding="utf-8", newline="\n")


def main(argv=None) -> int:
    """Starting point: read the options, parse the PDF, write the files and
    print a summary of what still needs attention."""
    utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf", type=Path, help="EUR-Lex consolidated PDF")
    ap.add_argument("outdir", type=Path, help="output folder for article files")
    ap.add_argument("--regulation", required=True,
                    help='full name, e.g. "Regulation (EU) No 575/2013"')
    ap.add_argument("--short", required=True, help="short name, e.g. CRR")
    ap.add_argument("--celex", help="CELEX number of the consolidated text")
    ap.add_argument("--version-date", help="consolidated version date, YYYY-MM-DD")
    ap.add_argument("--first-page", type=int, default=1,
                    help="first PDF page to read, 1-based (default: 1), to skip a cover or contents")
    ap.add_argument("--dry-run", action="store_true", help="do not write article files (crops, drafts and the review page are still written)")
    ap.add_argument("--formulas", type=Path,
                    help="file mapping formula ids (e.g. p232-formula-1) to LaTeX")
    ap.add_argument("--crops-dir", type=Path,
                    help="folder where formula crops (PNG) are saved for transcription")
    ap.add_argument("--draft-text-formulas", action="store_true",
                    help="append automatic LaTeX drafts of formulas written in ordinary "
                         "fonts (ids p<page>-text-<n>) to the --formulas file, each "
                         "with a '# row:' fingerprint used to warn about shifted ids")
    ap.add_argument("--review", type=Path,
                    help="write a markdown page rendering every transcribed formula, "
                         "grouped by article, for visual validation")
    args = ap.parse_args(argv)

    # infer CELEX / version date from the EUR-Lex file name when not given
    m = re.match(r"CELEX_(\d{5}[A-Z]\d{4})-(\d{4})(\d{2})(\d{2})", args.pdf.name)
    if m:
        args.celex = args.celex or m.group(1)
        args.version_date = args.version_date or f"{m.group(2)}-{m.group(3)}-{m.group(4)}"

    if args.formulas and args.formulas.exists():
        FORMULAS.update(load_formulas(args.formulas))
        FILE_IDS.update(FORMULAS)
    articles, footnotes = parse(args.pdf, args.first_page, args.crops_dir, kebab(args.short))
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
            print(f"warning: duplicate Article {art.number} (page {art.first_page}) "
                  f"written as {name}.md", file=sys.stderr)
        if not args.dry_run:
            (args.outdir / f"{name}.md").write_text(
                render(art, footnotes, args), encoding="utf-8", newline="\n")
    # Final report: formula ids in the file that no longer match the PDF,
    # automatic drafts, the review page, and formulas still without LaTeX.
    report_drift(args.formulas)
    stale = sorted(FILE_IDS - SEEN, key=fid_key)
    if stale:
        print(f"WARNING: {len(stale)} ids in the formulas file were not found in the PDF "
              "(ids renumbered or detection changed?): " + ", ".join(stale[:20])
              + (" ..." if len(stale) > 20 else ""))
    if AUTO:
        if args.draft_text_formulas and args.formulas:
            ids = sorted(AUTO, key=fid_key)
            with args.formulas.open("a", encoding="utf-8") as fh:
                fh.write("\n# Formulas written in ordinary fonts: automatic drafts "
                         f"added {today}, review against the PDF\n")
                for fid in ids:
                    fh.write(f"\n=== {fid}\n# row: {ROW_TEXT[fid]}\n{DRAFTS[fid]}\n")
            print(f"{len(ids)} text-formula drafts appended to {args.formulas}")
        else:
            print(f"{len(AUTO)} text formulas use automatic drafts "
                  "(add --draft-text-formulas to store them in the formulas file)")
    if args.review:
        write_review(args.review, args)
        print(f"formula review written to {args.review}")
    if MISSING:
        print(f"{len(set(MISSING))} formulas without LaTeX (see --crops-dir images): "
              + ", ".join(sorted(set(MISSING))[:20]) + (" ..." if len(set(MISSING)) > 20 else ""))
    empty = [a.number for a in articles if not a.blocks]
    print(f"{len(articles)} articles parsed, {len(footnotes)} footnotes"
          + ("" if args.dry_run else f", written to {args.outdir}"))
    if empty:
        print(f"articles with no body text: {', '.join(empty)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
