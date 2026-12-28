---
paths:
  - "vault_lib/**/*.py"
  - "scripts/**/*.py"
---

# Vault code: `vault_lib/` and `scripts/`

`vault_lib/` holds every function, class and constant, in modules grouped by topic.
`scripts/` holds runnable scripts only. A script is its docstring (usage), its imports, `main()` and `if __name__ == "__main__": main()`. `main()` parses the arguments, calls `vault_lib`, prints the result and sets the exit code. A script has no other function, class or module-level name.

## Rules

- Logic goes in `vault_lib` even when only one script uses it.
- Run scripts from the repo root with `.venv/Scripts/python -m scripts.<name>`.
- Scripts import from `vault_lib` only, never from another script. `vault_lib` never imports from `scripts`. Neither imports from `dev_tools`. Imports inside `vault_lib` are absolute: `from vault_lib.vault import ...`.
- Before writing a helper, grep `vault_lib/` for one that does the same. Do not copy code between modules.
- A name used outside its module is public: no leading underscore.
- Before you edit a public name, grep the repo for its users, and update every caller.

## Verifying a change

Besides the checks in `CLAUDE.md`, run from the repo root:

```
.venv/Scripts/python -m scripts.build_sources_index
.venv/Scripts/python -m scripts.concept_coverage
.venv/Scripts/python -m scripts.build_concept_backlog
```

The two `build_` scripts rewrite generated files, so finishing without an error is not enough: `git diff` must show only the changes you intended.

If the change touches the extractor or a helper it uses (`article_stem`, `kebab`), also run its dry run. It parses the whole PDF and writes nothing:

```
.venv/Scripts/python -m scripts.extract_regulation_articles raw-files/<pdf> <outdir> --dry-run --regulation "<full name>" --short <SHORT> --formulas formulas/<pdf-stem>.formulas.txt
```
