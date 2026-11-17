# upload_when_done.ps1 -- wait for run_remote.py to end, pack the results, copy them into Google Drive.
#
#   powershell -ExecutionPolicy Bypass -File upload_when_done.ps1
#
# While waiting, every 5 minutes it copies the progress log and the current report into
#   <My Drive>\ME295_results\latest_report\      (readable from a phone)
# When no run_remote.py process is left it runs pack_results.py and copies into <My Drive>\ME295_results\ :
#   me295_results_<date>_<time>.zip     runs/ + results/ + cache/ (what the WorkSpace needs)
#   me295_code_changes_<date>.zip       the files changed on the desktop (not in the results zip)
#   STATUS.txt                          what happened, file sizes and SHA-256
# It only READS the run; it never stops or restarts anything.  Google Drive for desktop does the
# upload itself after the copy, so the PC has to stay on (sleep is set to Never on this machine).
#
# Options:  -Dest <folder>   another destination        -DryRun   no waiting, no packing: checks the
#           destination, the runner detection and one verified copy of the report files.
param(
    [string]$Dest = "",
    [int]$PollSeconds = 30,
    [switch]$DryRun,
    [switch]$NoWait      # pack and copy immediately, whatever the runner is doing (testing)
)
$ErrorActionPreference = "Stop"
$repo = $PSScriptRoot
$py = Join-Path $repo ".venv\Scripts\python.exe"
$uplog = Join-Path $repo "runs\upload.log"
$changed = @("cavity\evaluate.py", "baselines\run_baseline.py", "run_remote.py", "analysis\family_compare.py",
             "tests\test_raised_cap.py", "README_REMOTE.md", "upload_when_done.ps1")

function Say([string]$m) {
    $line = "{0}  {1}" -f (Get-Date -Format "MM-dd HH:mm:ss"), $m
    Write-Host $line
    Add-Content -Path $uplog -Value $line -Encoding utf8
}

function RunnerAlive {
    [bool](Get-CimInstance Win32_Process -Filter "Name='python.exe'" |
           Where-Object { $_.CommandLine -match 'run_remote\.py' -and $_.CommandLine -notmatch '--plan' })
}

# copy one file and prove the copy is identical (3 attempts)
function CopyVerified([string]$src, [string]$dstDir) {
    $dst = Join-Path $dstDir (Split-Path $src -Leaf)
    $h = (Get-FileHash $src -Algorithm SHA256).Hash
    for ($i = 1; $i -le 3; $i++) {
        try {
            Copy-Item -LiteralPath $src -Destination $dst -Force
            if ((Get-FileHash $dst -Algorithm SHA256).Hash -eq $h) { return $h }
            Say ("   copy of {0} did not verify (attempt {1})" -f (Split-Path $src -Leaf), $i)
        } catch { Say ("   copy of {0} failed (attempt {1}): {2}" -f (Split-Path $src -Leaf), $i, $_.Exception.Message) }
        Start-Sleep -Seconds 10
    }
    throw "could not copy $src to $dstDir"
}

function CopyReport([string]$dstDir) {
    New-Item -ItemType Directory -Force $dstDir | Out-Null
    $n = 0
    foreach ($f in @("runs\remote.log", "results\D3_family_compare.md", "results\D3_family_curves.png", "results\D3_family_gallery.png")) {
        $p = Join-Path $repo $f
        if (Test-Path $p) { try { Copy-Item -LiteralPath $p -Destination $dstDir -Force; $n++ } catch { } }
    }
    return $n
}

# ---- destination: the real "My Drive" folder (G:\ holds a shortcut to it when Drive mirrors files)
if (-not $Dest) {
    if (Test-Path "G:\My Drive.lnk") { $root = (New-Object -ComObject WScript.Shell).CreateShortcut("G:\My Drive.lnk").TargetPath }
    elseif (Test-Path "G:\My Drive") { $root = "G:\My Drive" }
    else { throw "No Google Drive 'My Drive' found under G:\ . Pass -Dest <folder>." }
    if (-not (Test-Path $root)) { throw "Google Drive folder '$root' does not exist. Pass -Dest <folder>." }
    $Dest = Join-Path $root "ME295_results"
}
New-Item -ItemType Directory -Force $Dest | Out-Null
$report = Join-Path $Dest "latest_report"
Say ("upload_when_done start; destination {0}; Google Drive app running: {1}" -f $Dest, [bool](Get-Process GoogleDriveFS -ErrorAction SilentlyContinue))

if ($DryRun) {
    Say ("DRY RUN: runner alive = {0}; report files copied = {1}" -f (RunnerAlive), (CopyReport $report))
    $h = CopyVerified (Join-Path $repo "results\D3_family_compare.md") $report
    Say ("DRY RUN: verified copy of D3_family_compare.md, sha256 {0}" -f $h.Substring(0, 16))
    Set-Content -Path (Join-Path $Dest "STATUS.txt") -Encoding utf8 -Value ("TEST {0}: the upload script can write here. The run is still going; latest_report\ is refreshed every 5 minutes." -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"))
    exit 0
}

# ---- wait for the runner (two polls in a row without it, so a quick relaunch is not mistaken for the end)
$t0 = Get-Date
if (-not (RunnerAlive)) { Say "no run_remote.py is running right now: packing what is there" }
$gone = 0; $lastCopy = [datetime]::MinValue
if ($NoWait) { $gone = 2; Say "NoWait: not waiting for the runner" }
while ($gone -lt 2) {
    if (RunnerAlive) { $gone = 0 } else { $gone++ }
    if (((Get-Date) - $lastCopy).TotalMinutes -ge 5) {
        [void](CopyReport $report)
        $tail = Get-Content (Join-Path $repo "runs\remote.log") -Tail 1
        Say ("waiting; last runner line: {0}" -f $tail)
        Set-Content -Path (Join-Path $Dest "STATUS.txt") -Encoding utf8 -Value ("RUNNING as of {0}. Last runner line: {1}`r`nlatest_report\ holds the current progress log and report." -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $tail)
        $lastCopy = Get-Date
    }
    if ($gone -lt 2) { Start-Sleep -Seconds $PollSeconds }
}

# ---- how did it end?
$log = Get-Content (Join-Path $repo "runs\remote.log")
$iStart = ($log | Select-String -Pattern "run_remote.py start" | Select-Object -Last 1).LineNumber
$after = $log | Select-Object -Skip $iStart
$finished = [bool]($after | Select-String -Pattern "run_remote.py finished" -Quiet)
$ends = @($after | Select-String -Pattern " END rc=").Count
$outcome = if ($finished) { "FINISHED normally" } else { "STOPPED WITHOUT ITS FINISH LINE (Ctrl-C, crash or deadline): the zip holds what was done; re-running run_remote.py with the same options resumes" }
Say ("runner ended: {0}; {1} runs ended in this launch" -f $outcome, $ends)

# ---- small things first, so they sync before the big zip
[void](CopyReport $report)
$stamp = Get-Date -Format "yyyyMMdd_HHmm"
$codeZip = Join-Path (Split-Path $repo -Parent) ("me295_code_changes_{0}.zip" -f $stamp)
$pycode = "import sys, zipfile; z = zipfile.ZipFile(sys.argv[1], 'w', zipfile.ZIP_DEFLATED); [z.write(f, f.replace(chr(92), '/')) for f in sys.argv[2:]]; z.close()"
Push-Location $repo
try {
    & $py -X utf8 -c $pycode $codeZip @($changed | Where-Object { Test-Path $_ })
    if ($LASTEXITCODE -ne 0) { throw "could not write the code zip" }
    $hCode = CopyVerified $codeZip $Dest
    Say ("copied {0}" -f (Split-Path $codeZip -Leaf))

    # ---- the results zip
    $before = @(Get-ChildItem (Split-Path $repo -Parent) -Filter "me295_results_*.zip" | Select-Object -ExpandProperty FullName)
    Say "packing (runs + results + cache, about 800 MB: a few minutes) ..."
    $packOut = & $py -X utf8 pack_results.py
    if ($LASTEXITCODE -ne 0) { throw "pack_results.py failed" }
    Say ("pack_results.py: {0}" -f ($packOut | Select-Object -Last 1))
} finally { Pop-Location }
$zip = Get-ChildItem (Split-Path $repo -Parent) -Filter "me295_results_*.zip" | Where-Object { $before -notcontains $_.FullName } |
       Sort-Object LastWriteTime | Select-Object -Last 1
if (-not $zip) { $zip = Get-ChildItem (Split-Path $repo -Parent) -Filter "me295_results_*.zip" | Sort-Object LastWriteTime | Select-Object -Last 1 }
$hZip = CopyVerified $zip.FullName $Dest
Say ("copied {0} ({1:N0} MB), verified" -f $zip.Name, ($zip.Length / 1MB))

$status = @(
    ("DONE {0}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss")),
    ("Runner: {0}; {1} runs ended in its last launch; watcher waited {2:N0} min." -f $outcome, $ends, ((Get-Date) - $t0).TotalMinutes),
    "",
    ("{0}   {1:N0} MB   sha256 {2}" -f $zip.Name, ($zip.Length / 1MB), $hZip),
    ("{0}   sha256 {1}" -f (Split-Path $codeZip -Leaf), $hCode),
    "",
    "The results zip unpacks over the WorkSpace repo (runs/, results/, cache/).",
    "The code zip holds the files changed on the desktop for the raised mesh cap; see the end of README_REMOTE.md.",
    "latest_report\ has the final report and figures.",
    "",
    "Last lines of the runner log:"
) + ($log | Select-Object -Last 12)
Set-Content -Path (Join-Path $Dest "STATUS.txt") -Encoding utf8 -Value $status
Say ("all copied to {0}. Google Drive uploads it in the background; when STATUS.txt reads DONE online and the zip shows its full size, it is there." -f $Dest)
