r"""Every function, class and constant of the vault's scripts.

READ THIS FIRST (for agents and people editing code in this repo)
-----------------------------------------------------------------
The vault's code is in two folders at the repo root, next to each other:

* ``lib/`` (this package) holds every function, class and constant, in
  modules grouped by topic.
* ``scripts/`` holds runnable scripts only. A script is its docstring (usage),
  its imports, ``main()`` and ``if __name__ == "__main__": main()``.
  ``main()`` parses the arguments, calls ``lib``, prints the result and sets
  the exit code. A script has no other function, class or module-level name.

The code checks run by the git hooks, the Claude Code hook and CI are apart,
in ``tools/``, with their own rules in ``tools/__init__.py``. ``lib`` and
``scripts`` never import from ``tools``.

Both folders have an ``__init__.py``. Without one, ``lib`` and ``scripts`` would
be namespace packages merged with same-named folders of other packages on
``sys.path`` (pywin32 has both), instead of this repo's folders. This file
imports nothing, so ``import lib.vault`` never loads PyMuPDF or Pillow.

Rules
~~~~~
1. ``scripts/`` holds only runnable scripts, as defined above. Every function,
   class and constant is in ``lib/``. A ``lib`` module may serve a single
   script.
2. Run scripts from the repo root with ``python -m scripts.<name>``. The repo
   root is then on ``sys.path``, so ``from lib.vault import ...`` works without
   any ``sys.path`` code. Running the file by its path does not work (the import
   of ``lib`` fails).
3. Scripts import from ``lib`` only, never from another script. ``lib``
   modules never import from ``scripts``. Imports inside ``lib`` are absolute:
   ``from lib.vault import ...``.
4. Before writing a helper, grep ``lib/`` for one that does the same. Do not
   copy code between modules.
5. A name used outside its module is public: no leading underscore.
6. Modules marked stdlib below use the standard library and other stdlib
   ``lib`` modules only. The concept scripts and the verifier then run without
   PyMuPDF or Pillow.
7. No code replaces another module's functions at runtime. Code that needs to
   watch the extraction uses the observer.
8. Changing a module affects every script that uses it. Before you edit a
   public name, grep the repo for its users, keep the behaviour backward
   compatible or update every caller, and rerun the checks below.
9. Code style, enforced by ``python -m tools.scripts.check_code_quality`` (settings in
   ``[tool.ruff]`` of ``pyproject.toml``): single quotes; for two or more
   parameters (a first ``self`` or ``cls`` not counted), one parameter per line,
   with a comma after the last one; type annotations on every parameter and
   return value; a Google style docstring on every function except nested ones,
   with no blank line after it, with a ``Returns:`` section when the function
   returns a value and a ``Raises:`` section for every exception it raises.
   ``Args:`` follows the Google Python style guide (3.8.3): it may be left out
   when the name and the signature say enough about every parameter, else it
   lists all of them. Ruff cannot judge that, so this part is on you. The
   ``review-code-quality`` skill says how to decide.

Verifying a change
~~~~~~~~~~~~~~~~~~
Run from the repo root:

    python -m scripts.verify_regulation_output \
        banking-regulations-graph/sources/<regulation>
    python -m scripts.build_sources_index
    python -m scripts.lint_concepts
    python -m scripts.concept_coverage
    python -m scripts.build_concept_backlog
    python -m tools.scripts.check_code_quality <the .py files you changed>
    python -m pytest

If the change touches the extractor or a helper it uses (``article_stem``,
``kebab``), also run its dry run. It parses the whole PDF and
writes nothing:

    python -m scripts.extract_regulation_articles raw-files/<pdf> <outdir> --dry-run \
        --regulation "<full name>" --short <SHORT> \
        --formulas formulas/<pdf-stem>.formulas.txt

Modules
~~~~~~~
* ``vault`` (stdlib): paths, article and concept files, article names,
  ``HEADING_LEVELS``.
* ``notes`` (stdlib): frontmatter, links, sections, ``kebab``.
* ``mathtext`` (stdlib): inline and display math spans, ``$`` balance, ``braces_ok``,
  ``MATH_LEFT``.
* ``formulas_file`` (stdlib): ``load_formulas``, ``fid_key``, row fingerprints,
  ``report_drift``.
* ``pdf_layout`` (PyMuPDF): span and char text, span roles, formula fonts, page lines,
  ``formula_regions``, region numbering, ``MARGIN_X``.
* ``texify`` (PyMuPDF): text to LaTeX, text-formula detection and drafts,
  ``math_in_prose``, table cells with scripts.
* ``extraction`` (PyMuPDF): ``Row``, ``Article``, ``ExtractionRun``, ``page_rows``,
  tables, ``parse``, headings, footnotes, ``render``, the review page, the extraction
  run.
* ``article_checks`` (stdlib): the checks of ``verify_regulation_output.py``.
* ``sources_index`` (stdlib): the index builders of ``build_sources_index.py``.
* ``concept_lint`` (stdlib): the checks of ``lint_concepts.py``.
* ``concept_coverage`` (stdlib): cited articles, procedural parts, the coverage table.
* ``concept_backlog`` (stdlib): definition parsing, term matching, the backlog page
  text.
* ``formula_sheets`` (Pillow): crop tiling and labels.
* ``markdown_audit`` (stdlib): ``Scan``, the R, L, P, X, M and K checks, the LaTeX
  compile.
* ``detection_audit`` (PyMuPDF): the ``Recorder`` observer and the D1 to D5 findings.
"""
