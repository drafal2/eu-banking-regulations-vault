r"""Math in markdown text: inline and display spans, ``$`` balance, braces.

How the checks of the vault find math in a note: inline math between single
``$`` signs on one line, display blocks between ``$$`` signs, and whether the
``$`` signs and the braces of a formula are balanced. An escaped ``\$`` is
never a math delimiter. Standard library only. The rules for everything in
``lib/`` are in the docstring of ``lib/__init__.py``.
"""

from __future__ import annotations

import re

__all__ = [
    'MATH_LEFT',
    'braces_ok',
    'inline_math',
    'replace_math',
    'display_blocks',
    'blank_display_blocks',
    'unbalanced_dollars',
]

# math symbols that should normally be inside $...$ (LaTeX), not in plain text
MATH_LEFT = re.compile(r'[αβγδεθλμρσψΔΣ√≤≥∈×··]')

# an unescaped "$"
DOLLAR = re.compile(r'(?<!\\)\$')
# a display block: "$$ ... $$" anywhere, or only when both "$$" stand on lines of
# their own
DISPLAY = re.compile(r'\$\$(.*?)\$\$', flags=re.S)
DISPLAY_OWN_LINES = re.compile(r'\$\$\n(.*?)\n\$\$', flags=re.S)


def braces_ok(tex: str) -> bool:
    r"""Whether every "{" in a LaTeX formula has a matching "}".

    Escaped characters like "\{" are skipped, since they are literal braces.

    Args:
        tex: The LaTeX.

    Returns:
        True when the braces are balanced.
    """
    depth = 0  # how many "{" are currently open
    i = 0
    while i < len(tex):
        c = tex[i]
        if c == '\\':  # backslash: skip it and the next character
            i += 2
            continue
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth < 0:  # a "}" closes something that was never opened
                return False
        i += 1
    return depth == 0  # all opened braces were closed


def inline_math(line: str) -> tuple[list[tuple[int, int]], bool]:
    """Pairs of unescaped ``$`` positions in order, and whether one is left over.

    The LaTeX of a span is ``line[a + 1:b]`` for a pair ``(a, b)``.

    Args:
        line: One line of text.

    Returns:
        The pairs, and True when the number of ``$`` is odd.
    """
    pos = [m.start() for m in DOLLAR.finditer(line)]
    return [(pos[i], pos[i + 1]) for i in range(0, len(pos) - 1, 2)], len(pos) % 2 == 1


def replace_math(
    line: str,
    repl: str,
) -> str:
    """Replace every inline math span of a line, its ``$`` signs included.

    A ``$`` left over without a partner stays.

    Args:
        line: One line of text.
        repl: The text put in place of each span.

    Returns:
        The new line.
    """
    parts, last = [], 0
    for a, b in inline_math(line)[0]:
        parts.append(line[last:a])
        parts.append(repl)
        last = b + 1
    parts.append(line[last:])
    return ''.join(parts)


def display_blocks(
    text: str,
    own_lines: bool = False,
) -> list[re.Match]:
    """The ``$$ ... $$`` blocks of a text, in order.

    Args:
        text: The text.
        own_lines: Find only the blocks whose two ``$$`` stand on lines of their own,
            the form the extractor writes.

    Returns:
        One match per block. Its ``group(1)`` is the LaTeX between the signs.
    """
    return list((DISPLAY_OWN_LINES if own_lines else DISPLAY).finditer(text))


def blank_display_blocks(
    text: str,
    own_lines: bool = False,
) -> str:
    """Replace each display block by as many empty lines as it had.

    The line numbers of the rest of the text still match.

    Args:
        text: The text.
        own_lines: As for ``display_blocks``.

    Returns:
        The text without its display blocks.
    """
    return (DISPLAY_OWN_LINES if own_lines else DISPLAY).sub(
        lambda b: '\n' * b.group(0).count('\n'), text
    )


def unbalanced_dollars(text: str) -> str:
    r"""Why the ``$$`` and ``$`` delimiters of a text are not balanced.

    Escaped ``\$`` is ignored. Code fences are the caller's concern.

    Args:
        text: The text.

    Returns:
        A short reason, or an empty string when they are balanced.
    """
    text = text.replace('\\$', '')
    if text.count('$$') % 2:
        return 'odd number of $$'
    if inline_math(text.replace('$$', ''))[1]:
        return 'odd number of inline $'
    return ''
