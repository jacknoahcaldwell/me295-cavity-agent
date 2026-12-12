r"""finalists.py -- brief D6: which designs to finish, and how the finishing climbs came out.

    python -m analysis.finalists            -> results/D6_finalists.md

Part 1 ranks the best design of every 48-call run, of every arm (agent or not), by its
print-tolerance copies, not by its objective: a run's best is the best of 48 noisy solves, the
copies are fresh solves of slightly different bodies.  Part 2 lists the finishing climbs
(baselines/open_finish.py, runs D6_finish_*) with their own tolerance copies.
A design marked "dropped" was solved without one of its primitives (results/D6_dropped.json from
analysis/dropped_prims.py; rerun that first for a current mark).  Reads runs/ only.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
RUNS = REPO / "runs"
BRIEF = "D6"


def _json(p):
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return None


def copies(run_dir):
    """Objectives of the solved print-tolerance copies, and how many copies failed."""
    rb = _json(run_dir / "robust.json") or {}
    cs = ((rb.get("tolerance") or {}).get("copies")) or []
    ok = [float(c["objective"]) for c in cs if c.get("ok") and c.get("objective") is not None]
    return ok, len(cs) - len(ok)


def dropped_ids():
    rows = _json(REPO / "results" / "D6_dropped.json") or []
    return {r.get("eval_id") for r in rows
            if any(p["expected"] > 15 and p["removed"] < 0.2 * p["expected"] for p in r.get("prims", []))}


def structure(spec):
    kinds = [m["type"] for m in spec.get("metal", [])]
    return ", ".join("%d %s" % (kinds.count(k), k) for k in ("rod", "plate", "cut", "bump") if kinds.count(k)) or "no metal"


def row(s, run_dir, bad):
    ok, failed = copies(run_dir)
    return dict(run=run_dir.name, obj=s["best_dof"], nominal=s.get("best_nominal"), structure=structure(s["best"]["spec"]),
                ok=ok, failed=failed, mean=float(np.mean(ok)) if ok else None, low=min(ok) if ok else None,
                sd=float(np.std(ok, ddof=1)) if len(ok) > 1 else None, dropped=s["best"].get("eval_id") in bad, s=s)


def f(v, nd=1):
    return "-" if v is None else "%.*f" % (nd, v)


def main():
    bad = dropped_ids()
    cand, fin = [], []
    for p in sorted(RUNS.glob(BRIEF + "_*/summary.json")):
        s = _json(p)
        if not s or not s.get("best"):
            continue
        name = p.parent.name
        if name.startswith(BRIEF + "_finish_"):
            fin.append(row(s, p.parent, bad))
        elif re.fullmatch(BRIEF + r"_[a-z0-9]+_s\d+", name):          # the 48-call runs only (no _b<n> trials)
            cand.append(row(s, p.parent, bad))
    cand.sort(key=lambda r: -(r["mean"] if r["mean"] is not None else -1.0))
    L = ["# D6: finalists", "",
         "## 1. Best design of every 48-call run, ranked by its print-tolerance copies", "",
         "The objective is the jitter-mean score of the design as searched; the copies are re-solves with every "
         "dimension moved by about 0.15 mm. Ranked by the mean of the solved copies.", "",
         "| rank | run | objective | nominal | primitives | copies solved (failed) | copies mean | lowest | copies | note |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(cand, 1):
        L.append("| %d | %s | %s | %s | %s | %d (%d) | %s | %s | %s | %s |" % (
            i, r["run"], f(r["obj"]), f(r["nominal"]), r["structure"], len(r["ok"]), r["failed"], f(r["mean"]), f(r["low"]),
            ", ".join(f(v) for v in r["ok"]) or "-", "dropped primitive: solved without it" if r["dropped"] else ""))
    L += ["", "## 2. Finishing climbs", ""]
    if not fin:
        L.append("None yet (`runs_d6_finish.py`).")
    else:
        L += ["One long hill climb from a design above; same evaluator and objective. Outside the 48-call comparison.", "",
              "| run | from | start | after the climb | nominal | calls | steps kept | charged failures | copies solved (failed) "
              "| copies mean | sd | lowest | note |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in sorted(fin, key=lambda r: -(r["mean"] if r["mean"] is not None else r["obj"] - 1000.0)):
            s, pr = r["s"], r["s"].get("params") or {}
            L.append("| %s | %s | %s | %s | %s | %d | %d | %d | %d (%d) | %s | %s | %s | %s |" % (
                r["run"], pr.get("source_run", "-"), f(pr.get("start_objective")), f(r["obj"]), f(r["nominal"]),
                sum(1 for h in s["history"] if h.get("charged")), sum(1 for h in s["history"] if h.get("accepted")),
                s.get("n_failed", 0), len(r["ok"]), r["failed"], f(r["mean"]), f(r["sd"]), f(r["low"]),
                "dropped primitive: solved without it" if r["dropped"] else ""))
    (REPO / "results").mkdir(exist_ok=True)
    (REPO / "results" / "D6_finalists.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote results/D6_finalists.md: %d candidates, %d finishing climbs" % (len(cand), len(fin)))


if __name__ == "__main__":
    main()
