r"""runs_d6_finish.py -- queue for the D6 finishing stage: long hill climbs from chosen designs, then
print-tolerance copies of each result.  Not part of the 48-call comparison of the arms.

    python runs_d6_finish.py --from D6_randgram_s4,D6_fixed3_s2,D6_agent_s1 --plan
    python runs_d6_finish.py --from D6_randgram_s4,D6_fixed3_s2,D6_agent_s1 --calls 120 --copies 10 --jobs 3

Each --from item is RUN, RUN:EVALID (a design of that run other than its best) or RUN:EVALID:I+J
(leave out primitives I and J; EVALID may be empty, as in D6_agent_s2::4).  Which designs to
start from: results/D6_finalists.md (python -m analysis.finalists).

No agent and no model call.  Finished steps are skipped, so starting it again resumes; a killed
climb replays its solved designs from the cache.  A step that ends without its result file is
retried (three attempts).  Progress: runs/d6_finish.log, per-step logs runs/logs/<step>.log.
Report (refreshed after every step): results/D6_finalists.md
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
sys.path.insert(0, str(REPO))
RUNS = REPO / "runs"
LOGS = RUNS / "logs"
LOG = RUNS / "d6_finish.log"
PY = sys.executable
REPORT = ["-m", "analysis.finalists"]
ATTEMPTS = 3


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


def parse_item(item):
    """'RUN', 'RUN:EVALID' or 'RUN:EVALID:I+J' -> (run, eval_id or None, (i, j, ...))."""
    parts = (item.strip().split(":") + ["", ""])[:3]
    if not parts[0]:
        raise SystemExit("empty --from item")
    return parts[0], parts[1] or None, tuple(int(x) for x in parts[2].split("+") if x.strip())


def plan(items, calls, copies):
    from baselines.open_finish import run_id_for
    out = []
    for item in items:
        src, eid, wo = parse_item(item)
        rid = run_id_for(src, calls, eid, wo)
        args = ["-m", "baselines.open_finish", "--from", src, "--calls", str(calls)]
        args += (["--eval-id", eid] if eid else []) + (["--without", ",".join(str(i) for i in wo)] if wo else [])
        out.append(dict(name=rid, done=RUNS / rid / "summary.json", needs=None, args=args))
    if copies > 0:
        for run in list(out):
            out.append(dict(name=run["name"] + "_robust", done=RUNS / run["name"] / "robust.json", needs=run["done"],
                            args=["-m", "baselines.open_post", "--run", run["name"], "--copies", str(copies)]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="src", required=True, help="designs to climb from, comma separated (see above)")
    ap.add_argument("--calls", type=int, default=120, help="charged solver calls per climb")
    ap.add_argument("--copies", type=int, default=10, help="print-tolerance re-solves of each result")
    ap.add_argument("--jobs", type=int, default=3, help="steps at once")
    ap.add_argument("--gb-free", type=float, default=18.0, help="start another step only with this much RAM free")
    ap.add_argument("--plan", action="store_true")
    a = ap.parse_args()

    RUNS.mkdir(exist_ok=True); LOGS.mkdir(exist_ok=True)
    todo = plan([x for x in a.src.split(",") if x.strip()], a.calls, a.copies)
    pending = [s for s in todo if not s["done"].exists()]
    threads = max(1, (os.cpu_count() or 2) // max(1, a.jobs))
    print("%d steps planned, %d done, %d to go; %d at once, %d threads each, %.1f GB free now"
          % (len(todo), len(todo) - len(pending), len(pending), a.jobs, threads, free_gb()))
    for s in todo:
        print("   %-44s %s" % (s["name"], "done" if s["done"].exists() else "to run"))
    if a.plan:
        return

    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)       # no sleep while running
    env = dict(os.environ, ME295_THREADS=str(threads), OMP_NUM_THREADS=str(threads),
               OPENBLAS_NUM_THREADS=str(threads), MKL_NUM_THREADS=str(threads), PYTHONIOENCODING="utf-8")
    log("######## runs_d6_finish.py start: %d steps to go, %d at once x %d threads" % (len(pending), a.jobs, threads))
    running, attempts, gave_up = [], {}, set()
    while pending or running:
        for job in list(running):
            p, s, t0, fh = job
            if p.poll() is None:
                continue
            fh.close(); running.remove(job)
            ok = s["done"].exists()
            log("%-44s END rc=%d %.1f min%s" % (s["name"], p.returncode, (time.time() - t0) / 60,
                                               "" if ok else "  (no result file)"))
            if not ok:
                if attempts[s["name"]] < ATTEMPTS:
                    pending.insert(0, s)                                          # again: solved designs replay from cache
                else:
                    gave_up.add(str(s["done"]))
            subprocess.run([PY] + REPORT, cwd=REPO, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for s in [s for s in pending if s["needs"] is not None and str(s["needs"]) in gave_up]:
            pending.remove(s)
            log("%-44s SKIPPED: its climb did not finish" % s["name"])
        ready = [s for s in pending if s["needs"] is None or s["needs"].exists()]
        if ready and len(running) < a.jobs and (not running or free_gb() >= a.gb_free):
            s = ready[0]
            pending.remove(s)
            if s["done"].exists():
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
        if pending and not running and not ready:
            log("nothing left that can start: %s" % ", ".join(s["name"] for s in pending))
            break
        time.sleep(15)
    log("######## runs_d6_finish.py finished. Report: results/D6_finalists.md")


if __name__ == "__main__":
    main()
