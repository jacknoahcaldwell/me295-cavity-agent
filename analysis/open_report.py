r"""open_report.py -- brief D6 (open primitive vocabulary): the arms side by side.

    python -m analysis.open_report            -> results/D6_open.md, results/D6_open.png

Reads runs/D6_<arm>_s<seed>/summary.json (finished runs) and robust.json (print-tolerance copies).
The objective of D6 is the score under frequency jitter; the nominal score is shown beside it.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[1]
RUNS = REPO / "runs"
OUT = REPO / "results"
BRIEF = "D6"
ARMS = ["agent", "agentscore", "agentnopred", "fixed3", "randgram", "predgreedy"]
NAMES = {"agent": "agent", "agentscore": "agent, score only", "agentnopred": "agent, no predictor",
         "fixed3": "fixed three pins + hill climb", "randgram": "random grammar + hill climb",
         "predgreedy": "predictor greedy (no model)"}
COLS = {"agent": "tab:red", "agentscore": "tab:pink", "agentnopred": "tab:purple", "fixed3": "0.35",
        "randgram": "tab:blue", "predgreedy": "tab:orange"}


def why(h):
    r = str(h.get("reason") or "")
    if "mesh too large" in r:
        return "mesh over the cap"
    if "timed out" in r:
        return "timed out"
    if "crashed" in r:
        return "solver process crashed"
    if "esh" in r:
        return "meshing failed"
    return "other"


def load(suffix=""):
    """{arm: {seed: summary (+ 'robust')}}.  suffix: e.g. '_b6' for runs made with --budget 6."""
    runs = {}
    for p in sorted(RUNS.glob(BRIEF + "_*_s*/summary.json")):
        m = re.fullmatch(BRIEF + r"_([a-z0-9]+)_s(\d+)" + re.escape(suffix), p.parent.name)
        if not m:
            continue
        s = json.loads(p.read_text())
        rp = p.parent / "robust.json"
        s["robust"] = json.loads(rp.read_text()) if rp.exists() else None
        runs.setdefault(m.group(1), {})[int(m.group(2))] = s
    return runs


def fmt(v, nd=1):
    return "-" if v is None else "%.*f" % (nd, v)


def mean(vs):
    vs = [v for v in vs if v is not None]
    return float(np.mean(vs)) if vs else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--suffix", default="", help="run-name suffix of a reduced-budget trial, e.g. _b6")
    a = ap.parse_args()
    runs = load(a.suffix)
    arms = [x for x in ARMS if x in runs] + sorted(x for x in runs if x not in ARMS)
    OUT.mkdir(exist_ok=True)
    L = ["# D6: open primitive vocabulary, the arms side by side%s" % (" (trial runs `%s`)" % a.suffix if a.suffix else ""), ""]
    if not arms:
        L.append("No finished run yet.")
        (OUT / ("D6_open%s.md" % a.suffix)).write_text("\n".join(L), encoding="utf-8")
        print("\n".join(L))
        return
    budget = next(iter(runs[arms[0]].values()))["budget"]
    L += ["Every run starts from nothing and spends %d charged solver calls. The score is the brief's objective: "
          "percent of the fluid where a heptane blob is localizable, as the mean over 16 draws of 0.2 %% frequency "
          "error per mode (the nominal score, with no error, is in brackets). A design that failed before the eigen "
          "solve started was not charged, for the first 20 of a run." % budget, "",
          "| arm | runs | best per run (seed order) | mean | nominal of the best, mean | primitives in the best | charged calls that failed | uncharged failures per run | tolerance copies of the best: mean with a failed copy as 0 (lowest solved copy) |",
          "|---|---|---|---|---|---|---|---|---|"]
    for arm in arms:
        R = [runs[arm][s] for s in sorted(runs[arm])]
        best = [r["best_dof"] for r in R]
        nom = [r.get("best_nominal") for r in R]
        fails = sum(r.get("n_failed", 0) for r in R)
        calls = sum(sum(1 for h in r["history"] if h.get("charged", True)) for r in R)
        tol = [((r["robust"] or {}).get("tolerance") or {}) for r in R]
        L.append("| %s | %d | %s | %s | %s | %s | %d of %d (%.0f %%) | %s | %s (%s) |" % (
            NAMES.get(arm, arm), len(R), ", ".join("%.1f" % b for b in best), fmt(mean(best)), fmt(mean(nom)),
            ", ".join(str(r.get("best_n_prims", "-")) for r in R), fails, calls, 100.0 * fails / max(calls, 1),
            fmt(mean([r.get("n_free_fails", 0) for r in R])),
            fmt(mean([t.get("mean_failed_as_zero") for t in tol])), fmt(min([t["min"] for t in tol if t.get("min") is not None], default=None))))
    L += ["", "## The best design of every run", "",
          "| run | score | nominal | primitives | tolerance copies | found at call |", "|---|---|---|---|---|---|"]
    for arm in arms:
        for s in sorted(runs[arm]):
            r = runs[arm][s]
            kinds = Counter(r.get("best_kinds") or [])
            tl = ((r["robust"] or {}).get("tolerance") or {})
            L.append("| %s | %.1f | %s | %s | %s | %s |" % (
                r["run_id"], r["best_dof"], fmt(r.get("best_nominal")),
                ", ".join("%d %s" % (n, k) for k, n in sorted(kinds.items())) or "none",
                ", ".join(fmt(c.get("objective")) if c.get("ok") else "failed" for c in tl.get("copies", [])) or "-",
                r["best"].get("call") or r["best"]["i"]))
    rounds = [(arm, s, runs[arm][s]) for arm in arms if arm.startswith("agent") for s in sorted(runs[arm])]
    if rounds:
        L += ["", "## Agent rounds", "",
              "| round | best | before the harness fill | charged calls by agent / harness | uncharged failures | structures tried | "
              "free commands | decision | validator | cost | turns | hours |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for arm, s, r in rounds:
            rp = RUNS / r["run_id"] / "round_summary.json"
            q = json.loads(rp.read_text()) if rp.exists() else {}
            fc = q.get("free_cmds") or {}
            L.append("| %s | %.1f | %s | %s / %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                r["run_id"], r["best_dof"], fmt(q.get("best_dof_before_harness_fill")), q.get("calls_by_agent", "-"),
                q.get("calls_by_harness", "-"), q.get("uncharged_failures", "-"), len(q.get("structures") or []) or "-",
                ", ".join("%s %d" % (k, fc[k]) for k in ("check", "show", "maps", "predict") if fc.get(k)) or "-",
                (q.get("decision") or {}).get("decision", "-"), (q.get("validator") or {}).get("verdict", "-"),
                "-" if q.get("cost_usd") is None else "$%.2f" % q["cost_usd"], q.get("num_turns", "-"),
                "-" if q.get("wall_s") is None else "%.1f" % (q["wall_s"] / 3600.0)))
    L += ["", "## Why calls failed", "", "| arm | failure | charged | not charged |", "|---|---|---|---|"]
    for arm in arms:
        c, f = Counter(), Counter()
        for r in runs[arm].values():
            for h in r["history"]:
                if not h["ok"]:
                    (c if h.get("charged", True) else f)[why(h)] += 1
        for k in sorted(set(c) | set(f)):
            L.append("| %s | %s | %d | %d |" % (NAMES.get(arm, arm), k, c[k], f[k]))
    L += ["", "## What the random grammar drew and what scored", "",
          "| primitives in the design | designs solved | mean score | best score |", "|---|---|---|---|"]
    by_n = {}
    for arm in arms:
        for r in runs[arm].values():
            for h in r["history"]:
                if h["ok"] and h.get("phase") == "explore":
                    by_n.setdefault((arm, h["n_prims"]), []).append(h["dof"])
    for (arm, n) in sorted(by_n):
        v = by_n[(arm, n)]
        L.append("| %s: %d | %d | %.1f | %.1f |" % (NAMES.get(arm, arm), n, len(v), np.mean(v), np.max(v)))
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    for arm in arms:
        curves = [r["best_so_far"] for r in runs[arm].values() if r.get("best_so_far")]
        n = min(len(c) for c in curves) if curves else 0
        if not n:
            continue
        C = np.array([c[:n] for c in curves])
        for c in C:
            ax.plot(np.arange(1, n + 1), c, color=COLS.get(arm, "k"), lw=0.6, alpha=0.35)
        ax.plot(np.arange(1, n + 1), C.mean(axis=0), color=COLS.get(arm, "k"), lw=2.2, label="%s (%d)" % (NAMES.get(arm, arm), len(C)))
    ax.set_xlabel("charged solver calls"); ax.set_ylabel("best score so far (jitter mean, % of fluid)")
    ax.set_title("Brief D6: open vocabulary, best so far"); ax.grid(alpha=0.3); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(OUT / ("D6_open%s.png" % a.suffix), dpi=150); plt.close(fig)
    L += ["", "![best so far](D6_open%s.png)" % a.suffix, ""]
    (OUT / ("D6_open%s.md" % a.suffix)).write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
