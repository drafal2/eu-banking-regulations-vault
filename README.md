# EU banking regulations vault

This repo gives an AI agent the tools to bring European Union banking regulations into a knowledge vault, check its own work, and reason about the concepts in the regulatory text. The result is plain markdown, linked into a graph that you can browse in [Obsidian](https://obsidian.md).

- To read the regulations and the concept notes, see [Read the vault in Obsidian](#read-the-vault-in-obsidian). You need no Python and no programming.
- To work on the code, see [Work on the code](#work-on-the-code).

## The idea

An agent that copies a long legal text by itself can skip or change parts of it without anyone noticing. Here the work is split between scripts and the agent:

1. **Scripts onboard the regulation.** They split a PDF from EUR-Lex into one markdown file per article. The step is deterministic: the same PDF and the same formulas file always give the same articles. The agent adds what a script cannot read, the LaTeX of the formulas, and it is stored in a file of its own.
2. **The agent assesses the result.** Scripts check the articles and look for lost or broken formulas, and the agent compares samples with the PDF. When it finds an error, it corrects the script or the formulas file and runs the extraction again. It never edits the articles by hand.
3. **The agent reasons about the concepts.** It writes concept notes on top of the articles. Each note explains one concept, links to related ones and names the articles it comes from, so every note can be checked against the regulation.

The agent is [Claude Code](https://claude.com/claude-code). The skills in `.claude/skills/` tell it how to do each step.

## Regulations in the vault

| Regulation | Short name | Consolidated version | Concept notes so far |
|---|---|---|---|
| [Regulation (EU) No 575/2013](banking-regulations-graph/sources/capital-requirements-regulation/index.md) | CRR | 2027-01-01 | Market risk |

All articles of a listed regulation are in the vault, its annexes are not. The [sources index](banking-regulations-graph/sources/index.md) has the details of each regulation, and the [concepts index](banking-regulations-graph/concepts/index.md) lists every concept note.

## Read the vault in Obsidian

1. Get the files: clone this repo, or choose **Code > Download ZIP** on GitHub and unpack it.
2. In Obsidian, choose **Open folder as vault** and select the `banking-regulations-graph/` folder, not the root of the repo.
3. Open `concepts/index.md`. It lists the concepts from the broad frameworks down to single terms.

From there:

- **Follow the links.** A concept note links to related concepts, and its "Source articles" section links to the articles behind it.
- **Go from an article to its concepts.** The backlinks of an article show the concept notes that cite it.
- **Find an article by its number.** Article files are named like `crr-article-92.md`, so type `crr-article-92` in the quick switcher. `sources/index.md` leads to the articles in their legal order.
- **See the connections.** The graph view shows how concepts and articles are linked.

No community plugins are needed. Do not edit the files in `sources/`: scripts generate them, so your changes would be overwritten.

## Work on the code

### Find your way around

| Folder | What it holds |
|---|---|
| `banking-regulations-graph/` | The Obsidian vault: `concepts/`, `sources/` and `log.md`, the history of its content |
| `raw-files/` | The regulation PDFs from EUR-Lex, never changed |
| `formulas/` | The LaTeX of every formula, which the scripts put into the articles |
| `scripts/` | The commands that work on the vault, one per file. They only read the arguments and print the result |
| `vault_lib/` | The logic behind `scripts/` |
| `dev_tools/` | The checks of the Python code, run by the git hooks, the Claude Code hooks and CI. Independent of `vault_lib/` |
| `tests/` | The tests, one folder per package. So far they cover only `dev_tools/` |
| `.claude/` | The skills and rules for working on the repo with [Claude Code](https://claude.com/claude-code) |

To follow what a command does, open its file in `scripts/` and go from its imports to `vault_lib/`. The modules that most others build on are `vault_lib/vault.py` (paths and file names) and `vault_lib/notes.py` (frontmatter and links).

### Setup

Once per clone and machine:

- `git config core.hooksPath .githooks`, so git runs the hooks of `.githooks/`.
- `python -m venv --upgrade-deps .venv` with Python 3.11, for a virtual environment in the repo root. `--upgrade-deps` installs the newest pip: the next step needs pip 25.1 or newer, and Python 3.11 can come with an older one.
- `.venv\Scripts\python -m pip install --group dev` (on Linux and macOS `.venv/bin/python`), for Ruff, pytest and the libraries.

### Commands

Run them from the repo root as `.venv\Scripts\python -m scripts.<name>`. Each one explains its options with `--help`.

| Command | What it does |
|---|---|
| `extract_regulation_articles` | Splits a regulation PDF into article files |
| `make_formula_sheets` | Puts images of formulas on contact sheets, to write or check their LaTeX |
| `verify_regulation_output` | Checks the article files of a regulation |
| `build_sources_index` | Rebuilds the index pages of `sources/` |
| `lint_concepts` | Checks the concept notes |
| `concept_coverage` | Shows which articles the concept notes cite |
| `build_concept_backlog` | Rebuilds `concept-backlog.md`, the defined terms that could become concept notes |
| `audit_formula_detection` | Looks for formulas in a PDF that the extraction missed or misread |
| `audit_formula_markdown` | Looks for math in the notes that will not render |

Adding a regulation or a concept note takes several of these commands and some manual review. The skills in `.claude/skills/` describe the steps: `onboard-regulation` and `create-concepts`.

### Make a change

1. Create a branch. The `pre-push` hook blocks pushes to `master`.
2. Read the rules for the code you change in `.claude/rules/`. They are written for Claude Code but apply to everyone.
3. Check your files and run the tests:
   ```
   .venv\Scripts\python -m dev_tools.scripts.check_code_quality --fix <files>
   .venv\Scripts\python -m pytest
   ```
4. Commit. The `pre-commit` hook checks the staged Python files again.
5. Open a pull request. CI runs the same checks and all tests.

The terms used by the code checks are defined in [GLOSSARY.md](GLOSSARY.md).

## License

The code, the concept notes and the LaTeX transcriptions are under the [MIT License](LICENSE). It does not cover:

- **The regulation texts**: the PDFs in `raw-files/`, the articles in `banking-regulations-graph/sources/` and the text quoted from them elsewhere. Source: EUR-Lex, https://eur-lex.europa.eu, © European Union. EUR-Lex offers its consolidated texts under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), see its [legal notice](https://eur-lex.europa.eu/content/legal-notice/legal-notice.html). Changes made here: the text is split into one file per article, page headers and amendment markers are removed, metadata is added and formulas are transcribed to LaTeX.
- **PyMuPDF**, which the scripts use to read PDFs. You install it separately, and it has [its own license](https://pymupdf.readthedocs.io/en/latest/about.html): AGPL-3.0 or a commercial one. Check its terms before you distribute the code together with it or offer it as a service.

## Disclaimer

The article texts come from the consolidated versions on EUR-Lex, which are documentation tools only. Only the texts published in the Official Journal of the European Union are legally binding. The concept notes are summaries for study and reference, not legal advice.
