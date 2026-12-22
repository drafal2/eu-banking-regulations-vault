"""The tests of the repo's code, run with pytest from the repo root.

READ THIS FIRST (for agents and people editing code in this repo)
-----------------------------------------------------------------
One folder per package that is tested, named after it:

* ``tests/tools/``: the tests of ``tools/``.
* ``tests/lib/``: the tests of ``lib/``, from the first one written.

Settings are in ``[tool.pytest.ini_options]`` and ``[tool.coverage.*]`` of
``pyproject.toml``: pytest collects ``tests/`` with the repo root on ``sys.path``,
and coverage measures ``tools`` and ``lib``.

Rules
~~~~~
1. One test file per module, named ``test_<module>.py``.
2. ``tests/tools/`` imports only ``tools``, and ``tests/lib/`` only ``lib``: the
   tests keep the boundary of rule 1 in ``tools/__init__.py``.
3. Tests may import pytest. The code style is the one of rule 9 in
   ``lib/__init__.py``, except that test functions need no docstring: Ruff's ``D``
   rules are off for ``tests/``.
4. A test writes files only under pytest's ``tmp_path``, never in the repo.
5. Shared fixtures go in ``tests/conftest.py``.

Running
~~~~~~~
python -m pytest                   # every test
python -m pytest tests/tools       # the tests of one package
python -m pytest --cov             # with the coverage of tools and lib
"""
