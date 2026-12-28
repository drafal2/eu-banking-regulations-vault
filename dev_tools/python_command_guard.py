"""Find the shell commands of Claude that run a Python other than the one of ``.venv``.

``guard_report`` reads the JSON that Claude Code passes to the ``PreToolUse`` hook of
``.claude/settings.json`` and returns the message that blocks the command, or an empty
text. Nothing is blocked while the repo has no ``.venv``, as in a new clone.

The command is split with regular expressions, not with a real shell parser. It finds
``python``, ``py``, ``pip``, ``pytest`` and ``ruff`` as the program of a command, also
after ``&&``, a pipe or ``xargs``. It does not find a program named by a variable, or
one inside a quoted text, such as ``bash -c "python x.py"``.
"""

from __future__ import annotations

import re
from pathlib import Path

VENV_PYTHONS = ('.venv/Scripts/python.exe', '.venv/bin/python')  # Windows, others

# The programs that belong to one Python installation.
PYTHON_PROGRAM = re.compile(r'(pythonw?|py|pip|pytest|ruff)[\d.]*(\.exe)?', re.I)
ACTIVATE = re.compile(r'\.venv[\\/]\w+[\\/]activate', re.I)

# Words that can stand before the program of a command, and their arguments.
PREFIXES = {'!', 'do', 'elif', 'else', 'env', 'exec', 'if', 'nohup', 'then', 'time'}
PREFIXES |= {'timeout', 'until', 'while', 'xargs'}
PREFIX_ARGUMENT = re.compile(r'-.*|\d+\w?|\{\}')
ASSIGNMENT = re.compile(r'\w+=')

# Text that a command passes on as data: a Bash heredoc, a PowerShell here-string.
HEREDOC = re.compile(
    r'(?<!<)<<-?[ ]*(["\']?)(\w+)\1(?P<rest>[^\n]*)\n(?:.*?\n)??[ \t]*\2(?=\s|$)',
    re.S,
)
HERE_STRING = re.compile(r'@(["\'])\r?\n.*?\n\1@', re.S)

# A comment, the end of a command, or a word with its quoted parts.
BASH_TOKEN = re.compile(
    r"""(?P<comment>(?<!\S)\#[^\n]*)
    | (?P<end>[\n;|&()`])
    | (?P<word>(?:'[^']*' | "(?:\\.|[^"\\])*" | \\. | [^\s;|&()`'"\\])+)""",
    re.S | re.X,
)
POWERSHELL_TOKEN = re.compile(
    r"""(?P<comment>(?<!\S)\#[^\n]*)
    | (?P<end>[\n;|&()])
    | (?P<word>(?:'[^']*' | "(?:`.|[^"`])*" | `. | [^\s;|&()`'"])+)""",
    re.S | re.X,
)


def venv_python(root: Path) -> str | None:
    """The Python of the repo's virtual environment.

    Args:
        root: The repo root.

    Returns:
        Its path from the repo root, or None when the repo has no ``.venv``.
    """
    return next((name for name in VENV_PYTHONS if (root / name).is_file()), None)


def simple_commands(
    command: str,
    tool: str,
) -> list[list[str]]:
    """Split a command line into its single commands.

    Args:
        command: The command line, which can have several lines.
        tool: The Claude Code tool that runs it: ``PowerShell``, or ``Bash``.

    Returns:
        The words of each command, without quotes. Comments and the text of heredocs
        and here-strings are left out.
    """
    if tool == 'PowerShell':
        token, text = POWERSHELL_TOKEN, HERE_STRING.sub("''", command)
    else:
        token, text = BASH_TOKEN, HEREDOC.sub(r'\g<rest>', command)
    commands: list[list[str]] = [[]]
    for match in token.finditer(text):
        word = match['word']
        if match['end'] or word in ('{', '}'):
            commands.append([])
        elif word:
            # An escaped line end joins two lines, so it is not part of a word.
            word = re.sub(r'[\\`]\n|["\']', '', word)
            if word:
                commands[-1].append(word)
    return [words for words in commands if words]


def program_words(words: list[str]) -> list[str]:
    """Drop what stands before the program of a command.

    Args:
        words: The words of one command.

    Returns:
        The program and its arguments, without assignments and ``PREFIXES``.
    """
    if len(words) > 1 and words[0].startswith('$') and words[1] == '=':
        words = words[2:]
    prefixed = False
    for i, word in enumerate(words):
        if word.lower() in PREFIXES:
            prefixed = True
        elif not ASSIGNMENT.match(word) and not (
            prefixed and PREFIX_ARGUMENT.fullmatch(word)
        ):
            return words[i:]
    return []


def global_python(
    command: str,
    tool: str,
) -> str | None:
    """Find a program of a Python outside ``.venv`` in a command line.

    Args:
        command: The command line.
        tool: The Claude Code tool that runs it: ``PowerShell``, or ``Bash``.

    Returns:
        The first such program as it is written, or None. ``python -m venv`` is
        allowed, and so is everything after the activation of ``.venv``.
    """
    for words in simple_commands(command, tool):
        if any(ACTIVATE.search(word) for word in words[:2]):
            return None
        program, *arguments = program_words(words) or ['']
        parts = re.split(r'[\\/]', program)
        if '.venv' in parts or not PYTHON_PROGRAM.fullmatch(parts[-1]):
            continue
        if ('-m', 'venv') not in zip(arguments, arguments[1:], strict=False):
            return program
    return None


def guard_report(
    payload: dict,
    root: Path,
) -> str:
    """The message that blocks a command of Claude.

    Args:
        payload: The JSON that Claude Code passes to the hook on stdin.
        root: The repo root.

    Returns:
        What to run instead, or an empty text when the command may run.
    """
    python = venv_python(root)
    command = payload.get('tool_input', {}).get('command')
    if python is None or not command:
        return ''
    program = global_python(command, payload.get('tool_name', 'Bash'))
    if program is None:
        return ''
    return (
        f'Blocked: `{program}` is not the Python of this repo. From the repo root run '
        f'`{python}` instead, and pip, pytest and ruff as `{python} -m <name>`.'
    )
