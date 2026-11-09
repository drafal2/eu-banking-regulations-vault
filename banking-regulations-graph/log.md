# Log

## [2026-11-09 22:30] update | CRR Articles 473a and 520, formulas-file comments removed

- Removed two lines of formulas-file comments that had leaked into the article text: a heading line inside a paragraph of `sources/capital-requirements-regulation/crr-article-473a.md` and a comment line inside the formula block of `crr-article-520.md`.

## [2026-11-07 00:48] create | concepts: CRR market risk, alternative standardised approach (pilot batch)

- First concept batch, from CRR Part Three, Title IV, Chapter 1 (Art. 325 to 325b), Chapter 1a (Art. 325c to 325ay) and Art. 325az.
- Created 15 concepts: tier 1 `market-risk`; tier 2 `alternative-standardised-approach`, `simplified-standardised-approach`, `alternative-internal-model-approach` (permission only), `sensitivities-based-method`, `default-risk-charge`, `residual-risk-add-on`; tier 3 `risk-class`, `risk-factor`, `sensitivity`, `bucket`, `curvature-risk`, `jump-to-default-amount`, `alternative-correlation-trading-portfolio`, `risk-weights-and-correlations-asa`.
- Created `concepts/index.md`.

## [2026-11-06 01:15] create | source indexes

- Created `sources/index.md` and `sources/capital-requirements-regulation/index.md`.
- Fixed CRR Articles 255 and 257, whose titles (containing math) were missing.

## [2026-11-05 23:50] ingest | CRR articles from consolidated text

- Source: Regulation (EU) No 575/2013 (CRR), consolidated version of 1 January 2027.
- Output: 751 article files in `sources/capital-requirements-regulation/` (`crr-article-<number>.md`), from Article 1 to Article 521. Annexes not extracted.
- Each file has YAML frontmatter with part, title, chapter, section and sub-section (number and name), article number and title, amending acts (`amended_by`) and source pages.
