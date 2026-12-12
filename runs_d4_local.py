r"""runs_d4_local.py -- queue of the local no-agent controls for the D4 agent rounds.

For every D4 baseline (loft3 and posts3, seeds 0-4) run, from the same best design and with the
same 12 extra solver calls the agent got (see baselines/local_search.py):

    box20   all numbers free, box of 0.2 x range around the best design, Bayesian optimization
    hill05  (1+1) hill climb, first step 0.05
    box40   as box20 with 0.4 x range
    sub40   a random half of the numbers free, 0.4 x range, the rest frozen

    python runs_d4_local.py --plan
    python runs_d4_local.py --jobs 4

No agent and no model call: safe to run next to an agent queue.  Finished runs are skipped, so
re-running resumes.  Progress: runs/d4_local.log, per-run logs runs/logs/<run>.log.
Report (refreshed after every run): results/D4_local_control.md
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
LOG = RUNS / "d4_local.log"
PY = sys.executable
B = "D4"
METHODS = {"box20": ("box", ["--width", "0.2"]), "hill05": ("hill", ["--sigma", "0.05"]),
           "box40": ("box", ["--width", "0.4"]), "sub40": ("sub", ["--width", "0.4"]),
           # structural rules: abandon the baseline's family, fresh optimizer on another one
           "swposts3": ("switch", ["--family", "posts3"]), "swharmonic": ("switch", ["--family", "harmonic"]),
           # D1: the single-feature families of the agent's menu
           "swcoax_post_bottom": ("switch", ["--family", "coax_post_bottom"]),
           "swcoax_post_top": ("switch", ["--family", "coax_post_top"]),
           "swoffaxis_pin_bottom": ("switch", ["--family", "offaxis_pin_bottom"]),
           "swoffaxis_pin_top": ("switch", ["--family", "offaxis_pin_top"])}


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


def plan(methods, families, base_seeds, ctl_seeds, extra, brief=B, runs_from=None):
    src = Path(runs_from) if runs_from else RUNS
    out = []
    for c in ctl_seeds:
        for tag in methods:
            method, margs = METHODS[tag]
            for fam in families:
                if method == "switch" and margs[1] == fam:
                    continue                                       # switching to the same family is not a switch
                for s in base_seeds:
                    base = "%s_bo_%s_s%d" % (brief, fam, s)
                    if not (src / base / "summary.json").exists():
                        continue
                    rid = "%s_local_%s_c%d" % (base, tag, c)
                    out.append(dict(name=rid, done=RUNS / rid / "local_summary.json",
                                    args=["-m", "baselines.local_search", "--baseline", base, "--method", method]
                                         + margs + ["--extra", str(extra), "--seed", str(c)]
                                         + (["--runs-from", str(src)] if runs_from else [])))
    return out


def ints(txt):
    return [int(x) for x in txt.split(",") if x.strip()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jobs", type=int, default=4, help="runs at once")
    ap.add_argument("--gb-free", type=float, default=8.0, help="start another run only with this much RAM free "
                    "(a 3D solve peaks at about 7 GB at the default mesh cap)")
    ap.add_argument("--methods", default="box20,hill05,box40,sub40")
    ap.add_argument("--families", default="posts3,loft3")
    ap.add_argument("--base-seeds", default="0,1,2,3,4")
    ap.add_argument("--control-seeds", default="100", help="e.g. 100,101,102 for repeats")
    ap.add_argument("--extra", type=int, default=12)
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--brief", default=B, help="D4 (default) or e.g. D1")
    ap.add_argument("--runs-from", default=None, help="runs/ folder with the baselines and agent rounds of "
                    "another worktree (D1: ..\\me295-dev\\runs); results still go to this repo's runs/")
    a = ap.parse_args()

    global LOG
    if a.brief != B:
        LOG = RUNS / ("%s_local.log" % a.brief.lower())
    report = ["-m", "analysis.local_control", "--brief", a.brief] + (["--rounds-from", a.runs_from] if a.runs_from else [])
    RUNS.mkdir(exist_ok=True); LOGS.mkdir(exist_ok=True)
    todo = plan([m for m in a.methods.split(",") if m], [f for f in a.families.split(",") if f],
                ints(a.base_seeds), ints(a.control_seeds), a.extra, a.brief, a.runs_from)
    pending = [s for s in todo if not s["done"].exists()]
    cores = os.cpu_count() or 2
    threads = max(1, cores // max(1, a.jobs))
    print("%d runs planned, %d done, %d to go; %d at once, %d threads each, %.1f GB free now"
          % (len(todo), len(todo) - len(pending), len(pending), a.jobs, threads, free_gb()))
    for s in todo:
        print("   %-44s %s" % (s["name"], "done" if s["done"].exists() else "to run"))
    if a.plan:
        return

    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)       # no sleep while running
    env = dict(os.environ, ME295_THREADS=str(threads), OMP_NUM_THREADS=str(threads),
               OPENBLAS_NUM_THREADS=str(threads), MKL_NUM_THREADS=str(threads), PYTHONIOENCODING="utf-8")
    log("######## runs_d4_local.py start: %d runs to go, %d at once x %d threads" % (len(pending), a.jobs, threads))
    running, attempts = [], {}
    while pending or running:
        for job in list(running):
            p, s, t0, fh = job
            if p.poll() is None:
                continue
            fh.close(); running.remove(job)
            ok = s["done"].exists()
            log("%-44s END rc=%d %.1f min%s" % (s["name"], p.returncode, (time.time() - t0) / 60,
                                               "" if ok else "  (no summary)"))
            if not ok and attempts[s["name"]] < 2:
                pending.insert(0, s)                                              # one retry
            subprocess.run([PY] + report, cwd=REPO, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if pending and len(running) < a.jobs and (not running or free_gb() >= a.gb_free):
            s = pending.pop(0)
            if s["done"].exists():                                                # finished meanwhile (another launch)
                continue
            attempts[s["name"]] = attempts.get(s["name"], 0) + 1
            fh = open(LOGS / (s["name"] + ".log"), "a", encoding="utf-8")
            fh.write("\n==== START %s attempt %d\n" % (time.strftime("%m-%d %H:%M:%S"), attempts[s["name"]])); fh.flush()
            p = subprocess.Popen([PY, "-u"] + s["args"], cwd=REPO, env=env, stdout=fh, stderr=subprocess.STDOUT)
            running.append((p, s, time.time(), fh))
            log("%-44s START (attempt %d, %d running, %.1f GB free)" % (s["name"], attempts[s["name"]],
                                                                       len(running), free_gb()))
            time.sleep(20)                                                        # let it allocate first
            continue
        time.sleep(15)
    subprocess.run([PY] + report, cwd=REPO, env=env, stdout=subprocess.DEVNULL)
    log("######## runs_d4_local.py finished. Report: results/%s_local_control.md" % a.brief)


if __name__ == "__main__":
    main()
