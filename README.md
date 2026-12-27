# EU banking regulations vault

A knowledge vault of European Union banking regulations. The Obsidian vault is the `banking-regulations-graph/` folder.

## Setup

Once per clone and machine:

- `git config core.hooksPath .githooks`, so git runs the hooks of `.githooks/`.
- `python -m venv --upgrade-deps .venv` with Python 3.11, for a virtual environment in the repo root. `--upgrade-deps` installs the newest pip: the next step needs pip 25.1 or newer, and Python 3.11 can come with an older one.
- `.venv\Scripts\python -m pip install --group dev` (on Linux and macOS `.venv/bin/python`), for Ruff, pytest and the libraries.
