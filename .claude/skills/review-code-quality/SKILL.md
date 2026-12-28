---
name: review-code-quality
description: Work through the output of this repo's check_code_quality script. Use whenever check_code_quality, the pre-commit hook or the CI code checks report errors, and whenever the user asks to review, check, fix or clean up code quality, docstrings, type annotations or Ruff errors, or asks whether a function needs a docstring or its Args, Returns or Raises section.
---

# Review code quality

`check_code_quality` finds the problems and fixes the mechanical ones. What is left needs someone to read the code and decide what to change. That is your part.

The enabled rules are in `[tool.ruff.lint]` of `pyproject.toml`. Docstrings follow the Google Python style guide. The `docstring-audit` and `docstring-generate` skills are for NumPy style, so do not use them here.

## Step 1: Run the check

Use the files the user names, else the Python files changed on the branch. `git status --short` shows the untracked ones too.

```
git diff --name-only --diff-filter=ACMR master -- "*.py"
.venv/Scripts/python -m dev_tools.scripts.check_code_quality --fix <files>
```

Without paths it takes the whole repo. Pass only the files of the task: someone else may be editing others in the same checkout. The hooks and CI check whole files, so old errors of a changed file are part of the job.

## Step 2: Decide what to change

`custom-rules` and `ruff-format` errors are gone after `--fix`. These are the `ruff-check` errors that are left, and what to think about. `.venv/Scripts/python -m ruff rule <code>` explains any other code.

| Reported | Decide |
|---|---|
| `D100` to `D107` no docstring | What does a caller need to know? One line is often enough, see step 3. If a function is used only in its own module, a leading underscore may be the right fix, and then a docstring is needed only when it is long or not obvious |
| `D205` summary runs on | Write a real one-line summary and move the rest below it. Do not just add a blank line in the middle of a sentence |
| `D301` backslash | Make the docstring raw (`r"""`), then undo doubled backslashes. Without the `r`, `\text` starts with a tab |
| `D417`, `DOC102` parameters do not match | Read which side is wrong: the docstring may be out of date, or the parameter may be unused |
| `DOC201`, `DOC402` no `Returns:` or `Yields:` | Describe the meaning, and the empty and None cases, not the type. Or shorten the docstring to one line if that says it all |
| `DOC501` exception not listed | Is it part of the interface? Then add it to `Raises:`. An error that only means the function was called wrongly does not belong there: keep it out with `# noqa: DOC501` after the closing quotes |
| `DOC202`, `DOC403`, `DOC502` section for something the code does not do | The docstring is out of date, or the code lost something. Find out which |
| `W505` line too long | Rephrase or wrap. Commands continue on the next line with `\` |
| `ANN` no annotation | Find the real type from the callers and the returned values. Not `Any` to silence it |
| `B905` `zip()` without `strict=` | `strict=True` when the lengths must be equal, `strict=False` when they differ on purpose, such as `zip(rows, rows[1:])` |
| `B007`, `F841` unused variable | Leftover, or a sign that the wrong variable is used below? |
| `B023` loop variable in a function | Is the function called after the loop moved on? Then it is a bug. Bind the value either way |
| `E741` ambiguous name | Name it after what it holds |

Fix the cause. A `# noqa` other than the one above, or a change of the rules in `pyproject.toml`, needs the user's yes.

## Step 3: Review the short docstrings

The check accepts every one-line docstring, because it cannot tell whether one line is enough. List them, and read each one in your files next to its function:

```
git grep --untracked -nE "^ +r?\"\"\".*\"\"\"$" -- vault_lib scripts dev_tools
```

One line is enough when the reader can call the function from its name, signature and that line. Extend it to the full format when any of these is true:

- a parameter needs explaining: a unit, a format, allowed values, what None or the default does;
- the return value has a special case: None, empty, a tuple, a dictionary with fixed keys;
- it raises an exception that callers are expected to handle;
- it has a side effect: it changes an argument, writes or deletes files;
- it is long, or its logic is not obvious.

The full format has every section that applies. The check reports a missing `Returns:`, `Yields:` or `Raises:` there, but not a missing `Args:`, so look for that yourself.

What the [Google guide](https://google.github.io/styleguide/pyguide.html) (3.8) asks for:

| Part | Needed | May be left out |
|---|---|---|
| Docstring | function that is public, long or not obvious; class; module | small and obvious private function; tests; `@override` method that keeps the contract of the base method |
| `Args:` | in the full format, with every parameter | one-line docstring |
| `Returns:`, `Yields:` | in the full format | returns only None; the summary starts with "Return" or "Yield" and says it all; one-line docstring |
| `Raises:` | exceptions that matter to the caller | errors from calling it wrongly; one-line docstring |
| `Attributes:` | public attributes of a class | properties, which have their own docstring, written like an attribute: "The name of the thing." |

Annotated types are not repeated in the docstring. A full docstring where one line would do is not an error: leave it unless the user wants it shorter.

## Step 4: Check that the docstrings you touched are true

No check reads the content. Compare each docstring you wrote or changed with the code: what it returns in each case, what it changes, which parameters it does not use.

## Step 5: Verify

```
.venv/Scripts/python -m dev_tools.scripts.check_code_quality <files>
```

If you changed more than docstrings, comments and annotations, also run the checks in `CLAUDE.md` and, for `vault_lib/` and `scripts/`, the commands of "Verifying a change" in `.claude/rules/vault-code.md`, and compare the output of the affected scripts with the output from before your change.

## Step 6: Report

Say what `--fix` did, what you decided and why for the errors that had more than one answer, which short docstrings you extended or left short, and what is still open. While reporting, be concise.
