"""The checks of ``audit_formula_markdown.py``: math in markdown that will not render.

READ-ONLY scan of article and concept markdown for formulas that are not LaTeX
or that will not render (the codes R, L, P, X, M and K, and the pdflatex
compile of every unique formula). Math is skipped by comparing match positions
with the positions of ``$...$`` and ``$$...$$`` spans; no text is removed or
substituted. Standard library only (pdflatex is optional). The rules for
everything in ``lib/`` are in the docstring of ``lib/__init__.py``.
"""

from __future__ import annotations

import collections
import json
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from lib.mathtext import MATH_LEFT, display_blocks, inline_math
from lib.notes import split_frontmatter
from lib.vault import VAULT_ROOT, concept_files, regulation_articles

FOOTREF = re.compile(r'\[\^\d+\]')
GAP = '\u2063'  # invisible separator standing in for a math span in `plain`

PLAIN_MATH = [
    ('unicode', re.compile(r'[−×·∙≤≥≠±√∑Σ∞∈αβγδεθλμρσψΔΩπ′″ƒ⁄∂∫≈]')),
    (
        'dash between short operands',
        re.compile(
            r'(?:(?<=[\s(\[])|^)([A-Za-z]{1,3}\w{0,3}|\d[\d.,]*|\))\s?[–−]\s?(\(|[A-Za-z]{1,3}\b|\d)'
        ),
    ),
    ('caret', re.compile(r'(?<!\[)\^')),
    ('function', re.compile(r'\b(max|min|exp|ln|log|MAX|MIN)\s*[(\[{]')),
    ('bracketed operation', re.compile(r'\(\s*[\w.,]+\s*[–−+/*×·]\s*[\w.,]+\s*\)')),
    ('star after a symbol (lost ^*)', re.compile(r'\b[A-Za-z]\w*\s\*(?=\s|[,;.)=]|$)')),
]
LOST_SIGN = re.compile(r'[;:,]\s+=\s|^\s*=\s')
ORDINARY_WORDS = {
    'It',
    'This',
    'That',
    'There',
    'Such',
    'Each',
    'An',
    'As',
    'If',
    'In',
    'On',
    'The',
    'Where',
    'These',
    'They',
    'Its',
    'Any',
    'No',
    'All',
    'Both',
    'Who',
    'What',
    'Which',
    'One',
}
PLAIN_DEF = re.compile(
    r'^(?:\([a-z]+\)\s+)?(?:where\s+)?([A-Za-z][A-Za-z0-9]{0,6}\*?)\s+(=|is|denotes|represents)\s'
)
SYMBOL_VALUE = re.compile(
    r'(?<![\w$])([A-Z][A-Za-z]{0,4}|[a-z])\s=\s(\d[\d ,.]*\s?%?|[A-Za-z]{1,3}\s?/\s?[A-Za-z]{1,3})(?=[\s;,.)]|$)'
)
EMPHASIS = re.compile(r'(?<![\\\w])([_*])(?=\S)[^\n]{1,60}?(?<=\S)\1(?!\w)')
FUNCS = r'(max|min|exp|ln|log)'
LATEX_CHECKS = [
    (
        'X1',
        'dash between two words written as a minus',
        re.compile(
            r'\\text\{[^}]*[A-Za-z]\}\s*-\s*\\text\{[A-Za-z]|(?<![\\\w])[A-Za-z]{2,}\s-\s\\text\{[A-Za-z]'
        ),
    ),
    (
        'X2',
        'space inside a subscript of single letters (flattened nested subscript?)',
        # not after a command such as \rho, whose two indices k l are normal
        re.compile(r'(?<![\\a-z])[A-Za-z]{0,4}_\{[A-Za-z]{1,2}(?: [A-Za-z]{1,3})+\}'),
    ),
    (
        'X3',
        'function name without backslash or as \\text{}',
        re.compile(
            r'(?<![\\\w])'
            + FUNCS
            + r'\s*(\\left)?[(\[{]|\\text\{\s*'
            + FUNCS
            + r'\s*\}'
        ),
    ),
    ('X5', 'operator inside \\text{}', re.compile(r'\\text\{[^}]*[=+<>][^}]*\}')),
]


def plain_of(
    line: str,
    pairs: list[tuple[int, int]],
) -> str:
    """The line with each inline math span shown as a separator.

    Built from slices of the original line; the file itself is never changed.

    Args:
        line: The line.
        pairs: The ``$`` positions of its math spans, as ``inline_math`` returns them.

    Returns:
        The line with ``GAP`` in place of each span.
    """
    parts, last = [], 0
    for a, b in pairs:
        parts.append(line[last:a])
        parts.append(f' {GAP} ')
        last = b + 1
    parts.append(line[last:])
    return ''.join(parts)


class Scan:
    """The findings and formulas collected from the files scanned.

    Attributes:
        findings: Finding code and name -> ``(file label, line number, text)`` of each
            place.
        snippets: ``(kind, LaTeX)`` of each unique formula, with kind ``display`` or
            ``inline`` -> ``(file label, line number)`` of each place.
    """

    def __init__(self) -> None:
        """Start with nothing found."""
        self.findings: dict[str, list[tuple[str, int, str]]] = collections.defaultdict(
            list
        )
        self.snippets: dict[tuple[str, str], list[tuple[str, int]]] = {}

    def add(
        self,
        cat: str,
        where: str,
        n: int,
        text: str,
    ) -> None:
        """Add one finding.

        Args:
            cat: Code and name of the finding.
            where: Label of the file.
            n: Line number in the file.
            text: The text that shows the problem. Cut to its first 200
                characters.
        """
        self.findings[cat].append((where, n, text[:200]))

    def file(
        self,
        path: Path,
        label: str,
    ) -> None:
        """Scan one markdown file, opened for reading only.

        Args:
            path: The file.
            label: Name of the file in the findings: its path from the vault root.
        """
        with path.open('r', encoding='utf-8') as fh:  # read-only
            full = fh.read()
        _, body = split_frontmatter(full)
        offset = full[: len(full) - len(body)].count('\n')
        lines = body.split('\n')
        # display blocks: line ranges they cover, so inline checks skip them
        covered: set[int] = set()
        for m in display_blocks(body):
            first = body.count('\n', 0, m.start())
            last = body.count('\n', 0, m.end())
            covered.update(range(first, last + 1))
            tex = m.group(1).strip()
            inner = m.start(1) + len(m.group(1)) - len(m.group(1).lstrip())
            n = body.count('\n', 0, inner) + offset + 1  # line of the LaTeX itself
            self.snippets.setdefault(('display', tex), []).append((label, n))
            if not tex:
                self.add('R3 empty math', label, n, '$$ $$')
            self.latex_checks(tex, label, n)
        for i, line in enumerate(lines):
            if i in covered or not line.strip():
                continue
            self.line(line, label, i + offset + 1)

    def line(
        self,
        line: str,
        label: str,
        n: int,
    ) -> None:
        """Scan one line outside the display blocks.

        Args:
            line: The line.
            label: Label of the file.
            n: Line number in the file.
        """
        is_table = line.startswith('|')
        is_fn = line.startswith('[^')
        where = 'table' if is_table else 'footnote' if is_fn else 'text'
        if '$$' in line:
            self.add('R7 $$ in the middle of a line', label, n, line)
        pairs, odd = inline_math(line)
        is_article = '-article-' in label
        # verify checks article text lines, lint_concepts checks concept notes
        if odd and is_article and where == 'footnote':
            self.add(f'R1 odd number of $ [{where}]', label, n, line)
        for a, b in pairs:
            tex = line[a + 1 : b]
            self.snippets.setdefault(('inline', tex), []).append((label, n))
            if not tex.strip():
                self.add('R3 empty math', label, n, line)
                continue
            if tex != tex.strip():
                self.add(
                    'R2 space just inside $ (Obsidian does not render)',
                    label,
                    n,
                    f'${tex}$',
                )
            if re.match(r'^\s*[_^]', tex):
                self.add('R4 sub/superscript with no base', label, n, f'${tex}$')
            if '\\\\' in tex or re.search(r'(?<!\\)&', tex):
                self.add('X6 line break or & in inline math', label, n, f'${tex}$')
            self.latex_checks(tex, label, n)
        plain = plain_of(line, pairs)
        # verify_regulation_output.py reports these in articles
        for m in LOST_SIGN.finditer(plain):
            if not is_article:
                self.add(
                    f'L1 definition sign without its symbol [{where}]',
                    label,
                    n,
                    around(plain, m),
                )
        for name, rx in PLAIN_MATH:
            for m in rx.finditer(plain):
                if (
                    name == 'unicode'
                    and is_article
                    and where == 'text'
                    and MATH_LEFT.match(m.group())
                ):
                    continue  # a verify warning already
                self.add(f'P3 {name} in plain {where}', label, n, around(plain, m))
        if not is_table and not is_fn:
            m = PLAIN_DEF.match(plain.strip())
            sym = m.group(1) if m else ''
            # a symbol is one letter, or has two capitals or a digit (LGD, EaD, K1);
            # "it is" and "Power is" are prose
            if (
                m
                and sym not in ORDINARY_WORDS
                and (
                    len(sym) == 1
                    or sum(c.isupper() for c in sym) >= 2
                    or any(c.isdigit() for c in sym)
                )
            ):
                self.add('P1 definition line with a plain-text symbol', label, n, plain)
            for m in SYMBOL_VALUE.finditer(plain):
                self.add('P2 symbol = value in plain text', label, n, around(plain, m))
            # '=' with LaTeX on either side is a LaTeX definition line, not plain math
            if 'http' not in plain and any(
                not plain[: e.start()].rstrip().endswith(GAP)
                and not plain[e.end() :].lstrip().startswith(GAP)
                for e in re.finditer(r'(?<![<>!=])=(?!=)', plain)
            ):
                self.add("P4 '=' in plain text (broad, review only)", label, n, plain)
        # concept notes use **bold** on purpose; articles are generated and must not
        for m in EMPHASIS.finditer(line) if '-article-' in label else ():
            if (
                not any(a <= m.start() <= b or a <= m.end() - 1 <= b for a, b in pairs)
                and not FOOTREF.search(m.group(0))
                and set(m.group(0)) != {m.group(1)}
            ):  # not a ____ rule
                self.add(
                    f'M1 possible Markdown emphasis in plain {where}',
                    label,
                    n,
                    around(line, m),
                )

    def latex_checks(
        self,
        tex: str,
        label: str,
        n: int,
    ) -> None:
        """Check the LaTeX of one formula: the X1 to X5 and R6 findings.

        Args:
            tex: The LaTeX, without its ``$`` signs.
            label: Label of the file.
            n: Line number in the file.
        """
        for code, name, rx in LATEX_CHECKS:
            for m in rx.finditer(tex):
                self.add(f'{code} {name}', label, n, around(tex, m))
        for ch in sorted(set(re.findall(r'[^\x00-\x7f]', tex))):
            self.add(
                f'X4 non-ASCII character in math: {ch!r} U+{ord(ch):04X}', label, n, tex
            )
        if re.search(r'(?<!\\)%', tex):
            self.add(
                'R6 unescaped % in math (TeX comment: the rest is lost)', label, n, tex
            )


def around(
    text: str,
    m: re.Match,
    before: int = 50,
    after: int = 30,
) -> str:
    """The text around a match, to show it in a finding.

    Args:
        text: The text that was searched.
        m: The match.
        before: Number of characters to show before the match.
        after: Number of characters to show after it.

    Returns:
        The excerpt, with ``$..$`` in place of each math span.
    """
    return text[max(0, m.start() - before) : m.end() + after].replace(GAP, '$..$')


def compile_latex(
    scan: Scan,
    texdir: Path,
) -> str:
    """Compile every unique snippet with pdflatex and add the R8 findings.

    Args:
        scan: The finished scan. The findings are added to it.
        texdir: Folder for the pdflatex files, created when missing.

    Returns:
        A status line for the report head.
    """
    exe = shutil.which('pdflatex')
    if not exe:
        return 'pdflatex not found: R8 skipped'
    texdir.mkdir(parents=True, exist_ok=True)
    pre = [
        r'\documentclass{article}',
        r'\usepackage{amsmath,amssymb,xcolor}',
        r'\begin{document}',
        r'\setlength{\parindent}{0pt}',
    ]
    items = list(scan.snippets.items())

    def as_line(
        kind: str,
        tex: str,
    ) -> str:
        t = re.sub(
            r'[^\x00-\x7f]', 'X', tex.replace('\n', ' ')
        )  # a copy, for pdflatex only
        return f'${t}$\\par' if kind == 'inline' else f'\\[ {t} \\]\\par'

    def run(
        name: str,
        body: list[str],
    ) -> str:
        (texdir / f'{name}.tex').write_text(
            '\n'.join(pre + body + [r'\end{document}']), encoding='utf-8'
        )
        subprocess.run(
            [exe, '-interaction=nonstopmode', f'{name}.tex'],
            cwd=texdir,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=900,
        )
        return (texdir / f'{name}.log').read_text(encoding='latin-1')

    log = run('all', [as_line(k, t) for (k, t), _ in items])
    if 'Fatal error' in log or 'Output written' not in log:
        return f'pdflatex stopped before the end, R8 not reliable: see {texdir / "all.log"}'
    suspects = set()
    for m in re.finditer(r'^! .*?$.*?^l\.(\d+)', log, flags=re.S | re.M):
        idx = int(m.group(1)) - len(pre) - 1
        if 0 <= idx < len(items):
            suspects.add(idx)
    for idx in sorted(suspects):  # confirm each suspect on its own
        (kind, tex), locs = items[idx]
        errs = re.findall(
            r'^! (.*)$', run(f'one{idx}', [as_line(kind, tex)]), flags=re.M
        )
        if errs:
            label, n = locs[0]
            scan.add(
                f'R8 pdflatex error: {errs[0][:60]}', f'{label} (x{len(locs)})', n, tex
            )
    return f'pdflatex compiled {len(items)} unique snippets, {len(suspects)} suspects rechecked'


def concept_check(
    scan: Scan,
    articles: list[Path],
) -> None:
    """K1: formulas in concept notes that no article holds verbatim.

    Spaces are ignored in the comparison.

    Args:
        scan: The finished scan of the articles and concepts. The findings are added
            to it.
        articles: The article files scanned. Not used.
    """
    norm = lambda s: re.sub(r'\s+', '', s)  # noqa: E731
    known: set[str] = set()
    for (_kind, tex), locs in scan.snippets.items():
        if any('-article-' in label for label, _ in locs):
            known.add(norm(tex))
    for (kind, tex), locs in scan.snippets.items():
        concept_locs = [(lab, n) for lab, n in locs if 'concepts/' in lab]
        if not concept_locs or norm(tex) in known or len(norm(tex)) < 4:
            continue
        if kind == 'inline' and any(norm(tex) in k for k in known):
            continue
        for lab, n in concept_locs:
            scan.add(
                f'K1 concept {kind} formula not found verbatim in any article',
                lab,
                n,
                tex,
            )


@dataclass
class MarkdownScan:
    """What ``scan_markdown`` read.

    Attributes:
        scan: The findings and snippets.
        articles: How many articles were scanned.
        concepts: How many concept notes were scanned.
    """

    scan: Scan
    articles: int
    concepts: int


def scan_markdown(
    folders: list[Path],
    with_concepts: bool = True,
) -> MarkdownScan:
    """Scan the articles of regulations and the concept notes. Writes nothing.

    Args:
        folders: The regulation folders.
        with_concepts: Scan the concept notes of the vault too, the K1 check included.

    Returns:
        The scan and the number of files read.
    """
    scan = Scan()
    articles: list[Path] = []
    for folder in folders:
        for path in regulation_articles(folder):
            articles.append(path)
            scan.file(path, path.relative_to(VAULT_ROOT).as_posix())
    concepts = concept_files() if with_concepts else []
    for path in concepts:
        scan.file(path, path.relative_to(VAULT_ROOT).as_posix())
    if concepts:
        concept_check(scan, articles)
    return MarkdownScan(scan, len(articles), len(concepts))


def write_report(
    scan: Scan,
    out: Path,
    head: str,
) -> None:
    """Write ``scan.txt`` and ``scan.json``.

    Args:
        scan: The finished scan.
        out: Output folder, which must exist.
        head: First line of ``scan.txt``.
    """
    with (out / 'scan.txt').open('w', encoding='utf-8') as fh:
        fh.write(head + '\n')
        for cat in sorted(scan.findings):
            rows = scan.findings[cat]
            fh.write(f'\n## {cat}: {len(rows)} in {len({r[0] for r in rows})} files\n')
            for label, n, text in rows:
                fh.write(f'  {label}:{n}: {text}\n')
    (out / 'scan.json').write_text(
        json.dumps(scan.findings, ensure_ascii=False, indent=1), encoding='utf-8'
    )
