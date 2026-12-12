r"""robust_d4.py -- the D4 comparison (agent vs no-agent controls) rescored under frequency jitter.

Every arm's delivered design (the best of its 12 new solves, by NOMINAL score, as in
results/D4_local_control.md) is rescored with cavity/robust.py: every mode frequency moved by an
independent 0.2 % rms error, 32 draws, probe pair kept.  No solver call, about 12 s per design;
finished designs are kept in results/D4_robust.json, so a second run only adds new ones.

    python -m analysis.robust_d4            -> results/D4_robust.md, results/D4_robust.png

Question: does the ranking of the arms survive a score that an optimizer cannot game by parking
lines exactly 2 linewidths apart?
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

from analysis.local_control import NAMES, COLS
from cavity import robust

REPO = Path(__file__).resolve().parents[1]
RUNS = REPO / "runs"
OUT = REPO / "results"
ORDER = ["agent", "glob", "hill05", "box20", "box40", "sub40", "swposts3", "swharmonic"]
LABEL = dict(NAMES, agent="agent", glob="global optimizer")


def collect(brief):
    """{baseline: dict(start=(dof, eval_id), arms={arm: [(dof, eval_id), ...]})}"""
    d = {}
    for p in sorted(RUNS.glob(brief + "_bo_*_s*/summary.json")):
        if re.fullmatch(brief + r"_bo_[a-z0-9]+_s\d+", p.parent.name):
            s = json.loads(p.read_text())
            d[p.parent.name] = dict(start=(float(s["best_dof"]), s["best"].get("eval_id")), arms={})
    for p in sorted(RUNS.glob(brief + "_bo_*_agent_*/round_summary.json")):
        r = json.loads(p.read_text())
        if r.get("result_subtype") is None or r.get("control_best_dof") is None or r["baseline"] not in d \
                or r.get("variant", "full") != "full":
            continue
        ab, cb = r.get("agent_best") or {}, r.get("control_best") or {}
        a = d[r["baseline"]]["arms"]
        a.setdefault("agent", []).append((float(ab.get("dof") or 0.0), ab.get("eval_id")))
        a.setdefault("glob", []).append((float(r["control_best_dof"]), cb.get("eval_id")))
    for p in sorted(RUNS.glob(brief + "_bo_*_local_*/local_summary.json")):
        s = json.loads(p.read_text())
        if s["baseline"] in d:
            d[s["baseline"]]["arms"].setdefault(s["tag"], []).append((float(s["best_dof"]), (s.get("best") or {}).get("eval_id")))
    return {k: v for k, v in d.items() if v["arms"].get("agent")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--brief", default="D4")
    ap.add_argument("--sigma", type=float, default=robust.FREQ_SIGMA)
    ap.add_argument("--draws", type=int, default=32)
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    store_p = OUT / ("%s_robust.json" % a.brief)
    store = json.loads(store_p.read_text()) if store_p.exists() else {}
    key = "s%g_n%d" % (a.sigma, a.draws)
    J = store.setdefault(key, {})
    d = collect(a.brief)
    ids = sorted({e for v in d.values() for _, e in [v["start"]] + [x for xs in v["arms"].values() for x in xs] if e})
    todo = [e for e in ids if e not in J]
    print("%d designs, %d to rescore" % (len(ids), len(todo)), flush=True)
    for n, e in enumerate(todo):
        try:
            r = robust.jitter_score(e, sigma=a.sigma, draws=a.draws)
            J[e] = {k: r[k] for k in ("nominal", "mean", "p10", "min", "max", "tracked_nominal", "tracked_mean")}
        except (FileNotFoundError, KeyError, ValueError) as ex:
            J[e] = dict(error=str(ex)[:120])
        if n % 10 == 9 or n == len(todo) - 1:
            store_p.write_text(json.dumps(store, indent=1))
            print("   %d / %d" % (n + 1, len(todo)), flush=True)

    def jm(pair):                          # jitter mean of a delivered design; a failed delivery (score 0) stays 0
        dof, e = pair
        if dof <= 0 or not e:
            return 0.0
        return J.get(e, {}).get("mean")

    arms = [t for t in ORDER if any(v["arms"].get(t) for v in d.values())]
    cut = len(a.brief) + 4
    md = ["# %s: agent vs no-agent controls, rescored under frequency jitter" % a.brief, "",
          "Each arm's delivered design is the best of its 12 new solves by nominal score (as in "
          "%s_local_control.md). Here that same design is rescored with every mode frequency moved by an "
          "independent %.1f %% rms error (%d draws, probe pair kept): the mean over the draws. The measured "
          "sim-to-bench scatter on the printed tapered cavity was about 0.2 %% rms. No solver call."
          % (a.brief, 100 * a.sigma, a.draws), "",
          "| baseline | start: nominal | start: jitter | " + " | ".join(LABEL.get(t, t) for t in arms) + " |",
          "|" + "---|" * (3 + len(arms))]
    rows = {t: [] for t in arms}                      # (start nominal, start jitter, arm nominal mean, arm jitter mean)
    miss = 0
    for b, v in d.items():
        s_n, s_j = v["start"][0], jm(v["start"])
        cells = []
        for t in arms:
            xs = v["arms"].get(t) or []
            js = [jm(x) for x in xs]
            miss += sum(j is None for j in js)
            ok = [(x[0], j) for x, j in zip(xs, js) if j is not None]
            if ok and s_j is not None:
                rows[t].append((s_n, s_j, float(np.mean([o[0] for o in ok])), float(np.mean([o[1] for o in ok]))))
            cells.append(", ".join("%.1f" % o[1] for o in ok) or "-")
        md.append("| %s | %.1f | %s | %s |" % (b[cut:], s_n, "-" if s_j is None else "%.1f" % s_j, " | ".join(cells)))
    md += ["", "## Summary over baselines (each arm averaged over its repeats first)", "",
           "| arm | baselines | nominal: mean gain over start | jitter: mean gain over start | jitter: beats the start | "
           "share of nominal score kept under jitter | agent minus arm (jitter) | agent ahead in (jitter) |",
           "|---|---|---|---|---|---|---|---|"]
    agent_j = {}
    for b, v in d.items():
        js = [jm(x) for x in v["arms"].get("agent", [])]
        js = [j for j in js if j is not None]
        if js:
            agent_j[b] = float(np.mean(js))
    for t in arms:
        if not rows[t]:
            continue
        r = np.array(rows[t])
        bs = [b for b, v in d.items() if v["arms"].get(t) and jm(v["start"]) is not None
              and any(jm(x) is not None for x in v["arms"][t])]
        diff = [agent_j[b] - rj for b, rj in zip(bs, r[:, 3]) if b in agent_j]
        kept = r[:, 3].sum() / max(r[:, 2].sum(), 1e-9)
        md.append("| %s | %d | %+.1f | %+.1f | %d / %d | %.0f %% | %s | %s |" % (
            LABEL.get(t, t), len(r), float((r[:, 2] - r[:, 0]).mean()), float((r[:, 3] - r[:, 1]).mean()),
            int((r[:, 3] > r[:, 1]).sum()), len(r), 100 * kept,
            "-" if t == "agent" else "%+.1f" % float(np.mean(diff)),
            "-" if t == "agent" else "%d / %d" % (sum(x > 0 for x in diff), len(diff))))
    st = [(v["start"][0], jm(v["start"])) for v in d.values() if jm(v["start"]) is not None]
    md += ["", "Starting designs (the 20-solve optimizer baselines' best): nominal mean %.1f, jitter mean %.1f "
           "(%.0f %% kept)." % (np.mean([x[0] for x in st]), np.mean([x[1] for x in st]),
                                100 * sum(x[1] for x in st) / max(sum(x[0] for x in st), 1e-9)),
           "Designs that could not be rescored (basis not in this cache): %d." % miss, "",
           "Read it as: every arm selected its design on the nominal score, so this is a test of how well "
           "nominal-score search transfers, not a search for robust designs. An arm whose gain over the start "
           "disappears here gained by fitting the trackability rule, not by a better cavity."]
    (OUT / ("%s_robust.md" % a.brief)).write_text("\n".join(md) + "\n", encoding="utf-8")

    fig, ax = plt.subplots(figsize=(6.2, 5.4))
    for t in arms:
        if rows[t]:
            r = np.array(rows[t])
            ax.plot(r[:, 2] - r[:, 0], r[:, 3] - r[:, 1], "D" if t == "agent" else "o", ms=7 if t == "agent" else 5,
                    color=COLS.get(LABEL.get(t, t), "k"), alpha=0.8, label=LABEL.get(t, t))
    lim = [min(ax.get_xlim()[0], ax.get_ylim()[0]), max(ax.get_xlim()[1], ax.get_ylim()[1])]
    ax.plot(lim, lim, color="0.6", lw=0.8); ax.axhline(0, color="k", lw=0.6); ax.axvline(0, color="k", lw=0.6)
    ax.set_xlabel("gain over the start, nominal score"); ax.set_ylabel("gain over the start, under 0.2 % frequency jitter")
    ax.set_title("%s: does an arm's gain survive frequency jitter?\n(one point per starting design)" % a.brief, fontsize=10)
    ax.grid(alpha=0.3); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(OUT / ("%s_robust.png" % a.brief), dpi=140); plt.close(fig)
    print("\n".join(md))


if __name__ == "__main__":
    main()
