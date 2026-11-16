@echo off
rem One-time setup on Windows: makes .venv, installs packages, runs the quick tests.
cd /d "%~dp0"
where py >nul 2>nul && (py -3.14 -m venv .venv || py -3 -m venv .venv) || python -m venv .venv
if not exist .venv\Scripts\python.exe (echo Could not make a virtual environment: install Python 3.14 from python.org first & pause & exit /b 1)
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -r requirements.txt || .venv\Scripts\python -m pip install -r requirements-loose.txt
.venv\Scripts\python -m pytest -q tests\test_d3.py tests\test_d2.py
echo.
echo Setup done. Next: run_windows.bat   (or: .venv\Scripts\python run_remote.py --plan)
pause
