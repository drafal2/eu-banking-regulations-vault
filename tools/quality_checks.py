"""The quality checks of the repo's Python code, and the files they check.

A quality check is a subclass of ``QualityCheck`` with a kebab-case name, a ``check``
that returns a ``CheckResult`` for a list of checked files, and a ``fix`` that applies
the check's automatic fixes to them. ``QUALITY_CHECKS`` lists the checks that run, in
the order their fixes are applied:

1. ``custom-rules``: the custom rules of ``custom_rules``. Its fix adds the comma of
   each vertical signature, so it comes before ``ruff format``.
2. ``ruff-check``: the lint rules of ``[tool.ruff.lint]``.
3. ``ruff-format``: the files are formatted as ``[tool.ruff]`` of ``pyproject.toml``
   sets.

``run_checks`` runs them. Which files are checked is set only in ``pyproject.toml``:
``checked_files`` asks Ruff for its file list, so every check covers the same files.

Standard library only; Ruff runs as a separate program. The rules for everything in
``tools/`` are in the docstring of ``tools/__init__.py``; the terms are defined in
``GLOSSARY.md``.
"""

from __future__ import annotations

import subprocess
import sys
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar

from tools.custom_rules import (
    CUSTOM_RULE_SUFFIXES,
    CUSTOM_RULES,
    CustomRule,
    SourceFile,
    check_source,
    fix_text,
)

RUFF = [sys.executable, '-m', 'ruff']
RUFF_SUFFIXES = ('.py', '.pyi', '.ipynb')  # the files Ruff checks by default


def run_ruff(
    arguments: list[str],
    root: Path,
) -> subprocess.CompletedProcess:
    """Run Ruff from ``root``, so that it reads the repo's ``pyproject.toml``.

    Args:
        arguments: Arguments after ``ruff``, for example ``['check', 'lib']``.
        root: The repo root.

    Returns:
        The finished process, with its exit code and its output as text.
    """
    return subprocess.run(
        RUFF + arguments,
        cwd=root,
        capture_output=True,
        text=True,
        encoding='utf-8',
    )


def checked_files(
    paths: list[Path],
    root: Path,
) -> list[Path]:
    """The checked files that ``paths`` name or hold.

    Ruff lists the files of the repo as ``pyproject.toml`` sets: every file with a
    suffix of ``RUFF_SUFFIXES``, without those that ``extend-exclude``, ``.gitignore``
    and Ruff's default exclusions leave out. The list is always made from the repo
    root, because Ruff applies ``.gitignore`` only when it searches a folder, never to
    a file it is given by name.

    Args:
        paths: Files and folders. A folder is searched recursively.
        root: The repo root.

    Returns:
        The files, sorted and resolved. A path outside the repo, or a file that is not
        listed, adds nothing.

    Raises:
        RuntimeError: Ruff could not list the files, for example because it is not
            installed.
    """
    listed = run_ruff(['check', '--show-files', str(root)], root)
    if listed.returncode != 0:
        raise RuntimeError(f'Ruff could not list the files:\n{listed.stderr.strip()}')
    repo_files = {Path(line).resolve() for line in listed.stdout.splitlines() if line}
    wanted = [path.resolve() for path in paths]
    return sorted(
        file
        for file in repo_files
        if file.suffix in RUFF_SUFFIXES
        and any(file.is_relative_to(path) for path in wanted)
    )


def relative_names(
    files: list[Path],
    root: Path,
) -> list[str]:
    """The names of checked files relative to the repo root, as Ruff takes them.

    Args:
        files: Checked files, as ``checked_files`` returns them.
        root: The repo root.

    Returns:
        One POSIX path per file.
    """
    base = root.resolve()
    return [file.relative_to(base).as_posix() for file in files]


@dataclass(frozen=True)
class CheckResult:
    """The result of one quality check.

    Attributes:
        name: Name of the check, for example ``ruff-check``.
        ok: Whether every file passed.
        output: What the check found, one line per problem. Empty when it passed.
    """

    name: str
    ok: bool
    output: str


class QualityCheck(ABC):
    """One way of checking the repo's Python code.

    A subclass sets ``name`` and implements ``check`` and ``fix``. Both take checked
    files only (``checked_files``), never an empty list.

    Attributes:
        name: Name of the check in kebab case, for example ``ruff-check``. It is the
            value of ``--select``.
    """

    name: ClassVar[str]

    @abstractmethod
    def check(
        self,
        files: list[Path],
        root: Path,
    ) -> CheckResult:
        """Check the files, changing nothing.

        Args:
            files: Checked files.
            root: The repo root.

        Returns:
            The result of the check.
        """

    @abstractmethod
    def fix(
        self,
        files: list[Path],
        root: Path,
    ) -> None:
        """Apply the check's automatic fixes to the files, in place.

        Args:
            files: Checked files.
            root: The repo root.
        """


class CustomRulesCheck(QualityCheck):
    """The custom rules, on the checked files with a suffix of ``CUSTOM_RULE_SUFFIXES``.

    Attributes:
        rules: The custom rules that run.
    """

    name = 'custom-rules'

    def __init__(self, rules: tuple[CustomRule, ...] = CUSTOM_RULES) -> None:
        """Keep the rules to run.

        Args:
            rules: The custom rules that run.
        """
        self.rules = rules

    def readable(self, files: list[Path]) -> list[Path]:
        """The files that the custom rules can read.

        Args:
            files: Checked files.

        Returns:
            The files with a suffix of ``CUSTOM_RULE_SUFFIXES``.
        """
        return [file for file in files if file.suffix in CUSTOM_RULE_SUFFIXES]

    def check(
        self,
        files: list[Path],
        root: Path,
    ) -> CheckResult:
        """Check the files against the custom rules.

        Args:
            files: Checked files.
            root: The repo root. The file names in the output are relative to it.

        Returns:
            The result, one line per violation as
            ``path:line:column: CODE name: message``.
        """
        files = self.readable(files)
        lines = [
            f'{name}:{v.line}:{v.column}: {v.code} {v.name}: {v.message}'
            for file, name in zip(files, relative_names(files, root), strict=True)
            for v in check_source(SourceFile.read(file), self.rules)
        ]
        return CheckResult(self.name, not lines, '\n'.join(lines))

    def fix(
        self,
        files: list[Path],
        root: Path,
    ) -> None:
        """Apply the fixes of the custom rules, writing only the files that change.

        Args:
            files: Checked files.
            root: The repo root.
        """
        for file in self.readable(files):
            source = SourceFile.read(file)
            fixed, applied = fix_text(source.text, file, self.rules)
            if applied:
                with open(file, 'w', encoding='utf-8', newline='') as f:
                    f.write(fixed)


class RuffFormatCheck(QualityCheck):
    """Ruff's formatter: the files are formatted as ``[tool.ruff]`` sets."""

    name = 'ruff-format'

    def check(
        self,
        files: list[Path],
        root: Path,
    ) -> CheckResult:
        """Ask Ruff which files it would format.

        Args:
            files: Checked files.
            root: The repo root.

        Returns:
            The result, with Ruff's output when a file is not formatted.
        """
        done = run_ruff(['format', '--check', *relative_names(files, root)], root)
        ok = done.returncode == 0
        return CheckResult(self.name, ok, '' if ok else done.stdout + done.stderr)

    def fix(
        self,
        files: list[Path],
        root: Path,
    ) -> None:
        """Format the files.

        Args:
            files: Checked files.
            root: The repo root.
        """
        run_ruff(['format', '--quiet', *relative_names(files, root)], root)


class RuffLintCheck(QualityCheck):
    """Ruff's linter: the lint rules of ``[tool.ruff.lint]``.

    Attributes:
        unfixable: Codes of the lint rules that are reported but never fixed.
    """

    name = 'ruff-check'

    def __init__(self, unfixable: tuple[str, ...] = ()) -> None:
        """Keep the rules that are not fixed.

        Args:
            unfixable: Codes of the lint rules that are reported but never fixed.
        """
        self.unfixable = unfixable

    def check(
        self,
        files: list[Path],
        root: Path,
    ) -> CheckResult:
        """Lint the files.

        Args:
            files: Checked files.
            root: The repo root.

        Returns:
            The result, with one line per lint error when there are any.
        """
        done = run_ruff(
            ['check', '--output-format', 'concise', *relative_names(files, root)],
            root,
        )
        ok = done.returncode == 0
        return CheckResult(self.name, ok, '' if ok else done.stdout + done.stderr)

    def fix(
        self,
        files: list[Path],
        root: Path,
    ) -> None:
        """Apply Ruff's safe fixes, except those of the ``unfixable`` rules.

        Args:
            files: Checked files.
            root: The repo root.
        """
        keep = [f'--extend-unfixable={code}' for code in self.unfixable]
        run_ruff(
            ['check', '--fix', '--quiet', *keep, *relative_names(files, root)],
            root,
        )


QUALITY_CHECKS: tuple[QualityCheck, ...] = (  # the checks that run, in fix order
    CustomRulesCheck(),
    RuffLintCheck(),
    RuffFormatCheck(),
)
CHECK_NAMES = tuple(check.name for check in QUALITY_CHECKS)  # values of ``--select``


def run_checks(
    paths: list[Path],
    root: Path,
    fix: bool = False,
    select: list[str] | None = None,
    checks: tuple[QualityCheck, ...] = QUALITY_CHECKS,
) -> list[CheckResult]:
    """Run the quality checks on the checked files of ``paths``.

    A file that ``pyproject.toml`` or ``.gitignore`` leaves out is not checked, also
    when it is named.

    Args:
        paths: Files and folders to check. A folder is searched recursively.
        root: The repo root.
        fix: First apply the automatic fixes of the checks, in the order of
            ``checks``.
        select: Names of the checks to run, from ``CHECK_NAMES``. None runs them all.
        checks: The checks that ``select`` picks from.

    Returns:
        One result per check that ran, in the order of ``checks``. Empty when
        ``paths`` hold no checked file.
    """
    files = checked_files(paths, root)
    if not files:  # Ruff given no file would check the whole repo
        return []
    selected = [check for check in checks if select is None or check.name in select]
    if fix:
        for check in selected:
            check.fix(files, root)
    return [check.check(files, root) for check in selected]
