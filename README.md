# EU banking regulations vault

A knowledge vault of European Union banking regulations. The Obsidian vault is the `banking-regulations-graph/` folder. The instructions for agents are in `CLAUDE.md`.

## Setup

Once per clone and machine:

- `git config core.hooksPath .githooks`, so git runs the hooks of `.githooks/`.
- `python -m pip install --group dev` (pip 25.1 or newer), for Ruff, pytest and the libraries.
- On Windows, Python in UTF-8 mode for your own terminal runs: `[Environment]::SetEnvironmentVariable('PYTHONUTF8','1','User')` in PowerShell, then open a new terminal. Without it, Python prints with the locale's code page (cp1250 on Polish Windows) and crashes on a character outside it when the output is piped. Claude Code, the pre-commit hook and CI set `PYTHONUTF8=1` themselves, so no code of the repo reconfigures `sys.stdout`.
