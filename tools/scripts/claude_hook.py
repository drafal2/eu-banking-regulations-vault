"""Check the Python file that Claude just edited. The Claude Code hook of the repo.

``.claude/settings.json`` runs it after every ``Edit`` and ``Write``. It reads the hook
JSON from stdin and, when the edited file is a checked file of the repo, runs the
quality checks of ``tools/scripts/check_code_quality.py`` on it. ``--fix`` first
applies their automatic fixes, except that an unused import is reported and not
removed: the code that uses it may come in the next edit. Any other file is left alone.

Exit code 2 with the failed checks on stderr, which Claude Code passes back to
Claude; else 0.

Usage
-----
python -m tools.scripts.claude_hook --fix < hook.json
"""

from __future__ import annotations

import argparse
import json
import sys

from tools.quality_checks import (
    CustomRulesCheck,
    RuffFormatCheck,
    RuffLintCheck,
    run_checks,
)
from tools.script_io import REPO_ROOT, hook_file, hook_report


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
    # The checks of QUALITY_CHECKS, in the same order. An import can be added one edit
    # before the code that uses it, so an unused import (F401) is reported, not removed.
    hook_checks = (
        CustomRulesCheck(),
        RuffLintCheck(unfixable=('F401',)),
        RuffFormatCheck(),
    )
    results = run_checks([path], REPO_ROOT, fix=args.fix, checks=hook_checks)
    report = hook_report(results, path)
    if not report:
        return 0
    print(report, file=sys.stderr)
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
