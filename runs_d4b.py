r"""D4b: agent rounds on the frustum + 3 posts family (the best family under D2 and D4).

Waits for runs_d4.py to exit, then (one solver at a time, same machinery as runs_d4.py):
  1. agent v2/full on D4_bo_posts3_s0..s2 (12 extra calls, effort max) -> agent vs optimizer control
  2. Bayesian optimization over posts3, seeds 3-4, each followed by its agent round
Progress: runs/d4.log (same log).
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
DEADLINE = datetime(2026, 11, 20, 9, 0)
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
log("\n######## runs_d4b.py launched %s; waiting for runs_d4.py to exit" % time.strftime("%Y-%m-%d %H:%M:%S"))
while ps_lines("*runs_d4.py*"):
    if minutes_left() < 120:
        log("runs_d4.py still running near the deadline; D4b not started"); sys.exit(0)
    time.sleep(120)
log("######## D4b (agent on posts3) starting %s, %.1f GB free" % (time.strftime("%Y-%m-%d %H:%M:%S"), free_gb()))
P = "posts3"


def agent_p(s):
    base = base_id(s, P)
    if not (RUNS / base / "summary.json").exists():
        return
    run("agent v2a/full on %s s%d" % (P, s),
        ["agent.run_round", "--baseline", base, "--extra", "12", "--tag", "v2a", "--variant", "full", "--prompt", "v2"],
        "%s_agent_v2a/round_summary.json" % base, env={"ME295_EFFORT": "max"})


for s in (0, 1, 2):
    agent_p(s)
for s in (3, 4):
    bo(s, fam=P)
    agent_p(s)
log("######## runs_d4b.py FINISHED %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
