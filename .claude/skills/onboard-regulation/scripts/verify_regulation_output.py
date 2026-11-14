"""Check the article files produced by extract_regulation_articles.py.

Run it after every extraction, before the files replace anything in
``sources/``. It reports:

ERRORS (exit code 1)
  * missing frontmatter fields (regulation, article)
  * duplicate articles (files named ``...-article-<n>-2.md``)
  * formulas without LaTeX (``<!-- formula ... not transcribed -->``)
  * garbage glyphs from TeX math fonts (e.g. ``¼``, ``Ä``, ``þ``)
  * leftovers of the PDF layout: page headers, amendment markers, soft hyphens
  * an empty bold pair ``****``, left when an amendment marker set in bold is
    removed from a table cell
  * definition lines that lost their symbol (lines starting with ``= ``)
  * a definition sign that lost its symbol inside a line (``; = ``, ``: = ``,
    ``, = `` in plain text) and empty brackets ``()`` outside math
  * unbalanced ``$`` or braces in LaTeX
  * the same ``$$`` block twice in a row, with only blank lines between (one
    formula cropped twice)
  * a ``,`` ``;`` ``.`` ``:`` or ``=`` doubled at inline math (``$,,``, ``$ = =``)
  * brackets doubled around inline math (``($\left(...\right)$)``)
  * body lines starting with ``#`` other than the ``# Article`` title (also
    inside ``$$`` blocks), e.g. a formulas-file comment that leaked in

WARNINGS (to look at, may be legitimate)
  * math characters left in plain text (Greek letters, operators)
  * articles without a title or without text
  * gaps in the article numbering (deleted articles are normal)
  * paragraphs starting with a lowercase letter (possibly a wrong split)
  * articles missing structural fields that most articles have
  * a paragraph number ("6.") missing at the start of every line of an article
    but found inside a line (two paragraphs merged across a page break)

Usage
-----
python .claude/skills/onboard-regulation/scripts/verify_regulation_output.py banking-regulations-graph/sources/<regulation-folder>
"""

# --- What this script does, in plain words -------------------------------
# It is a quality check. It opens every article file of one regulation and
# looks for typical signs that the PDF-to-markdown conversion went wrong.
# It changes nothing; it only prints a report.
#   ERRORS   = almost certainly wrong, must be fixed.
#   WARNINGS = suspicious, worth a look, but may be fine.
# -------------------------------------------------------------------------

from __future__ import annotations

import argparse      # reads the options typed on the command line
import collections   # handy counting/grouping containers
import re            # pattern matching on text
import sys
from pathlib import Path

# Shared vault helpers live in .claude/lib/vault_lib.py (read its docstring
# before changing them): article file names and the header (frontmatter) reader.
# ARTICLE_FILE matches e.g. crr-article-92a.md; group 3 is set for a "-2"
# ending, which means a duplicate article.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "lib"))
from vault_lib import ARTICLE_FILE, parse_frontmatter, utf8_stdout

# Text patterns ("regular expressions") used by the checks:
# odd characters that appear when math fonts from the PDF are read as normal text
TEX_GARBAGE = re.compile(r"[¼½ÄÍÎþðÞâ]")
# PDF page header ("02013R0575 — EN —"), amendment arrows, invisible soft hyphen
LAYOUT = re.compile(r"\d{5}[A-Z]\d{4} — [A-Z]{2} —|[▼►◄]|\xad")
# math symbols that should normally be inside $...$ (LaTeX), not in plain text
MATH_LEFT = re.compile(r"[αβγδεθλμρσψΔΣ√≤≥∈×··]")
# a mark or sign doubled at inline math (``$,,``, ``$ = =``): the embedded
# formula value and the PDF text both hold it
DOUBLED_MARK = re.compile(r"\$([,;.:])\1|\$\s*=\s*=|=\s*=\s*\$")
# brackets doubled around inline math (``($\left(...\right)$)``): the crop
# shows brackets that are also printed as text
DOUBLED_BRACKET = re.compile(r"\(\$\\left\(|\\right\)\$\)|\[\$\\left\[|\\right\]\$\]")
# a definition sign right after a separator in plain text (``k; = the``): the
# symbol before it (an image or math crop) was dropped
LOST_SYMBOL = re.compile(r"[;:,] = ")
# empty brackets in plain text: a symbol that stood between them was dropped
EMPTY_BRACKETS = re.compile(r"\(\s*\)|\[\s*\]")
# header fields every article must have
REQUIRED = ["regulation", "article"]
# structure fields that most articles have
STRUCTURE = ["part", "title", "chapter"]


def braces_ok(tex: str) -> bool:
    """True if every "{" in a LaTeX formula has a matching "}".
    Escaped characters like "\\{" are skipped, since they are literal braces."""
    depth = 0  # how many "{" are currently open
    i = 0
    while i < len(tex):
        c = tex[i]
        if c == "\\":  # backslash: skip it and the next character
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth < 0:  # a "}" closes something that was never opened
                return False
        i += 1
    return depth == 0  # all opened braces were closed


def main(argv=None) -> int:
    utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path, help="folder with the article files")
    ap.add_argument("--examples", type=int, default=5, help="examples shown per check")
    args = ap.parse_args(argv)

    # Collect the article files.
    files = sorted(f for f in args.folder.glob("*.md") if ARTICLE_FILE.search(f.name))
    if not files:
        print(f"ERROR: no article files in {args.folder}")
        return 1

    # Problems are grouped by type: "type of problem" -> list of places.
    errors: dict[str, list[str]] = collections.defaultdict(list)
    warnings: dict[str, list[str]] = collections.defaultdict(list)
    numbers = []                              # article numbers found
    structure_count = collections.Counter()   # how many articles have part/title/chapter
    metas = {}

    # ---- Check each file ----
    for f in files:
        # Header as a dictionary, and the text below it.
        full = f.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(full)
        metas[f] = meta
        # The body is the end of the file, so the lines above it (the header)
        # are added to body line numbers to report real file line numbers.
        header_lines = full.count("\n") - body.count("\n")
        m = ARTICLE_FILE.search(f.name)
        numbers.append(int(m.group(1)))
        if m.group(3):  # name ends with "-2", "-3": same article extracted twice
            errors["duplicate article"].append(f.name)
        for key in REQUIRED:
            if not meta.get(key):
                errors[f"missing frontmatter field '{key}'"].append(f.name)
        for key in STRUCTURE:
            if meta.get(key):
                structure_count[key] += 1
        if not meta.get("article_title"):
            warnings["article without title"].append(f.name)
        if "_No text in source._" in body:
            warnings["article without text"].append(f.name)

        # Only the "# Article ..." title may start with "#". Checked before the
        # "$$" blocks are blanked, so comments leaked into a block are found too.
        for n, line in enumerate(body.split("\n"), header_lines + 1):
            if line.startswith("#") and not line.startswith("# Article "):
                errors["line starting with '#' (leaked comment?)"].append(
                    f"{f.name}:{n}: {line[:90]}")

        # Standalone formulas are written between "$$" lines. Check their braces,
        # then remove them so the line checks below look only at normal text.
        display = re.findall(r"\$\$\n(.*?)\n\$\$", body, flags=re.S)
        for tex in display:
            if not braces_ok(tex):
                errors["unbalanced braces in $$ block"].append(f"{f.name}: {tex[:60]}")
        # The same block twice with only blank lines between is one formula
        # cropped twice. A formula repeated in a later paragraph (Arts. 383q,
        # 383t) has text between the blocks and is fine.
        blocks = list(re.finditer(r"\$\$\n(.*?)\n\$\$", body, flags=re.S))
        for a, b in zip(blocks, blocks[1:]):
            if a.group(1).strip() and a.group(1) == b.group(1) and not body[a.end():b.start()].strip():
                line_no = header_lines + 1 + body.count("\n", 0, b.start())
                errors["same $$ block twice in a row"].append(f"{f.name}:{line_no}: {b.group(1)[:80]}")
        # Each block is replaced by as many empty lines as it had, so the line
        # numbers below still match the file.
        text = re.sub(r"\$\$\n.*?\n\$\$", lambda b: "\n" * b.group(0).count("\n"), body, flags=re.S)

        # Check the remaining text line by line.
        for n, line in enumerate(text.split("\n"), header_lines + 1):
            where = f"{f.name}:{n}: {line[:90]}"  # file:line: start of the line
            if "LaTeX not transcribed" in line:
                errors["formula without LaTeX"].append(where)
            if TEX_GARBAGE.search(line) and not line.startswith("|"):
                errors["TeX font garbage glyph"].append(where)
            if LAYOUT.search(line):
                errors["PDF layout leftover (header, marker, soft hyphen)"].append(where)
            if "****" in line:  # empty bold pair left by a removed marker
                errors["empty bold pair '****' (marker removed from bold text)"].append(where)
            if line.startswith("= "):  # "= the total amount" with the symbol lost
                errors["definition without symbol"].append(where)
            # Footnotes ("[^") are skipped for the rest.
            if line.startswith("[^"):
                continue
            # Inline math is "$...$", so "$" signs must come in pairs.
            if line.count("$") % 2:
                errors["odd number of $ on a line"].append(where)
            for tex in re.findall(r"\$([^$]+)\$", line):
                if not braces_ok(tex):
                    errors["unbalanced braces in inline math"].append(where)
                # A "|" inside inline math in a table row would split the cell.
                if line.startswith("|") and "|" in tex:
                    errors["'|' inside inline math in a table row"].append(where)
            # Table rows are skipped for the remaining checks.
            if line.startswith("|"):
                continue
            # Inline math replaced by "M": what is left is plain text only.
            masked = re.sub(r"\$[^$]*\$", "M", line)
            if LOST_SYMBOL.search(masked):
                errors["definition sign lost its symbol inside a line"].append(where)
            if EMPTY_BRACKETS.search(masked):
                errors["empty brackets outside math"].append(where)
            if DOUBLED_MARK.search(line):
                errors["doubled , ; . : or = at inline math"].append(where)
            if DOUBLED_BRACKET.search(line):
                errors["bracket doubled around inline math"].append(where)
            # Remove inline math and look for math symbols left in plain text.
            plain = re.sub(r"\$[^$]*\$", "", line)
            if MATH_LEFT.search(plain):
                warnings["math character in plain text"].append(where)
            # A paragraph starting in lowercase may be a sentence cut in two.
            if re.match(r"^[a-z]", line) and not line.startswith(("http", "where", "and ", "or ")):
                warnings["paragraph starts lowercase (possible wrong split)"].append(where)

        # A paragraph number missing at the start of every line of the article
        # but found inside a line: two paragraphs merged across a page break.
        starts = {int(x) for x in re.findall(r"^(\d{1,3})\. ", text, flags=re.M)}
        if starts:
            for n, line in enumerate(text.split("\n"), header_lines + 1):
                if line.startswith(("|", "[^")):
                    continue
                # the number follows a character that is no letter and no full
                # stop: an unpunctuated line end such as "Article 256" or "____"
                # ("Table 4. Risk ..." is just a sentence end)
                for mm in re.finditer(r"(?<=[^\sA-Za-z.]) (\d{1,3})\. (?=[A-Z])", line):
                    k = int(mm.group(1))
                    # a number that fits the sequence but never starts a line
                    # (a deleted paragraph leaves a gap, so k + 1 counts too)
                    if k not in starts and (k - 1 in starts or k + 1 in starts):
                        warnings["paragraph number inside a line (possible merged paragraphs)"].append(
                            f"{f.name}:{n}: ...{line[max(0, mm.start() - 30):mm.end() + 30]}")

    # ---- Checks across all files ----
    # If at least 80% of articles have e.g. a "chapter", the ones without are suspicious.
    for key in STRUCTURE:
        if 0 < structure_count[key] and structure_count[key] >= len(files) * 0.8:
            for f, meta in metas.items():
                if not meta.get(key):
                    warnings[f"no '{key}' although most articles have one"].append(f.name)

    # Missing numbers between the first and last article.
    present = set(numbers)
    gaps = [n for n in range(min(present), max(present) + 1) if n not in present]
    if gaps:
        warnings["gaps in article numbering (deleted articles are normal)"].append(
            ", ".join(map(str, gaps)))

    # ---- Print the report ----
    print(f"{len(files)} article files in {args.folder}, articles {min(present)} to {max(present)}")
    for title, bucket in (("ERRORS", errors), ("WARNINGS", warnings)):
        print(f"\n{title}: {sum(len(v) for v in bucket.values())}")
        for check, items in bucket.items():
            print(f"  {check}: {len(items)}")
            for item in items[:args.examples]:  # show only the first few examples
                print(f"      {item}")
    # Exit code 1 signals "errors found", 0 means "all good".
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
