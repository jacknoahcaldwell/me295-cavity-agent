r"""rescore_d4.py -- every design already solved under D2, rescored under D4 (no solver calls).

D4 = D2 with the bench-calibrated trackability (probe visibility + isolation in linewidths).
Reports how much the score drops, whether the ranking of designs changes, and why windows are
lost (dark to the probes vs crowded).  -> results/D4_rescore.md, results/D4_rescore.png
"""
import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from cavity.evaluate import CACHE_DIR, evaluate

REPO = Path(__file__).resolve().parents[1]


def main():
    rows = []
    for p in sorted(CACHE_DIR.glob("*.json")):
        r = json.loads(p.read_text())
        if r.get("brief") != "D2" or not r.get("ok") or "objective" not in (r.get("score") or {}):
            continue
        d4 = evaluate(r["spec"], "D4")
        if not d4.get("ok"):
            continue
        pr = d4["diagnostics"]["probes"]
        rows.append(dict(id=r["eval_id"], family=r["spec"].get("family"), d2=r["score"]["objective"],
                         d4=d4["score"]["objective"], n_win=pr["n_windows"], tracked=pr["n_tracked"],
                         dark=pr["n_dark"], crowded=pr["n_crowded"],
                         d2_windows=r["score"].get("n_observable_windows")))
    if not rows:
        print("nothing to rescore"); return
    d2 = np.array([x["d2"] for x in rows]); d4 = np.array([x["d4"] for x in rows])
    rho = spearmanr(d2, d4).correlation if len(rows) > 2 else float("nan")
    top2 = set(np.argsort(-d2)[:10]); top4 = set(np.argsort(-d4)[:10])
    md = ["# D2 designs rescored under D4 (probe visibility + isolation in linewidths)", "",
          "%d designs solved under D2 (cache), rescored without solver calls." % len(rows), "",
          "| | D2 | D4 |", "|---|---|---|",
          "| median objective (%% of fluid) | %.1f | %.1f |" % (np.median(d2), np.median(d4)),
          "| best objective | %.1f | %.1f |" % (d2.max(), d4.max()),
          "| windows counted, median | %s | %.0f |" % (
              "%.0f" % np.median([x["d2_windows"] for x in rows if x["d2_windows"] is not None])
              if any(x["d2_windows"] is not None for x in rows) else "-", np.median([x["tracked"] for x in rows])), "",
          "- Spearman rank correlation D2 vs D4: **%.2f**" % rho,
          "- top-10 overlap: %d of 10" % len(top2 & top4),
          "- windows lost under D4 (median per design): dark %.0f, crowded %.0f, of %.0f" % (
              np.median([x["dark"] for x in rows]), np.median([x["crowded"] for x in rows]),
              np.median([x["n_win"] for x in rows])), "",
          "## Top 10 under D4", "", "| eval | family | D2 | D4 | tracked / windows | dark | crowded |",
          "|---|---|---|---|---|---|---|"]
    for i in np.argsort(-d4)[:10]:
        x = rows[i]
        md.append("| %s | %s | %.1f | %.1f | %d / %d | %d | %d |" % (x["id"], x["family"], x["d2"], x["d4"],
                                                                 x["tracked"], x["n_win"], x["dark"], x["crowded"]))
    out = REPO / "results"; out.mkdir(exist_ok=True)
    (out / "D4_rescore.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (out / "D4_rescore.json").write_text(json.dumps(rows, indent=1))
    try:
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(5, 4.5))
        ax.scatter(d2, d4, s=12, alpha=0.6)
        lim = max(d2.max(), d4.max()) * 1.05
        ax.plot([0, lim], [0, lim], lw=0.8, color="grey")
        ax.set_xlabel("D2 objective (15 MHz rule), % of fluid"); ax.set_ylabel("D4 objective (visibility + linewidth), %")
        ax.set_title("Same designs, two trackability models (Spearman %.2f)" % rho, fontsize=9)
        fig.tight_layout(); fig.savefig(out / "D4_rescore.png", dpi=130)
    except Exception as e:
        print("plot skipped:", e)
    print("\n".join(md[:14]))


if __name__ == "__main__":
    main()
