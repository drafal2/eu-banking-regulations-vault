"""Text to LaTeX: formulas printed in ordinary fonts.

Turns spans of ordinary text into LaTeX or markdown with inline math: sub- and
superscripts, "symbol = definition" lines, standalone equations, math signs
inside prose, and table cells with scripts. Needs PyMuPDF. The rules for
everything in ``lib/`` are in the docstring of ``lib/__init__.py``.
"""

from __future__ import annotations

import re

from lib.pdf_layout import span_roles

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
    '·': r'\cdot',
    '•': r'\cdot',
    '×': r'\times',
    '–': '-',
    '−': '-',
    '—': '-',
    '≤': r'\leq',
    '≥': r'\geq',
    '≠': r'\neq',
    '∈': r'\in',
    '√': r'\sqrt',
    '%': r'\%',
    '{': r'\{',
    '}': r'\}',
    '∞': r'\infty',
    '±': r'\pm',
    '…': r'\ldots',
    'α': r'\alpha',
    'β': r'\beta',
    'γ': r'\gamma',
    'δ': r'\delta',
    'ε': r'\varepsilon',
    'θ': r'\theta',
    'λ': r'\lambda',
    'μ': r'\mu',
    'ρ': r'\rho',
    'σ': r'\sigma',
    'ψ': r'\psi',
    'Δ': r'\Delta',
    'Σ': r'\sum',
    '∑': r'\sum',
    '&': r'\&',
    '#': r'\#',
    '_': r'\_',
    '\u0387': r'\cdot',
    'є': r'\epsilon',
    '‘': '',
    '’': "'",
}
TEX_FUNCS = {'max', 'min', 'ln', 'exp', 'log'}
TOKEN_RE = re.compile(r"\d+(?:[.,]\d+)*|[A-Za-z][A-Za-z'’]*(?:-[A-Za-z]+)*|\s+|.")
WORD_RE = re.compile(r'[A-Z]?[a-z]{2,}(?:-[A-Za-z]+)*|[a-z]{2,}')
INWORD_DASH_RE = re.compile(r'(?<=[A-Za-z]{2})[–—](?=[A-Za-z]{2})')  # "csr–unhedged"


def tex_from_text(
    text: str,
    script: bool = False,
) -> str:
    r"""LaTeX for a run of plain characters.

    Words become \text{}, symbols are mapped to LaTeX commands, decimal commas are
    protected.

    A dash with no space around it between two words of at least two letters
    is a hyphen inside one word ("csr–unhedged" -> \text{csr-unhedged}). A
    dash between single letters ("D–K") or with spaces stays a minus: code
    cannot tell "Risk – weighted" from "gross loss – recovery".

    Args:
        text: The characters.
        script: Whether they are a sub- or superscript, where short lowercase tokens
            stay symbols.

    Returns:
        The LaTeX, without ``$`` signs.
    """
    text = INWORD_DASH_RE.sub('-', text)
    out: list[str] = []
    words: list[str] = []

    def flush() -> None:
        if words:
            out.append(r'\text{' + ' '.join(words) + '}')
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
                out.append('\\' + tok.lower())
            elif script and tok.islower() and len(tok) <= 3:
                flush()
                out.append(tok)
            elif WORD_RE.fullmatch(tok) or '-' in tok:
                words.append(tok)
            else:
                flush()
                out.append(tok)
            continue
        flush()
        if tok[0].isdigit():
            out.append(tok.replace(',', '{,}'))
        else:
            out.append(TEX_SYMBOLS.get(tok, tok))
    flush()
    return ' '.join(out)


def _script_open(role: str) -> str:
    """The LaTeX that opens a sub- or superscript.

    Args:
        role: Role of the script part, as ``span_roles`` returns it.

    Returns:
        ``_{`` for a subscript, ``^{`` for a superscript.
    """
    return '_{' if role.startswith('sub') else '^{'


def tex_from_parts(parts: list[tuple[str, str]]) -> str:
    """LaTeX for a row that is all math.

    Args:
        parts: The ``(role, text)`` parts of the row, as ``span_roles`` returns them.

    Returns:
        The LaTeX, without ``$`` signs.
    """
    out = ''
    for role, t in parts:
        if role == 'norm':
            out += ' ' + tex_from_text(t)
        elif role.endswith('2') and out.endswith('}'):
            # nested level inside the script just written: S_{t} -> S_{t_{k}}
            out = out[:-1] + _script_open(role) + tex_from_text(t, True) + '}}'
        else:
            out = out.rstrip() + _script_open(role) + tex_from_text(t, True) + '}'
    out = re.sub(r'\s+', ' ', out).strip()
    # a full-size star after a symbol is a superscript: "t * = 0,25"
    out = re.sub(r'(?<=[A-Za-z}])\s\*(?=\s*(?:=|$|\)|,|;))', '^{*}', out)
    return out


def md_from_parts(parts: list[tuple[str, str]]) -> str:
    """Prose with inline math.

    A word followed by a sub/superscript becomes $word_{sub}$; the rest stays plain
    text.

    Args:
        parts: The ``(role, text)`` parts of the row, as ``span_roles`` returns them.

    Returns:
        The markdown.
    """
    out = ''
    for role, t in parts:
        if role == 'norm':
            out += t
            continue
        m = re.search(r'\}\$\s*$', out)
        if role.endswith('2') and m:
            # nested level inside the script just written: $S_{t}$ -> $S_{t_{k}}$
            out = (
                out[: m.start()] + _script_open(role) + tex_from_text(t, True) + '}}$ '
            )
            continue
        script = _script_open(role) + tex_from_text(t, True) + '}'
        if re.search(r'\$\s*$', out):  # second script on the symbol just written
            out = re.sub(r'\$\s*$', '', out) + script + '$ '
            continue
        m = re.search(r'(\S+)\s*$', out)
        base = ''
        if m:
            base, out = m.group(1), out[: m.start()]
        lead = re.match(r"^[(\[‘'“]*", base).group(0)
        base = base[len(lead) :]
        sym = tex_from_text(base) + _script_open(role) + tex_from_text(t, True) + '}'
        out += lead + '$' + sym + '$ '
    out = re.sub(r'\$\s+\$', ' ', out)
    out = re.sub(r'[ \t]+', ' ', out).strip()
    out = re.sub(r' ([,;.:)])', r'\1', out)
    return out


def inline_fragment(tex: str) -> str:
    """Inline math for a fragment that ends a sentence.

    Brackets and punctuation stay outside the $...$, e.g.
    "( DF_{CCP} ) ;" -> "($DF_{CCP}$);".

    Args:
        tex: The LaTeX of the fragment.

    Returns:
        The markdown.
    """
    m = re.match(r'^\s*([(\[]?)\s*(.*?)\s*([)\]]?)\s*([;,.:]*)\s*$', tex)
    return f'{m.group(1)}${m.group(2)}${m.group(3)}{m.group(4)}'


def _split_math_punct(tex: str) -> tuple[str, str]:
    """Split the punctuation off the end of a formula.

    Args:
        tex: The formula.

    Returns:
        The formula without it, and the punctuation (may be empty).
    """
    m = re.match(r'^(.*?)\s*([;,.:]*)$', tex)
    return m.group(1), m.group(2)


MINUS_CHARS = '–−'
# "sign = – 1 where ..." : a worded variable set to a signed number
_SIGNED_VALUE_RE = re.compile(r'^[–−+]\s?\d+\s+where\b')


def _worded_minus_definition(plain: str) -> str | None:
    """Draft for "worded name = expression" lines that use the printed minus sign.

    For example "supervisory duration factor = E – S" or
    "(a) attachment point = (N – 1) / Total Names;". Also "sign = – 1 where ...".
    Narrow on purpose: lowercase words on the left, no prose words, and a
    minus sign on the right between operands or as the sign of a number.

    Args:
        plain: Plain text of the row.

    Returns:
        The draft with its ``md:`` prefix, or None when the row is no such line.
    """
    m = re.fullmatch(
        r'\s*(\([a-z]\)\s+)?([a-z]+(?: [a-z]+){0,3})\s*=\s*(\S.*?)\s*', plain
    )
    if not m:
        return None
    enum, left, right = m.group(1) or '', m.group(2), m.group(3)
    if _prose_words(left):
        return None
    if _SIGNED_VALUE_RE.match(right):
        # the line may hold several definitions:
        # "sign = – 1 where ...; sign = + 1 where ..."
        value, _, rest = right.partition(' where')
        return f'md:{enum}${tex_from_text(left)} = {tex_from_text(value)}$ where{rest}'
    if _prose_words(right) or not any(c in right for c in MINUS_CHARS):
        return None
    if not re.search(r'[\w)]\s[–−]\s[\w(]', right):
        return None
    right, punct = _split_math_punct(right)
    return f'md:{enum}${tex_from_text(left)} = {tex_from_text(right)}${punct}'


# a symbol: one letter ("D", "p") or a short capital abbreviation ("LGD", "PD")
_SYM = r'(?:[A-Za-z]|[A-Z]{2,4})'
_NUM_VALUE = r'\d+(?:[.,]\d+)*(?: %| days)?'
_SYM_IS_RE = re.compile(rf'(where )?({_SYM}) is ((?:the|set by)\b.*)')
_SYM_VALUE_RE = re.compile(
    rf'(?<![\w$\\.])({_SYM}) = ({_NUM_VALUE}|[a-z]/[a-z])(?=[\s,;.)]|$)'
)
_SYM_WORDS_RE = re.compile(rf"({_SYM}) = ([a-z][a-z' -]*[;,.:]?)")
_WORDED_LEFT = r'[a-z]+(?:[ -][a-z]+){0,7}'
_WORDED_EXPR_RE = re.compile(r'(?:[A-Z][A-Za-z]*|\d+(?:[.,]\d+)*|[()/+*·-]|\s)+')
_EL_RE = re.compile(
    r'(' + _WORDED_LEFT + r') = ([A-Z]{1,3}) \[([a-z ]+)\] ([a-z ]+?)\.?'
)


def _num_tex(value: str) -> str:
    """LaTeX for a number with an optional unit: "0,25", "5 %", "10 days".

    Args:
        value: The number as printed.

    Returns:
        The LaTeX, without ``$`` signs.
    """
    num, _, unit = value.partition(' ')
    num = num.replace(',', '{,}')
    if unit == '%':
        return num + r'\,\%'
    return num + (r'\ \text{' + unit + '}' if unit else '')


def _plain_symbol_formula(plain: str) -> str | None:
    r"""Draft for rows of plain letters that are formulas or symbol definitions.

    They have no sub/superscript, operator or italics (issue #16):
      "D is the detachment point ..."     -> "$D$ is the detachment point ..."
      "(b) p = 1,5;", "if PD = 0, ..."    -> only symbol and value become math
      "k = a specific equity security;"   -> "$k$ = a specific equity security;"
      "capital ratio = 8 %."              -> "$\text{capital ratio} = 8\,\%$."
      "(b) detachment point = N / Total Names;"
      "multiplier = the multiplication factor ..." -> "$\text{multiplier}$ = ..."
    Narrow on purpose: the symbol is a letter or a short capital abbreviation,
    a worded left side has no prose words, so sentences like "It is ...",
    "A CCP shall ..." and "(a) it is ..." stay prose.

    Args:
        plain: Plain text of the row.

    Returns:
        The draft with its ``md:`` prefix, or None when the row is prose.
    """
    plain = ' '.join(plain.split())
    m = _SYM_IS_RE.fullmatch(plain)
    if m:
        return f'md:{m.group(1) or ""}${m.group(2)}$ is {m.group(3)}'
    m = _EL_RE.fullmatch(plain)
    if m and not _prose_words(m.group(1)):
        return (
            f'md:$\\text{{{m.group(1)}}} = {m.group(2)}\\ \\text{{[{m.group(3)}]}}'
            f'\\ \\text{{{m.group(4)}}}$.'
        )
    if _SYM_VALUE_RE.search(plain):
        return 'md:' + _SYM_VALUE_RE.sub(
            lambda k: f'${k.group(1)} = {_num_tex(k.group(2))}$', plain
        )
    m = _SYM_WORDS_RE.fullmatch(plain)
    if m:
        return f'md:${m.group(1)}$ = {m.group(2)}'
    m = re.fullmatch(rf'(\([a-z]\) )?({_WORDED_LEFT}) = (\S.*?)', plain)
    if not m:
        return None
    enum, left, right = m.group(1) or '', m.group(2), m.group(3)
    # "for" is allowed in the name ("risk-weight floor for senior ... positions")
    if _prose_words(re.sub(r'\bfor\b', '', left)) or left.startswith('for '):
        return None
    body, punct = _split_math_punct(right)
    if re.fullmatch(_NUM_VALUE, body):
        return f'md:{enum}$\\text{{{left}}} = {_num_tex(body)}${punct}'
    if _WORDED_EXPR_RE.fullmatch(body) and re.search(r'[/*+·]', body):
        return f'md:{enum}${tex_from_text(left)} = {tex_from_text(body)}${punct}'
    words_left = left.split()
    if (
        not enum
        and len(words_left) <= 2
        and not _prose_words(left)
        and re.match(r'[a-z]', right)
        and _prose_words(right) >= 1
        and not re.search(r'[=$·×≤≥Σ]', right)
    ):
        return f'md:$\\text{{{left}}}$ = {right}'
    return None


def text_formula(
    spans: list[dict],
    text: str,
    size: float,
) -> tuple[str, str] | None:
    """Classify a row written in ordinary fonts.

    The general rules come first, then the worded minus definitions and the
    plain-letter rows that they leave as prose.

    Args:
        spans: The spans of the row.
        text: Text of the row, without its amendment markers.
        size: The largest font size of the row.

    Returns:
        ``(kind, draft)`` as ``_text_formula`` returns it, or None when the row is
        plain prose.
    """
    tf = _text_formula(spans, text, size)
    if tf is None and size >= 8.5 and '[^' not in text:
        plain = ''.join(t for _, t in span_roles(spans))
        wd = _worded_minus_definition(plain) or _plain_symbol_formula(plain)
        if wd:
            return 'inline', wd
    return tf


def _text_formula(
    spans: list[dict],
    text: str,
    size: float,
) -> tuple[str, str] | None:
    """Classify a row written in ordinary fonts by the general rules.

    Args:
        spans: The spans of the row.
        text: Text of the row, without its amendment markers.
        size: The largest font size of the row.

    Returns:
        ``(kind, draft)``, or None when the row is plain prose. The kind is "display"
        (standalone formula, LaTeX), "cont" (LaTeX fragment that continues the formula
        above or ends a sentence) or "inline" (markdown with $...$ after ``md:``).
    """
    if '[^' in text:
        return None
    parts = span_roles(spans)
    if not parts:
        return None
    # the CRR prints footnotes at 8.4 pt, but also some formula rows and
    # captions: below 8.5 pt only a row with a sub/superscript span counts
    # (footnote references are already excluded above, footnote lines have none)
    if size < 8.5 and all(role == 'norm' for role, _ in parts):
        return None
    plain = ''.join(t for _, t in parts)
    chars = [s for s in spans if s['text'].strip()]
    n = sum(len(s['text'].strip()) for s in chars) or 1
    italic = sum(len(s['text'].strip()) for s in chars if 'Italic' in s['font']) / n
    small = any(r != 'norm' for r, _ in parts)
    has_eq = '=' in plain
    has_ops = any(c in '··•×≤≥Σ∑√∈≠±' for c in plain)

    words_all = [w for w in re.findall(r'[a-z]{3,}', plain) if w not in TEX_FUNCS]
    if small and not words_all:  # pure math
        # with "=" or an operator it is a formula; otherwise a fragment that
        # continues the formula above or ends a sentence ("... NICA_MA.")
        return ('display' if has_eq or has_ops else 'cont'), tex_from_parts(parts)
    if has_eq and has_ops and _prose_words(plain) == 0 and len(plain.strip()) < 90:
        return 'display', tex_from_parts(parts)  # e.g. "RiskPosition = δ · AdjNot · MF"

    # split the parts at the first "="
    left, right, seen = [], [], False
    for role, t in parts:
        if not seen and role == 'norm' and '=' in t:
            a, _, b = t.partition('=')
            left.append((role, a))
            right.append((role, b))
            seen = True
        elif seen:
            right.append((role, t))
        else:
            left.append((role, t))
    left_norm = ''.join(t for r, t in left if r == 'norm').strip()
    right_text = ''.join(t for _, t in right)
    words_right = [
        w for w in re.findall(r'[a-z]{3,}', right_text) if w not in TEX_FUNCS
    ]

    # "symbol = definition" lines: the symbol becomes math, the words stay text
    if (
        has_eq
        and 0 < len(left_norm) <= 30
        and len(left_norm.split()) <= 4
        and not left_norm.startswith(('(', '‘', "'"))
        and not re.search(r'\b[a-z]{4,}\b', left_norm)
        and len(words_right) >= 2
        and _prose_words(right_text) >= 1
    ):
        rhs = (
            md_from_parts(right)
            if any(r != 'norm' for r, _ in right)
            else re.sub(r'\s+', ' ', right_text).strip()
        )
        sym = re.sub(r'\s*\*\s*$', '^{*}', tex_from_parts(left))  # "E *" -> "E^{*}"
        return 'inline', f'md:${sym}$ = {rhs}'

    if has_eq or has_ops:
        if _prose_words(plain) >= 2:  # a sentence containing math
            return ('inline', 'md:' + md_from_parts(parts)) if small else None
        if italic > 0.6 or small:
            return 'display', tex_from_parts(parts)
        if (
            has_eq
            and len(words_right) < 2
            and len(left_norm.split()) <= 4
            and not re.search(r'[a-z]{2,}', left_norm)
            and not left_norm.startswith('(')
        ):
            tex, punct = _split_math_punct(tex_from_parts(parts))
            return 'inline', f'md:${tex}${punct}'
        return None
    if small:
        return 'inline', 'md:' + md_from_parts(parts)
    return None


# ("a" is left out: it is also a common variable name)
PROSE_WORDS = {
    'the',
    'of',
    'for',
    'which',
    'that',
    'with',
    'and',
    'in',
    'to',
    'an',
    'is',
    'as',
    'by',
    'where',
    'shall',
    'be',
    'are',
    'on',
    'or',
    'from',
    'at',
    'if',
    'its',
    'this',
    'under',
    'referred',
}


GREEK_TEX = {
    'α': r'\alpha',
    'β': r'\beta',
    'γ': r'\gamma',
    'δ': r'\delta',
    'ε': r'\varepsilon',
    'θ': r'\theta',
    'λ': r'\lambda',
    'μ': r'\mu',
    'ρ': r'\rho',
    'σ': r'\sigma',
    'ψ': r'\psi',
    'Δ': r'\Delta',
}
COMPARE_TEX = {'≤': r'\leq', '≥': r'\geq'}


def math_in_prose(text: str) -> str:
    """Wrap math left in running text in $...$.

    Covers Greek letters (with a lowercase index, e.g. "ρkl"), square roots, "a × b"
    and comparisons.

    Args:
        text: The text. Math already between $ signs is left alone.

    Returns:
        The text with the math wrapped.
    """
    if not re.search(r'[αβγδεθλμρσψΔ√×≤≥\u0387·]', text):
        return text
    text = re.sub(
        r'(\$[^$]+)\$ ?([<>≤≥]) ?(\d[\d,.]*|[A-Za-z]\b)',
        lambda m: m.group(1)
        + ' '
        + COMPARE_TEX.get(m.group(2), m.group(2))
        + ' '
        + m.group(3)
        + '$',
        text,
    )
    parts = re.split(r'(\$[^$]*\$)', text)  # leave existing math alone
    for i in range(0, len(parts), 2):
        t = parts[i]
        t = re.sub(
            r'(?<![\w$\\])([αβγδεθλμρσψΔ])([a-z]{1,3})?(?![\w])',
            lambda m: '$'
            + GREEK_TEX[m.group(1)]
            + (f'_{{{m.group(2)}}}' if m.group(2) else '')
            + '$',
            t,
        )
        t = re.sub(r'√(\d+)', r'$\\sqrt{\1}$', t)
        t = re.sub(r'\(\s*(\w+)\s*×\s*(\w+)\s*\)', r'$(\1 \\times \2)$', t)
        t = re.sub(r'\(\s*(\w+)\s*[·\u0387]\s*(\w+)\s*\)', r'$(\1 \\cdot \2)$', t)
        t = re.sub(r'(?<=\s)(\S+) ≤ (\S+) ≤ (?=\S)', r'\1 $\\leq \2 \\leq$ ', t)
        t = re.sub(
            r'(\b\w+) ([≤≥]) (\w+\b)',
            lambda m: '$'
            + m.group(1)
            + ' '
            + COMPARE_TEX[m.group(2)]
            + ' '
            + m.group(3)
            + '$',
            t,
        )
        parts[i] = t
    return ''.join(parts)


def _prose_words(text: str) -> int:
    """Count the words of a text that mark it as prose.

    Args:
        text: The text.

    Returns:
        How many of its words are in ``PROSE_WORDS``.
    """
    return sum(1 for w in re.findall(r'[A-Za-z]+', text) if w.lower() in PROSE_WORDS)


def cell_with_scripts(lines: list[list[dict]]) -> str | None:
    """Rebuild a table cell that holds a sub- or superscript.

    A script is a span smaller than the main size of the cell. It becomes inline math
    on the token before it, as in text rows. The PDF lines are joined with <br> as
    PyMuPDF does; a script that continues on the next line is merged.

    Args:
        lines: The spans of each PDF line of the cell.

    Returns:
        The markdown of the cell, or None when it has no script.
    """
    lines = [[s for s in ln if s['text'].strip()] for ln in lines]
    lines = [ln for ln in lines if ln]
    if not lines:
        return None
    main = max(s['size'] for ln in lines for s in ln)
    if not any(s['size'] < main * 0.8 for ln in lines for s in ln):
        return None
    all_main = sorted(
        s['bbox'][3] for ln in lines for s in ln if s['size'] >= main * 0.8
    )
    parts: list[tuple[str, str]] = []
    for ln in lines:
        own = sorted(s['bbox'][3] for s in ln if s['size'] >= main * 0.8)
        base_y1 = (own or all_main)[len(own or all_main) // 2]
        lp: list[tuple[str, str]] = []
        for s in sorted(ln, key=lambda s: s['bbox'][0]):
            if s['size'] < main * 0.8:
                role = 'sup' if s['bbox'][3] < base_y1 - 2 else 'sub'
                text = s['text'].strip()
            else:
                role, text = 'norm', s['text']
            if lp and lp[-1][0] == role and role != 'norm':
                lp[-1] = (role, lp[-1][1] + text)
            else:
                lp.append((role, text))
        if parts and parts[-1][0] != 'norm' and parts[-1][0] == lp[0][0]:
            parts[-1] = (parts[-1][0], parts[-1][1] + lp[0][1])
            lp = lp[1:]
        elif parts:
            parts.append(('norm', '\n'))
        parts += lp
    md = md_from_parts(parts)
    return re.sub(r' ?\n ?', '<br>', md)
