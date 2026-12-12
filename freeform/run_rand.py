r"""run_rand.py -- queue of no-agent runs of the free brief (freeform/randarm.py).  No model.

    python -m freeform.run_rand --seeds 0,1,2,3 --plan
    python -m freeform.run_rand --seeds 0,1,2,3,4,5,6 --jobs 2 --threads 4

One run per seed (120 charged calls, then six print-tolerance copies of its best design and a
gallery page).  Finished seeds are skipped, so starting it again resumes; a killed run replays its
solved designs from the cache; a run that ends without its result is started again (three
attempts).  Progress: freeform/runs/rand.log and freeform/runs/logs/<run>.log.
Report: freeform/results/arms.md (written after every run).
"""
from __future__ import annotations

import argparse
import ctypes
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
RUNS = HERE / "runs"
LOG = RUNS / "rand.log"
ATTEMPTS = 3


def log(msg):
    line = "%s  %s" % (time.strftime("%m-%d %H:%M:%S"), msg)
    print(line, flush=True)
    RUNS.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


class _Idle:
    """Has the machine had room for one more run for a minute (four looks in a row)?"""

    def __init__(self):
        self.n = 0

    def roomy(self, cpu=60.0, free_gb=20.0):
        import psutil
        ok = psutil.cpu_percent(interval=1.0) < cpu and psutil.virtual_memory().available > free_gb * 2 ** 30
        self.n = self.n + 1 if ok else 0
        if self.n >= 4:
            self.n = 0
            return True
        return False


def main():
    from freeform import randarm
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seeds", required=True, help="comma-separated")
    ap.add_argument("--budget", type=int, default=randarm.BUDGET)
    ap.add_argument("--copies", type=int, default=6)
    ap.add_argument("--jobs", type=int, default=2, help="runs at the same time")
    ap.add_argument("--max-jobs", type=int, default=0, help="go up to this many while the machine has room "
                    "(under 60 %% CPU and over 20 GB of memory free for a minute); default: --jobs")
    ap.add_argument("--threads", type=int, default=4, help="solver threads per run")
    ap.add_argument("--plan", action="store_true")
    a = ap.parse_args()
    todo = []
    for sd in [int(x) for x in a.seeds.split(",") if x.strip()]:
        rid = randarm.run_id_for(sd, a.budget)
        todo.append(dict(name=rid, done=RUNS / rid / "robust.json",
                         args=["-m", "freeform.randarm", "--seed", str(sd), "--budget", str(a.budget), "--copies", str(a.copies), "--jobs", "2"]))
        print("   %-24s %s" % (rid, "done" if todo[-1]["done"].exists() else "to run"))
    if a.plan:
        return
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)       # no sleep while running
    env = dict(os.environ, ME295_THREADS=str(a.threads), OMP_NUM_THREADS=str(a.threads), OPENBLAS_NUM_THREADS=str(a.threads),
               MKL_NUM_THREADS=str(a.threads), PYTHONIOENCODING="utf-8")
    (RUNS / "logs").mkdir(parents=True, exist_ok=True)
    pending = [s for s in todo if not s["done"].exists()]
    log("######## run_rand start: %d runs to go, %d at once x %d threads" % (len(pending), a.jobs, a.threads))
    running, attempts, idle = [], {}, _Idle()
    while pending or running:
        for job in list(running):
            p, s, t0, fh = job
            if p.poll() is None:
                continue
            fh.close(); running.remove(job)
            ok = s["done"].exists()
            log("%-24s END rc=%d %.1f min%s" % (s["name"], p.returncode, (time.time() - t0) / 60, "" if ok else "  (no result file)"))
            if not ok and attempts[s["name"]] < ATTEMPTS:
                pending.insert(0, s)                                # again: the solved designs replay from the cache
            subprocess.run([sys.executable, "-m", "freeform.arms"], cwd=REPO, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        room = idle.roomy() if len(running) >= a.jobs else False
        if pending and (len(running) < a.jobs or (len(running) < max(a.jobs, a.max_jobs) and room)):
            s = pending.pop(0)
            attempts[s["name"]] = attempts.get(s["name"], 0) + 1
            fh = open(RUNS / "logs" / (s["name"] + ".log"), "a", encoding="utf-8")
            fh.write("\n==== START %s attempt %d\n" % (time.strftime("%m-%d %H:%M:%S"), attempts[s["name"]])); fh.flush()
            running.append((subprocess.Popen([sys.executable, "-u"] + s["args"], cwd=REPO, env=env, stdout=fh,
                                             stderr=subprocess.STDOUT), s, time.time(), fh))
            log("%-24s START (attempt %d, %d running)" % (s["name"], attempts[s["name"]], len(running)))
            time.sleep(5)
            continue
        time.sleep(15)
    log("######## run_rand finished. Report: freeform/results/arms.md")


if __name__ == "__main__":
    main()
