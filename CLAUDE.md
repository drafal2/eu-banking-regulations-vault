# CLAUDE.md

This folder is a European Union banking regulations knowledge vault. It follows the Open Knowledge Format (OKF). Knowledge is stored as plain markdown, one concept per file. The repo is a git repo. The Obsidian vault is the `banking-regulations-graph/` folder (`banking-regulations-graph/.obsidian/`), which holds only what the notes link to: `concepts/` and `sources/`. Everything else (formulas, raw files, skills, log) stays outside the vault. Wikilinks are written from the vault root, for example `[[sources/...]]`. In this file and in the skills, `concepts/` and `sources/` mean `banking-regulations-graph/concepts/` and `banking-regulations-graph/sources/`.

## Structure

- `banking-regulations-graph/` - The Obsidian vault. Open this folder in Obsidian.
- `banking-regulations-graph/concepts/` - One concept per file. Filename is the concept in kebab-case, for example `market-risk.md`.
- `banking-regulations-graph/concepts/index.md` - Reserved OKF file. A map that links to concepts.
- `banking-regulations-graph/sources/` - Regulation articles, immutable. One subfolder per regulation, named after the regulatory title in kebab-case, for example `sources/capital-requirements-regulation/`.
    - `sources/index.md` - Generated table of all onboarded regulations.
    - `sources/<regulation>/index.md` - Generated list of the regulation's articles grouped by part, title, chapter and section.
    - `sources/<regulation>/<short>-article-<n>.md` - One article per file, for example `crr-article-1.md`, `crr-article-104a.md`.
- `formulas/` - `<pdf-stem>.formulas.txt` files with the LaTeX transcription of every formula of a regulation, keyed by formula id. Source of truth for formulas in the articles. It is a source of formulas for scripts generating markdowns.
- `log.md` - Reserved OKF file. Chronological capture and changes. Start each entry with `## [YYYY-MM-DD HH:MM] <operation> | <subject>` so the log stays parseable. Entries are in descending order: add each new entry at the top, directly under the `# Log` heading, so the newest is always first.
- `to-do.md` - A place to store ideas that may be implemented in the vault or for improvement of agent that operates in the vault.

## Writing a concept

- Start with YAML frontmatter. Recommended fields: title, description, tags, timestamp.
- Write a short plain-language definition first, then detail. The section does not have to be called `Details`, its aim is to tell more about the concept.
- Every concept that relates to other concepts **must** have `Related` section that links the related concepts.
- Link related concepts inline with standard markdown links, for example `[market risk](market-risk.md)`.
- All sources that contribute to the concept must be indicated in the `Source articles` section. Source points to the concept's source articles. If the source file exists in the `sources/` folder, write it as a quoted wikilink with the full path, for example `resource: "[[sources/capital-requirements-regulation/crr-article-1.md]]"`.
- Formulas are written in LaTeX, taken from the `formulas/` files.
- Never invent facts.
- Use plain punctiation, no em dashes.

## Maintenance rules

- When you add a concept, add a link to it from any related concept that already exists and from `concepts/index.md`.
- Prefer editing an existing concept over creating a duplicate.
- If you are unsure whether two notes are the same idea, ask the user.
