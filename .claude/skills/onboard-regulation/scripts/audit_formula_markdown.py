"""READ-ONLY scan of article and concept markdown for formulas that are not
LaTeX or that will not render.

This script opens every file it checks for reading only and never writes into
the vault. Math is skipped by comparing match positions with the positions of
``$...$`` and ``$$...$$`` spans; no text is removed or substituted. The only
files it writes are the report and the pdflatex scratch files in ``--out``,
which must lie outside the vault.

It adds to the two checks in CLAUDE.md and leaves out what they already
report: ``verify_regulation_output.py`` (``$`` count on article text lines,
article lines starting with ``= ``, the Greek and operator characters of its
``MATH_LEFT`` on article text lines, formulas without LaTeX) and
``lint_concepts.py`` (``$`` count in concept notes). Run those first.

What it reports (codes are stable, the audit-formulas skill explains them):

RENDER   problems that stop or break rendering in Obsidian
  R1 odd number of ``$`` in an article table row or footnote
                                             R5 ``|`` inside math in a table row
  R2 space after ``$`` or before closing ``$``  R6 unescaped ``%`` in math
  R3 empty math                              R7 ``$$`` in the middle of a line
  R4 sub/superscript with no base            R8 pdflatex error (needs pdflatex)
LOST     a formula or symbol went missing or was doubled
  L1 definition sign that lost its symbol (``; = ``, or a concept line
     starting ``= ``)
  L2 empty brackets ``()`` in plain text
  L3 doubled punctuation or sign around inline math (``$,,``, ``= =``)
  L4 brackets doubled around inline math (``($\\left(...\\right)$)``)
  L5 the same ``$$`` block twice in a row, with only blank lines between
PLAIN    math left as plain text
  P1 definition line whose symbol is plain text (``D is the ...``)
  P2 symbol = value inside a sentence (``PD = 0``)
  P3 math characters in plain text (Greek, operators, carets, functions)
  P4 ``=`` in plain text (broad, review only)
LATEX    LaTeX that renders but says the wrong thing
  X1 dash between two words written as a minus (``\\text{a} - \\text{b}``,
     ``csr - \\text{x}``)
  X2 space inside a subscript of single letters (``_{t k}``, flattened
     nested subscript)
  X3 function name without backslash, or written as ``\\text{max}``
  X4 non-ASCII character inside math
  X5 operator inside ``\\text{}``
  X6 line break or ``&`` in inline math
OTHER
  M1 ``_`` or ``*`` pair in plain text that Markdown may read as emphasis
  K1 concept formula not found verbatim in any article

Usage
-----
python .claude/skills/onboard-regulation/scripts/audit_formula_markdown.py --out <scratch-dir> [sources/<regulation> ...] [--no-concepts] [--no-latex]

Without folders it scans every regulation in ``sources/``. Exit code 0 always:
the findings are for a person to judge, not a gate.
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

# Shared vault helpers live in .claude/lib/ (see vault_lib.py docstring).
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "lib"))
from vault_lib import (REPO_ROOT, SOURCES_DIR, VAULT_ROOT, concept_files,  # noqa: E402
                       regulation_articles, split_frontmatter, utf8_stdout)

# The verifier's own character list, so P3 skips exactly what it already warns about.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_regulation_output import MATH_LEFT  # noqa: E402

DISPLAY = re.compile(r"\$\$(.*?)\$\$", flags=re.S)
DOLLAR = re.compile(r"(?<!\\)\$")
FOOTREF = re.compile(r"\[\^\d+\]")
GAP = "\u2063"  # invisible separator standing in for a math span in `plain`

PLAIN_MATH = [
    ("unicode", re.compile(r"[−×·∙≤≥≠±√∑Σ∞∈αβγδεθλμρσψΔΩπ′″ƒ⁄∂∫≈]")),
    ("dash between short operands",
     re.compile(r"(?:(?<=[\s(\[])|^)([A-Za-z]{1,3}\w{0,3}|\d[\d.,]*|\))\s?[–−]\s?(\(|[A-Za-z]{1,3}\b|\d)")),
    ("caret", re.compile(r"(?<!\[)\^")),
    ("function", re.compile(r"\b(max|min|exp|ln|log|MAX|MIN)\s*[(\[{]")),
    ("bracketed operation", re.compile(r"\(\s*[\w.,]+\s*[–−+/*×·]\s*[\w.,]+\s*\)")),
    ("star after a symbol (lost ^*)", re.compile(r"\b[A-Za-z]\w*\s\*(?=\s|[,;.)=]|$)")),
]
LOST_SIGN = re.compile(r"[;:,]\s+=\s|^\s*=\s")
EMPTY_BRACKETS = re.compile(r"\(\s*\)")
DOUBLED = re.compile(r"\$([,;.:])\1|\$\s*=\s*=|=\s*=\s*\$")
DOUBLED_BRACKETS = re.compile(r"\(\$\\left\(|\\right\)\$\)|\[\$\\left\[|\\right\]\$\]")
ORDINARY_WORDS = {"It", "This", "That", "There", "Such", "Each", "An", "As", "If", "In", "On", "The",
                  "Where", "These", "They", "Its", "Any", "No", "All", "Both", "Who", "What",
                  "Which", "One"}
PLAIN_DEF = re.compile(r"^(?:\([a-z]+\)\s+)?(?:where\s+)?([A-Za-z][A-Za-z0-9]{0,6}\*?)\s+(=|is|denotes|represents)\s")
SYMBOL_VALUE = re.compile(
    r"(?<![\w$])([A-Z][A-Za-z]{0,4}|[a-z])\s=\s(\d[\d ,.]*\s?%?|[A-Za-z]{1,3}\s?/\s?[A-Za-z]{1,3})(?=[\s;,.)]|$)")
EMPHASIS = re.compile(r"(?<![\\\w])([_*])(?=\S)[^\n]{1,60}?(?<=\S)\1(?!\w)")
FUNCS = r"(max|min|exp|ln|log)"
LATEX_CHECKS = [
    ("X1", "dash between two words written as a minus",
     re.compile(r"\\text\{[^}]*[A-Za-z]\}\s*-\s*\\text\{[A-Za-z]|(?<![\\\w])[A-Za-z]{2,}\s-\s\\text\{[A-Za-z]")),
    ("X2", "space inside a subscript of single letters (flattened nested subscript?)",
     # not after a command such as \rho, whose two indices k l are normal
     re.compile(r"(?<![\\a-z])[A-Za-z]{0,4}_\{[A-Za-z]{1,2}(?: [A-Za-z]{1,3})+\}")),
    ("X3", "function name without backslash or as \\text{}",
     re.compile(r"(?<![\\\w])" + FUNCS + r"\s*(\\left)?[(\[{]|\\text\{\s*" + FUNCS + r"\s*\}")),
    ("X5", "operator inside \\text{}", re.compile(r"\\text\{[^}]*[=+<>][^}]*\}")),
]


def math_spans(line: str) -> tuple[list[tuple[int, int]], bool]:
    """Pairs of unescaped ``$`` positions in order, and whether one is left over."""
    pos = [m.start() for m in DOLLAR.finditer(line)]
    return [(pos[i], pos[i + 1]) for i in range(0, len(pos) - 1, 2)], len(pos) % 2 == 1


def plain_of(line: str, pairs: list[tuple[int, int]]) -> str:
    """The line with each inline math span shown as a separator.

    Built from slices of the original line; the file itself is never changed.
    """
    parts, last = [], 0
    for a, b in pairs:
        parts.append(line[last:a])
        parts.append(f" {GAP} ")
        last = b + 1
    parts.append(line[last:])
    return "".join(parts)


class Scan:
    def __init__(self) -> None:
        self.findings: dict[str, list[tuple[str, int, str]]] = collections.defaultdict(list)
        self.snippets: dict[tuple[str, str], list[tuple[str, int]]] = {}

    def add(self, cat: str, where: str, n: int, text: str) -> None:
        self.findings[cat].append((where, n, text[:200]))

    def file(self, path: Path, label: str) -> None:
        with path.open("r", encoding="utf-8") as fh:  # read-only
            full = fh.read()
        _, body = split_frontmatter(full)
        offset = full[: len(full) - len(body)].count("\n")
        lines = body.split("\n")
        # display blocks: line ranges they cover, so inline checks skip them
        covered: set[int] = set()
        blocks = []
        for m in DISPLAY.finditer(body):
            first = body.count("\n", 0, m.start())
            last = body.count("\n", 0, m.end())
            covered.update(range(first, last + 1))
            tex = m.group(1).strip()
            inner = m.start(1) + len(m.group(1)) - len(m.group(1).lstrip())
            n = body.count("\n", 0, inner) + offset + 1  # line of the LaTeX itself
            blocks.append((n, tex, m.start(), m.end()))
            self.snippets.setdefault(("display", tex), []).append((label, n))
            if not tex:
                self.add("R3 empty math", label, n, "$$ $$")
            self.latex_checks(tex, label, n)
        # only blank lines between the two blocks: a formula repeated in a
        # later paragraph (Arts. 383q, 383t) is printed twice in the PDF too
        for (_, x, _, end), (b, y, start, _) in zip(blocks, blocks[1:]):
            if x and x == y and not body[end:start].strip():
                self.add("L5 same $$ block twice in a row", label, b, x)
        for i, line in enumerate(lines):
            if i in covered or not line.strip():
                continue
            self.line(line, label, i + offset + 1)

    def line(self, line: str, label: str, n: int) -> None:
        is_table = line.startswith("|")
        is_fn = line.startswith("[^")
        where = "table" if is_table else "footnote" if is_fn else "text"
        if "$$" in line:
            self.add("R7 $$ in the middle of a line", label, n, line)
        pairs, odd = math_spans(line)
        is_article = "-article-" in label
        # verify checks article text lines, lint_concepts checks concept notes
        if odd and is_article and where != "text":
            self.add(f"R1 odd number of $ [{where}]", label, n, line)
        for a, b in pairs:
            tex = line[a + 1:b]
            self.snippets.setdefault(("inline", tex), []).append((label, n))
            if not tex.strip():
                self.add("R3 empty math", label, n, line)
                continue
            if tex != tex.strip():
                self.add("R2 space just inside $ (Obsidian does not render)", label, n, f"${tex}$")
            if re.match(r"^\s*[_^]", tex):
                self.add("R4 sub/superscript with no base", label, n, f"${tex}$")
            if is_table and "|" in tex:
                self.add("R5 | inside math in a table row", label, n, f"${tex}$")
            if "\\\\" in tex or re.search(r"(?<!\\)&", tex):
                self.add("X6 line break or & in inline math", label, n, f"${tex}$")
            self.latex_checks(tex, label, n)
        plain = plain_of(line, pairs)
        for m in LOST_SIGN.finditer(plain):
            if is_article and m.start() == 0 and line.startswith("= "):
                continue  # a verify error already
            self.add(f"L1 definition sign without its symbol [{where}]", label, n, around(plain, m))
        for m in EMPTY_BRACKETS.finditer(plain):
            self.add(f"L2 empty brackets in plain {where}", label, n, around(plain, m))
        for m in DOUBLED.finditer(line):
            self.add("L3 doubled punctuation or sign at inline math", label, n, around(line, m))
        for m in DOUBLED_BRACKETS.finditer(line):
            self.add("L4 brackets doubled around inline math", label, n, around(line, m))
        for name, rx in PLAIN_MATH:
            for m in rx.finditer(plain):
                if name == "unicode" and is_article and where == "text" and MATH_LEFT.match(m.group()):
                    continue  # a verify warning already
                self.add(f"P3 {name} in plain {where}", label, n, around(plain, m))
        if not is_table and not is_fn:
            m = PLAIN_DEF.match(plain.strip())
            sym = m.group(1) if m else ""
            # a symbol is one letter, or has two capitals or a digit (LGD, EaD, K1);
            # "it is" and "Power is" are prose
            if m and sym not in ORDINARY_WORDS and (
                    len(sym) == 1 or sum(c.isupper() for c in sym) >= 2 or any(c.isdigit() for c in sym)):
                self.add("P1 definition line with a plain-text symbol", label, n, plain)
            for m in SYMBOL_VALUE.finditer(plain):
                self.add("P2 symbol = value in plain text", label, n, around(plain, m))
            # '=' with LaTeX on either side is a LaTeX definition line, not plain math
            if "http" not in plain and any(
                    not plain[:e.start()].rstrip().endswith(GAP) and not plain[e.end():].lstrip().startswith(GAP)
                    for e in re.finditer(r"(?<![<>!=])=(?!=)", plain)):
                self.add("P4 '=' in plain text (broad, review only)", label, n, plain)
        # concept notes use **bold** on purpose; articles are generated and must not
        for m in EMPHASIS.finditer(line) if "-article-" in label else ():
            if not any(a <= m.start() <= b or a <= m.end() - 1 <= b for a, b in pairs) \
                    and not FOOTREF.search(m.group(0)) and set(m.group(0)) != {m.group(1)}:  # not a ____ rule
                self.add(f"M1 possible Markdown emphasis in plain {where}", label, n, around(line, m))

    def latex_checks(self, tex: str, label: str, n: int) -> None:
        for code, name, rx in LATEX_CHECKS:
            for m in rx.finditer(tex):
                self.add(f"{code} {name}", label, n, around(tex, m))
        for ch in sorted(set(re.findall(r"[^\x00-\x7f]", tex))):
            self.add(f"X4 non-ASCII character in math: {ch!r} U+{ord(ch):04X}", label, n, tex)
        if re.search(r"(?<!\\)%", tex):
            self.add("R6 unescaped % in math (TeX comment: the rest is lost)", label, n, tex)


def around(text: str, m: re.Match, before: int = 50, after: int = 30) -> str:
    return text[max(0, m.start() - before): m.end() + after].replace(GAP, "$..$")


def compile_latex(scan: Scan, texdir: Path) -> str:
    """Compile every unique snippet with pdflatex; return a status line."""
    exe = shutil.which("pdflatex")
    if not exe:
        return "pdflatex not found: R8 skipped"
    texdir.mkdir(parents=True, exist_ok=True)
    pre = [r"\documentclass{article}", r"\usepackage{amsmath,amssymb,xcolor}",
           r"\begin{document}", r"\setlength{\parindent}{0pt}"]
    items = list(scan.snippets.items())

    def as_line(kind: str, tex: str) -> str:
        t = re.sub(r"[^\x00-\x7f]", "X", tex.replace("\n", " "))  # a copy, for pdflatex only
        return f"${t}$\\par" if kind == "inline" else f"\\[ {t} \\]\\par"

    def run(name: str, body: list[str]) -> str:
        (texdir / f"{name}.tex").write_text("\n".join(pre + body + [r"\end{document}"]), encoding="utf-8")
        subprocess.run([exe, "-interaction=nonstopmode", f"{name}.tex"], cwd=texdir,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)
        return (texdir / f"{name}.log").read_text(encoding="latin-1")

    log = run("all", [as_line(k, t) for (k, t), _ in items])
    if "Fatal error" in log or "Output written" not in log:
        return f"pdflatex stopped before the end, R8 not reliable: see {texdir / 'all.log'}"
    suspects = set()
    for m in re.finditer(r"^! .*?$.*?^l\.(\d+)", log, flags=re.S | re.M):
        idx = int(m.group(1)) - len(pre) - 1
        if 0 <= idx < len(items):
            suspects.add(idx)
    for idx in sorted(suspects):  # confirm each suspect on its own
        (kind, tex), locs = items[idx]
        errs = re.findall(r"^! (.*)$", run(f"one{idx}", [as_line(kind, tex)]), flags=re.M)
        if errs:
            label, n = locs[0]
            scan.add(f"R8 pdflatex error: {errs[0][:60]}", f"{label} (x{len(locs)})", n, tex)
    return f"pdflatex compiled {len(items)} unique snippets, {len(suspects)} suspects rechecked"


def concept_check(scan: Scan, articles: list[Path]) -> None:
    """K1: formulas in concept notes that no article holds verbatim (spaces ignored)."""
    norm = lambda s: re.sub(r"\s+", "", s)  # noqa: E731
    known: set[str] = set()
    for (kind, tex), locs in scan.snippets.items():
        if any("-article-" in label for label, _ in locs):
            known.add(norm(tex))
    for (kind, tex), locs in scan.snippets.items():
        concept_locs = [(lab, n) for lab, n in locs if "concepts/" in lab]
        if not concept_locs or norm(tex) in known or len(norm(tex)) < 4:
            continue
        if kind == "inline" and any(norm(tex) in k for k in known):
            continue
        for lab, n in concept_locs:
            scan.add(f"K1 concept {kind} formula not found verbatim in any article", lab, n, tex)


def main(argv=None) -> int:
    utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folders", nargs="*", type=Path, help="regulation folders in sources/ (default: all)")
    ap.add_argument("--out", type=Path, required=True, help="scratch folder for the report, outside the vault")
    ap.add_argument("--no-concepts", action="store_true", help="skip concepts/")
    ap.add_argument("--no-latex", action="store_true", help="skip the pdflatex compile (R8)")
    ap.add_argument("--examples", type=int, default=5, help="examples per code printed to the console")
    args = ap.parse_args(argv)

    out = args.out.resolve()
    if out == REPO_ROOT or REPO_ROOT in out.parents:
        ap.error("--out must be outside the repository (use the scratchpad)")
    folders = [f.resolve() for f in args.folders] or sorted(p for p in SOURCES_DIR.iterdir() if p.is_dir())
    scan = Scan()
    articles: list[Path] = []
    for folder in folders:
        for path in regulation_articles(folder):
            articles.append(path)
            scan.file(path, path.relative_to(VAULT_ROOT).as_posix())
    concepts = [] if args.no_concepts else concept_files()
    for path in concepts:
        scan.file(path, path.relative_to(VAULT_ROOT).as_posix())
    if concepts:
        concept_check(scan, articles)
    out.mkdir(parents=True, exist_ok=True)
    status = "R8 skipped (--no-latex)" if args.no_latex else compile_latex(scan, out / "tex")

    head = f"{len(articles)} articles, {len(concepts)} concepts, {len(scan.snippets)} unique formulas; {status}"
    with (out / "scan.txt").open("w", encoding="utf-8") as fh:
        fh.write(head + "\n")
        for cat in sorted(scan.findings):
            rows = scan.findings[cat]
            fh.write(f"\n## {cat}: {len(rows)} in {len({r[0] for r in rows})} files\n")
            for label, n, text in rows:
                fh.write(f"  {label}:{n}: {text}\n")
    (out / "scan.json").write_text(json.dumps(scan.findings, ensure_ascii=False, indent=1), encoding="utf-8")
    print(head)
    for cat in sorted(scan.findings):
        rows = scan.findings[cat]
        print(f"{len(rows):5d}  {cat}")
        for label, n, text in rows[: args.examples]:
            print(f"         {label}:{n}: {text[:120]}")
    print(f"full report: {out / 'scan.txt'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
