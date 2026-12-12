# The no-agent arm of the free brief, then one finishing climb per run.  No model, this desktop only.
# Start it in its own PowerShell window (not the Claude app's terminal):
#     powershell -NoExit -File freeform\run_rand_all.ps1
# Both steps resume: finished runs are skipped, killed ones replay their solved designs from the cache.
Set-Location (Split-Path $PSScriptRoot -Parent)
$py = "..\.venv-me295\Scripts\python.exe"
$env:FREEFORM_RAM_GB = "10"      # the arm starts no solve with less memory free than this (other queues share the machine)
& $py -m freeform.run_rand --seeds 0,1,2,3,4,5,6 --jobs 3 --max-jobs 6 --threads 3
& $py -m freeform.run_finish --items "F1_rand_s0::auto,F1_rand_s1::auto,F1_rand_s2::auto,F1_rand_s3::auto,F1_rand_s4::auto,F1_rand_s5::auto,F1_rand_s6::auto" --calls 250 --jobs 4 --threads 4 --wait-hours 1
& $py -m freeform.arms
Write-Host "run_rand_all finished: freeform\results\arms.md"
