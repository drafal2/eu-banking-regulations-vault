# Log

## [2026-11-07 17:40] refactor | shared module for skill scripts

- Problem: `create-concepts/scripts/vault_common.py` put `onboard-regulation/scripts` on `sys.path` and imported `ARTICLE_FILE`, `article_key` and `read_frontmatter` from `build_sources_index.py`, so one skill depended on another skill's script. `verify_regulation_output.py` also had its own copies of the article pattern and the frontmatter parser.
- Added `.claude/lib/vault_lib.py`: vault paths, article file pattern, legal order, frontmatter parsing (no longer raises on an unclosed header), link extraction, section, kebab, UTF-8 output. Its docstring holds the rules for agents.
- `create-concepts` scripts and `build_sources_index.py`, `verify_regulation_output.py` now import from it. Removed `create-concepts/scripts/vault_common.py`.
- Checked: lint, coverage, backlog, sources indexes and verify give the same output as before; verify's reported line numbers are now one lower (the body no longer starts with an empty line).
- CLAUDE.md: `.claude/lib/` added to Structure, new "Skill scripts" section. Both SKILL.md files point to the module.

## [2026-11-07 00:48] create | concepts: CRR market risk, alternative standardised approach (pilot batch)

- First concept batch, from CRR Part Three, Title IV, Chapter 1 (Art. 325 to 325b), Chapter 1a (Art. 325c to 325ay) and Art. 325az.
- Created 15 concepts: tier 1 `market-risk`; tier 2 `alternative-standardised-approach`, `simplified-standardised-approach`, `alternative-internal-model-approach` (permission only), `sensitivities-based-method`, `default-risk-charge`, `residual-risk-add-on`; tier 3 `risk-class`, `risk-factor`, `sensitivity`, `bucket`, `curvature-risk`, `jump-to-default-amount`, `alternative-correlation-trading-portfolio`, `risk-weights-and-correlations-asa`.
- Created `concepts/index.md`.
- All 41 display formulas copied verbatim from the article text (checked by script). Lint clean, one warning: an en dash kept in the verbatim text of Art. 325f(8).
- Coverage: Chapter 1 and 1a 52/52 articles cited, plus Art. 4 and 325az. Backlog: 6 terms covered.
- `build_concept_backlog.py`: names with a parenthetical abbreviation, e.g. 'gross jump-to-default (gross JTD) amount', now also get the name without it as an alias.
- Source defects noticed, not changed: Art. 325g(2) the downward position symbol is missing ("()"), 325g(4) has $p_{kl}$ for $\rho_{kl}$; garbled credit quality columns in the tables of 325ah, 325ak and 325am; 325ax has no paragraph 3.

## [2026-11-07 00:34] create | create-concepts skill and concept backlog

- Added the local skill `.claude/skills/create-concepts/SKILL.md`: concept tiers (`tier-1` framework, `tier-2` approach, `tier-3` defined term), granularity rules, the concept template and the batch workflow (the user confirms the concept list before notes are written).
- Added scripts: `build_concept_backlog.py` (defined terms ranked by article mentions), `concept_coverage.py` (source articles cited by concepts per part, title or chapter), `lint_concepts.py` (links, sections, two-way Related, index, em dashes, LaTeX delimiters) and `vault_common.py` (shared helpers, reusing the onboard-regulation frontmatter reader).
- Generated `concept-backlog.md`: 310 CRR defined terms from 14 definitions articles, 3 defined in more than one place (e.g. 'risk class' in Art. 325d and Art. 383).
- CLAUDE.md: `concept-backlog.md` added to Structure, pointer to the skill added to "Writing a concept".

## [2026-11-06 17:21] update | CLAUDE.md and onboard-regulation skill deduplicated

- CLAUDE.md: removed the "Saving an article to source" section (article frontmatter list, index rebuild, pointer to the skill, folder name confirmation), all covered by the skill.
- Skill: folder name confirmation is now its own ground rule, without reference to CLAUDE.md.
- Skill: removed the vault layout block (structure is defined in CLAUDE.md only) and the "Read CLAUDE.md first" line.
- Skill: the log step no longer defines or points to the log format; the format lives in CLAUDE.md only.

## [2026-11-06 17:20] update | CLAUDE.md formatting for Obsidian

- Paths with placeholders such as `<regulation>` put in code spans so Obsidian does not hide them as HTML tags.
- Example links put in code spans so they do not show as broken links or empty nodes in the graph.
- Added a top-level heading, `Maintenance rules` changed to a level 2 heading, nested lists indented with 4 spaces.

## [2026-11-06 17:05] update | CLAUDE.md structure

- Structure section now describes `sources/<regulation>/` subfolders, generated indexes, `formulas/`, `raw-files/` and the onboard-regulation skill.
- Source wikilink example uses the real path `sources/capital-requirements-regulation/crr-article-1.md`.
- Article frontmatter fields listed as the extraction script writes them.
- Removed the duplicated intro sentence at the end of the maintenance rules.

## [2026-11-06 16:33] update | log.md format and order

- Entry headings now include the hour of creation: `## [YYYY-MM-DD HH:MM] <operation> | <subject>` (local time, 24-hour clock).
- Entries are now in descending order, newest at the top.
- Hours for earlier entries taken from the session transcripts in which they were written.
- Rule added to `CLAUDE.md`.

## [2026-11-06 01:15] create | onboard-regulation skill and source indexes

- Added the local skill `.claude/skills/onboard-regulation/SKILL.md`: workflow for onboarding a EUR-Lex regulation PDF (folder name confirmed by the user, one file per article, formulas into LaTeX by id, verification, indexes, log).
- Added `scripts/verify_regulation_output.py` (output checks) and `scripts/build_sources_index.py` (indexes). The extractor now warns about formula ids that no longer match the PDF; `make_formula_sheets.py` can tile existing entries for review.
- Created `sources/index.md` and `sources/capital-requirements-regulation/index.md`.
- Fixed CRR Articles 255 and 257, whose titles (containing math) were missing.

## [2026-11-06 01:03] update | CRR formulas in ordinary fonts converted to LaTeX

- Formulas printed in the normal text font are now written as LaTeX: standalone formulas as `$$...$$`, symbols in "where:" definitions and in sentences as inline `$...$`.
- 752 new entries (`p<page>-text-<n>`) and 4 symbol images (`p<page>-symbol-<n>`) added to `raw-files/CELEX_02013R0575-20270101_EN_TXT.formulas.txt`. The text entries are automatic drafts from the PDF, checked against the PDF (all standalone formulas, a sample of inline ones) with about 10 corrected by hand.
- Math-font symbols inside a line of text are now placed back in their sentence. Greek letters, roots, products and comparisons left in plain text are wrapped in inline LaTeX.
- All 751 article files in `sources/capital-requirements-regulation/` regenerated; formula review page regenerated (1070 formulas, 109 articles).

## [2026-11-06 00:06] create | CRR formula review page

- Added `raw-files/CELEX_02013R0575-20270101_EN_TXT.formulas-review.md`: every formula in the formulas file rendered as LaTeX, grouped by article (73 articles, 314 formula ids), with links to the article and the PDF page.
- Generated with the new `--review` option of `scripts/extract_regulation_articles.py`.

## [2026-11-05 23:50] ingest | CRR articles from consolidated text

- Source: `raw-files/CELEX_02013R0575-20270101_EN_TXT.pdf`, Regulation (EU) No 575/2013 (CRR), consolidated version of 1 January 2027.
- Output: 751 article files in `sources/capital-requirements-regulation/` (`crr-article-<number>.md`), from Article 1 to Article 521. Annexes not extracted.
- Each file has YAML frontmatter with part, title, chapter, section and sub-section (number and name), article number and title, amending acts (`amended_by`) and source pages.
- Formulas are written as LaTeX (`$$...$$` blocks, inline `$...$`). The LaTeX was transcribed from formula crops and is stored in `raw-files/CELEX_02013R0575-20270101_EN_TXT.formulas.txt`.
- Tools: `scripts/extract_regulation_articles.py`, `scripts/make_formula_sheets.py`.
