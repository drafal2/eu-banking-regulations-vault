#!/bin/sh
# Choose a Python and run it with the given arguments: the one of the repo's .venv, or
# the one on PATH when the repo has no .venv (a new clone, a worktree). For the git and
# Claude Code hooks, which cannot rely on an activated .venv.
#
# Usage, from the repo root: sh dev_tools/shell/choose_python.sh -m dev_tools.scripts.<name>

for python in .venv/Scripts/python.exe .venv/bin/python; do
    if [ -x "$python" ]; then
        exec "$python" "$@"
    fi
done
exec python "$@"
