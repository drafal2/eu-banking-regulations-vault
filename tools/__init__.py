"""The code checks of the repo, run by the git hooks, the Claude Code hook and CI.

READ THIS FIRST (for agents and people editing code in this repo)
-----------------------------------------------------------------
``tools/`` checks the repo's Python code. It is apart from the vault's own code:
``lib/`` and ``scripts/`` work on the knowledge in the vault, ``tools/`` works on
the code. Everything that ``.githooks/``, ``.claude/settings.json`` and
``.github/workflows/`` run is here; those places only hold the trigger. The terms
(quality check, custom rule, violation, fix, checked file) are defined in
``GLOSSARY.md`` at the repo root.

* ``tools/`` holds the modules: every function, class and constant.
* ``tools/scripts/`` holds the runnable scripts only: a docstring (usage), imports,
  ``main()`` and ``if __name__ == '__main__': raise SystemExit(main())``.
* The tests are in ``tests/tools/``, with their rules in ``tests/__init__.py``.

This file imports nothing. Without it, ``tools`` would be a namespace package
merged with same-named folders of other packages on ``sys.path``.

Rules
~~~~~
1. ``tools/`` is self-contained: it never imports from ``lib`` or ``scripts``,
   and ``lib`` and ``scripts`` never import from ``tools``. A broken ``lib``
   then cannot stop the checks from running.
2. Run the scripts from the repo root with ``python -m tools.scripts.<name>``.
3. A script holds only ``main()``. Every other function, class and constant is in
   a module of ``tools/``.
4. ``tools`` modules use the standard library only; Ruff runs as a separate
   program. The code style is the one of rule 9 in ``lib/__init__.py``.
5. Output is UTF-8 because Python runs in UTF-8 mode (``PYTHONUTF8=1``, set by
   ``.claude/settings.json``, ``.githooks/pre-commit``, CI and the setup step of
   ``README.md``). No code reconfigures ``sys.stdout`` or ``sys.stderr``.
6. A change to a module comes with its tests: ``python -m pytest tests/tools``.

Modules
~~~~~~~
* ``custom_rules``: the custom rules, which Ruff does not have. The abstract
  ``CustomRule``, one subclass per rule, the ``CUSTOM_RULES`` that run, and the
  ``SourceFile``, ``Violation`` and ``Fix`` they work with.
* ``quality_checks``: the quality checks (custom rules, ``ruff check``,
  ``ruff format``) as subclasses of ``QualityCheck``, the ``QUALITY_CHECKS`` that
  run, ``checked_files`` and ``run_checks``.
* ``script_io``: what the scripts read and print: ``REPO_ROOT``, the file of a
  Claude Code hook payload, and the reports.

Scripts
~~~~~~~
* ``check_code_quality``: the quality checks on files or folders, for the terminal,
  the pre-commit hook and CI. ``--fix`` applies the automatic fixes first,
  ``--select`` runs only some checks.
* ``claude_hook``: the custom rules and ``ruff format`` on the file of a Claude Code
  ``Edit`` or ``Write``, with exit code 2 and the failures on stderr. It leaves out the
  lint rules, which are for a finished change.

Adding a custom rule
~~~~~~~~~~~~~~~~~~~~
1. In ``custom_rules.py``, write a subclass of ``CustomRule`` with the next free
   rule code (``CUST002``, ...), a kebab-case rule name and a summary. Its
   ``check`` reads ``source.tree`` or ``source.tokens`` and returns
   ``self.violation(...)`` for each place that breaks the rule, with a ``Fix``
   when the rule can be fixed by text edits.
2. Add an instance to ``CUSTOM_RULES``.
3. List it in the module docstring of ``custom_rules.py`` and add its tests to
   ``tests/tools/test_custom_rules.py``: the text that breaks it, the text that
   passes, and the fixed text.

Adding a quality check
~~~~~~~~~~~~~~~~~~~~~~
Write a subclass of ``QualityCheck`` in ``quality_checks.py`` and add an instance
to ``QUALITY_CHECKS`` where its fixes belong in the order. Its name becomes a value
of ``--select``. If it should also run after every edit of Claude, add its name to
``main()`` of ``claude_hook``. Add its tests to ``tests/tools/test_quality_checks.py``.
"""
