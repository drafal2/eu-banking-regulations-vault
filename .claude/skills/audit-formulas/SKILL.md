---
name: audit-formulas
description: Audit the formulas of this vault's onboarded regulations and concept notes for math that is missing LaTeX, renders wrongly, is lost or is shown twice, find the root cause in the onboarding code or the formulas file, and compare the findings with the GitHub issues. Use whenever the user asks to check, audit or review formulas, LaTeX or math rendering in sources/ or concepts/, asks which formulas are plain text or broken, or wants to know which formula problems are not yet tracked in an issue. Read-only, it changes nothing in the vault.
---

# Audit formulas

This skill finds formula defects in `sources/<regulation>/` and `concepts/`, traces each one to its cause, and reports which ones no GitHub issue covers yet. It never changes the vault, the formulas file or the skill scripts. Fixing is done later through issues (raise-issue skill, then work-issue).

The skill holds no scripts. The mechanical checks are two read-only scripts of the onboard-regulation skill, next to the extractor and the verifier they build on. They only produce candidates. This skill is the judgement around them: deciding what is real, confirming it on the PDF, naming the cause and matching it to the issues.

## Ground rules

- **Read-only.** Both scripts open vault files for reading only and write only into `--out`, which must be in the scratchpad. When you need an extra check, write it as a scratchpad script that says in its docstring that it is read-only. Skip math by comparing match positions with `$...$` spans, never with `re.sub(..., "")`. Do not use a long inline `python -c`. The user rejected removal-looking code in the first audit.
- **Every finding is confirmed on the PDF** before you report it. The scripts produce candidates, and some codes (P3, P4, D4 "math signs only", D5) are mostly noise or need a person to judge. Count only what you checked.
- **Report exact places:** full file names with line numbers (`crr-article-259.md:30`), PDF page, formula id. Say which branch the line numbers refer to when it is not the main branch.
- **Formulas are LaTeX transcribed from the crops** by reading them, never OCR (see the onboard-regulation skill).

## Step 1: Locate the inputs

For each regulation folder to audit (default: all folders in `sources/`):

1. Read the frontmatter of any article: `celex` and `consolidated_version` give the PDF `raw-files/CELEX_<celex>-<yyyymmdd>_EN_TXT.pdf` and the formulas file `formulas/<pdf-stem>.formulas.txt`.
2. Note the branch and `git status`. Line numbers in the report are those of the working tree.
3. Check `pdflatex` is on the PATH (`which pdflatex`). Without it the R8 compile check is skipped, so say so in the report.

## Step 2: Run the two scans

Use a subfolder of the scratchpad as `<out>`. Start the PDF audit in the background first, because it takes about 4 minutes for the CRR, and run the markdown scan while it works.

The scripts are in `scripts/` at the repo root (both have `--help`). They are read-only and onboarding does not need them.

| Script | Purpose |
|---|---|
| `audit_formula_detection.py` | runs the extractor in memory and lists formula detection defects the article text cannot show |
| `audit_formula_markdown.py` | scans articles and concept notes for formulas that do not render or are not LaTeX, beyond what the verifier and `lint_concepts.py` report |

```
python scripts/audit_formula_detection.py raw-files/<pdf> --formulas formulas/<pdf-stem>.formulas.txt --out <out>/pdf
python scripts/audit_formula_markdown.py --out <out>/md [banking-regulations-graph/sources/<regulation> ...]
```

- `audit_formula_markdown.py` checks the articles and concept notes as text: rendering problems (R1 to R4 and R6 to R8, including a pdflatex compile of every unique formula; the verifier reports an odd `$` count and a `|` inside math in article table rows), lost or doubled formulas (L1 for concept notes; the verifier reports doubled marks and brackets at inline math, lost definition symbols, empty brackets and a repeated `$$` block in articles), math left as plain text (P1 to P4), wrong LaTeX (X1 to X6), and concept formulas missing from the articles (K1). Its docstring lists every code.
- `audit_formula_detection.py` runs the extractor in memory and reports what the article text cannot show: plain-text sub/superscripts with the reason (D1), dropped images (D2), formulas cropped twice (D3), tables with flattened scripts (D4), unreviewed text-formula drafts (D5), and a self-check (D6). If D6 is not empty, the script no longer numbers regions like `page_rows()`, so fix `regions()` before you trust D2 or D3.
- Also run the two checks from CLAUDE.md, and read the extractor's summary (stale ids, formulas without LaTeX) from a `--dry-run`. The two audit scripts leave out what those already report, so read the outputs together.

If the pdflatex run says it stopped before the end, R8 is not reliable. Read `<out>/md/tex/all.log` (a missing package such as `cancel` is the usual cause), then rerun.

## Step 3: Triage and confirm on the PDF

Go through `<out>/md/scan.txt` and `<out>/pdf/detection.txt` code by code.

1. Drop false positives. Typical ones: P1 and P2 on prose, P3 comparison signs in tables (they render), P4 worded definitions that are prose in the PDF too, X2 with two real indices.
2. For every remaining candidate, look at the PDF. Use `--show PAGE:Y0-Y1` of `audit_formula_detection.py` (formula regions red, dropped images blue), or `--crops` for the extractor's crop of each id, then read the PNG. For plain-text rows, check the span sizes and fonts with PyMuPDF in a scratchpad script.
3. Also check transcriptions: pick about 12 random hand-transcribed `p*-formula-*` ids and compare each crop with its LaTeX in the formulas file. Say how many matched.
4. Group the confirmed findings by root cause, not by code. One cause often shows up as several codes (a dropped image gives D2 and a verifier error).

## Step 4: Find the root cause

Read `references/failure-modes.md`: it maps the symptoms seen so far to the function or file that produced them. For each group:

- Read the function in `extract_regulation_articles.py` and confirm the mechanism on the actual case. Name the function, not a line number.
- Decide where the fix belongs: the extractor, the formulas file (a wrong or never reviewed value), `verify_regulation_output.py` (a check that would have caught it), or a concept note (create-concepts).
- For a new cause, add a row to `references/failure-modes.md` after the user has seen the report.

## Step 5: Compare with GitHub

1. `gh issue list --state all --limit 200` and `gh pr list --state all --limit 50`.
2. Read the body and comments of every open issue and open PR that touches formulas, LaTeX, the extractor or the formulas file. Closed issues matter too: a closed issue whose symptom is back is a regression.
3. Map each finding to an issue only when the issue names the same cause or the same places. When the counts differ (the issue says 6 articles and you find 5), report the difference.
4. A fix that is in progress on the current branch counts as tracked. Note it as such.

## Step 6: Report

Write the report in chat, in this order:

1. **How I checked:** articles and concept notes scanned, formulas compiled, PDF checks run, sample size and result.
2. **Already tracked:** one line per issue, with any count differences.
3. **Not tracked:** one numbered item per root cause. Give what goes wrong, the exact places, what the PDF shows, and the cause (function and mechanism). Put the most damaging first: lost or duplicated formulas, then wrong meaning, then plain text.
4. **Noticed in passing:** defects that are not formula problems (layout, markup). List them briefly and do not investigate them.
5. **Suggested order:** formula ids are positional (`p<page>-formula-<n>`), so changes to detection can renumber ids. Changes that do not move ids (tables, the formulas file) can go anywhere, and a review of drafts goes last.

Then offer to file the untracked items with the raise-issue skill, which drafts each issue and asks the user to accept it. Do not create issues without that skill.
