r"""runs_d6.py -- queue for brief D6 (open primitive vocabulary): the no-agent arms.

Three arms x five seeds, 48 charged solver calls each (baselines/openarms.py), then for every
finished run four print-tolerance re-solves of its best design (baselines/open_post.py).

    python runs_d6.py --plan
    python runs_d6.py --jobs 5

No agent and no model call.  Finished steps are skipped, so starting it again resumes; a killed
search run replays its solved designs from the cache.  A step that ends without its result file is
retried once.  Progress: runs/d6.log, per-step logs runs/logs/<step>.log.
Report (refreshed after every step): results/D6_open.md
"""
from __future__ import annotations

import argparse
import ctypes
import os
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent
RUNS = REPO / "runs"
LOGS = RUNS / "logs"
LOG = RUNS / "d6.log"
PY = sys.executable
BRIEF = "D6"
ARMS = ["fixed3", "randgram", "predgreedy"]
REPORT = ["-m", "analysis.open_report"]


def free_gb():
    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + \
                   [(n, ctypes.c_ulonglong) for n in ("tp", "ap", "tpf", "apf", "tv", "av", "aev")]
    m = MS(); m.dwLength = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ap / 2**30


def log(msg):
    line = "%s  %s" % (time.strftime("%m-%d %H:%M:%S"), msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def plan(arms, seeds, budget, post=True, copies=4, explore=None):
    """Search runs first (seed by seed, so every arm has its early seeds before any has its late ones),
    then one print-tolerance step per run, which waits for that run's summary."""
    out = []
    for s in seeds:
        for arm in arms:
            rid = "%s_%s_s%d%s" % (BRIEF, arm, s, "" if budget == 48 else "_b%d" % budget)
            out.append(dict(name=rid, done=RUNS / rid / "summary.json", needs=None,
                            args=["-m", "baselines.openarms", "--arm", arm, "--seed", str(s), "--budget", str(budget)]
                            + (["--explore", str(explore)] if explore else [])))
    if post:
        for run in list(out):
            out.append(dict(name=run["name"] + "_robust", done=RUNS / run["name"] / "robust.json", needs=run["done"],
                            args=["-m", "baselines.open_post", "--run", run["name"], "--copies", str(copies)]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jobs", type=int, default=5, help="steps at once")
    ap.add_argument("--gb-free", type=float, default=18.0, help="start another step only with this much RAM free "
                    "(a D6 solve peaks at about 17 GB at its mesh cap of 400k unknowns, about 7 GB typically)")
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--seeds", default="0,1,2,3,4")
    ap.add_argument("--budget", type=int, default=48)
    ap.add_argument("--copies", type=int, default=4, help="print-tolerance re-solves per run")
    ap.add_argument("--explore", type=int, default=None, help="random designs before the climb (trials with a "
                    "small --budget; default: each arm's own)")
    ap.add_argument("--no-post", action="store_true", help="search runs only")
    ap.add_argument("--plan", action="store_true")
    a = ap.parse_args()

    global REPORT
    if a.budget != 48:                                   # a reduced-budget trial reports to its own file
        REPORT = REPORT + ["--suffix", "_b%d" % a.budget]
    RUNS.mkdir(exist_ok=True); LOGS.mkdir(exist_ok=True)
    todo = plan([x for x in a.arms.split(",") if x], [int(x) for x in a.seeds.split(",") if x.strip()], a.budget,
                post=not a.no_post, copies=a.copies, explore=a.explore)
    pending = [s for s in todo if not s["done"].exists()]
    cores = os.cpu_count() or 2
    threads = max(1, cores // max(1, a.jobs))
    print("%d steps planned, %d done, %d to go; %d at once, %d threads each, %.1f GB free now"
          % (len(todo), len(todo) - len(pending), len(pending), a.jobs, threads, free_gb()))
    for s in todo:
        print("   %-34s %s" % (s["name"], "done" if s["done"].exists() else "to run"))
    if a.plan:
        return

    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)       # no sleep while running
    env = dict(os.environ, ME295_THREADS=str(threads), OMP_NUM_THREADS=str(threads),
               OPENBLAS_NUM_THREADS=str(threads), MKL_NUM_THREADS=str(threads), PYTHONIOENCODING="utf-8")
    log("######## runs_d6.py start: %d steps to go, %d at once x %d threads" % (len(pending), a.jobs, threads))
    running, attempts, gave_up = [], {}, set()
    while pending or running:
        for job in list(running):
            p, s, t0, fh = job
            if p.poll() is None:
                continue
            fh.close(); running.remove(job)
            ok = s["done"].exists()
            log("%-34s END rc=%d %.1f min%s" % (s["name"], p.returncode, (time.time() - t0) / 60,
                                               "" if ok else "  (no result file)"))
            if not ok:
                if attempts[s["name"]] < 2:
                    pending.insert(0, s)                                          # one retry
                else:
                    gave_up.add(str(s["done"]))
            subprocess.run([PY] + REPORT, cwd=REPO, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # a step whose input can never arrive (its search run failed twice) is dropped, not waited for
        for s in [s for s in pending if s["needs"] is not None and str(s["needs"]) in gave_up]:
            pending.remove(s)
            log("%-34s SKIPPED: its search run did not finish" % s["name"])
        ready = [s for s in pending if s["needs"] is None or s["needs"].exists()]
        if ready and len(running) < a.jobs and (not running or free_gb() >= a.gb_free):
            s = ready[0]
            pending.remove(s)
            if s["done"].exists():                                                # finished meanwhile (another launch)
                continue
            attempts[s["name"]] = attempts.get(s["name"], 0) + 1
            fh = open(LOGS / (s["name"] + ".log"), "a", encoding="utf-8")
            fh.write("\n==== START %s attempt %d\n" % (time.strftime("%m-%d %H:%M:%S"), attempts[s["name"]])); fh.flush()
            p = subprocess.Popen([PY, "-u"] + s["args"], cwd=REPO, env=env, stdout=fh, stderr=subprocess.STDOUT)
            running.append((p, s, time.time(), fh))
            log("%-34s START (attempt %d, %d running, %.1f GB free)" % (s["name"], attempts[s["name"]],
                                                                       len(running), free_gb()))
            time.sleep(20)                                                        # let it allocate first
            continue
        if pending and not running and not ready:
            log("nothing left that can start: %s" % ", ".join(s["name"] for s in pending))
            break
        time.sleep(15)
    subprocess.run([PY] + REPORT, cwd=REPO, env=env, stdout=subprocess.DEVNULL)
    log("######## runs_d6.py finished. Report: results/D6_open.md")


if __name__ == "__main__":
    main()
