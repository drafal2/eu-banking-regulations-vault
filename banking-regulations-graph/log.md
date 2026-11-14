# Log

## [2026-11-14 23:02] update | Risk weights and correlations (ASA), theta of Art. 325af

- `risk-weights-and-correlations-asa` writes the intra-bucket parameter as `$\theta = 3\,\%$`, copied from the corrected Art. 325af.

## [2026-11-14 23:02] update | CRR Articles 92, 153, 154, 156, 162, 239, 278, 279a, 280d, 325af, 325ba, 325r, 384 and 497, reviewed text formulas

- Nested subscripts are written as printed: `S_{t_{k}}`, `EE_{t_{k}}`, `\text{df}_{t_{k}}` (Art. 162), `S_{r_{kt}}`, `S_{x_{j}}`, `S_{CS_{kt}}`, `S_{x_{k}}` (Art. 325r) and `K_{CM_{i}}` (Art. 497), matching the formulas that use them.
- Words joined by a dash stay one word: `BACVA^{\text{csr-unhedged}}` (Art. 384), `ASA_{\text{non-aima}}` (Art. 325ba) and `\text{Risk-weighted exposure amount}` (Arts. 153, 154, 156), no longer rendered as a minus between words.
- After a review against the PDF: `G^{*}` in Art. 239, `and` out of the math in Art. 279a, the lost subscript of `AddOn^{\text{Equity}}_{j}` in Art. 280d, `\text{Floor}_{m}` in Art. 278 and `ASA_{all\ portofolio}` as printed in Art. 325ba; percentages with a thin space in Arts. 92, 156, 278 and 325af.

## [2026-11-14 22:31] update | CRR Articles 325ah, 325ak, 325am, 325as and 397, amendment markers in table cells

- Arts. 325ah (1 cell), 325ak (3 cells), 325am (3 cells) and 325as (1 cell): the table cells that began with an empty `****` (a bold `►M17` marker) now begin with their text.
- Art. 325as gains `amended_by: ["M17"]` from its tables. Art. 397 gains `M8` in `amended_by` (now `["C2", "M8"]`), from the `►M8` marker in its table header.
- Cause: the extractor removed a marker from a table after the cell was already wrapped in bold, and dropped the codes of markers inside tables. It now removes a bold marker with its asterisks and records the codes. The verifier reports `****` as an error. Re-extracted with the corrected script; only these five articles changed.

## [2026-11-14 22:12] update | CRR Articles 161, 164, 230, 263, 264, 325at and 384, sub- and superscripts in tables

- Symbols in table cells show their subscripts as math instead of flattened text: `$LGD_{\text{U-floor}}$` and `$LGD_{\text{S-floor}}$` (Arts. 161 and 164), `$LGD_{S}$` and `$H_{c}$` (Art. 230), `$M_{T}$` (Arts. 263 and 264), `$\rho_{kl}$` (Art. 325at) and `$r_{hc}$` (Art. 384). Re-extracted with the fixed extractor; only these table cells changed.

## [2026-11-14 22:08] update | CRR Articles 160 and 263, paragraph 6 split from the text before it

- Art. 160: paragraph 6 (`For dilution risk of purchased corporate receivables ...`) is its own paragraph again; the deletion rule `__________` of paragraph 5 stays separate.
- Art. 263: paragraph 6 (`The risk weights for non-senior tranches ...`) is its own paragraph again; the definition `A is the attachment point ...` no longer runs into it.
- Cause: both paragraph numbers open a page and the line before the page break has no final punctuation. The extractor now starts a new paragraph at a paragraph number printed as its own span.

## [2026-11-14 21:41] update | Jump-to-default amount, formulas of Art. 325ac(3)

- The ACTP section of `jump-to-default-amount.md` now gives the attachment and detachment point formulas as printed in Art. 325ac(3), with the names of the points, instead of the retyped `N / Total Names`.

## [2026-11-14 21:34] update | CRR Articles 153, 154, 156, 158, 259 to 263, 269, 278, 279a, 279b, 281, 318, 325ac, 325bc, 325r, 340, 465 and 520, plain-letter symbols as LaTeX

- Symbol definitions such as `D is the detachment point ...`, `m is set by the institution.` and `where t is ...` (Arts. 156, 259, 261, 263) show the symbol as math, like the other entries of the same lists. Same for `k = a specific equity security;` (Art. 325r) and `M = total maturity.` (Art. 340).
- Lettered points and values inside sentences show only the symbol and its value as math: `(b) p = 1,5;` (Arts. 269, 465), `PD = 0` and `PD = 1` (Arts. 153, 154, 158), `D = n/k` (Art. 279a), `R = 5 %` (Art. 279b), `MF = 0,42` (Art. 281) and `T = 10 days` (Art. 325bc).
- Worded formulas are math: `detachment point = N / Total Names` (Art. 325ac), `risk-weight floor for senior securitisation positions = 10 %` (Arts. 260, 262), `capital ratio = 8 %` (Art. 520) and `expected loss amount = EL [multiplied by] exposure value` (Art. 158, printed words kept). The defined words `multiplier` (Art. 278), `gross loss` and `recovery` (Art. 318) are math too.

## [2026-11-14 20:58] update | CRR Articles 161, 164, 259 and 261, small-print formulas

- Arts. 259 and 261: the first case `RW = 1 250 % when D <= K_IRB` (`K_A` in Art. 261) is now part of the risk-weight `cases` formula instead of a plain text line above it.
- Arts. 161 and 164: the captions `LGD input floors (LGD_floor) ...` (one in Art. 161, two in Art. 164) show the subscript of `LGD_floor` as math.
- Art. 259: in the formula for `p`, the raised asterisks (`B*(1/N)`, `C*K_IRB`, `D*LGD`, `E*M_T`) are multiplication signs, no longer superscripts.

## [2026-11-14 20:24] update | CRR Articles 162, 259, 280e, 308, 325g, 340 and 383b, dropped and doubled formulas

- Art. 383b: the formula `S_c = max{-K_c; min(sum WS_k; K_c)}` is back after the definition of `S_b`.
- Art. 325g(2): the downward net curvature risk position now shows its symbol `CVR_k^-` between the brackets, which were empty.
- Art. 280e: the supervisory factor `SF_k^Com` is back in front of its definition.
- Arts. 162, 259, 308 and 340: a formula that the regulation prints once was shown twice; the repeated block is removed.

## [2026-11-14 19:46] update | CRR Articles 280e, 325ae, 325f, 325g, 325h, 384 and 473a, doubled marks around formulas

- Doubled punctuation after inline formulas removed (`;;`, `..`, `,,` in Arts. 280e, 325ae, 325f, 325h and 473a) and the doubled `=` in Art. 384.
- Art. 325g: the brackets around `CVR_k^+` and `CVR_k^-` now appear once.
- Art. 473a(7): `A_{4,IRB}`, `t_2` and `t_3` are now LaTeX, like the other symbols of the same sentence.

## [2026-11-14 17:37] update | generation timestamps removed from generated files

- The generation date (`timestamp`) is no longer written in the CRR articles, `sources/index.md`, `sources/capital-requirements-regulation/index.md`, `concept-backlog.md` and the formula review page. They were regenerated without it; the only change in them is the removed `timestamp:` line. Concept notes keep `timestamp`.

## [2026-11-11 22:10] update | concepts: sensitivities-based-method, alternative specification as LaTeX

- `sensitivities-based-method` now carries the alternative specification of `S_b` and `S_c` (Art. 325f(8)) as LaTeX, copied word for word from the corrected article, replacing the version with the minus sign as plain text.

## [2026-11-11 22:00] update | CRR Articles 263, 279a, 281, 325ac and 325f, minus-sign formulas as LaTeX

- Formulas printed in ordinary fonts that were still partly plain text are now written as LaTeX, with the minus sign inside the math: the tranche thickness `D - A` in Art. 263, the `sign` and `type` values in Art. 279a, the supervisory duration factor `E - S` in Art. 281, the attachment point in Art. 325ac and the alternative specification of `S_b` and `S_c` with `max` and `min` in Art. 325f(8).
- Re-extracted from the PDF; only these five articles changed.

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
