r"""D4c: repeat agent rounds on posts3 under D4 (run-to-run spread of the agent result).

Same prompt (v2), variant (full), effort (max), 12 extra calls and baselines as D4b's v2a rounds.
Repeat r2 on seeds 0-4, then r3 on seeds 0-4. Each repeat's control BO gets its own seed
(r2: 101, r3: 102; v2a used 100), so the control spread is measured too.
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
DEADLINE = datetime(2026, 11, 30, 9, 0)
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
log("\n######## runs_d4c.py launched %s (posts3 agent repeats), %.1f GB free" % (time.strftime("%Y-%m-%d %H:%M:%S"), free_gb()))
P = "posts3"
for tag, cseed in (("v2a_r2", 101), ("v2a_r3", 102)):
    for s in range(5):
        base = base_id(s, P)
        if not (RUNS / base / "summary.json").exists():
            continue
        run("agent %s/full on %s s%d" % (tag, P, s),
            ["agent.run_round", "--baseline", base, "--extra", "12", "--tag", tag, "--variant", "full",
             "--prompt", "v2", "--seed", str(cseed)],
            "%s_agent_%s/round_summary.json" % (base, tag), env={"ME295_EFFORT": "max"})
log("######## runs_d4c.py FINISHED %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
