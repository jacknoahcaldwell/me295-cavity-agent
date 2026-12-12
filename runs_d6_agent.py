r"""runs_d6_agent.py -- queue for the AGENT arm of brief D6 (open primitive vocabulary).

One agent round per seed (agent/run_d6.py: 48 charged solver calls from nothing, the agent proposes
designs in the open vocabulary, the harness hill-climbs their numbers), then the same
print-tolerance pass as the no-agent arms (baselines/open_post.py) and the report.

    $env:ME295_AGENT_WS = 'C:\me295_agent_ws'        (a folder outside every project tree)
    python runs_d6_agent.py --plan
    python runs_d6_agent.py --seeds 0,1,2,3,4
    python runs_d6_agent.py --seeds 0 --budget 8      (a short live round: runs/D6_agent_s0_b8)
    python runs_d6_agent.py --variant nopred          (ablation: diagnostics, no predictor)
    python runs_d6_agent.py --variant score           (ablation: scores only)

Rounds run ONE AT A TIME (the runner sweeps leftover agent/dk6.py solver processes).  The no-agent
queue (runs_d6.py) may run beside it: give this one fewer threads then (--threads).  Needs the
`claude` command logged in (run `claude` once and sign in).  Finished rounds are skipped; a round
that ends without a result is retried once, and its folder is kept under runs/_superseded/.
Progress: runs/d6_agent.log; a round's own log is runs/logs/<round>.log and its solver calls are in
runs/<round>/dk.log.  Report: results/D6_open.md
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
LOG = RUNS / "d6_agent.log"
PY = sys.executable


def log(msg):
    line = "%s  %s" % (time.strftime("%m-%d %H:%M:%S"), msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def step(name, args, env):
    LOGS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    log("%-28s START" % name)
    with open(LOGS / (name + ".log"), "a", encoding="utf-8") as fh:
        fh.write("\n==== START %s\n" % time.strftime("%m-%d %H:%M:%S")); fh.flush()
        rc = subprocess.run([PY, "-u"] + args, cwd=REPO, env=env, stdout=fh, stderr=subprocess.STDOUT).returncode
    log("%-28s END rc=%d %.1f min" % (name, rc, (time.time() - t0) / 60))
    return rc


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seeds", default="0,1,2,3,4")
    ap.add_argument("--variant", choices=["full", "score", "nopred"], default="full")
    ap.add_argument("--budget", type=int, default=48)
    ap.add_argument("--threads", type=int, default=0, help="solver threads (default: all cores)")
    ap.add_argument("--effort", default="max", help="model reasoning effort (the earlier campaigns used max)")
    ap.add_argument("--copies", type=int, default=4, help="print-tolerance re-solves per round")
    ap.add_argument("--link", default=None, help="solve on another machine through this link target (a shared folder "
                    "or rclone:<remote>:<path>); that machine runs `python -m agent.link_worker --link TARGET` and also "
                    "does the robustness pass and the report")
    ap.add_argument("--plan", action="store_true")
    a = ap.parse_args()

    arm = {"full": "agent", "score": "agentscore", "nopred": "agentnopred"}[a.variant]
    sfx = "" if a.budget == 48 else "_b%d" % a.budget
    seeds = [int(x) for x in a.seeds.split(",") if x.strip()]
    rids = ["D6_%s_s%d%s" % (arm, s, sfx) for s in seeds]

    def finished(rid):
        if not a.link:
            return (RUNS / rid / "summary.json").exists()
        p = RUNS / rid / "round_summary.json"                 # this machine's copy of the solver machine's answer
        return p.exists() and '"best_dof"' in p.read_text(encoding="utf-8")
    for s, rid in zip(seeds, rids):
        print("   %-24s round %-8s robustness %s" % (rid, "done" if finished(rid) else "to run", "on the solver machine"
                                                     if a.link else "done" if (RUNS / rid / "robust.json").exists() else "to run"))
    ws = os.environ.get("ME295_AGENT_WS")
    print("agent workspace root (ME295_AGENT_WS): %s" % (ws or "NOT SET"))
    if a.plan:
        return
    if not ws:
        sys.exit("Set ME295_AGENT_WS to a folder outside every project tree first, e.g.\n"
                 "    $env:ME295_AGENT_WS = 'C:\\me295_agent_ws'")

    RUNS.mkdir(exist_ok=True)
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)       # no sleep while running
    threads = a.threads or (os.cpu_count() or 2)
    env = dict(os.environ, ME295_THREADS=str(threads), OMP_NUM_THREADS=str(threads), OPENBLAS_NUM_THREADS=str(threads),
               MKL_NUM_THREADS=str(threads), PYTHONIOENCODING="utf-8", ME295_EFFORT=a.effort)
    report = ["-m", "analysis.open_report"] + (["--suffix", sfx] if sfx else [])
    log("######## runs_d6_agent.py start: %d rounds (%s), %d solver threads, effort %s" % (len(seeds), arm, threads, a.effort))
    link = None
    if a.link:
        sys.path.insert(0, str(REPO / "agent"))
        import link as lk                                     # stdlib-only module
        link = lk.Link(a.link)
        # an agent command that meets an outage waits this long before it reports an error (the
        # agent's shell allows 3 h per command)
        env.setdefault("ME295_LINK_STALE_S", str(150 * 60))
    for s, rid in zip(seeds, rids):
        for attempt in (1, 2):
            if finished(rid):
                break
            if link is not None:
                lk.wait_for_worker(link, say=log)             # an outage pauses the campaign, it does not use up attempts
            step("%s_try%d" % (rid, attempt), ["-m", "agent.run_d6", "--seed", str(s), "--variant", a.variant,
                                              "--budget", str(a.budget)] + (["--link", a.link] if a.link else []), env)
        if not finished(rid):
            log("%-28s NO RESULT after 2 attempts (see runs/logs and runs/_superseded)" % rid)
            continue
        if a.link:
            continue                                          # robustness pass and report: done by the solver machine
        if not (RUNS / rid / "robust.json").exists():
            step(rid + "_robust", ["-m", "baselines.open_post", "--run", rid, "--copies", str(a.copies)], env)
        subprocess.run([PY] + report, cwd=REPO, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    log("######## runs_d6_agent.py finished. Report: results/D6_open%s.md" % sfx)


if __name__ == "__main__":
    main()
