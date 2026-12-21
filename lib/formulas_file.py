"""The formulas file: formula ids, their LaTeX and the row fingerprints.

Reads the ``formulas/<pdf-stem>.formulas.txt`` file that maps formula ids
(``p<page>-formula-<n>``, ``p<page>-symbol-<n>``, ``p<page>-text-<n>``) to
LaTeX, sorts the ids, and warns when text ids point at a different row than
the one they were drafted for. Standard library only. The rules for everything
in ``lib/`` are in the docstring of ``lib/__init__.py``.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

__all__ = ['fid_key', 'load_formulas', 'load_row_fingerprints', 'report_drift']


def fid_key(fid: str) -> tuple[int, str, int]:
    """Sort key for formula ids: page, then kind, then number.

    ``p5-formula-2`` comes before ``p12-formula-1``.

    Args:
        fid: The formula id.

    Returns:
        The page, the kind and the number. ``(0, '', 0)`` for any other text.
    """
    m = re.match(r'p(\d+)-(formula|symbol|text)-(\d+)$', fid)
    return (int(m.group(1)), m.group(2), int(m.group(3))) if m else (0, '', 0)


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

    Args:
        path: The formulas file.

    Returns:
        Formula id -> value. Ids without a value are left out.
    """
    text = path.read_text(encoding='utf-8')
    if path.suffix == '.json':
        return json.loads(text)
    out: dict[str, str] = {}
    fid = None
    buf: list[str] = []
    for line in text.splitlines():
        m = re.match(r'^===\s*(\S+)\s*$', line)
        if m:
            if fid:
                out[fid] = '\n'.join(buf).strip()
            fid, buf = m.group(1), []
        elif line.startswith('#'):
            continue
        elif fid:
            buf.append(line)
    if fid:
        out[fid] = '\n'.join(buf).strip()
    return {k: v for k, v in out.items() if v}


def load_row_fingerprints(path: Path) -> tuple[dict[str, str], int]:
    """Read the ``# row: <text>`` fingerprints of a formulas file.

    ``--draft-text-formulas`` writes the plain text of the row a text id
    (``p<page>-text-<n>``) was drafted for, as a comment directly under its
    ``=== <id>`` line. ``load_formulas`` ignores these lines, so values do
    not change. Not read for ``.json`` files.

    Args:
        path: The formulas file.

    Returns:
        Formula id -> fingerprint, and the number of text ids in the file without one.
    """
    if path.suffix == '.json':
        return {}, 0
    out: dict[str, str] = {}
    texts: set[str] = set()
    fid = None
    for line in path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^===\s*(\S+)\s*$', line)
        if m:
            fid = m.group(1)
            if '-text-' in fid:
                texts.add(fid)
        elif fid and line.startswith('# row:'):
            out[fid] = ' '.join(line[len('# row:') :].split())
    return out, len(texts - set(out))


def report_drift(
    path: Path | None,
    row_text: dict[str, str],
) -> None:
    """Warn about text ids whose row changed since the formulas file was made.

    Text ids are positional, so a new text formula on a page shifts the later
    ids and their entries would silently apply to other rows. Compare each
    stored fingerprint with the row the id points at in this run.

    Args:
        path: The formulas file. Nothing is checked when it is None or missing.
        row_text: Text-formula id -> plain text of its row in this run.
    """
    if not path or not path.exists():
        return
    stored, nofp = load_row_fingerprints(path)
    by_row: dict[tuple[int, str], str] = {}
    for fid, row in row_text.items():
        by_row[(int(fid.split('-')[0][1:]), row)] = fid
    moved = []
    for fid in sorted(stored, key=fid_key):
        if fid in row_text and stored[fid] != row_text[fid]:
            moved.append(fid)
    if moved:
        print(
            f'WARNING: {len(moved)} text ids now point at a different row (ids shifted?):'
        )
        for fid in moved:
            page = int(fid.split('-')[0][1:])
            new_id = by_row.get((page, stored[fid]))
            print(
                f'  {fid}: file row: {stored[fid]!r}; PDF row now: {row_text[fid]!r}'
                + (f' -> now {new_id}' if new_id else '')
            )
    if nofp:
        print(
            f"{nofp} text ids in the formulas file have no '# row:' fingerprint "
            '(drift cannot be checked for them)'
        )
