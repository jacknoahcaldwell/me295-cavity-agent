r"""plot_runs.py -- figures and a results table from runs/*/summary.json and agent rounds.

    python -m analysis.plot_runs

Writes results/best_so_far.png, results/best_profiles.png and results/results.md.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[1]
RUNS = REPO / "runs"
OUT = REPO / "results"


BRIEF = "D0"


def load_baselines():
    out = {}
    for p in sorted(RUNS.glob(BRIEF + "_*_frustum_s*/summary.json")):
        if not re.fullmatch(BRIEF + r"_(bo|random)_frustum_s\d+", p.parent.name):
            continue                                  # agent rounds, controls, structural arms
        s = json.loads(p.read_text())
        out.setdefault(s["mode"], []).append(s)
    return out


def load_rounds():
    return [json.loads(p.read_text()) for p in sorted(RUNS.glob(BRIEF + "_*_agent_*/round_summary.json"))]


VCOL = {"v1/full": "tab:red", "v2/full": "tab:orange", "v2/scalar": "tab:green", "v1/scalar": "tab:olive"}


def variant_key(rd):
    return "%s/%s" % (rd.get("prompt_version", "v1"), rd.get("variant", "full"))


def variant_table(rounds):
    md = ["", "## Agent vs control, by agent variant (each round: same baseline, same extra calls)", "",
          "| variant | rounds | agent best dof: median | control: median | agent - control: mean (min..max) "
          "| agent wins / ties / losses (tie = within 0.1) | structural decisions | validator PASS | cost USD: median |",
          "|---|---|---|---|---|---|---|---|---|"]
    groups = {}
    for rd in rounds:
        groups.setdefault(variant_key(rd), []).append(rd)
    for vk, rs in sorted(groups.items()):
        pairs = [((rd.get("agent_best") or {}).get("dof") or 0.0, rd["control_best_dof"]) for rd in rs
                 if rd.get("control_best_dof") is not None]
        d = [a - c for a, c in pairs]
        w = sum(x > 0.1 for x in d); l = sum(x < -0.1 for x in d)
        costs = [rd["cost_usd"] for rd in rs if rd.get("cost_usd") is not None]
        md.append("| %s | %d | %.2f | %.2f | %+.2f (%+.2f..%+.2f) | %d / %d / %d | %d | %d | %s |" % (
            vk, len(rs), np.median([a for a, _ in pairs]) if pairs else float("nan"),
            np.median([c for _, c in pairs]) if pairs else float("nan"),
            np.mean(d) if d else float("nan"), min(d) if d else float("nan"), max(d) if d else float("nan"),
            w, len(d) - w - l, l, sum(1 for rd in rs if (rd.get("decision") or {}).get("decision") == "structural"),
            sum(1 for rd in rs if rd["validator"]["verdict"] == "PASS"),
            "%.2f" % np.median(costs) if costs else "-"))
    return md


def main():
    OUT.mkdir(exist_ok=True)
    base = load_baselines()
    rounds = load_rounds()
    colors = {"bo": "tab:blue", "random": "tab:gray"}
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    md = ["# Results (brief %s, objective = localization dof at 0.3 MHz line noise)" % BRIEF, "",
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
    labelled = set()
    for rd in rounds:
        b0 = rd["baseline_best_dof"]
        vk = variant_key(rd)
        n0 = len(json.loads((RUNS / rd["baseline"] / "summary.json").read_text())["history"])
        if rd.get("control_best_dof") is not None:
            lab = None if "control" in labelled else "optimizer continues (control)"
            labelled.add("control")
            ax.plot([n0, n0 + rd["extra"]], [b0, max(b0, rd["control_best_dof"])], "s--", color="tab:blue",
                    ms=5, lw=1, alpha=0.6, label=lab)
        if rd.get("agent_best"):
            lab = None if vk in labelled else "agent %s" % vk
            labelled.add(vk)
            ax.plot([n0, n0 + rd["extra"]], [b0, max(b0, rd["agent_best"]["dof"] or 0)], "o-",
                    color=VCOL.get(vk, "tab:purple"), ms=6, lw=1.5, alpha=0.8, label=lab)
    ax.set_xlabel("solver calls")
    ax.set_ylabel("best localization dof so far")
    ax.set_title("Brief %s: equal solver budget" % BRIEF)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / ("best_so_far.png" if BRIEF == "D0" else BRIEF + "_best_so_far.png"), dpi=140)
    plt.close(fig)

    if rounds:
        md += ["", "## Agent rounds (equal extra budget vs the optimizer continuing)", "",
               "| round | variant | decision | deficiency | validator | solver calls | agent best dof | control best dof | baseline dof | cost USD |",
               "|---|---|---|---|---|---|---|---|---|---|"]
        for rd in rounds:
            dec = rd.get("decision") or {}
            ab = (rd.get("agent_best") or {}).get("dof")
            md.append("| %s | %s | %s | %s | %s | %s | %s | %s | %.3f | %s |" % (
                rd["run_id"].split("_agent_")[-1], variant_key(rd), dec.get("decision"), dec.get("targeted_deficiency"),
                rd["validator"]["verdict"], rd.get("solver_calls_used"),
                "%.3f" % ab if ab is not None else "-",
                "%.3f" % rd["control_best_dof"] if rd.get("control_best_dof") is not None else "-",
                rd["baseline_best_dof"], rd.get("cost_usd")))
        md += variant_table(rounds)
    # paired comparison per baseline seed (agent column: the first v1/full round on that baseline): every follow-on arm spends the same extra calls
    arms = {}
    for p in sorted(RUNS.glob(BRIEF + "_bo_frustum_s*_*/arm_summary.json")):
        s = json.loads(p.read_text())
        arms.setdefault(s["baseline"], {})[s["arm"]] = s
    for rd in rounds:
        if variant_key(rd).endswith("/full"):
            arms.setdefault(rd["baseline"], {}).setdefault("agent", rd)
    if arms:
        md += ["", "## Paired follow-on comparison (same baseline, same extra solver calls)", "",
               "| baseline | baseline dof | control (frustum BO) | agent | multi-family BO | random family switch |",
               "|---|---|---|---|---|---|"]
        for bl, d in sorted(arms.items()):
            ag = d.get("agent", {})
            bdof = (ag.get("baseline_best_dof") or (d.get("multi") or d.get("switch") or {}).get("baseline_best_dof"))
            def cell(x):
                return "-" if x is None else "%.2f" % x
            sw = d.get("switch")
            md.append("| %s | %s | %s | %s | %s | %s |" % (
                bl, cell(bdof), cell(ag.get("control_best_dof")),
                cell((ag.get("agent_best") or {}).get("dof")) + (" (%s)" % (ag.get("decision") or {}).get("decision") if ag else ""),
                cell((d.get("multi") or {}).get("best_dof")) +
                (" (%s)" % (d["multi"]["best"].get("family")) if d.get("multi") else ""),
                cell((sw or {}).get("best_dof")) + (" (%s)" % sw["family"] if sw else "")))
    (OUT / ("results.md" if BRIEF == "D0" else BRIEF + "_results.md")).write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        BRIEF = sys.argv[1]
    main()
    # geometry pictures of every run's best design (build only, no solver); never fatal
    import subprocess
    subprocess.run([sys.executable, "-m", "analysis.geometry_figs", BRIEF], cwd=REPO)
