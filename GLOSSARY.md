# Code checks

The language of the checks that keep the repo's Python code in shape. The banking terms of the vault are not here: they are the concept notes of `banking-regulations-graph/concepts/`.

## Language

**Quality check**:
One way of checking the repo's Python code, which passes or fails on a set of checked files and can fix some of what it finds. Ruff's formatter, Ruff's linter and the custom rules are the three quality checks.
_Avoid_: Code check, step, tool, linter

**Checked file**:
A Python file that the quality checks cover: one that the Ruff settings of the repo do not exclude.
_Avoid_: Target, source file

**Custom rule**:
A code quality rule of this repo that Ruff does not have. Together, the custom rules are one quality check.
_Avoid_: Style rule, layout rule, custom check

**Rule code**:
The identifier of a custom rule: `CUST` followed by three digits, such as `CUST001`.
_Avoid_: Rule id, error code

**Rule name**:
The kebab-case name of a custom rule, shown next to its rule code, such as `vertical-signature`.
_Avoid_: Rule title

**Violation**:
One place in a checked file that breaks a custom rule.
_Avoid_: Issue, error, finding, problem

**Fix**:
The change to a file's text that removes a violation. Fixes are applied only when asked for.
_Avoid_: Autofix, correction, patch

**Vertical signature**:
A function signature with one parameter per line and a comma after the last one. Required from two parameters, a first `self` or `cls` not counted.
_Avoid_: Exploded signature, multi-line signature
