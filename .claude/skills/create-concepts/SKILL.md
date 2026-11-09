---
name: create-concepts
description: Create or extend concept notes in this vault's concepts/ folder from the onboarded regulation articles in sources/. Use this whenever the user asks to write, create, add, draft or extend concepts or concept notes, to "cover" a part, title, chapter or section of a regulation (for example "make concepts for CRR market risk"), to pick the next batch of concepts, to check concept coverage or the concept backlog, or to lint or fix the concept notes.
---

# Create concepts

This skill builds the concept graph in `concepts/` top-down from the regulation's own structure, **one batch at a time**. A batch is one chapter or section of a regulation. Articles are not concepts: one concept draws on many articles, and one article (for example CRR Art. 4) feeds many concepts. So never write one note per article.

Three scripts in `.claude/skills/create-concepts/scripts/` support the work (all have `--help`; on Windows they print UTF-8 themselves):

| Script | Purpose |
|---|---|
| `build_concept_backlog.py` | writes `concept-backlog.md`: every defined term (from the definitions articles), its aliases, where it is defined, how many articles mention it, and the concept that covers it |
| `concept_coverage.py` | how many source articles are cited by a concept, per part, title or chapter; `--filter "PART THREE/TITLE IV" --uncited` lists the gaps |
| `lint_concepts.py` | checks the notes (links, sections, two-way Related, index, em dashes, LaTeX delimiters); exit code 1 on errors |

## Ground rules (why they matter)

- **Never invent facts.** Every statement in a concept must be traceable to a source article listed in its `Source articles`. The vault is a reference: a plausible but unsourced sentence is worse than a gap.
- **The user confirms the concept list of a batch before any note is written.** Names and granularity shape the whole graph and are hard to change once links point to them.
- **Prefer extending an existing note over creating a duplicate, and ask when two notes might be the same idea.** Check the existing notes, their `aliases` and the backlog before proposing a new note.
- **Formulas are copied word for word from the markdown article text** (which is built from `formulas/`), never retyped from memory. LaTeX only, as `$...$` and `$$...$$`. Write notes with the Write/Edit tools, never with shell heredocs: they collapse `\\` to `\`.
- **Use the regulation's own terms.** For example "alternative standardised approach", not "FRTB-SA". Industry names go in `aliases`.

## Conventions

### Tiers

Every concept has exactly one tier tag:

| Tag | What | Roughly maps to | Examples |
|---|---|---|---|
| `tier-1` | framework | a part or major title | own funds, market risk, credit risk |
| `tier-2` | approach or mechanism | a chapter or section | alternative standardised approach, sensitivities-based method |
| `tier-3` | defined term or parameter | a definition or a few articles | sensitivity, bucket, jump-to-default amount |

Build tiers top-down: a tier-3 note must have a tier-1 or tier-2 parent to link to. If the parent does not exist yet, create it in the same batch, even if only as a short note.

### Granularity

- Split a sub-topic into its own note only if it has **its own formulas or its own set of articles**. Otherwise it is a section of the parent note.
- Long runs of similar parameter articles (for example risk weights and correlations per risk class) go into one overview note, or one note per risk class. There is never one note per article.
- A term defined differently in several places (the backlog shows it, e.g. 'risk class' in CRR Art. 325d and Art. 383) gets one note with one section per context, unless the meanings are unrelated. In that case ask the user.
- Defined terms become notes **on demand**: when a batch needs them or when they rank high in the backlog. Not all at once.
- Notes are regulation-neutral. The file name is the concept, so sources from other regulations (CRD, RTS, Basel) can be added later.

### Template

File name: the concept in kebab-case, e.g. `concepts/sensitivities-based-method.md`.

```markdown
---
title: "Sensitivities-based method"
description: "One-line plain-language summary"
aliases: ["SBM"]
tags: ["concept", "tier-2", "market-risk", "crr"]
timestamp: 2026-11-07
---

# Sensitivities-based method

Short plain-language definition, two to four sentences.

## How it works

Detail with formulas, copied from the source article text.

## Related

- [alternative standardised approach](alternative-standardised-approach.md) - parent approach
- [bucket](bucket.md) - input: sensitivities are aggregated per bucket

## Source articles

- resource: "[[sources/capital-requirements-regulation/crr-article-325e.md]]" - components
- resource: "[[sources/capital-requirements-regulation/crr-article-325f.md]]" - delta and vega
```

- Frontmatter is one `key: value` per line with JSON-style values (quoted strings, `["lists"]`), like the article files. The shared parser does not read multi-line YAML. Required: `title`, `description`, `tags`, `timestamp`. `aliases` is optional and is used by Obsidian and by the backlog.
- Tags: `concept`, the tier, a topic tag (`market-risk`, `own-funds`, ...), and the regulation short names in lower case.
- The detail section can have any heading or headings. `## Related` and `## Source articles` are fixed names (the linter looks for them).
- Every `Related` entry says how the concepts relate (parent, component, input to, alternative to, ...). Related links are **two-way**: if A lists B, B lists A.
- Inline links to other concepts in the text are welcome. Link articles in the text only through `Source articles`, to keep the graph readable.

### `concepts/index.md`

The reserved OKF map. Grouped by tier-1 framework (`## Market risk`), with tier-2 notes as a list and their tier-3 notes nested under them. Every concept must be linked from it.

## Workflow for one batch

1. **Choose the batch.** Run `concept_coverage.py` (and `--filter ... --uncited` for detail), then propose the next chapter or section, or take the one the user names. Refresh the backlog with `build_concept_backlog.py` so its "Concept" column is current.
2. **Read every article of the batch in full** (the list is in `sources/<regulation>/index.md`), plus the definitions articles it relies on.
3. **Propose the concept list** to the user and wait for confirmation. Give the file name, tier, parent, source articles, and whether it has formulas. Mark which entries extend an existing note instead of creating one, and ask about possible duplicates.
4. **Write the notes** from the template. Facts and formulas come from the sources only.
5. **Link them in.** Add the reciprocal `Related` entries in existing notes and update `concepts/index.md`.
6. **Check.** Run `lint_concepts.py` until it is clean (0 errors and 0 warnings). Rerun `build_concept_backlog.py` and `concept_coverage.py` and report the coverage change to the user.
7. **Log.** Add a `log.md` entry. A batch is a `create` entry; it lists the scope the batch covers (part, title, chapter), the notes created and extended, and the indexes written. A correction to existing notes is an `update` entry; it lists the notes corrected and what was corrected. Lint, coverage and backlog results, script changes and source defects you noticed go in the report to the user, not in the log.

A small edit outside a batch (fixing or extending one note) skips steps 1 to 3 but still follows 4 to 7: sources only, reciprocal `Related` and index links, `lint_concepts.py` clean, and a log entry. A correction is logged as `update`, an extension as `create`.

## Commands

From the repo root:

```
python .claude/skills/create-concepts/scripts/build_concept_backlog.py --top 30
python .claude/skills/create-concepts/scripts/concept_coverage.py --level chapter --filter "PART THREE/TITLE IV" --uncited
python .claude/skills/create-concepts/scripts/lint_concepts.py
```
