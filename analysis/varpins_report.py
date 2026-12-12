r"""varpins_report.py -- brief D5 (variable number of pins): the arms side by side.

    python -m analysis.varpins_report            -> results/D5_varpins.md, results/D5_varpins.png

Reads runs/D5_<arm>_s<seed>/summary.json (finished search runs) and robust.json (robustness pass).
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
ARMS = ["agent", "agentscalar", "fixed3", "randstruct", "evo", "greedy"]
NAMES = {"agent": "agent structure + hill climb", "agentscalar": "agent, score only", "fixed3": "fixed three pins",
         "randstruct": "random structure", "evo": "evolutionary search", "greedy": "greedy rule"}
COLS = {"agent": "tab:red", "agentscalar": "tab:pink", "fixed3": "0.35", "randstruct": "tab:blue", "evo": "tab:green",
        "greedy": "tab:orange"}


def why(reason):
    r = str(reason or "")
    if "mesh too large" in r:
        return "mesh too large"
    if "timed out" in r:
        return "timed out"
    if "crashed" in r:
        return "mesher crash"
    if "esh" in r:
        return "meshing failed"
    return "other"


def load(brief="D5", suffix=""):
    """{arm: {seed: summary (+ 'robust')}}.  suffix: e.g. '_b5' for runs made with --budget 5."""
    runs = {}
    for p in sorted(RUNS.glob(brief + "_*_s*/summary.json")):
        m = re.fullmatch(brief + r"_([a-z0-9]+)_s(\d+)" + re.escape(suffix), p.parent.name)
        if not m:
            continue
        s = json.loads(p.read_text())
        rp = p.parent / "robust.json"
        s["robust"] = json.loads(rp.read_text()) if rp.exists() else None
        runs.setdefault(m.group(1), {})[int(m.group(2))] = s
    return runs


def in_progress(brief="D5", suffix=""):
    out = []
    for d in sorted(RUNS.glob(brief + "_*_s*")):
        if re.fullmatch(brief + r"_[a-z0-9]+_s\d+" + re.escape(suffix), d.name) and (d / "evals.jsonl").exists() \
                and not (d / "summary.json").exists():
            out.append((d.name, sum(1 for _ in open(d / "evals.jsonl", encoding="utf-8"))))
    return out


def _l(v, fmt="%.1f"):
    return ", ".join(fmt % x for x in v) if len(v) else "-"


def _m(v):
    v = [x for x in v if x is not None]
    return "%.1f" % float(np.mean(v)) if v else "-"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--brief", default="D5")
    ap.add_argument("--suffix", default="", help="run-name suffix, e.g. _b5 for a reduced-budget trial "
                    "(written to results/<brief>_varpins<suffix>.md)")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    runs = load(a.brief, a.suffix)
    arms = [x for x in ARMS if x in runs] + sorted(x for x in runs if x not in ARMS)
    md = ["# %s: number and arrangement of pins free (1-6 pins), same budget for every arm" % a.brief, "",
          "Each run spends its whole budget of solver calls starting from nothing; the number is the brief's "
          "objective (percent of the fluid where a small heptane blob can be located), higher is better. "
          "A failed solve is charged and scores 0.", ""]
    if not runs:
        md.append("No finished run yet.")
    prog = in_progress(a.brief, a.suffix)
    if prog:
        md += ["Still running (solver calls logged so far, replays after a restart are counted again): "
               + ", ".join("%s %d" % x for x in prog), ""]

    if runs:
        md += ["## Best design per run (nominal score)", "",
               "| arm | runs | best of each run (by seed) | mean | median | pins in the best design | failed solves |",
               "|---|---|---|---|---|---|---|"]
        for arm in arms:
            ss = [runs[arm][k] for k in sorted(runs[arm])]
            best = [s["best_dof"] for s in ss]
            nf = sum(s["n_failed"] for s in ss); nt = sum(len(s["history"]) for s in ss)
            md.append("| %s | %d | %s | %.1f | %.1f | %s | %d of %d (%.0f %%) |" % (
                NAMES.get(arm, arm), len(ss), _l(best), np.mean(best), np.median(best),
                _l([s["best_n_pins"] for s in ss], "%d"), nf, nt, 100.0 * nf / max(nt, 1)))
        if "fixed3" in runs:
            md += ["", "Paired by seed against fixed three pins (same seed, same budget):", ""]
            for arm in arms:
                if arm == "fixed3":
                    continue
                d = [runs[arm][k]["best_dof"] - runs["fixed3"][k]["best_dof"] for k in sorted(runs[arm]) if k in runs["fixed3"]]
                if d:
                    md.append("- %s: %s; mean %+.1f, ahead in %d of %d" % (NAMES.get(arm, arm), _l(d, "%+.1f"),
                                                                        np.mean(d), sum(x > 0 for x in d), len(d)))

        rounds = []
        for arm in arms:
            for k in sorted(runs[arm]):
                rp = RUNS / runs[arm][k]["run_id"] / "round_summary.json"
                if rp.exists():
                    rounds.append((arm, k, json.loads(rp.read_text())))
        if rounds:
            md += ["", "## Agent rounds", "",
                   "The agent proposes pin structures; every charged call goes through the same evaluator and hill "
                   "climb as the other arms. Calls the agent left unspent are spent by the harness on a hill climb "
                   "from the round's best design.", "",
                   "| round | calls by agent | by harness | best before / after the harness calls | structures tried "
                   "(pins: best score) | decision check |", "|---|---|---|---|---|---|"]
            for arm, k, r in rounds:
                st = ", ".join("%d: %s" % (g["n_pins"], "-" if g["best_objective"] is None else "%.1f" % g["best_objective"])
                               for g in r.get("structures") or [])
                md.append("| %s s%d | %s | %s | %s / %s | %s | %s |" % (
                    NAMES.get(arm, arm), k, r.get("calls_by_agent"), r.get("calls_by_harness"),
                    "%.1f" % r["best_dof_before_harness_fill"] if r.get("best_dof_before_harness_fill") is not None else "-",
                    "%.1f" % r["best_dof"] if r.get("best_dof") is not None else "-", st or "-",
                    (r.get("validator") or {}).get("verdict", "-")))

        rb_runs = [(arm, k, runs[arm][k]) for arm in arms for k in sorted(runs[arm]) if runs[arm][k]["robust"]]
        if rb_runs:
            r0 = rb_runs[0][2]["robust"]
            md += ["", "## Robustness of each run's best design", "",
                   "- **jitter**: the same design rescored with every mode frequency moved by an independent %.1f %% "
                   "rms error (%d draws, probe pair kept). No solver call. Mean and 10th percentile over the draws."
                   % (100 * r0["sigma"], r0["draws"]),
                   "- **robust pick**: the design of the same run with the highest jitter mean, i.e. what the run would "
                   "have delivered had it been selecting on the jitter mean instead of the nominal score.",
                   "- **tolerance**: the best design re-solved as print-tolerance copies (every dimension moved by "
                   "N(0, %.2f mm)); mean over the copies that solved, and the worst copy." %
                   ((r0.get("tolerance") or {}).get("tol_mm") or 0.15), "",
                   "| arm | runs | nominal | jitter mean | jitter p10 | robust pick: jitter mean | tolerance mean | "
                   "tolerance worst | copies failed |", "|---|---|---|---|---|---|---|---|---|"]
            for arm in arms:
                rr = [s["robust"] for x, _, s in rb_runs if x == arm]
                if not rr:
                    continue
                tl = [r["tolerance"] for r in rr if r.get("tolerance")]
                nfail = sum(len(t["copies"]) - t["n_ok"] for t in tl); ncop = sum(len(t["copies"]) for t in tl)
                md.append("| %s | %d | %s | %s | %s | %s | %s | %s | %s |" % (
                    NAMES.get(arm, arm), len(rr), _m([r["best_nominal"] for r in rr]),
                    _m([(r["best_jitter"] or {}).get("mean") for r in rr]),
                    _m([(r["best_jitter"] or {}).get("p10") for r in rr]),
                    _m([(r["robust_pick"] or {}).get("mean") for r in rr]),
                    _m([t["mean"] for t in tl]), _m([t["min"] for t in tl]),
                    "%d of %d" % (nfail, ncop) if ncop else "-"))
            md += ["", "Per run:", "", "| run | pins | nominal | jitter mean | jitter p10 | robust pick (call, pins, nominal, "
                   "jitter mean) | tolerance copies |", "|---|---|---|---|---|---|---|"]
            for arm, k, s in rb_runs:
                r = s["robust"]; bj = r["best_jitter"] or {}; pk = r["robust_pick"] or {}; tl = r.get("tolerance") or {}
                md.append("| %s s%d | %d | %.1f | %s | %s | %s | %s |" % (
                    NAMES.get(arm, arm), k, s["best_n_pins"], r["best_nominal"],
                    "%.1f" % bj["mean"] if bj else "-", "%.1f" % bj["p10"] if bj else "-",
                    "call %d, %s pins, %.1f, %.1f" % (pk["i"], pk.get("n_pins"), pk["nominal"], pk["mean"]) if pk else "-",
                    ", ".join("%.1f" % c["objective"] if c["objective"] is not None else "failed"
                              for c in tl.get("copies", [])) or "-"))

        # every solved design, by pin count
        H = [h for arm in arms for s in runs[arm].values() for h in s["history"]]
        J = {r["eval_id"]: r["mean"] for arm in arms for s in runs[arm].values() if s["robust"]
             for r in s["robust"]["designs"]}
        md += ["", "## All charged solver calls, by number of pins (every arm together)", "",
               "| pins | calls | solved | median score of solved | best | median jitter mean | failures |",
               "|---|---|---|---|---|---|---|"]
        for n in sorted({h.get("n_pins") for h in H if h.get("n_pins") is not None}):
            hh = [h for h in H if h.get("n_pins") == n]
            ok = [h["dof"] for h in hh if h["ok"]]
            jm = [J[h["eval_id"]] for h in hh if h["ok"] and h.get("eval_id") in J]
            fl = {}
            for h in hh:
                if not h["ok"]:
                    fl[why(h["reason"])] = fl.get(why(h["reason"]), 0) + 1
            md.append("| %d | %d | %d (%.0f %%) | %s | %s | %s | %s |" % (
                n, len(hh), len(ok), 100.0 * len(ok) / len(hh), "%.1f" % np.median(ok) if ok else "-",
                "%.1f" % max(ok) if ok else "-", "%.1f" % np.median(jm) if jm else "-",
                ", ".join("%s %d" % kv for kv in sorted(fl.items())) or "none"))
        md += ["", "The pin counts are not sampled evenly (each arm decides where its calls go), so this table "
               "describes what the searches visited; it is not a controlled comparison of pin counts.",
               "", "Read it as: five seeds per arm is a small sample. A difference between arms smaller than the spread "
               "between seeds of one arm is not a result."]

        fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.8))
        for arm in arms:
            cs = [s["best_so_far"] for s in runs[arm].values()]
            n = min(len(c) for c in cs)
            for c in cs:
                axs[0].plot(range(1, len(c) + 1), c, color=COLS.get(arm, "k"), lw=0.6, alpha=0.35)
            axs[0].plot(range(1, n + 1), np.median([c[:n] for c in cs], axis=0), color=COLS.get(arm, "k"), lw=2.2,
                        label="%s (median of %d)" % (NAMES.get(arm, arm), len(cs)))
        axs[0].set_xlabel("solver calls"); axs[0].set_ylabel("best score so far (% of the fluid)")
        axs[0].set_title("Search progress"); axs[0].grid(alpha=0.3); axs[0].legend(fontsize=8)
        for j, arm in enumerate(arms):
            for k, s in sorted(runs[arm].items()):
                x = j + (k - 2) * 0.09
                axs[1].plot(x, s["best_dof"], "o", color=COLS.get(arm, "k"), ms=7)
                bj = (s["robust"] or {}).get("best_jitter") if s["robust"] else None
                if bj:
                    axs[1].plot([x, x], [bj["mean"], s["best_dof"]], color=COLS.get(arm, "k"), lw=1.0)
                    axs[1].plot(x, bj["mean"], "v", color=COLS.get(arm, "k"), ms=6, mfc="white")
        axs[1].set_xticks(range(len(arms))); axs[1].set_xticklabels([NAMES.get(x, x) for x in arms], fontsize=8)
        axs[1].set_ylabel("score of each run's best design")
        axs[1].set_title("Nominal (dot) and under 0.2 % frequency jitter (triangle), one pair per seed")
        axs[1].grid(alpha=0.3, axis="y")
        fig.tight_layout(); fig.savefig(OUT / ("%s_varpins%s.png" % (a.brief, a.suffix)), dpi=140); plt.close(fig)

    (OUT / ("%s_varpins%s.md" % (a.brief, a.suffix))).write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
