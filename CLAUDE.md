# CLAUDE.md

This folder is a European Union banking regulations knowledge vault following the Open Knowledge Format (OKF): plain markdown, one concept per file. The repo is a git repo. The Obsidian vault is the `banking-regulations-graph/` folder (`banking-regulations-graph/.obsidian/`) and holds the knowledge itself: `concepts/`, `sources/` and `log.md`. Everything else (raw files, formulas, skills) stays outside it. In this file and in the skills, `concepts/`, `sources/` and `log.md` mean `banking-regulations-graph/concepts/`, `banking-regulations-graph/sources/` and `banking-regulations-graph/log.md`. Wikilinks are written from the vault root, for example `[[sources/...]]`. Run commands from the repo root.

## Structure

- `raw-files/` - Input regulation PDFs, immutable.
- `formula-reviews/` - Generated `<pdf-stem>.formulas-review.md` pages rendering every formula of a regulation, for human validation againts the input PDF.
- `concepts/` - One concept per file. Filename is the concept in kebab-case, for example `market-risk.md`.
    - `concepts/index.md` - Reserved OKF file. A map that links every concept.
- `sources/` - Regulation articles, generated from the PDFs and `formulas/`. One subfolder per regulation, named after the regulatory title in kebab-case, for example `sources/capital-requirements-regulation/`.
    - `sources/index.md` - Generated table of all onboarded regulations.
    - `sources/<regulation>/index.md` - Generated list of the regulation's articles grouped by part, title, chapter and section.
    - `sources/<regulation>/<short>-article-<n>.md` - One article per file, for example `crr-article-1.md`, `crr-article-104a.md`.
- `formulas/` - `<pdf-stem>.formulas.txt` files with the LaTeX transcription of every formula of a regulation, keyed by formula id. Source of truth for formulas in the articles.
- `concept-backlog.md` - Generated list of defined terms of the regulations, ranked by how many articles mention them, with the concept covering each. Candidates for new concepts.
- `log.md` - Reserved OKF file. Chronological capture and changes of the knowledge in the vault, see "Log".
- `to-do.md` - A place to store ideas that may be implemented in the vault or for improvement of the agent that operates in the vault.
- `.claude/lib/vault_lib.py` - Shared Python module for all skill scripts. Read its docstring before writing or changing any skill script: it holds the rules and how to verify a change.

Files marked generated are rebuilt by skill scripts; never edit them by hand.

## Writing

Use plain punctuation, no em dashes, in everything you write yourself. Text extracted or quoted from a regulation keeps the regulation's own punctuation, em dashes included.

## Log

Start each entry of `log.md` with `## [YYYY-MM-DD HH:MM] <operation> | <subject>` so the log stays parseable, with the local time from the system clock. Entries are in descending order: add each new entry at the top, directly under the `# Log` heading, so the newest is always first.

The log records only changes to the knowledge in the vault, as a short account of what was added or changed:

- `ingest`: a regulation captured into `sources/`. Give the regulation, its consolidated version, where the articles are, how many, the range covered, what was not extracted, and what each article file carries.
- `create`: concepts or indexes created or extended. Give the scope the batch covers (part, title, chapter), the notes created and extended, and the indexes written.
- `update`: a correction to existing notes in the vault, for example a fixed article title.
