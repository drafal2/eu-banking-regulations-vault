---
paths:
  - "tests/**/*.py"
---

# Tests: `tests/`

## Rules

- One folder per package that is tested, named after it, e.g. `tests/tools/` for `tools/`.
- One test file per module, named `test_<module>.py`.
- Test functions need no docstring.
- A test writes files only under pytest's `tmp_path`, never in the repo.
- Shared fixtures go in `tests/conftest.py`.

`.venv/Scripts/python -m pytest tests/<package>` runs the tests of one package, and `--cov` adds the coverage report.
