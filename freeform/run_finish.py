r"""run_finish.py -- queue of finishing climbs for free designs (freeform/finish.py).  No model.

    python -m freeform.run_finish --items "F1_free_s0::metal,F1_free_s0::all" --calls 250 --plan
    python -m freeform.run_finish --items "F1_free_s0::metal,F1_free_s0::all,F1_free_s0:8bf6309d:metal" --calls 250

Each item is ROUND:EVALID:FREE.  EVALID may be empty (the round's best; a prefix is enough); FREE is
`all`, `auto` (the metal if the design has any, else all) or selectors joined by `+` (what the climb
moves).  An item may name a round that is still running: it is planned when that round has
finished (its tolerance copies included), and skipped if that takes longer than --wait-hours.  Every item is one climb followed by its
print-tolerance copies and a gallery page.  Finished items are skipped, so starting it again
resumes; a killed climb replays its solved designs from the cache; an item that ends without its
result is started again (three attempts).  Progress: freeform/runs/finish.log and
freeform/runs/logs/<run>.log.  Report: freeform/results/finalists.md.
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
LOG = RUNS / "finish.log"
ATTEMPTS = 3


def log(msg):
    line = "%s  %s" % (time.strftime("%m-%d %H:%M:%S"), msg)
    print(line, flush=True)
    RUNS.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def plan(items, calls):
    """One step per item.  An item whose round has not finished yet (no robust.json in its folder)
    comes back with name None: it is planned again later."""
    from freeform import finish
    out = []
    for item in items:
        p = (item.strip().split(":") + ["", ""])[:3]
        if not p[0]:
            raise SystemExit("empty item")
        if not (RUNS / p[0] / "robust.json").exists():
            out.append(dict(item=item, name=None, round=p[0]))
            continue
        free = None if p[2] in ("", "all") else [x for x in p[2].split("+") if x.strip()]
        row = finish.source(p[0], p[1] or None)
        if free == ["auto"]:
            free = finish.auto_free(row)
        ftxt = "all" if not free else "+".join(free)
        rid = finish.run_id_for(p[0], row, free, calls)
        out.append(dict(item=item, name=rid, done=RUNS / rid / "robust.json", start=row["dof"],
                        args=["-m", "freeform.finish", "--from", p[0], "--eval-id", row["eval_id"], "--free", ftxt, "--calls", str(calls)]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--items", required=True)
    ap.add_argument("--calls", type=int, default=250)
    ap.add_argument("--copies", type=int, default=10)
    ap.add_argument("--jobs", type=int, default=3, help="climbs at the same time")
    ap.add_argument("--threads", type=int, default=0, help="solver threads per climb (default: half the cores / climbs at once)")
    ap.add_argument("--wait-hours", type=float, default=10.0, help="how long to wait for a round that has not finished yet")
    ap.add_argument("--plan", action="store_true")
    a = ap.parse_args()
    items = [x for x in a.items.split(",") if x.strip()]
    todo = plan(items, a.calls)
    for s in todo:
        if s["name"] is None:
            print("   %-58s waits for round %s to finish (up to %g h)" % (s["item"], s["round"], a.wait_hours))
        else:
            print("   %-58s start %.1f   %s" % (s["name"], s["start"], "done" if s["done"].exists() else "to run"))
    if a.plan:
        return
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)       # no sleep while running
    threads = a.threads or max(2, (os.cpu_count() or 8) // max(1, 2 * min(a.jobs, len(todo))))
    env = dict(os.environ, ME295_THREADS=str(threads), OMP_NUM_THREADS=str(threads), OPENBLAS_NUM_THREADS=str(threads),
               MKL_NUM_THREADS=str(threads), PYTHONIOENCODING="utf-8")
    (RUNS / "logs").mkdir(parents=True, exist_ok=True)
    extra = ["--copies", str(a.copies), "--jobs", "2"]
    pending = [s for s in todo if s["name"] and not s["done"].exists()]
    waiting = [s["item"] for s in todo if s["name"] is None]
    t_start = time.time()
    log("######## run_finish start: %d climbs to go, %d waiting for their round, %d at once x %d threads"
        % (len(pending), len(waiting), a.jobs, threads))
    running, attempts = [], {}
    while pending or running or waiting:
        for job in list(running):
            p, s, t0, fh = job
            if p.poll() is None:
                continue
            fh.close(); running.remove(job)
            ok = s["done"].exists()
            log("%-58s END rc=%d %.1f min%s" % (s["name"], p.returncode, (time.time() - t0) / 60, "" if ok else "  (no result file)"))
            if not ok and attempts[s["name"]] < ATTEMPTS:
                pending.insert(0, s)                                # again: the solved designs replay from the cache
            subprocess.run([sys.executable, "-m", "freeform.finalists"], cwd=REPO, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for item in list(waiting):                                  # has its round finished meanwhile?
            s = plan([item], a.calls)[0]
            if s["name"] is not None:
                waiting.remove(item)
                if s["done"].exists():
                    log("%-58s is done already" % s["name"])
                else:
                    pending.append(s)
                    log("%-58s round finished: planned, start %.1f" % (s["name"], s["start"]))
            elif time.time() - t_start > a.wait_hours * 3600 and not running and not pending:
                waiting.remove(item)
                log("%-58s SKIPPED: round %s did not finish within %g h" % (item, s["round"], a.wait_hours))
        if pending and len(running) < a.jobs:
            s = pending.pop(0)
            attempts[s["name"]] = attempts.get(s["name"], 0) + 1
            fh = open(RUNS / "logs" / (s["name"] + ".log"), "a", encoding="utf-8")
            fh.write("\n==== START %s attempt %d\n" % (time.strftime("%m-%d %H:%M:%S"), attempts[s["name"]])); fh.flush()
            running.append((subprocess.Popen([sys.executable, "-u"] + s["args"] + extra, cwd=REPO, env=env, stdout=fh,
                                             stderr=subprocess.STDOUT), s, time.time(), fh))
            log("%-58s START (attempt %d, %d running)" % (s["name"], attempts[s["name"]], len(running)))
            time.sleep(5)
            continue
        time.sleep(15)
    log("######## run_finish finished. Report: freeform/results/finalists.md")


if __name__ == "__main__":
    main()
