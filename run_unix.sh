#!/usr/bin/env bash
# Runs the family comparison. Safe to stop and re-run: finished runs are skipped.
cd "$(dirname "$0")"
exec .venv/bin/python run_remote.py "$@"
