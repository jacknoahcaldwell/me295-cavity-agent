@echo off
rem Runs the family comparison. Safe to close and re-run: finished runs are skipped.
cd /d "%~dp0"
.venv\Scripts\python run_remote.py %*
pause
