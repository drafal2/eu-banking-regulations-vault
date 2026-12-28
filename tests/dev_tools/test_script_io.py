"""Tests of ``dev_tools.script_io``."""

from __future__ import annotations

from pathlib import Path

import pytest

from dev_tools.quality_checks import CheckResult
from dev_tools.script_io import REPO_ROOT, hook_file, hook_report, terminal_report

PASSED = CheckResult('ruff-format', True, '')
FAILED = CheckResult('ruff-check', False, 'a.py:1:1: F401 unused\n')


def test_repo_root_holds_the_pyproject() -> None:
    assert (REPO_ROOT / 'pyproject.toml').is_file()


def test_hook_file_returns_a_python_file_of_the_repo(tmp_path: Path) -> None:
    payload = {'tool_input': {'file_path': str(tmp_path / 'vault_lib' / 'x.py')}}
    assert hook_file(payload, tmp_path) == (tmp_path / 'vault_lib' / 'x.py').resolve()


@pytest.mark.parametrize(
    'payload',
    [
        {},
        {'tool_input': {}},
        {'tool_input': {'file_path': ''}},
        {'tool_input': {'file_path': 'notes.md'}},
    ],
)
def test_hook_file_ignores_other_payloads(
    payload: dict,
    tmp_path: Path,
) -> None:
    assert hook_file(payload, tmp_path) is None


def test_hook_file_ignores_a_file_outside_the_repo(tmp_path: Path) -> None:
    payload = {'tool_input': {'file_path': str(tmp_path / 'x.py')}}
    assert hook_file(payload, tmp_path / 'repo') is None


def test_terminal_report() -> None:
    assert terminal_report([PASSED, FAILED]) == (
        'ok   ruff-format\nFAIL ruff-check\na.py:1:1: F401 unused'
    )
    assert terminal_report([]) == 'No Python files to check.'


def test_hook_report_names_only_the_failures() -> None:
    assert hook_report([PASSED, FAILED], Path('vault_lib/a.py')) == (
        'ruff-check failed on a.py:\na.py:1:1: F401 unused'
    )
    assert hook_report([PASSED], Path('vault_lib/a.py')) == ''
