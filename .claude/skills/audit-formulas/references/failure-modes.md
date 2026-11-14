# Known formula failure modes

Root causes found in the first audit (CRR, 2026-11-11). Each row links a symptom code of the two scripts to the code that produced it. Functions are in `extract_regulation_articles.py` unless said otherwise. Line numbers drift, so find the function by name and read it before you name it as the cause. A symptom can have a new cause; confirm on the PDF every time.

| Symptom | Where it comes from | Mechanism |
|---|---|---|
| D2, L1, L2 (formula or symbol missing, `; = the ...`, `()`) | `page_rows()` step 3 | An embedded image is skipped when it intersects an existing formula region. Regions are padded, so an image on the next line touches the padding and gets no id, no crop and no LaTeX. The "formulas without LaTeX" report lists ids only, so it stays silent. |
| D3, L5 (same formula twice) | `formula_regions()` | A new band starts when two math-font lines are more than about 2 pt apart. A fraction's numerator and denominator can be further apart, so one formula gives two bands that grow into the same box and get two ids, both transcribed with the same LaTeX. |
| D1 "small print" (half a formula in text, `$D \leq K$ IRB`) | `_text_formula()` and `text_formula()` | Rows below 8.5 pt are never classified (meant for footnotes). Some formula rows and captions are 8.4 pt too. `math_in_prose()` then wraps only the comparison in `$...$` and leaves the subscript outside. |
| D1 "row hosts an embedded formula" (plain `A 4,IRB`) | `page_rows()` | Text-formula detection is skipped for any row that hosts an `md:` formula, so ordinary-font subscripts in the same row stay plain. |
| L3 (`$,,`, `$;;`, `= =`), L4 (`($\left(...\right)$)`) | the formulas file (`md:` values) | The `md:` value repeats a character the crop shows at its edge (punctuation, `=`, brackets) and the PDF text after the crop holds the same character. Fix the value or strip the overlap when embedding. |
| D4 (`LGD U-floor`, `ρ kl`, `M T` in tables) | `page_rows()` step 7 | Tables are written with PyMuPDF's `to_markdown()`, which keeps only the characters of a cell, so sub- and superscripts flatten. `verify_regulation_output.py` skips table rows for math checks. |
| P1, P2 (`D is the detachment point`, `PD = 0`) | `_text_formula()` | A row becomes a text formula only when it has a sub/superscript span or another strong signal. Single plain letters and simple equations in ordinary fonts stay prose although the neighbouring "where" entries are LaTeX. |
| X1 (`\text{Risk} - \text{weighted}`, `csr - \text{unhedged}`) | `tex_from_text()` via `TEX_SYMBOLS` | Every en dash becomes a minus, also when it joins two words. A dash between letters with no spaces is a hyphen; one with spaces can be a real minus (`gross loss - recovery`), so those need a human. |
| X2 (`S_{t k}` for `S_{t_k}`) | `_span_roles()` | All spans below 80 % of the main size get the same role and are joined, so a sub-subscript (third font size) merges into the subscript. Two real indices (`\rho_{k l}`) are not this defect. |
| D5 (draft identical to the file value) | the formulas file | `p*-text-*` drafts were appended with `--draft-text-formulas` and never reviewed against their crops. |
| `P3` star after a symbol, `B^{*}` in a formula | transcription | A raised `*` printed as a multiplication sign was transcribed as a superscript, or the reverse. Check the crop. |
| K1 (concept formula not in any article) | `create-concepts` | The concept note was written by hand or copied before a correction to the article. Compare it with the article it cites. |

Not formula problems, report them separately if you see them: paragraphs merged across a page break (`parse()`), `****` left by amendment markers in table cells, M1 emphasis in plain text.
