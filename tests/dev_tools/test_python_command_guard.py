"""Tests of ``dev_tools.python_command_guard``."""

from __future__ import annotations

from pathlib import Path

import pytest

from dev_tools.python_command_guard import global_python, guard_report, venv_python


@pytest.fixture(params=['.venv/Scripts/python.exe', '.venv/bin/python'])
def python_path(request: pytest.FixtureRequest) -> str:
    return request.param


@pytest.fixture
def repo(
    tmp_path: Path,
    python_path: str,
) -> Path:
    python = tmp_path / python_path
    python.parent.mkdir(parents=True)
    python.touch()
    return tmp_path


@pytest.mark.parametrize(
    ('command', 'program'),
    [
        ('python -m pytest', 'python'),
        ('python3.11 x.py', 'python3.11'),
        ('pip install x', 'pip'),
        ('ruff check .', 'ruff'),
        ('/c/Python311/python.exe x.py', '/c/Python311/python.exe'),
        ('/usr/bin/python3 x.py', '/usr/bin/python3'),
        ('cd vault_lib && python x.py', 'python'),
        ('git status\npython x.py', 'python'),
        ('cat a.json | python -m json.tool', 'python'),
        ('git ls-files -z | xargs -0 -n 1 python x.py', 'python'),
        ('PYTHONUTF8=1 timeout 60 python x.py', 'python'),
        ('for f in *; do python "$f"; done', 'python'),
        ('n=$(python -c "print(1)")', 'python'),
        ('cat <<EOF > a.txt\ntext\nEOF\npython x.py', 'python'),
        ("# don't stop here\npython x.py", 'python'),
    ],
)
def test_global_python_in_bash(
    command: str,
    program: str,
) -> None:
    assert global_python(command, 'Bash') == program


@pytest.mark.parametrize(
    'command',
    [
        '.venv/Scripts/python -m pytest',
        '"C:/a repo/.venv/Scripts/python.exe" x.py',
        '.venv/bin/python -m pytest',
        '/home/user/repo/.venv/bin/python x.py',
        'source .venv/Scripts/activate && python x.py',
        'source .venv/bin/activate && python x.py',
        'python -m venv --upgrade-deps .venv',
        'sh dev_tools/shell/choose_python.sh -m dev_tools.scripts.check_code_quality',
        'grep -rn python .',
        'command -v python',
        'git commit -m "docs: a; python b"',
        'git commit -m "say \\"a; python b\\""',
        "cat <<'EOF' > a.txt\npython x.py\nEOF",
        'ls  # then; python x.py',
        'ls ${dir}/python',
        '',
    ],
)
def test_other_bash_commands_are_allowed(command: str) -> None:
    assert global_python(command, 'Bash') is None


@pytest.mark.parametrize(
    ('command', 'program'),
    [
        ('Set-Location vault_lib; python x.py', 'python'),
        ('& "C:\\Python311\\python.exe" x.py', 'C:\\Python311\\python.exe'),
        ('$out = py -3 x.py', 'py'),
        ('ls | ForEach-Object { python $_ }', 'python'),
        ("$t = @'\ntext\n'@\npython x.py", 'python'),
    ],
)
def test_global_python_in_powershell(
    command: str,
    program: str,
) -> None:
    assert global_python(command, 'PowerShell') == program


@pytest.mark.parametrize(
    'command',
    [
        '.venv\\Scripts\\python -m pytest',
        '& "C:\\a repo\\.venv\\Scripts\\python.exe" x.py',
        '.venv\\Scripts\\Activate.ps1; python x.py',
        'Get-Command python',
        "git commit -m @'\npython x.py\n'@",
        'git commit -m "say `"a; python b`""',
    ],
)
def test_other_powershell_commands_are_allowed(command: str) -> None:
    assert global_python(command, 'PowerShell') is None


def test_guard_report_names_the_python_to_run(
    repo: Path,
    python_path: str,
) -> None:
    payload = {'tool_name': 'Bash', 'tool_input': {'command': 'python x.py'}}
    assert venv_python(repo) == python_path
    report = guard_report(payload, repo)
    assert '`python`' in report
    assert f'`{python_path}`' in report


def test_guard_report_allows_everything_without_a_venv(tmp_path: Path) -> None:
    payload = {'tool_name': 'Bash', 'tool_input': {'command': 'python x.py'}}
    assert venv_python(tmp_path) is None
    assert guard_report(payload, tmp_path) == ''


@pytest.mark.parametrize('payload', [{}, {'tool_input': {}}])
def test_guard_report_allows_a_payload_without_a_command(
    payload: dict,
    repo: Path,
) -> None:
    assert guard_report(payload, repo) == ''
