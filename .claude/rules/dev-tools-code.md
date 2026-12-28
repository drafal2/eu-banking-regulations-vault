---
paths:
  - "dev_tools/**/*.py"
---

# Code checks: `dev_tools/`

`dev_tools/` checks the repo's Python code quality, while `vault_lib/` and `scripts/` work on the knowledge in the vault. Everything that `.githooks/`, `.claude/settings.json` and `.github/workflows/` run is here; those places only hold the trigger.

`dev_tools/` holds every function, class and constant. `dev_tools/scripts/` and `dev_tools/claude_hooks/` (the scripts that the Claude Code hooks run) hold runnable scripts only: a docstring (usage), imports, `main()` and `if __name__ == '__main__': raise SystemExit(main())`.

## Rules

- `dev_tools/` is self-contained: it never imports from `vault_lib` or `scripts`, and they never import from `dev_tools`. A broken `vault_lib` then cannot stop the checks from running.
- Run the scripts from the repo root with `.venv/Scripts/python -m dev_tools.scripts.<name>`.
- A change to a module comes with its tests: `.venv/Scripts/python -m pytest tests/dev_tools`.

## Adding a custom rule

1. In `custom_rules.py`, write a subclass of `CustomRule` with the next free rule code (`CUST002`, ...), a kebab-case rule name and a summary. Its `check` reads `source.tree` or `source.tokens` and returns `self.violation(...)` for each place that breaks the rule, with a `Fix` when the rule can be fixed by text edits.
2. Add an instance to `CUSTOM_RULES`.
3. List it in the module docstring of `custom_rules.py` and add its tests to `tests/dev_tools/test_custom_rules.py`: the text that breaks it, the text that passes, and the fixed text.

## Adding a quality check

1. Write a subclass of `QualityCheck` in `quality_checks.py` and add an instance to `QUALITY_CHECKS` where its fixes belong in the order. Its name becomes a value of `--select`.
2. If it should also run after every edit of Claude, add its name to `main()` of `dev_tools/claude_hooks/check_edited_file.py`.
3. Add its tests to `tests/dev_tools/test_quality_checks.py`.
