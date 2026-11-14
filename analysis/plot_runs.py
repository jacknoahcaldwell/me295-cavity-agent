r"""plot_runs.py -- figures and a results table from runs/*/summary.json and agent rounds.

    python -m analysis.plot_runs

Writes results/best_so_far.png, results/best_profiles.png and results/results.md.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[1]
RUNS = REPO / "runs"
OUT = REPO / "results"


def load_baselines():
    out = {}
    for p in sorted(RUNS.glob("D0_*_frustum_s*/summary.json")):
        if "_agent_" in p.parent.name:
            continue                                  # agent rounds and their controls
        s = json.loads(p.read_text())
        out.setdefault(s["mode"], []).append(s)
    return out


def load_rounds():
    return [json.loads(p.read_text()) for p in sorted(RUNS.glob("*_agent_*/round_summary.json"))]


def main():
    OUT.mkdir(exist_ok=True)
    base = load_baselines()
    rounds = load_rounds()
    colors = {"bo": "tab:blue", "random": "tab:gray"}
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    md = ["# Results (brief D0, objective = localization dof at 0.3 MHz line noise)", "",
          "| arm | seeds | best dof: median (min-max) | best n_resolvable: median | failed evals (total) |",
          "|---|---|---|---|---|"]
    for mode, runs in sorted(base.items()):
        curves = np.array([r["best_so_far"] for r in runs])
        x = np.arange(1, curves.shape[1] + 1)
        for c in curves:
            ax.plot(x, c, color=colors.get(mode, "k"), alpha=0.25, lw=1)
        ax.plot(x, np.median(curves, axis=0), color=colors.get(mode, "k"), lw=2.2,
                label="%s, frustum (median of %d)" % ("Bayesian opt." if mode == "bo" else "random search", len(runs)))
        bests = [r["best_dof"] for r in runs]
        nres = [r["best"]["n_resolvable"] for r in runs]
        fails = sum(1 for r in runs for h in r["history"] if not h["ok"])
        md.append("| %s (frustum) | %d | %.2f (%.2f-%.2f) | %s | %d |" % (mode, len(runs), np.median(bests),
                  min(bests), max(bests), np.median(nres), fails))
    for rd in rounds:
        b0 = rd["baseline_best_dof"]
        n0 = len(json.loads((RUNS / rd["baseline"] / "summary.json").read_text())["history"])
        if rd.get("control_best_dof") is not None:
            ax.plot([n0, n0 + rd["extra"]], [b0, max(b0, rd["control_best_dof"])], "s--", color="tab:blue",
                    ms=5, lw=1, label="optimizer continues (control) %s" % rd["run_id"].split("_agent_")[-1])
        if rd.get("agent_best"):
            ax.plot([n0, n0 + rd["extra"]], [b0, max(b0, rd["agent_best"]["dof"] or 0)], "o-", color="tab:red",
                    ms=6, lw=1.5, label="agent round %s" % rd["run_id"].split("_agent_")[-1])
    ax.set_xlabel("solver calls")
    ax.set_ylabel("best localization dof so far")
    ax.set_title("Brief D0: equal solver budget")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "best_so_far.png", dpi=140)
    plt.close(fig)

    if rounds:
        md += ["", "## Agent rounds (equal extra budget vs the optimizer continuing)", "",
               "| round | decision | deficiency | validator | solver calls | agent best dof | control best dof | baseline dof | cost USD |",
               "|---|---|---|---|---|---|---|---|---|"]
        for rd in rounds:
            dec = rd.get("decision") or {}
            ab = (rd.get("agent_best") or {}).get("dof")
            md.append("| %s | %s | %s | %s | %s | %s | %s | %.3f | %s |" % (
                rd["run_id"].split("_agent_")[-1], dec.get("decision"), dec.get("targeted_deficiency"),
                rd["validator"]["verdict"], rd.get("solver_calls_used"),
                "%.3f" % ab if ab is not None else "-",
                "%.3f" % rd["control_best_dof"] if rd.get("control_best_dof") is not None else "-",
                rd["baseline_best_dof"], rd.get("cost_usd")))
    (OUT / "results.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
