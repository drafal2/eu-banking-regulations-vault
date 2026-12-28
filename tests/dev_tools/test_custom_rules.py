"""Tests of ``dev_tools.custom_rules``."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from dev_tools.custom_rules import (
    CUSTOM_RULES,
    Edit,
    Fix,
    SourceFile,
    VerticalSignature,
    Violation,
    apply_fixes,
    check_source,
    fix_text,
)

PATH = Path('example.py')


def violations(text: str) -> list[Violation]:
    """The violations of every custom rule in ``text``.

    Args:
        text: Python source.

    Returns:
        The violations, in line order.
    """
    return check_source(SourceFile(PATH, text))


def test_rules_have_unique_codes_and_names() -> None:
    codes = [rule.code for rule in CUSTOM_RULES]
    names = [rule.name for rule in CUSTOM_RULES]
    assert len(set(codes)) == len(codes)
    assert len(set(names)) == len(names)
    for rule in CUSTOM_RULES:
        assert re.fullmatch(r'CUST\d{3}', rule.code)
        assert re.fullmatch(r'[a-z]+(-[a-z]+)*', rule.name)
        assert rule.summary


@pytest.mark.parametrize(
    'text',
    [
        'def f(a, b):\n    pass\n',
        'async def f(a, b):\n    pass\n',
        'def f(a, *args):\n    pass\n',
        'def f(*, a, **kwargs):\n    pass\n',
        'def f(a, /, b):\n    pass\n',
        'class C:\n    def m(self, a, b):\n        pass\n',
        'def f(\n    a,\n    b  # the last one\n):\n    pass\n',
    ],
)
def test_vertical_signature_finds_a_missing_comma(text: str) -> None:
    [violation] = violations(text)
    assert violation.code == 'CUST001'
    assert violation.name == 'vertical-signature'
    assert 'f' in violation.message or 'm' in violation.message


@pytest.mark.parametrize(
    'text',
    [
        'def f():\n    pass\n',
        'def f(a):\n    pass\n',
        'def f(a: int = 1):\n    pass\n',
        'class C:\n    def m(self, a):\n        pass\n',
        'class C:\n    @classmethod\n    def m(cls, a):\n        pass\n',
        'def f(\n    a,\n    b,\n):\n    pass\n',
        'def f(a, b,):\n    pass\n',
    ],
)
def test_vertical_signature_passes(text: str) -> None:
    assert violations(text) == []


def test_vertical_signature_position_is_the_def() -> None:
    [violation] = violations(
        'x = 1\n\n\nclass C:\n    def m(self, a, b):\n        pass\n'
    )
    assert (violation.line, violation.column) == (5, 5)


def test_vertical_signature_skips_brackets_inside_the_list() -> None:
    text = 'def f(a: dict[str, int], b=(1, 2)) -> list[int]:\n    return []\n'
    fixed, applied = fix_text(text, PATH)
    assert applied == 1
    assert fixed == (
        'def f(a: dict[str, int], b=(1, 2),) -> list[int]:\n    return []\n'
    )


def test_vertical_signature_finds_nested_functions() -> None:
    text = 'def outer(a, b):\n    def inner(c, d):\n        pass\n'
    assert [v.line for v in violations(text)] == [1, 2]


def test_counted_parameters_ignores_only_a_first_self() -> None:
    rule = VerticalSignature()
    tree = SourceFile(PATH, 'def f(a, self):\n    pass\n').tree
    assert rule.counted_parameters(tree.body[0]) == 2


def test_fix_text_inserts_every_comma_and_keeps_line_endings() -> None:
    text = 'def f(a, b):\r\n    pass\r\n\r\n\r\ndef g(\r\n    c,\r\n    d\r\n):\r\n    pass\r\n'
    fixed, applied = fix_text(text, PATH)
    assert applied == 2
    assert fixed == (
        'def f(a, b,):\r\n    pass\r\n\r\n\r\ndef g(\r\n    c,\r\n    d,\r\n):\r\n    pass\r\n'
    )
    assert violations(fixed) == []


def test_fix_text_leaves_valid_text_alone() -> None:
    text = 'def f(a):\n    pass\n'
    assert fix_text(text, PATH) == (text, 0)


@pytest.mark.parametrize('text', ['def f(a, b:\n', 'def f(a, b)\n    pass\n', '(\n'])
def test_text_that_is_not_python_has_no_violations(text: str) -> None:
    assert violations(text) == []
    assert fix_text(text, PATH) == (text, 0)


def test_apply_fixes_skips_a_fix_that_overlaps_an_earlier_one() -> None:
    first = Violation(1, 1, 'CUST900', 'first', 'first', Fix((Edit(1, 0, 1, 3, 'X'),)))
    second = Violation(
        1, 2, 'CUST901', 'second', 'second', Fix((Edit(1, 2, 1, 4, 'Y'),))
    )
    third = Violation(1, 6, 'CUST902', 'third', 'third', Fix((Edit.insert(1, 5, 'Z'),)))
    unfixable = Violation(1, 1, 'CUST903', 'fourth', 'fourth')
    fixed, applied = apply_fixes('abcdef', [second, first, third, unfixable])
    assert (fixed, applied) == ('XdeZf', 2)


def test_apply_fixes_applies_every_edit_of_a_fix() -> None:
    fix = Fix((Edit.insert(2, 0, '>'), Edit(1, 0, 1, 1, 'A')))
    violation = Violation(1, 1, 'CUST900', 'both', 'both', fix)
    assert apply_fixes('a\nb\n', [violation]) == ('A\n>b\n', 1)


def test_source_file_read_keeps_line_endings(tmp_path: Path) -> None:
    path = tmp_path / 'module.py'
    path.write_bytes('x = "é"\r\n'.encode())
    source = SourceFile.read(path)
    assert source.text == 'x = "é"\r\n'
    assert source.tree.body
    assert source.tokens
