# Finishing climbs of the no-agent runs (freeform/randarm.py), one 250-call climb per run.
# Started on its own on 2026-12-07 so the finished runs do not wait for seeds 5 and 6; a run that
# is still going is picked up when its robust.json appears.  Starting it again resumes.
Set-Location (Split-Path $PSScriptRoot -Parent)
$py = "..\.venv-me295\Scripts\python.exe"
& $py -m freeform.run_finish --items "F1_rand_s0::auto,F1_rand_s1::auto,F1_rand_s2::auto,F1_rand_s3::auto,F1_rand_s4::auto,F1_rand_s5::auto,F1_rand_s6::auto" --calls 250 --jobs 5 --threads 4 --wait-hours 24
& $py -m freeform.arms
