# Log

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
