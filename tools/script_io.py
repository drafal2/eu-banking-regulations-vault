"""What the scripts of ``tools/scripts/`` read and print.

* ``REPO_ROOT``: the repo root, which every script checks from.
* ``hook_file``: the Python file named by the JSON that Claude Code passes to the
  ``Edit`` and ``Write`` hook of ``.claude/settings.json``.
* ``terminal_report`` and ``hook_report``: the results of the quality checks, as
  text for a person in a terminal and for Claude.

Standard library only. The rules for everything in ``tools/`` are in the docstring of
``tools/__init__.py``.
"""

from __future__ import annotations

from pathlib import Path

from tools.quality_checks import RUFF_SUFFIXES, CheckResult

REPO_ROOT = Path(__file__).resolve().parents[1]


def hook_file(
    payload: dict,
    root: Path,
) -> Path | None:
    """The Python file that a Claude Code ``Edit`` or ``Write`` hook payload names.

    Args:
        payload: The JSON that Claude Code passes to the hook on stdin.
        root: The repo root.

    Returns:
        The file, when it is in the repo and has a suffix of ``RUFF_SUFFIXES``; else
        None. Whether the file is excluded is left to ``checked_files``.
    """
    name = payload.get('tool_input', {}).get('file_path')
    if not name:
        return None
    path = Path(name).resolve()
    if path.suffix not in RUFF_SUFFIXES or not path.is_relative_to(root.resolve()):
        return None
    return path


def terminal_report(results: list[CheckResult]) -> str:
    """The results of the quality checks, for a person in a terminal.

    Args:
        results: The results, as ``run_checks`` returns them.

    Returns:
        One ``ok`` or ``FAIL`` line per check, each failure followed by what it found.
    """
    if not results:
        return 'No Python files to check.'
    lines = []
    for result in results:
        lines.append(f'{"ok  " if result.ok else "FAIL"} {result.name}')
        if not result.ok:
            lines.append(result.output.strip())
    return '\n'.join(lines)


def hook_report(
    results: list[CheckResult],
    path: Path,
) -> str:
    """The failed quality checks of one edited file, for Claude.

    Args:
        results: The results, as ``run_checks`` returns them.
        path: The edited file.

    Returns:
        One block per failed check, naming the check and the file. Empty when every
        check passed.
    """
    return '\n\n'.join(
        f'{result.name} failed on {path.name}:\n{result.output.strip()}'
        for result in results
        if not result.ok
    )
