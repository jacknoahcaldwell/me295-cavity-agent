r"""Waits for the D2 driver (runs_d2.py) to exit, then reruns D1's multi-family arm on seed 1, which
crashed twice on 11-16 (Netgen heap corruption on its 3rd proposal; evaluations are now isolated in
child processes).  Logs to runs/d1.log and refreshes results/D1_results.md."""
import os, shutil, subprocess, sys, time
from pathlib import Path

REPO = Path(__file__).resolve().parent
MAIN = REPO.parent / "me295-cavity-agent"
PY = sys.executable
LOG = REPO / "runs" / "d1.log"
RUN = REPO / "runs" / "D1_bo_frustum_s1_multi"


def d2_running():
    ps = ("Get-CimInstance Win32_Process -Filter \"name='python.exe'\" | Where-Object { $_.CommandLine -like '*runs_d2.py*' }"
          " | ForEach-Object { $_.ProcessId }")
    return bool(subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.split())


with open(LOG, "a", encoding="utf-8") as fh:
    fh.write("\n######## runs_after_d2.py launched %s; waiting for runs_d2.py to exit\n" % time.strftime("%m-%d %H:%M:%S"))
while d2_running():
    time.sleep(120)
time.sleep(60)                                     # let the last solver release its memory
subprocess.Popen([PY, str(MAIN / "tools" / "keep_awake.py"), str(os.getpid())])
if not (RUN / "arm_summary.json").exists():
    if RUN.exists():
        dest = REPO / "runs" / "_superseded" / ("%s_crashed_%s" % (RUN.name, time.strftime("%m%d")))
        dest.parent.mkdir(exist_ok=True)
        shutil.move(str(RUN), str(dest))
    with open(LOG, "a", encoding="utf-8") as fh:
        t = time.time()
        fh.write("\n==== multi on s1 (rerun, isolated evals)  START %s\n" % time.strftime("%m-%d %H:%M:%S")); fh.flush()
        rc = subprocess.run([PY, "-u", "-m", "baselines.structural_arms", "--arm", "multi",
                             "--baseline", "D1_bo_frustum_s1", "--extra", "12"],
                            cwd=REPO, stdout=fh, stderr=subprocess.STDOUT).returncode
        fh.write("==== multi on s1 (rerun)  END rc=%d  %.1f min\n" % (rc, (time.time() - t) / 60)); fh.flush()
        subprocess.run([PY, "-u", "-m", "analysis.plot_runs", "D1"], cwd=REPO, stdout=subprocess.DEVNULL, stderr=fh)
with open(LOG, "a", encoding="utf-8") as fh:
    fh.write("######## runs_after_d2.py FINISHED %s\n" % time.strftime("%m-%d %H:%M:%S"))
