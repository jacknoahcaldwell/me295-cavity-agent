r"""Phase 5: which way of breaking symmetry localizes best?  Brief D2, equal budget per run.

Runs from the me295-d3 worktree (branch "d3").  Waits until the D2 driver (me295-d2/runs_d2.py) and
the queued D1 rerun (me295-dev/runs_after_d2.py) have exited, then imports D2's evaluation cache and
its loft3 runs (so lofts are not re-solved) and runs, one solver at a time:
  1. Bayesian optimization, seeds 0-2: harmonic, posts3 (and loft3 for any seed D2 did not finish)
  2. random search, seeds 0-2: harmonic, posts3, loft3
  3. Bayesian optimization, seeds 3-4: all three families
Skips finished steps (re-launching resumes), retries once, gates on RAM, refreshes
results/D3_family_compare.md and the figures after every step.  Progress: runs/d3.log
"""
import ctypes, os, shutil, subprocess, sys, time
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent
ROOT = REPO.parent
D2 = ROOT / "me295-d2"
MAIN = ROOT / "me295-cavity-agent"
PY = sys.executable
RUNS = REPO / "runs"
LOG = RUNS / "d3.log"
DEADLINE = datetime(2026, 11, 17, 9, 0)
MIN_FREE_GB = 3.0
B = "D2"
k32 = ctypes.windll.kernel32


def free_gb():
    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + \
                   [(n, ctypes.c_ulonglong) for n in ("tp", "ap", "tpf", "apf", "tv", "av", "aev")]
    m = MS(); m.dwLength = ctypes.sizeof(MS)
    k32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ap / 2**30


def log(msg):
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(msg + "\n")


def minutes_left():
    return (DEADLINE - datetime.now()).total_seconds() / 60


def running(pattern):
    ps = ("Get-CimInstance Win32_Process -Filter \"name='python.exe'\" | Where-Object { $_.CommandLine -like '%s' }"
          " | ForEach-Object { $_.ProcessId }" % pattern)
    return bool(subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.split())


def run(name, args, done, retries=1):
    if (RUNS / done).exists():
        log("==== %s  SKIP (done)" % name); return
    for attempt in range(1 + retries):
        if minutes_left() < 40:
            log("==== %s  SKIP (deadline)" % name); return
        waited = 0
        while free_gb() < MIN_FREE_GB and waited < 1800:
            time.sleep(30); waited += 30
        t = time.time()
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write("\n==== %s  START %s  attempt %d, %.1f GB free\n" % (name, time.strftime("%m-%d %H:%M:%S"),
                                                                       attempt + 1, free_gb())); fh.flush()
            rc = subprocess.run([PY, "-u", "-m"] + args, cwd=REPO, stdout=fh, stderr=subprocess.STDOUT).returncode
            fh.write("==== %s  END rc=%d  %.1f min\n" % (name, rc, (time.time() - t) / 60)); fh.flush()
        if (RUNS / done).exists():
            break
    with open(LOG, "a", encoding="utf-8") as fh:
        subprocess.run([PY, "-u", "-m", "analysis.family_compare"], cwd=REPO, stdout=subprocess.DEVNULL, stderr=fh)


def search(fam, s, mode="bo"):
    run("%s %s s%d" % (mode, fam, s), ["baselines.run_baseline", "--arm", mode, "--brief", B, "--family", fam,
                                        "--seeds", str(s)], "%s_%s_%s_s%d/summary.json" % (B, mode, fam, s))


def import_d2():
    """D2's evaluation cache (same evaluator code) and its finished loft3 runs."""
    src = D2 / "cache" / "evals"
    dst = REPO / "cache" / "evals"
    dst.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in src.glob("*.json"):
        if not (dst / f.name).exists():
            shutil.copy2(f, dst / f.name); n += 1
    runs = 0
    for d in D2.joinpath("runs").glob("D2_*_loft3_s*"):
        if (d / "summary.json").exists() and not (RUNS / d.name / "summary.json").exists():
            shutil.copytree(d, RUNS / d.name, dirs_exist_ok=True); runs += 1
    log("     imported %d cached evaluations and %d finished loft3 runs from me295-d2" % (n, runs))


RUNS.mkdir(exist_ok=True)
log("\n######## runs_d3.py launched %s; waiting for runs_d2.py and runs_after_d2.py to exit"
    % time.strftime("%Y-%m-%d %H:%M:%S"))
while running("*runs_d2.py*") or running("*runs_after_d2.py*"):
    if minutes_left() < 60:
        log("D2 / the D1 rerun did not finish before the deadline; D3 not started"); sys.exit(0)
    time.sleep(120)
time.sleep(60)
subprocess.Popen([PY, str(MAIN / "tools" / "keep_awake.py"), str(os.getpid())])
import_d2()
log("######## D3 family comparison starting %s, %.1f GB free" % (time.strftime("%H:%M:%S"), free_gb()))

SMOKE = {
    "harmonic": {"family": "harmonic", "params": {"r0": 24, "taper": 0.05, "bulge": -0.1, "m1": [0.1, 0, 0, 0.05],
                                                  "m2": [0.08, -0.05, 0.03, 0], "m3": [0, 0.04, 0, 0]}},
    "posts3": {"family": "frustum", "params": {"r_bot": 26, "r_top": 22}, "features3d": [
        {"type": "offaxis_post", "end": "bottom", "r_frac": 0.6, "angle_deg": 20, "post_r": 3, "post_len": 30},
        {"type": "offaxis_post", "end": "bottom", "r_frac": 0.3, "angle_deg": 150, "post_r": 4, "post_len": 20},
        {"type": "offaxis_post", "end": "top", "r_frac": 0.5, "angle_deg": 260, "post_r": 3.5, "post_len": 40}]},
}
fams = ["loft3"]
sys.path.insert(0, str(REPO))
from baselines.run_baseline import evaluate_isolated
from cavity.forecast import objective
for fam, spec in SMOKE.items():
    t = time.time()
    res = evaluate_isolated(spec, B, RUNS / "smoke_evals.jsonl", "smoke_" + fam)
    obj = objective(res["score"]) if res.get("ok") else None
    log("     smoke test %s: ok=%s objective=%s (%s) %.1f min" % (fam, res.get("ok"), obj, res.get("reason"),
                                                                 (time.time() - t) / 60))
    if res.get("ok"):
        fams.insert(-1, fam)
    else:
        log("     %s SKIPPED for this campaign: its smoke-test design did not solve" % fam)

for s in (0, 1, 2):
    for fam in fams:
        search(fam, s)                 # loft3: SKIP when D2 finished it (imported)
for s in (0, 1, 2):
    for fam in fams:
        search(fam, s, "random")
for s in (3, 4):
    for fam in fams:
        search(fam, s)
import_d2()                            # nothing new expected; keeps the comparison complete
subprocess.run([PY, "-u", "-m", "analysis.family_compare"], cwd=REPO, stdout=subprocess.DEVNULL)
log("######## runs_d3.py FINISHED %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
