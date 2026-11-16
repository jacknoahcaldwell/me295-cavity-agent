r"""Phase 2 (2026-11-14 night): agent rounds with the lessons learned, until the deadline.

Waits for runs_tonight.py to finish, then runs agent rounds (each = agent + equal-budget
control; the control is a cached rerun when the baseline already has one, so it is cheap):
  1. prompt v2 (process lessons from r1-r3) on BO seeds 0-2       -> v1 vs v2, paired by seed
  2. scalar-only ablation (v2 prompt, no diagnostics) on seeds 0-2 -> does diagnosis matter?
  3. v2 and v1 on BO seeds 3-4 (if those baselines exist)         -> more pairs
  4. repeats of v2/full and v2/scalar across seeds                 -> run-to-run variance
until DEADLINE.  A round is retried once if it produced no summary or no agent result.
Launched detached (Start-Process) so Claude Code's memory reaper cannot stop it.
Progress: runs/phase2.log
"""
import ctypes, json, subprocess, sys, time
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent
PY = sys.executable
RUNS = REPO / "runs"
LOG = RUNS / "phase2.log"
PHASE1_LOG = RUNS / "tonight.log"
DEADLINE = datetime(2026, 11, 16, 6, 0)          # restart 11-15 ~17:45 (after the reboot), ~12 h
ROUND_MIN = 50                                    # do not start a round with less time left
MIN_FREE_GB = 3.5


def free_gb():
    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + \
                   [(n, ctypes.c_ulonglong) for n in ("tp", "ap", "tpf", "apf", "tv", "av", "aev")]
    m = MS(); m.dwLength = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ap / 2**30


def log(msg):
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(msg + "\n")


def minutes_left():
    return (DEADLINE - datetime.now()).total_seconds() / 60


def round_ok(rid):
    f = RUNS / rid / "round_summary.json"
    if not f.exists():
        return False
    s = json.loads(f.read_text())
    return s.get("result_subtype") is not None and s.get("control_best_dof") is not None


def agent_round(seed, tag, variant, prompt):
    base = "D0_bo_frustum_s%d" % seed
    rid = "%s_agent_%s" % (base, tag)
    if not (RUNS / base / "summary.json").exists():
        log("==== %s  SKIP (no baseline %s)" % (rid, base)); return
    if round_ok(rid):
        log("==== %s  SKIP (done)" % rid); return
    for attempt in (1, 2):
        if minutes_left() < ROUND_MIN:
            log("==== %s  SKIP (deadline: %.0f min left)" % (rid, minutes_left())); return
        waited = 0
        while free_gb() < MIN_FREE_GB and waited < 1800:
            time.sleep(30); waited += 30
        t = time.time()
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write("\n==== %s (%s/%s)  START %s  attempt %d, %.1f GB free, %.0f min left\n"
                     % (rid, prompt, variant, time.strftime("%m-%d %H:%M:%S"), attempt, free_gb(), minutes_left()))
            fh.flush()
            rc = subprocess.run([PY, "-u", "-m", "agent.run_round", "--baseline", base, "--extra", "12",
                                 "--tag", tag, "--variant", variant, "--prompt", prompt],
                                cwd=REPO, stdout=fh, stderr=subprocess.STDOUT).returncode
            fh.write("==== %s  END rc=%d  %.1f min\n" % (rid, rc, (time.time() - t) / 60)); fh.flush()
        if round_ok(rid):
            break
    with open(LOG, "a", encoding="utf-8") as fh:
        subprocess.run([PY, "-u", "-m", "analysis.plot_runs"], cwd=REPO, stdout=subprocess.DEVNULL,
                       stderr=fh)


def arm(seed, which):
    rid = "D0_bo_frustum_s%d_%s" % (seed, which)
    if (RUNS / rid / "arm_summary.json").exists():
        log("==== %s  SKIP (done)" % rid); return
    if minutes_left() < ROUND_MIN:
        return
    t = time.time()
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write("\n==== %s  START %s  %.1f GB free\n" % (rid, time.strftime("%m-%d %H:%M:%S"), free_gb())); fh.flush()
        rc = subprocess.run([PY, "-u", "-m", "baselines.structural_arms", "--arm", which, "--baseline",
                             "D0_bo_frustum_s%d" % seed, "--extra", "12"], cwd=REPO, stdout=fh,
                            stderr=subprocess.STDOUT).returncode
        fh.write("==== %s  END rc=%d  %.1f min\n" % (rid, rc, (time.time() - t) / 60)); fh.flush()


RUNS.mkdir(exist_ok=True)
log("\n######## runs_phase2.py launched %s; waiting for runs_tonight.py" % time.strftime("%Y-%m-%d %H:%M:%S"))
PHASE1_PID = int(sys.argv[1]) if len(sys.argv) > 1 else None


def alive(pid):
    k = ctypes.windll.kernel32
    h = k.OpenProcess(0x1000, False, pid)            # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return False
    code = ctypes.c_ulong()
    k.GetExitCodeProcess(h, ctypes.byref(code)); k.CloseHandle(h)
    return code.value == 259                          # STILL_ACTIVE


while "runs_tonight.py FINISHED" not in PHASE1_LOG.read_text(encoding="utf-8", errors="replace"):
    if PHASE1_PID and not alive(PHASE1_PID):
        log("phase-1 driver (pid %d) is gone without FINISHED; starting phase 2 anyway" % PHASE1_PID)
        break
    if minutes_left() < ROUND_MIN:
        log("phase 1 did not finish before the deadline; phase 2 not started"); sys.exit(0)
    time.sleep(60)
log("######## phase 2 starting %s, %.0f min to deadline" % (time.strftime("%H:%M:%S"), minutes_left()))

# v1 reruns first: r2 lost 11 of its 12 calls and r3 was stopped, because the agent's Bash
# tool capped ./dk optimize at 10 min (fixed in run_round 11-14 18:00). r1 was not affected.
queue = [(2, "r3", "full", "v1"), (1, "r2b", "full", "v1")]
queue += [(s, "v2a", "full", "v2") for s in (0, 1, 2)]
queue += [(s, "v2sa", "scalar", "v2") for s in (0, 1, 2)]
queue += [(s, "ARM") for s in (1, 2)]          # comparison arms, re-run with per-baseline seeds
queue += [(s, t, "full", p) for s in (3, 4) for t, p in (("v2a", "v2"), ("v1a", "v1"))]
for rep in "bcdefgh":
    queue += [(s, "v2" + rep, "full", "v2") for s in range(5)]
    queue += [(s, "v2s" + rep, "scalar", "v2") for s in range(5)]
for item in queue:
    if minutes_left() < ROUND_MIN:
        break
    if item[1] == "ARM":
        arm(item[0], "multi"); arm(item[0], "switch")
        with open(LOG, "a", encoding="utf-8") as fh:
            subprocess.run([PY, "-u", "-m", "analysis.plot_runs"], cwd=REPO, stdout=subprocess.DEVNULL, stderr=fh)
        continue
    agent_round(*item)
log("######## runs_phase2.py FINISHED %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
