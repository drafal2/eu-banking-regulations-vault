---
name: onboard-regulation
description: Onboard a new EU regulatory PDF (EUR-Lex consolidated text) into this vault's sources folder. Use this whenever the user adds or mentions a new regulation, directive or delegated act PDF in raw-files/, asks to "onboard", "ingest", "import", "extract" or "split" a regulatory PDF, or wants to re-run the extraction of an already onboarded regulation (for example a newer consolidated version).
---

# Onboard a regulatory PDF

This skill turns a EUR-Lex consolidated PDF in `raw-files/` (input, immutable) into vault sources. Besides the vault files it generates `formula-reviews/<pdf-stem>.formulas-review.md`, a page rendering every formula, for checking.

The work is done by the scripts in `.claude/skills/onboard-regulation/scripts/` (all have `--help`). The last two are read-only formula audits. Onboarding does not need them. The `audit-formulas` skill runs them and judges their findings.

| Script | Purpose |
|---|---|
| `extract_regulation_articles.py` | PDF to article files; formula detection, crops, LaTeX lookup, drafts, review page |
| `make_formula_sheets.py` | tiles formula crops into labelled sheets you can read and transcribe |
| `verify_regulation_output.py` | checks the article files; exit code 1 on errors |
| `build_sources_index.py` | rebuilds `sources/index.md` and `sources/<folder>/index.md` |
| `audit_formula_detection.py` | runs the extractor in memory and lists formula detection defects the article text cannot show |
| `audit_formula_markdown.py` | scans articles and concept notes for formulas that do not render or are not LaTeX, beyond what the verifier and `lint_concepts.py` report |

## Ground rules (why they matter)

- **Never create a regulation folder in `sources/` without the user's confirmation.** Always propose the folder name (the regulatory title) and wait for the answer: the folder name is how the user finds the regulation in the vault.
- **Nothing is written into `sources/` until the output has been verified.** Extract into the scratchpad, check, then copy. `sources/` is generated output: only these scripts replace its files. The files replaced or deleted are listed in the report.
- **Article files are never edited by hand.** They are rebuilt on every run, so a hand edit is lost. Fix the formulas file or the script and re-run.
- **Formulas are LaTeX only, never images, never OCR.** The user wants machine-readable, professional-looking sources. You transcribe formulas yourself by reading crop images. Crops and sheets stay in the scratchpad.
- **Every formula has an id, and the article text is rebuilt from the formulas file on each run.** Ids are positional: `p<page>-formula-<n>` (math fonts or images), `p<page>-symbol-<n>` (tiny symbol images), `p<page>-text-<n>` (formulas in ordinary fonts). Because they are positional, changing the detection code can renumber them. So finish any script changes before hand-correcting drafts, and watch the `WARNING: ... ids ... not found in the PDF` line, which means ids disappeared. Text ids can also shift to other rows without disappearing: each `p*-text-*` entry carries a `# row: <row text>` fingerprint, and the `WARNING: ... text ids now point at a different row` line lists the ids whose row changed, with `-> now <id>` naming the id the old row has now.
- A full extraction of ~900 pages takes 2 to 3 minutes: use a long timeout.

## Step 1: Inspect the PDF and propose names

1. Read the first 3 to 5 pages of the PDF (Read tool with `pages`). Note:
   - the regulation's full name (e.g. "Regulation (EU) No 575/2013"), common name and acronym;
   - whether it is a EUR-Lex consolidated text: page header like `02013R0575 — EN — 01.01.2027 — ...`, amendment markers `▼M8` in the margin, centred italic `Article N` headings with a bold title below. The script relies on this layout. If the layout differs, tell the user before going further: the script will likely need adapting.
   - The CELEX number and version date come from the file name `CELEX_<celex>-<yyyymmdd>_...` when present.
2. Propose to the user, with AskUserQuestion, and **wait for confirmation** before creating the subdirectory:
   - folder name: kebab-case of the regulation's common title, e.g. `capital-requirements-regulation`;
   - short name used in file names and frontmatter, e.g. `CRR` (files become `crr-article-92a.md`).
3. If the folder already exists (a re-extraction), say so in the report: its article files will be regenerated.

## Step 2: First extraction (dry run with crops)

```bash
S=<scratchpad>
python .claude/skills/onboard-regulation/scripts/extract_regulation_articles.py raw-files/<pdf> banking-regulations-graph/sources/<folder> \
  --regulation "<full name>" --short <SHORT> \
  --formulas formulas/<pdf-stem>.formulas.txt \
  --crops-dir "$S/crops" --dry-run
```

`--dry-run` writes nothing into `sources/`; crops go to the scratchpad. Read the summary:
- `N articles parsed`: compare with the regulation (last article number, letters like 92a). A very low count means headings were not recognised.
- `N formulas without LaTeX`: ids to transcribe in step 3.
- the stale-id warning (should not appear on a first run).

If the structure looks wrong, look at the PDF spans before changing anything (PyMuPDF `page.get_text("dict")`: font, size, flags, bbox). Heading detection is in `heading_kind()` and the regexes at the top of the script.

## Step 3: Formulas into LaTeX

The formulas file format:

```
=== p232-formula-1
RW = \left( LGD \cdot N\left( ... \right) \right) \cdot 12{,}5

=== p407-formula-6
md:point (a) of paragraph 1, $SF_{k,l}^{Credit}$ shall be mapped to one of the

=== p396-formula-2
-
```

- Plain value: a standalone formula, written as a `$$` block.
- `md:` value: markdown with inline `$...$`, used when the crop holds words around the math. It joins the surrounding paragraph. An `md:` value may contain a `$$` block followed by text (e.g. `where:`).
- `-`: the crop is a piece of a formula transcribed under a neighbouring id (e.g. one case of a piecewise `\begin{cases}`).
- Lines starting with `#` are comments anywhere in the file. A value never starts a line with `#`.

### 3a. Formulas in math fonts and images

```bash
python .claude/skills/onboard-regulation/scripts/make_formula_sheets.py "$S/crops" "$S/sheets" --formulas formulas/<pdf-stem>.formulas.txt
```

Read the sheets (8 crops each) and transcribe every id faithfully:
- copy exactly what is printed, including the source's own inconsistencies (`12,5` vs `12.5`) and typos; never fix the regulation;
- decimal commas as `0{,}12`, percent as `8\,\%`, words as `\text{...}`, `\max`, `\min`, `\ln`;
- a crop that is only a symbol inside a sentence (e.g. `H_l^{sec}`) gets an `md:$...$` value: the script puts it back into the sentence at its position;
- a crop that shows whole text lines with some math becomes an `md:` line with exactly the words visible in the crop (partial lines cut at the crop edge belong to neighbours).

Append the entries to the formulas file (Write/Edit tool). Rerun the dry run until `formulas without LaTeX` is gone.

### 3b. Formulas in ordinary fonts

These are detected automatically (italic or subscripted equations, "symbol = definition" lines, symbols with sub/superscripts in sentences). The script drafts their LaTeX; store the drafts in the file so they can be corrected:

```bash
python .claude/skills/onboard-regulation/scripts/extract_regulation_articles.py ... --formulas formulas/<pdf-stem>.formulas.txt \
  --draft-text-formulas --crops-dir "$S/crops" --dry-run
```

Each draft is written with a `# row: <plain text of its row>` line directly under its `=== <id>` line. It is a fingerprint, a comment that does not change the value. Every later run compares the fingerprints with the rows the ids point at and prints `WARNING: N text ids now point at a different row`, with `-> now <id>` when the old row sits under another id on the same page. Ids without a fingerprint are only counted. When you remap entries to their new ids, move the `# row:` line together with the value (the new row text is in the warning). A re-draft writes fresh fingerprints.

Review the drafts, most error-prone first:
1. **All display drafts** against their crops:
   `python .claude/skills/onboard-regulation/scripts/make_formula_sheets.py "$S/crops" "$S/review" --formulas F --all --match text --kind display --list --max-per-sheet 14`
2. **Definition symbols** as text: list the distinct `md:$...$ = ` left sides and look for odd ones (`$)$`, missing stars `E *` instead of `E^{*}`, words glued together).
3. **Inline sentences**: read the `md:` drafts as text, then check a random sample of about 20 against crops with `--match` on their ids.
4. Correct entries in the file. Keep a small script (written with Write) that applies your corrections **matched by the draft content, not by id**, so they survive if you later have to re-draft.

If a review shows a systematic problem, fix the code first, then remove the `p*-text-*` drafts (everything after the line `# Formulas written in ordinary fonts`), re-draft (fresh `# row:` fingerprints are written) and re-apply your content-matched corrections.

## Step 4: Extract and verify

```bash
python .claude/skills/onboard-regulation/scripts/extract_regulation_articles.py raw-files/<pdf> "$S/out" \
  --regulation "<full name>" --short <SHORT> --formulas formulas/<pdf-stem>.formulas.txt
python .claude/skills/onboard-regulation/scripts/verify_regulation_output.py "$S/out"
```

The verifier must report **0 errors**. Then judge the warnings:
- *gaps in article numbering*: check two or three gaps in the PDF; deleted articles are normal;
- *article without title / text*: open the article and the PDF page; titles containing math were a past bug;
- *no 'title' although most articles have one*: normal for parts without titles;
- *math character in plain text*, *paragraph starts lowercase*: read a few; fix the cause if it is systematic.

Then read a handful of articles end to end against the PDF: the first article, one with a table, one with footnotes, one formula-heavy article, the last article. Look at frontmatter (part, title, chapter, section names), paragraph breaks across pages, tables, footnotes, formulas. The verifier catches mechanical problems; only reading catches wrong structure.

**If you changed the script** while onboarding this regulation, also re-run it on every already onboarded regulation with `--dry-run` and `--formulas`: there must be no stale-id warning and no shifted-row warning, and a scratch extraction should differ from `sources/` only where you intended (compare with `diff --strip-trailing-cr`).

## Step 5: Install into sources

1. Tell the user what will be written (new folder, or which existing files get replaced).
2. Copy the article files: `cp "$S"/out/<short>-article-*.md banking-regulations-graph/sources/<folder>/`. On a re-extraction remove the old `<short>-article-*.md` files first, so deleted articles do not linger; never touch other files in the folder.
3. Check the copy: `diff -rq "$S/out" banking-regulations-graph/sources/<folder>` should only list `index.md` as extra.
4. Rebuild the indexes and the formula review page:
   ```bash
   python .claude/skills/onboard-regulation/scripts/build_sources_index.py
   python .claude/skills/onboard-regulation/scripts/extract_regulation_articles.py raw-files/<pdf> banking-regulations-graph/sources/<folder> \
     --regulation "<full name>" --short <SHORT> --formulas formulas/<pdf-stem>.formulas.txt \
     --review formula-reviews/<pdf-stem>.formulas-review.md --dry-run
   ```

## Step 6: Log and report

Add a `log.md` entry. A first extraction is an `ingest` entry; it lists:

- Source: regulation name and consolidated version.
- Output: the folder where the articles are, how many, the range covered, what was not extracted, and what each article file carries (for example text, tables, footnotes, formulas as LaTeX, frontmatter fields).

A re-extraction of an already onboarded regulation is an `update` entry; it lists what changed and why, and which articles.

Keep formula counts, how they were checked, the verifier result and the tools used out of the log.

Report to the user: what was created, formula counts by id type and how many were corrected by hand, the verifier result, what you checked by eye and what you did not, known limitations, and the review page path so they can check formulas visually.

## Article file metadata

Produced by the script:

```yaml
regulation: "Regulation (EU) No 575/2013"      # required
regulation_short: "CRR"
celex: "02013R0575"
consolidated_version: "2027-01-01"
part: "PART THREE"                               # structural fields when present
part_name: "CAPITAL REQUIREMENTS"
title: "TITLE II"
title_name: "CAPITAL REQUIREMENTS FOR CREDIT RISK"
chapter: "CHAPTER 2"
chapter_name: "Standardised approach"
section: "Section 2"
section_name: "Risk weights"
sub_section: ...                                 # with sub_section_name
article: "114"                                   # required
article_title: "Exposures to central governments or central banks"
description: "CRR Article 114: Exposures to central governments or central banks"
tags: ["crr", "article", "part-three", "title-ii", "chapter-2", "section-2"]
amended_by: ["C2", "M11"]                        # amendment markers seen in the article
source_file: "CELEX_02013R0575-20270101_EN_TXT.pdf"
pages: "167-168"
```

## Known limitations

- Extraction stops at the first `ANNEX` heading; annexes are not extracted.
- Plain-letter symbols are detected only in these shapes: `D is the ...` / `m is set by ...`, a symbol set to a number or to `n/k` (`(b) p = 1,5;`, `if PD = 0`, `R = 5 %`), `k = a ...` definitions, and worded formulas or worded symbol definitions (`capital ratio = 8 %`, `detachment point = N / Total Names`, `gross loss = a loss ...`). Any other simple expression in a sentence stays plain text, for example `N(x)` or `x = G(z)`.
- Tables are detected by PyMuPDF; a table split across pages becomes two tables.
- The script targets the EUR-Lex consolidated layout. Other layouts (Official Journal originals, EBA standards) need code changes, which you should discuss with the user first.
