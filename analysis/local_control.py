r"""local_control.py -- agent rounds against the no-agent controls: global, local and structural.

Every arm starts from the same baseline run's best design and spends the same 12 extra solver
calls.  Score of an arm = best of ITS OWN new solves (the start is not counted), as in the round
summaries.

    python -m analysis.local_control                                   (brief D4, this repo's runs/)
    python -m analysis.local_control --brief D1 --rounds-from ..\me295-dev\runs

Baselines, agent rounds and the older structural arms are read from --rounds-from; the local
control runs always from this repo's runs/.  Writes results/<brief>_local_control.md and .png
"""
from __future__ import annotations

import argparse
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
LOCAL = ["box20", "box40", "sub40", "hill05", "swposts3", "swharmonic", "swcoax_post_bottom", "swcoax_post_top",
         "swoffaxis_pin_bottom", "swoffaxis_pin_top"]
NAMES = {"box20": "box 0.2", "box40": "box 0.4", "sub40": "random half, 0.4", "hill05": "hill climb",
         "swposts3": "switch to 3 posts", "swharmonic": "switch to harmonic",
         "swcoax_post_bottom": "switch to coax post (bottom)", "swcoax_post_top": "switch to coax post (top)",
         "swoffaxis_pin_bottom": "switch to off-axis pin (standing)",
         "swoffaxis_pin_top": "switch to off-axis pin (hanging)",
         "arm_multi": "multi-family optimizer", "arm_switch": "random family switch"}
NOTES = {
    "box20": "**box W**: fresh Bayesian optimization in a box of W x range around the start, all numbers free.",
    "sub40": "**random half, 0.4**: the same with a random half of the numbers frozen at the start "
             "(one draw per family and control seed).",
    "hill05": "**hill climb**: (1+1) search from the start, first step 0.05 of the range.",
    "swposts3": "**switch to F**: a structural rule with no model: drop the baseline's family and spend all 12 "
                "calls on a fresh optimizer over one fixed family F. Picking F needs hindsight, so the best "
                "of these columns is an upper bound for a rule.",
    "arm_multi": "**multi-family optimizer / random family switch**: the earlier no-agent structural arms "
                 "(baselines/structural_arms.py) over the menu of families the agent can build.",
}
COLS = {"agent": "tab:red", "agent, score only": "tab:pink", "global optimizer": "0.45", "box 0.2": "tab:blue",
        "box 0.4": "tab:cyan", "random half, 0.4": "tab:purple", "hill climb": "tab:green",
        "switch to 3 posts": "tab:orange", "switch to harmonic": "tab:brown",
        "multi-family optimizer": "tab:olive", "random family switch": "gold"}


def load(brief, src):
    """{baseline: dict(start, agent, scalar, glob, local={tag: [..]})}"""
    d = {}
    for p in sorted(src.glob(brief + "_bo_*_s*/summary.json")):
        if re.fullmatch(brief + r"_bo_[a-z0-9]+_s\d+", p.parent.name):
            d[p.parent.name] = dict(start=json.loads(p.read_text())["best_dof"], agent=[], scalar=[], glob=[], local={})
    for p in sorted(src.glob(brief + "_bo_*_agent_*/round_summary.json")):
        r = json.loads(p.read_text())
        if r.get("result_subtype") is None or r.get("control_best_dof") is None or r["baseline"] not in d:
            continue                                         # unfinished round: not a result
        a = (r.get("agent_best") or {}).get("dof")
        e = d[r["baseline"]]
        if r.get("variant", "full") == "full":
            e["agent"].append(0.0 if a is None else float(a))
            e["glob"].append(float(r["control_best_dof"]))
        else:
            e["scalar"].append(0.0 if a is None else float(a))
    for p in sorted(src.glob(brief + "_bo_*_s*_*/arm_summary.json")):
        s = json.loads(p.read_text())
        if s.get("baseline") in d and s.get("best_dof") is not None:
            d[s["baseline"]]["local"].setdefault("arm_" + s["arm"], []).append(float(s["best_dof"]))
    for p in sorted(RUNS.glob(brief + "_bo_*_local_*/local_summary.json")):
        s = json.loads(p.read_text())
        if s["baseline"] in d:
            d[s["baseline"]]["local"].setdefault(s["tag"], []).append(float(s["best_dof"]))
    return d


def _f(v):
    return "-" if not v else ", ".join("%.1f" % x for x in v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--brief", default="D4")
    ap.add_argument("--rounds-from", default=None, help="runs/ folder with the baselines and agent rounds")
    a = ap.parse_args()
    brief = a.brief
    OUT.mkdir(exist_ok=True)
    d = {k: v for k, v in load(brief, Path(a.rounds_from) if a.rounds_from else RUNS).items() if v["agent"]}
    tags = [t for t in LOCAL + ["arm_multi", "arm_switch"] if any(v["local"].get(t) for v in d.values())]
    scalar = any(v["scalar"] for v in d.values())
    cut = len(brief) + 4
    md = ["# %s: agent rounds vs no-agent controls (global, local, structural)" % brief, "",
          "Every arm starts from the same baseline best design and spends 12 more solver calls; the number "
          "shown is the best of the arm's own new solves (the brief's objective, higher is better). Several "
          "numbers in a cell are repeats.", "",
          "- **global optimizer**: the round's original control, Bayesian optimization over the baseline "
          "family's full bounds, warm-started on the baseline's 20 solves."]
    md += ["- " + NOTES[t] for t in NOTES if t in tags or (t == "box20" and "box40" in tags)
           or (t == "swposts3" and any(x.startswith("sw") for x in tags))]
    if scalar:
        md.append("- **agent, score only**: the ablation in which the agent sees only the scalar score.")
    head = ["baseline", "start", "agent"] + (["agent, score only"] if scalar else []) + ["global optimizer"] + \
           [NAMES[t] for t in tags]
    md += ["", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for b, v in d.items():
        md.append("| " + " | ".join([b[cut:], "%.1f" % v["start"], _f(v["agent"])]
                                    + ([_f(v["scalar"])] if scalar else []) + [_f(v["glob"])]
                                    + [_f(v["local"].get(t)) for t in tags]) + " |")

    # paired summary: per baseline, mean over repeats of each arm
    md += ["", "## Summary over baselines (each arm averaged over its repeats first)", "",
           "| arm | baselines | beats the start | mean gain over start | median gain | agent minus arm: mean | "
           "agent ahead in |", "|---|---|---|---|---|---|---|"]
    arms = [("agent", lambda v: v["agent"])] + ([("agent, score only", lambda v: v["scalar"])] if scalar else []) + \
           [("global optimizer", lambda v: v["glob"])] + \
           [(NAMES[t], (lambda v, t=t: v["local"].get(t) or [])) for t in tags]
    for name, get in arms:
        rows = [(v["start"], float(np.mean(get(v))), float(np.mean(v["agent"]))) for v in d.values() if get(v)]
        if not rows:
            continue
        st, arm, ag = (np.array(x) for x in zip(*rows))
        md.append("| %s | %d | %d / %d | %+.1f | %+.1f | %s | %s |" % (
            name, len(rows), int((arm > st).sum()), len(rows), float((arm - st).mean()), float(np.median(arm - st)),
            "-" if name == "agent" else "%+.1f" % float((ag - arm).mean()),
            "-" if name == "agent" else "%d / %d" % (int((ag > arm).sum()), len(rows))))
    n_local = sum(len(x) for v in d.values() for k, x in v["local"].items() if not k.startswith("arm_"))
    md += ["", "Local/structural control runs included: %d. Baselines with a valid agent round: %d." % (n_local, len(d)),
           "", "Read it as: an agent result is evidence for the agent only where it stays ahead of the cheapest "
           "rule that makes the same kind of move (local search for a parameter decision, a fixed family switch "
           "for a structural one)."]
    (OUT / ("%s_local_control.md" % brief)).write_text("\n".join(md) + "\n", encoding="utf-8")

    # figure: gain over start per baseline, one marker per arm
    fig, ax = plt.subplots(figsize=(max(7.0, 0.95 * len(d) + 3.0), 4.8))
    xs = np.arange(len(d))
    for j, (name, get) in enumerate(arms):
        off = (j - (len(arms) - 1) / 2) * (0.8 / max(len(arms), 1))
        first = True
        for i, v in enumerate(d.values()):
            for y in get(v):
                ax.plot(xs[i] + off, y - v["start"], "D" if name.startswith("agent") else "o",
                        color=COLS.get(name, "k"), ms=7 if name == "agent" else 5.5, alpha=0.85,
                        label=name if first else None)
                first = False
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xticks(xs); ax.set_xticklabels([b[cut:] for b in d], rotation=30, ha="right")
    ax.set_ylabel("best of 12 new solves minus start")
    ax.set_title("%s: agent vs no-agent controls from the same starting design" % brief)
    ax.grid(alpha=0.3, axis="y"); ax.legend(fontsize=7, ncol=3)
    fig.tight_layout(); fig.savefig(OUT / ("%s_local_control.png" % brief), dpi=140); plt.close(fig)
    print("\n".join(md))


if __name__ == "__main__":
    main()
