r"""rescore_scale.py -- does the score reward size?  Re-score every cached D0 design (no solves).

For each cached evaluation (energy weights + frequencies are stored), recompute the score with
absolute 6 mm slabs (D0) and with K scale-relative slabs (axial_rel), and report the rank
correlation of each score with fluid volume, plus what the best designs look like under each.

    python -m analysis.rescore_scale [--cache DIR]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from cavity import forecast

REPO = Path(__file__).resolve().parents[1]


def load(cache):
    out = []
    for j in sorted(Path(cache).glob("*.json")):
        npz = j.with_name(j.stem + "_w.npz")
        if not npz.exists():
            continue
        r = json.loads(j.read_text())
        if not r.get("ok") or r.get("brief") != "D0":
            continue
        z = np.load(npz)
        basis = dict(pts_mm=z["pts_mm"].astype(float), freq_GHz=z["freq_GHz"],
                     E=np.sqrt(np.maximum(z["w"].astype(float), 0))[:, :, None])
        out.append((r, basis, float(z["ymid"])))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default=str(REPO.parent / "me295-cavity-agent" / "cache" / "evals"))
    a = ap.parse_args()
    data = load(a.cache)
    vol = np.array([r["spec"].get("volume_mL", np.nan) for r, _, _ in data])
    tier2 = np.array([bool(r["spec"].get("features3d")) for r, _, _ in data])
    fam = [r["spec"]["family"] + ("+coax" if r["spec"].get("features") else "") +
           ("+pin" if r["spec"].get("features3d") else "") for r, _, _ in data]
    variants = [("axial 6 mm (D0)", dict(zones="axial"))] + \
               [("axial_rel K=%d" % k, dict(zones="axial_rel", n_rel=k)) for k in (12, 16, 24, 32)]
    lines = ["# Does the score reward cavity size?  %d cached D0 designs re-scored (no new solves)" % len(data),
             "", "Spearman rank correlation with fluid volume (1 = bigger always scores higher), "
             "and the top-5 designs' median volume.", "",
             "| score | rho(volume) | rho, revolved only | median vol of top 5 (mL) | best design |",
             "|---|---|---|---|---|"]
    res = {}
    for name, kw in variants:
        d = np.array([forecast.localization_score(b, ym, diagnostics=False, **kw)["dof"] for _, b, ym in data])
        res[name] = d
        top = np.argsort(-d)[:5]
        rho = spearmanr(vol, d).statistic
        rho_rev = spearmanr(vol[~tier2], d[~tier2]).statistic
        ib = int(top[0])
        lines.append("| %s | %+.2f | %+.2f | %.0f | %.2f (%s, %.0f mL) |" % (
            name, rho, rho_rev, np.median(vol[top]), d[ib], fam[ib], vol[ib]))
    # binned view: mean score per volume bin
    bins = [100, 140, 180, 220, 251]
    lines += ["", "Mean score by volume bin:", "", "| score | " + " | ".join("%d-%d mL" % (lo, hi) for lo, hi in zip(bins, bins[1:])) + " |",
              "|---|" + "---|" * (len(bins) - 1)]
    for name, d in res.items():
        cells = []
        for lo, hi in zip(bins, bins[1:]):
            m = (vol >= lo) & (vol < hi)
            cells.append("%.2f (n=%d)" % (d[m].mean(), m.sum()) if m.any() else "-")
        lines.append("| %s | %s |" % (name, " | ".join(cells)))
    out = REPO / "results" / "scale_bias.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
