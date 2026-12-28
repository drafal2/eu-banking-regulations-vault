"""Check the Python file that Claude just edited. The Claude Code hook for edits.

``.claude/settings.json`` runs it after every ``Edit`` and ``Write``. It reads the hook
JSON from stdin and, when the edited file is a checked file of the repo, runs the
``custom-rules`` and ``ruff-format`` checks on it. ``--fix`` first applies their
automatic fixes. Any other file is left alone.

The lint rules (``ruff-check``) are left out: in the middle of a change they report
code that is not finished yet. ``dev_tools/scripts/check_code_quality.py`` runs them on
the finished change.

Exit code 2 with the failed checks on stderr, which Claude Code passes back to
Claude; else 0.

Usage
-----
.venv/Scripts/python -m dev_tools.claude_hooks.check_edited_file --fix < hook.json
"""

from __future__ import annotations

import argparse
import json
import sys

from dev_tools.quality_checks import run_checks
from dev_tools.script_io import REPO_ROOT, hook_file, hook_report


def main(argv: list[str] | None = None) -> int:
    """Check the edited file and print the failures for Claude.

    Args:
        argv: Command-line arguments. None reads them from ``sys.argv``.

    Returns:
        The exit code: 2 when a check fails, else 0.
    """
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument(
        '--fix',
        action='store_true',
        help='apply the automatic fixes before checking',
    )
    args = ap.parse_args(argv)

    path = hook_file(json.load(sys.stdin), REPO_ROOT)
    if path is None:
        return 0
    results = run_checks(
        [path],
        REPO_ROOT,
        fix=args.fix,
        select=['custom-rules', 'ruff-format'],
    )
    report = hook_report(results, path)
    if not report:
        return 0
    print(report, file=sys.stderr)
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
