r"""predict_check.py -- how good is the first-order predictor (cavity/predict.py)?

Solves a few base designs and the same designs with ONE more primitive (brief D6), then compares
the predicted mode shifts (from the base's cached fields, no solver) with the solved ones.

    python -m analysis.predict_check            about 12 solves, 1-2 min each
    python -m analysis.predict_check --report   rebuild the report from what is cached

-> results/D6_predict_check.md / .json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import cavity.evaluate as ev                      # noqa: E402
from cavity import open3d, predict               # noqa: E402
from cavity.briefs import BRIEFS, print_rules    # noqa: E402
from cavity.forecast import F_BAND_GHZ           # noqa: E402

BODY = {"family": "frustum", "params": {"r_bot": 30.0, "r_top": 24.0}}


def rod(a, b, r, rb=None):
    return {"type": "rod", "a": a, "b": b, "ra": r, "rb": r if rb is None else rb}


BASES = {
    "A": [rod([0, 0.5, 0], [0.5, 0.5, 0], 3), rod([0.15, 1.0, 40], [0.75, 0.3, 55], 3, 2.5)],
    "B": [rod([1, 0.5, 90], [0.5, 0.5, 90], 3), {"type": "plate", "a": [0.25, 1.1, 200], "b": [0.6, 1.1, 200],
                                                "width": 21, "thick": 3}],
}
ADDS = {
    "A": {"wall bump r6": {"type": "bump", "c": [0.5, 1.0, 120], "r": 6},
          "standing rod r3": rod([0, 0.5, 200], [0.35, 0.5, 200], 3),
          "hanging rod r3": rod([1, 0.55, 270], [0.6, 0.55, 270], 3),
          "wall fin": {"type": "plate", "a": [0.3, 1.1, 300], "b": [0.6, 1.1, 300], "width": 21, "thick": 3},
          "small bump r4": {"type": "bump", "c": [0.75, 1.0, 250], "r": 4}},
    "B": {"wall bump r6": {"type": "bump", "c": [0.3, 1.0, 300], "r": 6},
          "standing rod r3": rod([0, 0.5, 0], [0.4, 0.5, 0], 3),
          "tilted rod": rod([0.15, 1.0, 320], [0.7, 0.35, 335], 3, 2.5),
          "standing rod r4": rod([0, 0.45, 150], [0.3, 0.45, 150], 4),
          "bottom cut 15 deg": {"type": "cut", "end": "bottom", "t": 0.05, "tilt_deg": 15, "toward_deg": 30}},
}


def solve(metal):
    return ev.evaluate(dict(BODY, metal=metal), "D6")


def compare(base_res, add, full_res):
    F = predict.load(base_res["eval_id"], ev.CACHE_DIR)
    mask, _ = predict._mask(F, add)
    f0 = np.sort(F["f"])
    f1 = np.sort(np.asarray(full_res["freq_below_band_GHz"] + full_res["freq_GHz"], float))
    n = min(len(f0), len(f1))
    inb = (f0[:n] >= F_BAND_GHZ[0]) & (f0[:n] <= F_BAND_GHZ[1] - 0.15)        # the top of the list may be cut differently
    act = (f1[:n] - f0[:n])[inb] * 1e3
    raw = (predict.shifted(F, mask, gain=1.0)[:n] - f0[:n])[inb] * 1e3
    naive = np.array([0.5 * F["dV"] * (np.sum(F["H"][j][mask].astype(float) ** 2) - np.sum(F["E"][j][mask].astype(float) ** 2))
                      for j in np.argsort(F["f"])])[:n][inb] * f0[:n][inb] * 1e3
    gain = float(np.sum(raw * act) / max(np.sum(raw * raw), 1e-12))
    big = np.abs(act) > 5.0
    return dict(metal_mL=round(float(mask.sum()) * F["dV"] / 1e3, 3), n_modes=int(inb.sum()),
                actual_med=round(float(np.median(np.abs(act))), 1), actual_max=round(float(np.abs(act).max()), 1),
                corr=round(float(np.corrcoef(raw, act)[0, 1]), 3), gain=round(gain, 2),
                rms_raw=round(float(np.sqrt(np.mean((raw - act) ** 2))), 1),
                rms_fit=round(float(np.sqrt(np.mean((gain * raw - act) ** 2))), 1),
                rms_zero=round(float(np.sqrt(np.mean(act ** 2))), 1),
                corr_diag_only=round(float(np.corrcoef(naive, act)[0, 1]), 3),
                sign_ok=int(np.sum(np.sign(raw[big]) == np.sign(act[big]))), n_big=int(big.sum()),
                pred_MHz=[round(float(x), 1) for x in raw], actual_MHz=[round(float(x), 1) for x in act])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--report", action="store_true", help="no new solves: only what is already cached")
    a = ap.parse_args()
    rules, vol, rows = print_rules("D6"), float(BRIEFS["D6"]["volume_mL"]), []
    for b, base in BASES.items():
        todo = {"base": base, **{k: base + [v] for k, v in ADDS[b].items()}}
        res = {}
        for name, metal in todo.items():
            spec = dict(BODY, metal=metal)
            if a.report and not (Path(ev.CACHE_DIR) / (ev.eval_key(spec, "D6") + ".json")).exists():
                continue
            issues = open3d.layout(spec, vol, rules).issues if name != "base" and not a.report else []
            if issues:
                print("%s + %s: not printable, skipped (%s)" % (b, name, issues[0][:80]), flush=True)
                continue
            r = solve(metal)
            print("%s %-18s ok=%s %s %.0f s" % (b, name, r["ok"], (r.get("reason") or "")[:60], r.get("seconds", 0)), flush=True)
            if r["ok"]:
                res[name] = r
        if "base" not in res:
            continue
        for name in ADDS[b]:
            if name in res:
                rows.append(dict(base=b, add=name, **compare(res["base"], ADDS[b][name], res[name])))
    out = REPO / "results"
    out.mkdir(exist_ok=True)
    (out / "D6_predict_check.json").write_text(json.dumps(rows, indent=1))
    if not rows:
        print("nothing to report")
        return
    P = np.concatenate([r["pred_MHz"] for r in rows]); A = np.concatenate([r["actual_MHz"] for r in rows])
    g = float(np.sum(P * A) / np.sum(P * P))
    L = ["# D6: the first-order predictor against real solves", "",
         "Each row: a solved base design, one primitive added, the pair solved again. Predicted shifts come from "
         "the base's cached fields (`cavity/predict.py`, gain 1); actual shifts are solved minus base, mode by mode "
         "in frequency order, in-band modes only. The solved body is re-sized to keep the fluid volume; the "
         "prediction allows for that with a uniform shift.", "",
         "| base | added | metal mL | modes | actual shift, median / max MHz | correlation | best gain | rms error MHz: gain 1 / best gain / predicting no change | sign right (shifts over 5 MHz) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append("| %s | %s | %.2f | %d | %.1f / %.1f | %.2f | %.2f | %.1f / %.1f / %.1f | %d of %d |" % (
            r["base"], r["add"], r["metal_mL"], r["n_modes"], r["actual_med"], r["actual_max"], r["corr"], r["gain"],
            r["rms_raw"], r["rms_fit"], r["rms_zero"], r["sign_ok"], r["n_big"]))
    big = np.abs(A) > 5.0
    L += ["", "All %d mode shifts together: correlation %.2f, best single gain %.2f, rms error %.1f MHz at gain 1 and "
          "%.1f MHz at that gain (predicting no change: %.1f MHz); sign right on %d of %d shifts over 5 MHz."
          % (len(A), float(np.corrcoef(P, A)[0, 1]), g, float(np.sqrt(np.mean((P - A) ** 2))),
             float(np.sqrt(np.mean((g * P - A) ** 2))), float(np.sqrt(np.mean(A ** 2))),
             int(np.sum(np.sign(P[big]) == np.sign(A[big]))), int(big.sum())),
          "(The pooled figures are dominated by the cut, which is far outside first order.)", "",
          "## By kind of primitive", "",
          "| kind | pairs | correlation (mean) | best gain (range) | sign right (shifts over 5 MHz) | verdict |", "|---|---|---|---|---|---|"]
    kinds = [("wall bump", lambda n: "bump" in n, "good for ranking"), ("wall fin", lambda n: "fin" in n, "usable for ranking"),
             ("rod", lambda n: "rod" in n, "not reliable: solve it"), ("cut", lambda n: "cut" in n, "not reliable: solve it")]
    for kind, pick, verdict in kinds:
        R = [r for r in rows if pick(r["add"])]
        if R:
            L.append("| %s | %d | %.2f | %.2f - %.2f | %d of %d | %s |" % (
                kind, len(R), float(np.mean([r["corr"] for r in R])), min(r["gain"] for r in R), max(r["gain"] for r in R),
                sum(r["sign_ok"] for r in R), sum(r["n_big"] for r in R), verdict))
    L += ["", "Mean correlation per pair when each mode is given only its own Slater integral (no mixing between "
          "modes): %.2f; with mixing: %.2f." % (float(np.mean([r["corr_diag_only"] for r in rows])),
                                                float(np.mean([r["corr"] for r in rows]))),
          "", "Why rods fail: a rod of 20-35 mm is a quarter-wave resonator inside the band (oil, 2-6 GHz). It moves "
          "modes by 100-200 MHz, sometimes upward where first order says downward, and can bring an extra line into "
          "the band (the number of modes in the list changed in 4 of the 6 rod and cut pairs).", ""]
    (out / "D6_predict_check.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L[4:]))


if __name__ == "__main__":
    main()
