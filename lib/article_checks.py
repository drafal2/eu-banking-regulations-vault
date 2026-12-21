"""The checks of ``verify_regulation_output.py`` on the article files of one regulation.

Opens every article file of a regulation folder and looks for typical signs
that the PDF-to-markdown conversion went wrong. It changes nothing and
returns what it found: ERRORS are almost certainly wrong, WARNINGS are
suspicious but may be fine. Standard library only. The rules for everything
in ``lib/`` are in the docstring of ``lib/__init__.py``.
"""

from __future__ import annotations

import collections
import re
from dataclasses import dataclass, field
from pathlib import Path

from lib.mathtext import (
    MATH_LEFT,
    blank_display_blocks,
    braces_ok,
    display_blocks,
    inline_math,
    replace_math,
)
from lib.notes import parse_frontmatter
from lib.vault import ARTICLE_FILE, HEADING_LEVELS

# Text patterns ("regular expressions") used by the checks:
# odd characters that appear when math fonts from the PDF are read as normal text
TEX_GARBAGE = re.compile(r'[¼½ÄÍÎþðÞâ]')
# PDF page header ("02013R0575 — EN —"), amendment arrows, invisible soft hyphen
LAYOUT = re.compile(r'\d{5}[A-Z]\d{4} — [A-Z]{2} —|[▼►◄]|\xad')
# a mark or sign doubled at inline math (``$,,``, ``$ = =``): the embedded
# formula value and the PDF text both hold it
DOUBLED_MARK = re.compile(r'\$([,;.:])\1|\$\s*=\s*=|=\s*=\s*\$')
# brackets doubled around inline math (``($\left(...\right)$)``): the crop
# shows brackets that are also printed as text
DOUBLED_BRACKET = re.compile(r'\(\$\\left\(|\\right\)\$\)|\[\$\\left\[|\\right\]\$\]')
# a definition sign right after a separator in plain text (``k; = the``): the
# symbol before it (an image or math crop) was dropped
LOST_SYMBOL = re.compile(r'[;:,] = ')
# empty brackets in plain text: a symbol that stood between them was dropped
EMPTY_BRACKETS = re.compile(r'\(\s*\)|\[\s*\]')
# header fields every article must have
REQUIRED = ['regulation', 'article']
# structure fields that most articles have


@dataclass
class ArticleReport:
    """What ``check_articles`` found in one regulation folder.

    Attributes:
        files: The article files checked.
        errors: Almost certain problems, as "type of problem" -> places.
        warnings: Suspicious places that may be fine, grouped the same way.
        first: The first article number, 0 when there are no files.
        last: The last article number, 0 when there are no files.
    """

    files: list[Path]
    errors: dict[str, list[str]] = field(default_factory=dict)
    warnings: dict[str, list[str]] = field(default_factory=dict)
    first: int = 0
    last: int = 0


def check_articles(folder: Path) -> ArticleReport:
    """Check the article files of one regulation folder.

    Args:
        folder: Folder with the article files.

    Returns:
        The report. Its ``files`` is empty when the folder has no article files.
    """
    # Collect the article files.
    files = sorted(f for f in folder.glob('*.md') if ARTICLE_FILE.search(f.name))
    # Problems are grouped by type: "type of problem" -> list of places.
    errors: dict[str, list[str]] = collections.defaultdict(list)
    warnings: dict[str, list[str]] = collections.defaultdict(list)
    if not files:
        return ArticleReport(files, errors, warnings)
    numbers = []  # article numbers found
    structure_count = collections.Counter()  # how many articles have part/title/chapter
    metas = {}

    # ---- Check each file ----
    for f in files:
        # Header as a dictionary, and the text below it.
        full = f.read_text(encoding='utf-8')
        meta, body = parse_frontmatter(full)
        metas[f] = meta
        # The body is the end of the file, so the lines above it (the header)
        # are added to body line numbers to report real file line numbers.
        header_lines = full.count('\n') - body.count('\n')
        m = ARTICLE_FILE.search(f.name)
        numbers.append(int(m.group(1)))
        if m.group(3):  # name ends with "-2", "-3": same article extracted twice
            errors['duplicate article'].append(f.name)
        for key in REQUIRED:
            if not meta.get(key):
                errors[f"missing frontmatter field '{key}'"].append(f.name)
        for key in HEADING_LEVELS[:3]:
            if meta.get(key):
                structure_count[key] += 1
        if not meta.get('article_title'):
            warnings['article without title'].append(f.name)
        if '_No text in source._' in body:
            warnings['article without text'].append(f.name)

        # Only the "# Article ..." title may start with "#". Checked before the
        # "$$" blocks are blanked, so comments leaked into a block are found too.
        for n, line in enumerate(body.split('\n'), header_lines + 1):
            if line.startswith('#') and not line.startswith('# Article '):
                errors["line starting with '#' (leaked comment?)"].append(
                    f'{f.name}:{n}: {line[:90]}'
                )

        # Standalone formulas are written between "$$" lines. Check their braces,
        # then remove them so the line checks below look only at normal text.
        blocks = display_blocks(body, own_lines=True)
        for b in blocks:
            tex = b.group(1)
            if not braces_ok(tex):
                errors['unbalanced braces in $$ block'].append(f'{f.name}: {tex[:60]}')
        # The same block twice with only blank lines between is one formula
        # cropped twice. A formula repeated in a later paragraph (Arts. 383q,
        # 383t) has text between the blocks and is fine.
        for a, b in zip(blocks, blocks[1:], strict=False):
            if (
                a.group(1).strip()
                and a.group(1) == b.group(1)
                and not body[a.end() : b.start()].strip()
            ):
                line_no = header_lines + 1 + body.count('\n', 0, b.start())
                errors['same $$ block twice in a row'].append(
                    f'{f.name}:{line_no}: {b.group(1)[:80]}'
                )
        # Each block is replaced by as many empty lines as it had, so the line
        # numbers below still match the file.
        text = blank_display_blocks(body, own_lines=True)

        # Check the remaining text line by line.
        for n, line in enumerate(text.split('\n'), header_lines + 1):
            where = f'{f.name}:{n}: {line[:90]}'  # file:line: start of the line
            if 'LaTeX not transcribed' in line:
                errors['formula without LaTeX'].append(where)
            if TEX_GARBAGE.search(line) and not line.startswith('|'):
                errors['TeX font garbage glyph'].append(where)
            if LAYOUT.search(line):
                errors['PDF layout leftover (header, marker, soft hyphen)'].append(
                    where
                )
            if '****' in line:  # empty bold pair left by a removed marker
                errors["empty bold pair '****' (marker removed from bold text)"].append(
                    where
                )
            if line.startswith('= '):  # "= the total amount" with the symbol lost
                errors['definition without symbol'].append(where)
            # Footnotes ("[^") are skipped for the rest.
            if line.startswith('[^'):
                continue
            # Inline math is "$...$", so "$" signs must come in pairs.
            spans, odd = inline_math(line)
            if odd:
                errors['odd number of $ on a line'].append(where)
            for a, b in spans:
                tex = line[a + 1 : b]
                if not braces_ok(tex):
                    errors['unbalanced braces in inline math'].append(where)
                # A "|" inside inline math in a table row would split the cell.
                if line.startswith('|') and '|' in tex:
                    errors["'|' inside inline math in a table row"].append(where)
            # Table rows are skipped for the remaining checks.
            if line.startswith('|'):
                continue
            # Inline math replaced by "M": what is left is plain text only.
            masked = replace_math(line, 'M')
            if LOST_SYMBOL.search(masked):
                errors['definition sign lost its symbol inside a line'].append(where)
            if EMPTY_BRACKETS.search(masked):
                errors['empty brackets outside math'].append(where)
            if DOUBLED_MARK.search(line):
                errors['doubled , ; . : or = at inline math'].append(where)
            if DOUBLED_BRACKET.search(line):
                errors['bracket doubled around inline math'].append(where)
            # Remove inline math and look for math symbols left in plain text.
            plain = replace_math(line, '')
            if MATH_LEFT.search(plain):
                warnings['math character in plain text'].append(where)
            # A paragraph starting in lowercase may be a sentence cut in two.
            if re.match(r'^[a-z]', line) and not line.startswith(
                ('http', 'where', 'and ', 'or ')
            ):
                warnings['paragraph starts lowercase (possible wrong split)'].append(
                    where
                )

        # A paragraph number missing at the start of every line of the article
        # but found inside a line: two paragraphs merged across a page break.
        starts = {int(x) for x in re.findall(r'^(\d{1,3})\. ', text, flags=re.M)}
        if starts:
            for n, line in enumerate(text.split('\n'), header_lines + 1):
                if line.startswith(('|', '[^')):
                    continue
                # the number follows a character that is no letter and no full
                # stop: an unpunctuated line end such as "Article 256" or "____"
                # ("Table 4. Risk ..." is just a sentence end)
                for mm in re.finditer(r'(?<=[^\sA-Za-z.]) (\d{1,3})\. (?=[A-Z])', line):
                    k = int(mm.group(1))
                    # a number that fits the sequence but never starts a line
                    # (a deleted paragraph leaves a gap, so k + 1 counts too)
                    if k not in starts and (k - 1 in starts or k + 1 in starts):
                        warnings[
                            'paragraph number inside a line (possible merged paragraphs)'
                        ].append(
                            f'{f.name}:{n}: ...{line[max(0, mm.start() - 30) : mm.end() + 30]}'
                        )

    # ---- Checks across all files ----
    # If at least 80% of articles have e.g. a "chapter", the ones without are
    # suspicious.
    for key in HEADING_LEVELS[:3]:
        if 0 < structure_count[key] and structure_count[key] >= len(files) * 0.8:
            for f, meta in metas.items():
                if not meta.get(key):
                    warnings[f"no '{key}' although most articles have one"].append(
                        f.name
                    )

    # Missing numbers between the first and last article.
    present = set(numbers)
    gaps = [n for n in range(min(present), max(present) + 1) if n not in present]
    if gaps:
        warnings['gaps in article numbering (deleted articles are normal)'].append(
            ', '.join(map(str, gaps))
        )
    return ArticleReport(files, errors, warnings, min(present), max(present))
