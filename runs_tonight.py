r"""Overnight pipeline, 2026-11-14: resumes everything the 11-13 run did not finish.

Launched DETACHED (Start-Process), not as a Claude Code background shell, so the low-memory
reaper that stopped the 11-13 run cannot kill it.  Robust to interruptions:
  * a step whose output summary already exists is skipped, so re-launching resumes;
  * one solver at a time (sequential), and each step waits until >= MIN_FREE_GB RAM is free;
  * a failed no-agent step is retried once; agent rounds are never retried (they cost money);
  * the figures/table are regenerated after every block, so partial results are always usable.
Progress: runs/tonight.log
"""
import subprocess, sys, time, ctypes
from pathlib import Path

REPO = Path(__file__).resolve().parent
PY = sys.executable
RUNS = REPO / "runs"
LOG = RUNS / "tonight.log"
MIN_FREE_GB = 3.5


def free_gb():
    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    m = MS(); m.dwLength = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullAvailPhys / 2**30


def log(msg):
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(msg + "\n")


def step(name, args, done_file, retry=True):
    if (RUNS / done_file).exists():
        log("==== %s  SKIP (already done: %s)" % (name, done_file))
        return 0
    waited = 0
    while free_gb() < MIN_FREE_GB and waited < 1800:
        if waited == 0:
            log("     waiting for RAM (%.1f GB free)" % free_gb())
        time.sleep(30); waited += 30
    for attempt in (1, 2) if retry else (1,):
        t = time.time()
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write("\n==== %s  START %s  (attempt %d, %.1f GB free)\n"
                     % (name, time.strftime("%m-%d %H:%M:%S"), attempt, free_gb())); fh.flush()
            rc = subprocess.run([PY, "-u", "-m"] + args, cwd=REPO, stdout=fh,
                                stderr=subprocess.STDOUT).returncode
            fh.write("==== %s  END rc=%d  %.1f min\n" % (name, rc, (time.time() - t) / 60)); fh.flush()
        if rc == 0 and (RUNS / done_file).exists():
            return 0
    return rc


def plots():
    with open(LOG, "a", encoding="utf-8") as fh:
        subprocess.run([PY, "-u", "-m", "analysis.plot_runs"], cwd=REPO, stdout=fh, stderr=subprocess.STDOUT)
    log("     plots regenerated %s" % time.strftime("%H:%M:%S"))


RUNS.mkdir(exist_ok=True)
log("\n######## runs_tonight.py started %s, pid-driven, %.1f GB free" % (time.strftime("%Y-%m-%d %H:%M:%S"), free_gb()))

# 1. the two remaining approved agent rounds (each = agent + equal-budget control)
for tag, s in (("r2", 1), ("r3", 2)):
    step("agent round %s (on BO s%d)" % (tag, s),
         ["agent.run_round", "--baseline", "D0_bo_frustum_s%d" % s, "--extra", "12", "--tag", tag],
         "D0_bo_frustum_s%d_agent_%s/round_summary.json" % (s, tag), retry=False)
plots()

# 2. the fair no-agent structural arms on the seed with the first agent round, then random floor
for arm in ("multi", "switch"):
    step("%s on BO s0" % arm, ["baselines.structural_arms", "--arm", arm, "--baseline", "D0_bo_frustum_s0",
                               "--extra", "12"], "D0_bo_frustum_s0_%s/arm_summary.json" % arm)
for s in (0, 1, 2):
    step("random s%d" % s, ["baselines.run_baseline", "--arm", "random", "--seeds", str(s)],
         "D0_random_frustum_s%d/summary.json" % s)
plots()

# 3. structural arms on the other two agent-round seeds
for s in (1, 2):
    for arm in ("multi", "switch"):
        step("%s on BO s%d" % (arm, s), ["baselines.structural_arms", "--arm", arm, "--baseline",
             "D0_bo_frustum_s%d" % s, "--extra", "12"], "D0_bo_frustum_s%d_%s/arm_summary.json" % (s, arm))
plots()

# 4. more seeds for the baseline statistics
for s in (3, 4):
    step("BO s%d" % s, ["baselines.run_baseline", "--arm", "bo", "--seeds", str(s)],
         "D0_bo_frustum_s%d/summary.json" % s)
for s in (3, 4):
    step("random s%d" % s, ["baselines.run_baseline", "--arm", "random", "--seeds", str(s)],
         "D0_random_frustum_s%d/summary.json" % s)
plots()
log("######## runs_tonight.py FINISHED %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
