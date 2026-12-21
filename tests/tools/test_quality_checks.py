"""Tests of ``tools.quality_checks``, with Ruff run on a small repo in ``tmp_path``."""

from __future__ import annotations

from pathlib import Path

import pytest

from tools.quality_checks import (
    CHECK_NAMES,
    QUALITY_CHECKS,
    CustomRulesCheck,
    RuffFormatCheck,
    RuffLintCheck,
    checked_files,
    run_checks,
)

PYPROJECT = """\
[tool.ruff]
line-length = 88
extend-exclude = ["excluded"]

[tool.ruff.format]
quote-style = "single"

[tool.ruff.lint]
select = ["F"]
"""
UNFORMATTED = 'def f(a,b):\n    return a+b\n'
VERTICAL = 'def f(\n    a,\n    b,\n):\n    return a + b\n'
UNUSED_IMPORT = '"""Doc."""\n\nimport json\n\n\ndef f(a,b):\n    return a+b\n'


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A repo root with Ruff settings, a package and an excluded folder.

    Args:
        tmp_path: pytest's temporary folder.

    Returns:
        The repo root.
    """
    (tmp_path / 'pyproject.toml').write_text(PYPROJECT, encoding='utf-8')
    for name in ('package/module.py', 'package/notes.txt', 'excluded/old.py'):
        path = tmp_path / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(UNFORMATTED, encoding='utf-8')
    return tmp_path


def test_check_names_are_in_fix_order() -> None:
    assert CHECK_NAMES == ('custom-rules', 'ruff-check', 'ruff-format')
    assert [check.name for check in QUALITY_CHECKS] == list(CHECK_NAMES)


def test_checked_files_follow_the_ruff_settings(repo: Path) -> None:
    module = (repo / 'package' / 'module.py').resolve()
    assert checked_files([repo], repo) == [module]
    assert checked_files([repo / 'excluded' / 'old.py'], repo) == []
    assert checked_files([repo / 'package' / 'notes.txt'], repo) == []
    assert checked_files([repo.parent], repo) == [module]


def test_run_checks_reports_every_failure(repo: Path) -> None:
    results = run_checks([repo], repo)
    assert [(result.name, result.ok) for result in results] == [
        ('custom-rules', False),
        ('ruff-check', True),
        ('ruff-format', False),
    ]
    assert results[0].output == (
        'package/module.py:1:1: CUST001 vertical-signature: '
        'f: no comma after the last parameter'
    )
    assert (repo / 'package' / 'module.py').read_text(encoding='utf-8') == UNFORMATTED


def test_run_checks_fix_makes_a_vertical_signature(repo: Path) -> None:
    results = run_checks([repo], repo, fix=True)
    assert all(result.ok for result in results)
    assert (repo / 'package' / 'module.py').read_text(encoding='utf-8') == VERTICAL
    assert (repo / 'excluded' / 'old.py').read_text(encoding='utf-8') == UNFORMATTED


def test_run_checks_fix_formats_what_a_lint_fix_leaves(repo: Path) -> None:
    module = repo / 'package' / 'module.py'
    module.write_text(UNUSED_IMPORT, encoding='utf-8')
    results = run_checks([repo], repo, fix=True)
    assert all(result.ok for result in results)
    assert module.read_text(encoding='utf-8') == f'"""Doc."""\n\n\n{VERTICAL}'


def test_an_unfixable_lint_rule_is_reported_and_not_fixed(repo: Path) -> None:
    module = repo / 'package' / 'module.py'
    module.write_text(UNUSED_IMPORT, encoding='utf-8')
    checks = (
        CustomRulesCheck(),
        RuffLintCheck(unfixable=('F401',)),
        RuffFormatCheck(),
    )
    results = run_checks([repo], repo, fix=True, checks=checks)
    assert [result.name for result in results if not result.ok] == ['ruff-check']
    assert 'F401' in results[1].output
    fixed = module.read_text(encoding='utf-8')
    assert fixed == f'"""Doc."""\n\nimport json\n\n\n{VERTICAL}'


def test_run_checks_select_runs_only_the_named_checks(repo: Path) -> None:
    results = run_checks([repo], repo, fix=True, select=['custom-rules'])
    assert [result.name for result in results] == ['custom-rules']
    assert results[0].ok
    fixed = (repo / 'package' / 'module.py').read_text(encoding='utf-8')
    assert fixed == 'def f(a,b,):\n    return a+b\n'


def test_run_checks_without_checked_files_runs_nothing(repo: Path) -> None:
    assert run_checks([repo / 'excluded'], repo) == []


def test_custom_rules_check_skips_text_that_is_not_python(repo: Path) -> None:
    module = repo / 'package' / 'module.py'
    module.write_text('def f(a, b:\n', encoding='utf-8')
    check = CustomRulesCheck()
    assert check.check([module.resolve()], repo).ok
    check.fix([module.resolve()], repo)
    assert module.read_text(encoding='utf-8') == 'def f(a, b:\n'
