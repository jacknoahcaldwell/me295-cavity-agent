r"""run_local.py -- the local-search control: trust-region BO started at an agent round's incumbent.

Same starting point, same history (warm GP), same 12 solver calls and seed as the agent round and its
global "optimizer alone" control; the only difference from that control is locality. Candidates are drawn
from a box around the best design so far (side 0.2 of each parameter's range at first; doubled after 2
improvements in a row, halved after 3 misses, between 0.05 and 0.8; TuRBO-style). This answers: is the
agent's edge over the optimizer just that it searches near the incumbent?

    python -m baselines.run_local                                 # every D4 baseline that has an agent round
    python -m baselines.run_local --baselines D4_bo_posts3_s0,D4_bo_loft3_s1 --jobs 4
    python -m baselines.run_local --plan

Writes runs/<baseline>_local/summary.json (+ evals.jsonl) and results/D4_local_vs_agent.md.
Finished runs are skipped, so rerunning resumes.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RUNS = REPO / "runs"


def baselines_with_rounds(brief="D4"):
    out = set()
    for p in RUNS.glob(brief + "_bo_*_s*_agent_*/round_summary.json"):
        m = re.match(r"(%s_bo_[a-z0-9]+_s\d+)_agent_" % brief, p.parent.name)
        if m and (RUNS / m.group(1) / "summary.json").exists():
            out.add(m.group(1))
    return sorted(out)


def run_one(base, extra, seed):
    """In this process: one local-search run from a baseline's incumbent."""
    from baselines.run_baseline import optimize
    b = json.loads((RUNS / base / "summary.json").read_text())
    warm = list(zip(b["x_unit"], [h["dof"] or 0.0 for h in b["history"]]))
    rid = base + "_local"
    s = optimize(b["template"], b["bounds"], b["brief"], extra, seed, mode="bo", run_id=rid,
                 out_dir=RUNS / rid, warm=warm, trust=True)
    s["baseline"] = base
    s["baseline_best_dof"] = b["best_dof"]
    (RUNS / rid / "summary.json").write_text(json.dumps(s, indent=1))
    return s


def report(brief="D4"):
    rows = []
    for base in baselines_with_rounds(brief):
        p = RUNS / (base + "_local") / "summary.json"
        loc = json.loads(p.read_text()) if p.exists() else None
        start = json.loads((RUNS / base / "summary.json").read_text())["best_dof"]
        rounds = []
        for q in sorted(RUNS.glob(base + "_agent_*/round_summary.json")):
            r = json.loads(q.read_text())
            if r.get("result_subtype") is None or r.get("control_best_dof") is None:
                continue
            rounds.append((r["run_id"].split("_agent_")[-1], (r.get("agent_best") or {}).get("dof"), r["control_best_dof"]))
        rows.append((base, start, loc["best_dof"] if loc else None, rounds))
    f = lambda v: "-" if v is None else "%.2f" % v
    md = ["# %s: local search vs agent vs global optimizer (12 extra solver calls each)" % brief, "",
          "Each number is the best of that arm's own 12 new designs. `start` = the baseline's best (all arms start there).",
          "Local = trust-region BO around the incumbent (baselines/run_local.py); global = BO over the whole family (the agent round's control).", "",
          "| start run | start | local | agent (per round) | global optimizer (per round) |", "|---|---|---|---|---|"]
    for base, start, loc, rounds in rows:
        md.append("| %s | %s | %s | %s | %s |" % (base, f(start), f(loc), " / ".join(f(a) for _, a, _ in rounds) or "-",
                                                  " / ".join(f(c) for _, _, c in rounds) or "-"))
    done = [(s, l, r) for _, s, l, r in rows if l is not None and r]
    if done:
        agent_mean = lambda r: sum(a or 0 for _, a, _ in r) / len(r)
        md += ["", "Starts with a local run: %d. Local beats its start: %d. Local beats the mean agent result: %d. "
               "Local beats the mean global result: %d." % (
                   len(done), sum(l > s for s, l, _ in done), sum(l > agent_mean(r) for _, l, r in done),
                   sum(l > sum(c for _, _, c in r) / len(r) for _, l, r in done))]
    out = REPO / "results" / ("%s_local_vs_agent.md" % brief)
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    print("->", out)


def pack():
    """me295_local_results_<date>.zip next to SweepProject: local runs, logs, report, and every cache file
    written since the first local run started (so the WorkSpace never re-solves them)."""
    import zipfile
    dirs = sorted(RUNS.glob("*_local"))
    if not dirs:
        print("no local runs yet"); return
    t0 = min(d.stat().st_ctime for d in dirs) - 60
    out = REPO.parent.parent / ("me295_local_results_%s.zip" % time.strftime("%Y%m%d_%H%M"))
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        files = [f for d in dirs for f in d.rglob("*") if f.is_file()]
        files += [RUNS / "local.log", REPO / "results" / "D4_local_vs_agent.md"] + sorted((RUNS / "logs").glob("*_local.log"))
        files += [f for f in (REPO / "cache" / "evals").iterdir() if f.is_file() and f.stat().st_mtime >= t0]
        for f in files:
            if f.exists():
                z.write(f, "me295-d4/" + f.relative_to(REPO).as_posix()); n += 1
    print("%d files -> %s (%.0f MB)" % (n, out, out.stat().st_size / 2**20))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--baselines", help="comma list (default: every D4 baseline with an agent round)")
    ap.add_argument("--extra", type=int, default=12)
    ap.add_argument("--seed", type=int, default=100, help="same seed as the agent round's control")
    ap.add_argument("--jobs", type=int, default=1, help="runs at once (each solve needs ~3 GB, up to ~17 GB near the mesh cap)")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--report", action="store_true", help="only rewrite the report")
    ap.add_argument("--pack", action="store_true", help="zip the local runs + their new cache files to bring back")
    ap.add_argument("--one", help=argparse.SUPPRESS)                 # worker mode
    a = ap.parse_args()
    if a.pack:
        pack(); return
    if a.one:
        run_one(a.one, a.extra, a.seed); return
    if a.report:
        report(); return
    todo = a.baselines.split(",") if a.baselines else baselines_with_rounds()
    todo = [b for b in todo if not (RUNS / (b + "_local") / "summary.json").exists()]
    print("local-search runs to do (%d): %s" % (len(todo), ", ".join(todo) or "none"))
    if a.plan or not todo:
        report(); return
    (RUNS / "logs").mkdir(parents=True, exist_ok=True)
    master = RUNS / "local.log"

    threads = max(1, (os.cpu_count() or 2) // max(1, a.jobs))
    print("%d run(s) at once, %d solver threads each" % (a.jobs, threads))

    def job(base):
        t = time.time()
        with open(master, "a", encoding="utf-8") as fh:
            fh.write("==== local %s  START %s\n" % (base, time.strftime("%m-%d %H:%M:%S")))
        with open(RUNS / "logs" / (base + "_local.log"), "a", encoding="utf-8") as fh:
            rc = subprocess.run([sys.executable, "-u", "-m", "baselines.run_local", "--one", base,
                                 "--extra", str(a.extra), "--seed", str(a.seed)], cwd=REPO, stdout=fh,
                                stderr=subprocess.STDOUT, env=dict(os.environ, ME295_THREADS=str(threads), OMP_NUM_THREADS=str(threads),
                                         OPENBLAS_NUM_THREADS=str(threads), MKL_NUM_THREADS=str(threads))).returncode
        with open(master, "a", encoding="utf-8") as fh:
            fh.write("==== local %s  END rc=%d  %.1f min\n" % (base, rc, (time.time() - t) / 60))
        print("%s done rc=%d (%.0f min)" % (base, rc, (time.time() - t) / 60), flush=True)

    with ThreadPoolExecutor(max_workers=max(1, a.jobs)) as ex:
        list(ex.map(job, todo))
    report()


if __name__ == "__main__":
    main()
