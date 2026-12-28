"""Run the quality checks of the repo on Python files. Exit code 1 on a failure.

Checks, in the order of ``QUALITY_CHECKS`` in ``dev_tools/quality_checks.py``:

* ``custom-rules``: the repo's own rules, which Ruff does not have, such as
  ``CUST001 vertical-signature``. See ``dev_tools/custom_rules.py``.
* ``ruff-check``: the lint rules of ``[tool.ruff.lint]`` in ``pyproject.toml``.
* ``ruff-format``: the files are formatted as ``[tool.ruff]`` of ``pyproject.toml``
  sets.

``--fix`` first applies the automatic fixes of every check, in that order: the custom
rules add the comma of each vertical signature, ``ruff check`` applies its safe fixes,
and ``ruff format`` then formats the result, with those parameters one per line. Then
every check runs. What is left needs a person.

``--select`` runs only the named checks, for example ``--select custom-rules``.

Which files are checked is set only in ``[tool.ruff]`` of ``pyproject.toml``: Ruff
searches the given folders, and leaves out the excluded files even when they are named.

The git pre-commit hook (``.githooks/pre-commit``) and every pull request
(``.github/workflows/code-checks.yml``) run this script.

Usage
-----
.venv/Scripts/python -m dev_tools.scripts.check_code_quality            # the whole repo
.venv/Scripts/python -m dev_tools.scripts.check_code_quality vault_lib  # files, folders
.venv/Scripts/python -m dev_tools.scripts.check_code_quality --fix vault_lib/notes.py
.venv/Scripts/python -m dev_tools.scripts.check_code_quality --select custom-rules
"""

from __future__ import annotations

import argparse
from pathlib import Path

from dev_tools.quality_checks import CHECK_NAMES, run_checks
from dev_tools.script_io import REPO_ROOT, terminal_report


def main(argv: list[str] | None = None) -> int:
    """Run the checks and print the result of each.

    Args:
        argv: Command-line arguments. None reads them from ``sys.argv``.

    Returns:
        The exit code: 0 when every check passes, else 1.
    """
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument(
        'paths',
        nargs='*',
        type=Path,
        help='files or folders to check (default: the whole repo)',
    )
    ap.add_argument(
        '--fix',
        action='store_true',
        help='apply the automatic fixes before checking',
    )
    ap.add_argument(
        '--select',
        action='append',
        choices=CHECK_NAMES,
        metavar='CHECK',
        help=f'run only this check; repeat for more ({", ".join(CHECK_NAMES)})',
    )
    args = ap.parse_args(argv)

    results = run_checks(
        args.paths or [REPO_ROOT],
        REPO_ROOT,
        fix=args.fix,
        select=args.select,
    )
    print(terminal_report(results))
    return 0 if all(result.ok for result in results) else 1


if __name__ == '__main__':
    raise SystemExit(main())
