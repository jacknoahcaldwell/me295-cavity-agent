r"""Phase 3 (2026-11-15 night): the D1 campaign (scale-fair score + probe placement).

Runs from the me295-dev worktree (branch "probes") so the D0 pipeline in the main checkout keeps
its own code.  Waits for phase 2's first pass to finish (the s4 v1 round), then stops phase 2's
D0 repeats (D0 rewards size; D1 is the campaign that matters), and runs, one solver at a time:

  1. Bayesian optimization, frustum, seeds 0-2 (20 calls)          -> D1 baselines
  2. agent v2/full on seeds 0-2 (12 extra calls, effort max)        -> agent vs optimizer control
  3. structural no-agent arms (multi-family BO, random switch) 0-2  -> fair competitors
  4. agent v2/scalar on seeds 0-2                                   -> do diagnostics matter?
  5. random search seeds 0-2
  6. seeds 3-4 for all of the above, then agent repeats
Each step is skipped if its summary exists (re-launching resumes), retried once if it fails,
gated on free RAM, and followed by a figure/table refresh (results/D1_results.md).
Progress: runs/d1.log
"""
import ctypes, json, os, subprocess, sys, time
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent
MAIN = REPO.parent / "me295-cavity-agent"
PY = sys.executable
RUNS = REPO / "runs"
LOG = RUNS / "d1.log"
DEADLINE = datetime(2026, 11, 16, 16, 0)
MIN_FREE_GB = 3.0
B = "D1"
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


def stop_phase2():
    for pid in ps_lines("*runs_phase2.py*"):
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], capture_output=True)
        log("     stopped phase-2 process %d (D0 repeats)" % pid)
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


def bo(s, mode="bo"):
    run("%s s%d" % (mode, s), ["baselines.run_baseline", "--arm", mode, "--brief", B, "--seeds", str(s)],
        "%s_%s_frustum_s%d/summary.json" % (B, mode, s))


def agent(s, tag, variant):
    base = "%s_bo_frustum_s%d" % (B, s)
    if not (RUNS / base / "summary.json").exists():
        return
    run("agent %s/%s on s%d" % (tag, variant, s),
        ["agent.run_round", "--baseline", base, "--extra", "12", "--tag", tag, "--variant", variant, "--prompt", "v2"],
        "%s_agent_%s/round_summary.json" % (base, tag), env={"ME295_EFFORT": "max"})


def arms(s):
    base = "%s_bo_frustum_s%d" % (B, s)
    if not (RUNS / base / "summary.json").exists():
        return
    for arm in ("multi", "switch"):
        run("%s on s%d" % (arm, s), ["baselines.structural_arms", "--arm", arm, "--baseline", base, "--extra", "12"],
            "%s_%s/arm_summary.json" % (base, arm))


RUNS.mkdir(exist_ok=True)
subprocess.Popen([PY, str(MAIN / "tools" / "keep_awake.py"), str(os.getpid())])
log("\n######## runs_d1.py launched %s; waiting for phase 2's first pass" % time.strftime("%Y-%m-%d %H:%M:%S"))
p2log = MAIN / "runs" / "phase2.log"
while True:
    txt = p2log.read_text(encoding="utf-8", errors="replace")
    if "D0_bo_frustum_s4_agent_v1a  END" in txt or "D0_bo_frustum_s4_agent_v1a  SKIP" in txt \
            or not ps_lines("*runs_phase2.py*"):
        break
    time.sleep(60)
stop_phase2()
log("######## D1 campaign starting %s, %.1f GB free" % (time.strftime("%H:%M:%S"), free_gb()))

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
for s in (3, 4):
    bo(s, "random")
log("######## runs_d1.py FINISHED %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
