"""Block a shell command of Claude that runs a Python other than the one of ``.venv``.

``.claude/settings.json`` runs it before every ``Bash`` and ``PowerShell`` command. It
reads the hook JSON from stdin. ``dev_tools/python_command_guard.py`` says what it
finds and what it cannot find. Nothing is blocked while the repo has no ``.venv``.

Exit code 2 with the reason on stderr, which stops the command and which Claude Code
passes back to Claude; else 0.

Usage
-----
.venv/Scripts/python -m dev_tools.claude_hooks.check_command_python < hook.json
"""

from __future__ import annotations

import json
import sys

from dev_tools.python_command_guard import guard_report
from dev_tools.script_io import REPO_ROOT


def main() -> int:
    """Check the command and print the reason when it is blocked.

    Returns:
        The exit code: 2 when the command is blocked, else 0.
    """
    report = guard_report(json.load(sys.stdin), REPO_ROOT)
    if not report:
        return 0
    print(report, file=sys.stderr)
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
