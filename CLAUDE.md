# CLAUDE.md

This folder is a European Union banking regulations knowledge vault following the Open Knowledge Format (OKF): plain markdown, one concept per file. The Obsidian vault is the `banking-regulations-graph/` folder (`banking-regulations-graph/.obsidian/`) and holds the knowledge itself: `concepts/`, `sources/` and `log.md`. Everything else (raw files, formulas, scripts, skills) stays outside it. In this file and in the skills, `concepts/`, `sources/` and `log.md` mean `banking-regulations-graph/concepts/`, `banking-regulations-graph/sources/` and `banking-regulations-graph/log.md`. Wikilinks are written from the vault root, for example `[[sources/...]]`. Run commands from the repo root.

## Code

Before writing or changing any code, read the docstring of the package's `__init__.py`. It holds the rules and how to verify a change:

- `lib/__init__.py` - for `lib/` (every function, class and constant of the vault's code) and `scripts/` (runnable scripts only). Skills do not own scripts: each `SKILL.md` lists the commands it runs.
- `tools/__init__.py` - for `tools/`, the quality checks of the repo's Python code. It never imports `lib` or `scripts`, and they never import it.
- `tests/__init__.py` - for `tests/`.

## Inputs and generated files

- `raw-files/` - Input regulation PDFs, immutable.
- `formulas/` - The LaTeX transcription of every formula, keyed by formula id. Source of truth for formulas in the articles.

Generated files are never edited by hand: fix the script or its input and rerun the script.

- `sources/<regulation>/<short>-article-<n>.md` and `formula-reviews/` - by `extract_regulation_articles.py`.
- `sources/index.md` and `sources/<regulation>/index.md` - by `build_sources_index.py`.
- `concept-backlog.md` - by `build_concept_backlog.py`.

## Writing

Use plain punctuation, no em dashes, in everything you write yourself. Text extracted or quoted from a regulation keeps the regulation's own punctuation, em dashes included.

Write files with the Write/Edit tools or a Python script created with Write, never with shell heredocs.

## Checks

Each must report 0 errors:

- `python -m scripts.lint_concepts`
- `python -m scripts.verify_regulation_output banking-regulations-graph/sources/<regulation>` (once per onboarded regulation folder)
- `python -m tools.scripts.check_code_quality <files>` on every Python file you changed. `--fix` applies the automatic fixes first.
- `python -m pytest`

## Log

Start each entry of `log.md` with `## [YYYY-MM-DD HH:MM] <operation> | <subject>` so the log stays parseable, with the local time from the system clock. Entries are in descending order: add each new entry at the top, directly under the `# Log` heading, so the newest is always first.

The log records only changes to the knowledge in the vault, as a short account of what was added or changed. What each entry lists is defined in the skill that makes the change. Operations:

- `ingest`: a regulation captured into `sources/`.
- `create`: concepts or indexes created or extended.
- `update`: a correction to existing notes, or a re-extraction of a regulation.

## Agent skills

### Issue tracker

Issues live in the repo's GitHub Issues, managed with the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default triage labels, each named after its role (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.
