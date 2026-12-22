"""The repo's custom rules: code quality rules that Ruff does not have.

A custom rule is a subclass of ``CustomRule`` with a rule code (``CUST`` and three
digits), a kebab-case rule name and a one-line summary. Its ``check`` reads one
``SourceFile`` and returns a ``Violation`` per place that breaks the rule. A violation
can carry a ``Fix``: the text edits that remove it. ``apply_fixes`` applies the fixes of
every rule, so a rule never changes text itself. A rule is on when it is in
``CUSTOM_RULES``.

Rules so far:

* ``CUST001 vertical-signature``: the parameter list of a function with two or more
  parameters ends with a comma (the magic trailing comma), so ``ruff format`` puts each
  parameter on its own line. A first parameter named ``self`` or ``cls`` is not
  counted. A function with fewer parameters is left to ``ruff format``.

A file that is not valid Python has no violations: ``ruff check`` reports its syntax
error. Running the rules over files, next to Ruff, is the job of ``quality_checks``.

Standard library only. The rules for everything in ``tools/`` are in the docstring of
``tools/__init__.py``; the terms are defined in ``GLOSSARY.md``.
"""

from __future__ import annotations

import ast
import io
import tokenize
from abc import ABC, abstractmethod
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import ClassVar

CUSTOM_RULE_SUFFIXES = ('.py', '.pyi')  # the files the custom rules can read
FIX_LOOP_LIMIT = 10  # stops ``fix_text`` when rules keep undoing each other's fixes


@dataclass(frozen=True)
class Edit:
    """A replacement of the text between two positions of a file.

    Lines are counted from 1, offsets in characters from the start of the line, from
    0. An edit whose start and end are equal inserts ``text``.

    Attributes:
        start_line: Line of the first replaced character.
        start_offset: Offset of the first replaced character.
        end_line: Line of the position just after the replaced text.
        end_offset: Offset of the position just after the replaced text.
        text: Text put in place of the replaced text.
    """

    start_line: int
    start_offset: int
    end_line: int
    end_offset: int
    text: str

    @classmethod
    def insert(
        cls,
        line: int,
        offset: int,
        text: str,
    ) -> Edit:
        """An edit that inserts ``text`` at one position.

        Args:
            line: Line of the position, counted from 1.
            offset: Offset of the position in the line, counted from 0.
            text: Text to insert.

        Returns:
            The edit.
        """
        return cls(line, offset, line, offset, text)


@dataclass(frozen=True)
class Fix:
    """The edits that remove one violation, applied together or not at all.

    Attributes:
        edits: The edits, in any order. They must not overlap.
    """

    edits: tuple[Edit, ...]


@dataclass(frozen=True)
class Violation:
    """One place in a file that breaks a custom rule.

    Attributes:
        line: Line of the violation, counted from 1.
        column: Column of the violation, counted from 1, as Ruff shows it.
        code: Rule code of the broken rule, for example ``CUST001``.
        name: Rule name of the broken rule, for example ``vertical-signature``.
        message: What is wrong, naming the place.
        fix: The fix of the violation, or None when it needs a person.
    """

    line: int
    column: int
    code: str
    name: str
    message: str
    fix: Fix | None = None


@dataclass
class SourceFile:
    """The text of one Python file, with its syntax tree and tokens made once.

    ``tree`` and ``tokens`` are made the first time a rule asks for them and kept, so
    the file is parsed once however many rules read it. Both raise ``SyntaxError``
    (``tokenize.TokenError`` for some unclosed brackets) when the text is not valid
    Python.

    Attributes:
        path: Path of the file.
        text: Text of the file, with its own line endings.
    """

    path: Path
    text: str

    @classmethod
    def read(cls, path: Path) -> SourceFile:
        """Read a file as UTF-8, keeping its line endings.

        Args:
            path: Path of the file.

        Returns:
            The source file.
        """
        with open(path, encoding='utf-8', newline='') as f:
            return cls(path, f.read())

    @cached_property
    def tree(self) -> ast.Module:
        """The syntax tree of the text."""
        return ast.parse(self.text, filename=str(self.path))

    @cached_property
    def tokens(self) -> list[tokenize.TokenInfo]:
        """The tokens of the text, comments and line breaks included."""
        return list(tokenize.generate_tokens(io.StringIO(self.text).readline))


class CustomRule(ABC):
    """A code quality rule of this repo that Ruff does not have.

    A subclass sets ``code``, ``name`` and ``summary`` and implements ``check``. It
    builds its violations with ``violation``, which fills in the code and the name.

    Attributes:
        code: Rule code: ``CUST`` and three digits, for example ``CUST001``.
        name: Rule name in kebab case, for example ``vertical-signature``.
        summary: What the rule requires, in one line.
    """

    code: ClassVar[str]
    name: ClassVar[str]
    summary: ClassVar[str]

    @abstractmethod
    def check(self, source: SourceFile) -> list[Violation]:
        """The violations of the rule in one file.

        ``source.tree`` and ``source.tokens`` may raise ``SyntaxError``; the rule lets
        it pass, and ``check_source`` handles it.

        Args:
            source: The file to check.

        Returns:
            One violation per place that breaks the rule, in any order.
        """

    def violation(
        self,
        line: int,
        column: int,
        message: str,
        fix: Fix | None = None,
    ) -> Violation:
        """A violation of this rule.

        Args:
            line: Line of the violation, counted from 1.
            column: Column of the violation, counted from 1.
            message: What is wrong, naming the place.
            fix: The fix of the violation, or None when it needs a person.

        Returns:
            The violation, with this rule's code and name.
        """
        return Violation(line, column, self.code, self.name, message, fix)


class VerticalSignature(CustomRule):
    """A function with two or more parameters has a comma after the last one.

    With the comma, ``ruff format`` puts each parameter on its own line. Every
    parameter counts, ``*args`` and ``**kwargs`` included, except a first parameter
    named ``self`` or ``cls``. The ``/`` and ``*`` markers are not parameters.
    """

    code = 'CUST001'
    name = 'vertical-signature'
    summary = 'a signature with two or more parameters ends with a comma'

    vertical_from: ClassVar[int] = 2  # parameters from which the comma is required
    uncounted: ClassVar[frozenset[str]] = frozenset({'self', 'cls'})
    opening: ClassVar[frozenset[str]] = frozenset({'(', '[', '{'})
    closing: ClassVar[frozenset[str]] = frozenset({')', ']', '}'})

    def counted_parameters(
        self,
        function: ast.FunctionDef | ast.AsyncFunctionDef,
    ) -> int:
        """The number of parameters of a function that the rule counts.

        Args:
            function: The function's node in the syntax tree.

        Returns:
            The number of counted parameters.
        """
        arguments = function.args
        positional = [*arguments.posonlyargs, *arguments.args]
        count = (
            len(positional)
            + len(arguments.kwonlyargs)
            + (arguments.vararg is not None)
            + (arguments.kwarg is not None)
        )
        if positional and positional[0].arg in self.uncounted:
            count -= 1
        return count

    def check(self, source: SourceFile) -> list[Violation]:
        """The functions with two or more parameters whose list has no last comma.

        Args:
            source: The file to check.

        Returns:
            One violation per function, each with the fix that inserts the comma.
        """
        functions = sorted(
            (
                node
                for node in ast.walk(source.tree)
                if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
            ),
            key=lambda node: (node.lineno, node.col_offset),
        )
        tokens = [
            t for t in source.tokens if t.type not in (tokenize.COMMENT, tokenize.NL)
        ]
        defs = [  # one per function, in the order of the file, like ``functions``
            i
            for i, token in enumerate(tokens)
            if token.type == tokenize.NAME and token.string == 'def'
        ]
        violations = []
        for function, i in zip(functions, defs, strict=True):
            if self.counted_parameters(function) < self.vertical_from:
                continue
            last = tokens[self.closing_bracket(tokens, i + 2) - 1]
            if last.string == ',':
                continue
            violations.append(
                self.violation(
                    line=tokens[i].start[0],
                    column=tokens[i].start[1] + 1,
                    message=f'{function.name}: no comma after the last parameter',
                    fix=Fix((Edit.insert(last.end[0], last.end[1], ','),)),
                ),
            )
        return violations

    def closing_bracket(
        self,
        tokens: list[tokenize.TokenInfo],
        start: int,
    ) -> int:
        """The index of the bracket that closes the bracket at ``start``.

        Args:
            tokens: Tokens of the file, without comments and line breaks.
            start: Index of an opening bracket.

        Returns:
            The index of its closing bracket.

        Raises:
            SyntaxError: The bracket is never closed.
        """
        depth = 0
        for end in range(start, len(tokens)):
            if tokens[end].type != tokenize.OP:
                continue
            if tokens[end].string in self.opening:
                depth += 1
            elif tokens[end].string in self.closing:
                depth -= 1
                if depth == 0:
                    return end
        raise SyntaxError('unclosed bracket')


CUSTOM_RULES: tuple[CustomRule, ...] = (VerticalSignature(),)  # the rules that run


def check_source(
    source: SourceFile,
    rules: tuple[CustomRule, ...] = CUSTOM_RULES,
) -> list[Violation]:
    """The violations of every rule in one file.

    Args:
        source: The file to check.
        rules: The rules to run.

    Returns:
        The violations, in line and column order. Empty when the file is not valid
        Python, which ``ruff check`` reports.
    """
    try:
        found = [violation for rule in rules for violation in rule.check(source)]
    except (SyntaxError, tokenize.TokenError):
        return []
    return sorted(found, key=lambda violation: (violation.line, violation.column))


def line_starts(text: str) -> list[int]:
    """The index in ``text`` where each line starts, as ``tokenize`` counts lines.

    Args:
        text: Text of a file.

    Returns:
        One index per line: line ``n`` (counted from 1) starts at item ``n - 1``.
    """
    starts = [0]
    starts.extend(i + 1 for i, character in enumerate(text) if character == '\n')
    return starts


def apply_fixes(
    text: str,
    violations: list[Violation],
) -> tuple[str, int]:
    """Apply the fixes of the violations that have one.

    A fix whose edits overlap an edit of an earlier fix (in the order of the file) is
    left out; ``fix_text`` applies it on its next pass.

    Args:
        text: Text of a file.
        violations: Violations found in that text.

    Returns:
        The fixed text and the number of fixes applied.
    """
    starts = line_starts(text)

    def index(
        line: int,
        offset: int,
    ) -> int:
        return starts[line - 1] + offset

    fixes = [violation.fix for violation in violations if violation.fix is not None]
    fixes.sort(
        key=lambda fix: min(index(e.start_line, e.start_offset) for e in fix.edits)
    )
    taken: list[tuple[int, int]] = []
    edits: list[tuple[int, int, str]] = []
    applied = 0
    for fix in fixes:
        spans = [
            (
                index(e.start_line, e.start_offset),
                index(e.end_line, e.end_offset),
                e.text,
            )
            for e in fix.edits
        ]
        if any((a < y and x < b) or a == x for a, b, _ in spans for x, y in taken):
            continue
        taken.extend((a, b) for a, b, _ in spans)
        edits.extend(spans)
        applied += 1
    for start, end, new in sorted(edits, reverse=True):  # from the end of the text
        text = text[:start] + new + text[end:]
    return text, applied


def fix_text(
    text: str,
    path: Path,
    rules: tuple[CustomRule, ...] = CUSTOM_RULES,
) -> tuple[str, int]:
    """Fix every violation that has a fix, checking again after each pass.

    Args:
        text: Text of a file.
        path: Path of the file, for the messages of a syntax error.
        rules: The rules to run.

    Returns:
        The fixed text and the number of fixes applied.
    """
    total = 0
    for _ in range(FIX_LOOP_LIMIT):
        text, applied = apply_fixes(text, check_source(SourceFile(path, text), rules))
        if not applied:
            break
        total += applied
    return text, total
