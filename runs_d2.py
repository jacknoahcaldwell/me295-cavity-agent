r"""Phase 4: the D2 campaign (zone-free 3D blob localization; lofted non-symmetric family).

Runs from the me295-d2 worktree (branch "d2").  Waits for the D1 campaign's core block (seeds 0-2:
baselines, agent, structural arms, scalar ablation), then stops D1's remainder (random search,
seeds 3-4, repeats) and runs D2, one solver at a time:
  1. Bayesian optimization over the loft3 family (15 numbers), seeds 0-2 (20 calls)
  2. agent v2/full on seeds 0-2 (12 extra calls, effort max)   -> agent vs optimizer control
  3. structural no-agent arms (multi-family BO incl. loft3 and pins; random switch) on 0-2
  4. agent v2/scalar on seeds 0-2
  5. random search over loft3, seeds 0-2
  6. seeds 3-4, then agent repeats
Skips finished steps (re-launching resumes), retries once, gates on RAM, refreshes
results/D2_results.md and the geometry gallery after every step.  Progress: runs/d2.log
"""
import ctypes, json, os, subprocess, sys, time
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent
MAIN = REPO.parent / "me295-cavity-agent"
DEV = REPO.parent / "me295-dev"
PY = sys.executable
RUNS = REPO / "runs"
LOG = RUNS / "d2.log"
DEADLINE = datetime(2026, 11, 16, 20, 0)
MIN_FREE_GB = 3.0
B = "D2"
FAM = "loft3"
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


def stop_d1():
    for pid in ps_lines("*runs_d1.py*"):
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], capture_output=True)
        log("     stopped the D1 driver %d (its remainder: random search, seeds 3-4, repeats)" % pid)
    for pid in ps_lines("*agent/dk.py*") + ps_lines("*agent.run_round*") + ps_lines("*baselines.*"):
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], capture_output=True)


def run(name, args, done, retries=1, env=None):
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
            rc = subprocess.run([PY, "-u", "-m"] + args, cwd=REPO, stdout=fh, stderr=subprocess.STDOUT,
                                env=dict(os.environ, **(env or {}))).returncode
            fh.write("==== %s  END rc=%d  %.1f min\n" % (name, rc, (time.time() - t) / 60)); fh.flush()
        if (RUNS / done).exists() and _complete(done):
            break
    with open(LOG, "a", encoding="utf-8") as fh:
        subprocess.run([PY, "-u", "-m", "analysis.plot_runs", B], cwd=REPO, stdout=subprocess.DEVNULL, stderr=fh)


def _complete(done):
    if not done.endswith("round_summary.json"):
        return True
    s = json.loads((RUNS / done).read_text())
    return s.get("result_subtype") is not None and s.get("control_best_dof") is not None


def base_id(s):
    return "%s_bo_%s_s%d" % (B, FAM, s)


def bo(s, mode="bo"):
    run("%s s%d" % (mode, s), ["baselines.run_baseline", "--arm", mode, "--brief", B, "--family", FAM,
                               "--seeds", str(s)], "%s_%s_%s_s%d/summary.json" % (B, mode, FAM, s))


def agent(s, tag, variant):
    base = base_id(s)
    if not (RUNS / base / "summary.json").exists():
        return
    run("agent %s/%s on s%d" % (tag, variant, s),
        ["agent.run_round", "--baseline", base, "--extra", "12", "--tag", tag, "--variant", variant, "--prompt", "v2"],
        "%s_agent_%s/round_summary.json" % (base, tag), env={"ME295_EFFORT": "max"})


def arms(s):
    base = base_id(s)
    if not (RUNS / base / "summary.json").exists():
        return
    for arm in ("multi", "switch"):
        run("%s on s%d" % (arm, s), ["baselines.structural_arms", "--arm", arm, "--baseline", base, "--extra", "12"],
            "%s_%s/arm_summary.json" % (base, arm))


RUNS.mkdir(exist_ok=True)
subprocess.Popen([PY, str(MAIN / "tools" / "keep_awake.py"), str(os.getpid())])
log("\n######## runs_d2.py launched %s; waiting for the D1 core block" % time.strftime("%Y-%m-%d %H:%M:%S"))
d1log = DEV / "runs" / "d1.log"
while True:
    txt = d1log.read_text(encoding="utf-8", errors="replace") if d1log.exists() else ""
    core_done = ("agent v2sa/scalar on s2  END" in txt or "agent v2sa/scalar on s2  SKIP" in txt
                 or "runs_d1.py FINISHED" in txt)
    if core_done or not ps_lines("*runs_d1.py*"):
        break
    if minutes_left() < 60:
        log("the D1 core did not finish before the deadline; D2 not started"); sys.exit(0)
    time.sleep(60)
stop_d1()
log("######## D2 campaign starting %s, %.1f GB free" % (time.strftime("%H:%M:%S"), free_gb()))

for s in (0, 1, 2):
    bo(s)
for s in (0, 1, 2):
    agent(s, "v2a", "full")
for s in (0, 1, 2):
    arms(s)
for s in (0, 1, 2):
    agent(s, "v2sa", "scalar")
for s in (0, 1, 2):
    bo(s, "random")
for s in (3, 4):
    bo(s)
    agent(s, "v2a", "full")
    arms(s)
    agent(s, "v2sa", "scalar")
for rep in "bcd":
    for s in range(5):
        agent(s, "v2" + rep, "full")
    for s in range(5):
        agent(s, "v2s" + rep, "scalar")
log("######## runs_d2.py FINISHED %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
