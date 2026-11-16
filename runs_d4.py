r"""D4 campaign: brief D2 with the bench-calibrated trackability (probe visibility + isolation in
linewidths, cavity/trackability.py LW).  Runs from the me295-d4 worktree (branch "d4").

Waits until the earlier queues have exited (runs_d2.py, runs_after_d2.py, runs_d3.py), so it never
competes with them for the solver, then, one solver at a time:
  0. copy every D2-brief solve from the D2/D3 caches and rescore them under D4 (no solves)
       -> results/D4_rescore.md
  1. Bayesian optimization over loft3, seeds 0-2 (20 calls; D2 solves are reused, not re-solved)
  2. agent v2/full on seeds 0-2 (12 extra calls, effort max)   -> agent vs optimizer control
  3. random search over loft3, seeds 0-2
  4. Bayesian optimization over harmonic and posts3, seeds 0-2
  5. seeds 3-4 (BO loft3 + agent)
Skips finished steps (re-launching resumes), retries once, gates on RAM, refreshes
results/D4_results.md after every step.  Progress: runs/d4.log
"""
import ctypes, json, os, shutil, subprocess, sys, time
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent
ROOT = REPO.parent
MAIN = ROOT / "me295-cavity-agent"
PY = sys.executable
RUNS = REPO / "runs"
LOG = RUNS / "d4.log"
DEADLINE = datetime(2026, 11, 19, 9, 0)
MIN_FREE_GB = 3.0
B = "D4"
FAM = "loft3"
WAIT_FOR = ("*runs_d2.py*", "*runs_after_d2.py*", "*runs_d3.py*")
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


def ps_lines(pattern):
    ps = ("Get-CimInstance Win32_Process -Filter \"name='python.exe'\" | Where-Object { $_.CommandLine -like '%s' }"
          " | ForEach-Object { $_.ProcessId }" % pattern)
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout
    return [int(x) for x in out.split()]


def _complete(done):
    if not done.endswith("round_summary.json"):
        return True
    s = json.loads((RUNS / done).read_text())
    return s.get("result_subtype") is not None and s.get("control_best_dof") is not None


def run(name, args, done, retries=1, env=None):
    if done and (RUNS / done).exists():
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
            rc = subprocess.run([PY, "-u", "-m"] + args, cwd=REPO, stdout=fh, stderr=subprocess.STDOUT,
                                env=dict(os.environ, **(env or {}))).returncode
            fh.write("==== %s  END rc=%d  %.1f min\n" % (name, rc, (time.time() - t) / 60)); fh.flush()
        if not done or ((RUNS / done).exists() and _complete(done)):
            break
    with open(LOG, "a", encoding="utf-8") as fh:
        subprocess.run([PY, "-u", "-m", "analysis.plot_runs", B], cwd=REPO, stdout=subprocess.DEVNULL, stderr=fh)


def base_id(s, fam=FAM):
    return "%s_bo_%s_s%d" % (B, fam, s)


def bo(s, mode="bo", fam=FAM):
    run("%s %s s%d" % (mode, fam, s), ["baselines.run_baseline", "--arm", mode, "--brief", B, "--family", fam,
                                       "--seeds", str(s)], "%s_%s_%s_s%d/summary.json" % (B, mode, fam, s))


def agent(s, tag="v2a", variant="full"):
    base = base_id(s)
    if not (RUNS / base / "summary.json").exists():
        return
    run("agent %s/%s on s%d" % (tag, variant, s),
        ["agent.run_round", "--baseline", base, "--extra", "12", "--tag", tag, "--variant", variant, "--prompt", "v2"],
        "%s_agent_%s/round_summary.json" % (base, tag), env={"ME295_EFFORT": "max"})


def import_cache():
    dst = REPO / "cache" / "evals"; dst.mkdir(parents=True, exist_ok=True)
    n = 0
    for src in (ROOT / "me295-d2" / "cache" / "evals", ROOT / "me295-d3" / "cache" / "evals"):
        if src.exists():
            for f in src.iterdir():
                if f.is_file() and not (dst / f.name).exists():
                    shutil.copy2(f, dst / f.name); n += 1
    log("     imported %d cache files from the D2/D3 worktrees" % n)


RUNS.mkdir(exist_ok=True)
subprocess.Popen([PY, str(MAIN / "tools" / "keep_awake.py"), str(os.getpid())])
log("\n######## runs_d4.py launched %s; waiting for runs_d2 / runs_after_d2 / runs_d3 to exit"
    % time.strftime("%Y-%m-%d %H:%M:%S"))
while any(ps_lines(p) for p in WAIT_FOR):
    if minutes_left() < 120:
        log("earlier queues still running near the deadline; D4 not started"); sys.exit(0)
    time.sleep(120)
log("######## D4 campaign starting %s, %.1f GB free" % (time.strftime("%Y-%m-%d %H:%M:%S"), free_gb()))
import_cache()
run("rescore D2 designs under D4", ["analysis.rescore_d4"], None, retries=0)

for s in (0, 1, 2):
    bo(s)
for s in (0, 1, 2):
    agent(s)
for s in (0, 1, 2):
    bo(s, "random")
for fam in ("harmonic", "posts3"):
    for s in (0, 1, 2):
        bo(s, fam=fam)
for s in (3, 4):
    bo(s)
    agent(s)
log("######## runs_d4.py FINISHED %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
