# Fresh tolerance copies and a finer mesh for the final candidates (freeform/recheck.py).
# Solved items are cached: run it again to pick up after an interruption.
Set-Location (Split-Path $PSScriptRoot -Parent)
$py = "..\.venv-me295\Scripts\python.exe"
& $py -m freeform.recheck --copies 20 --jobs 4 --mesh "4.0,3.5" --mesh-jobs 2 --threads 4 *>> freeform\results\recheck_console.log
