#!/usr/bin/env bash
# One-time setup on macOS / Linux: makes .venv, installs packages, runs the quick tests.
set -e
cd "$(dirname "$0")"
PY=$(command -v python3.14 || command -v python3)
"$PY" -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt || .venv/bin/python -m pip install -r requirements-loose.txt
.venv/bin/python -m pytest -q tests/test_d3.py tests/test_d2.py
echo "Setup done. Next: ./run_unix.sh   (or: .venv/bin/python run_remote.py --plan)"
