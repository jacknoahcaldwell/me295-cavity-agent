r"""rescore_blob.py -- the zone-free blob-localizability score on every cached design (no solves).

    python -m analysis.rescore_blob [--cache DIR] [--limit N]
Writes results/blob_rescore.md and results/blob_rescore.json.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from cavity import localize

REPO = Path(__file__).resolve().parents[1]


def family(spec):
    s = spec["family"]
    if spec.get("features"):
        s += "+coax"
    if spec.get("features3d"):
        s += "+pin"
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default=str(REPO.parent / "me295-cavity-agent" / "cache" / "evals"))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default="blob_rescore")
    a = ap.parse_args()
    rows = []
    files = sorted(Path(a.cache).glob("*.json"))
    t0 = time.time()
    for j in files:
        npz = j.with_name(j.stem + "_w.npz")
        if not npz.exists():
            continue
        r = json.loads(j.read_text())
        if not r.get("ok"):
            continue
        z = np.load(npz)
        basis = dict(pts_mm=z["pts_mm"].astype(float), freq_GHz=z["freq_GHz"],
                     E=np.sqrt(np.maximum(z["w"].astype(float), 0))[:, :, None])
        vol = r["build"]["volume_mL"] * 1e3
        b = localize.blob_score(basis, vol, diagnostics=True)
        rows.append(dict(eval_id=r["eval_id"], brief=r["brief"], family=family(r["spec"]), spec=r["spec"],
                         volume_mL=r["build"]["volume_mL"], dof=r["score"]["dof"], **b))
        if a.limit and len(rows) >= a.limit:
            break
    (REPO / "results").mkdir(exist_ok=True)
    (REPO / "results" / (a.out + ".json")).write_text(json.dumps(rows, indent=0))
    keys = ("localizable_3d", "localizable_axial", "precise_3d", "ambiguous_3d", "ambiguous_axial")
    md = ["# Blob localizability of %d cached designs (no new solves, %.0f s)" % (len(rows), time.time() - t0), "",
          "ell = 10%% of the cube-root size (about %.1f mm at 150 mL); blob = ball of radius ell." %
          (0.1 * 150e3 ** (1 / 3)), "",
          "| family | n | localizable 3D: median (max) | localizable axial: median (max) | precise 3D | ambiguous 3D | ambiguous axial | old dof: median |",
          "|---|---|---|---|---|---|---|---|"]
    fams = sorted(set(x["family"] for x in rows))
    for f in fams:
        g = [x for x in rows if x["family"] == f]
        def m(k):
            v = np.array([x.get(k, 0.0) for x in g], float)
            return "%.3f (%.3f)" % (np.median(v), v.max())
        md.append("| %s | %d | %s | %s | %s | %s | %s | %.2f |" % (f, len(g), m("localizable_3d"), m("localizable_axial"),
                  m("precise_3d"), m("ambiguous_3d"), m("ambiguous_axial"), np.median([x["dof"] for x in g])))
    from scipy.stats import spearmanr
    v = np.array([x["volume_mL"] for x in rows]); d = np.array([x["dof"] for x in rows])
    la = np.array([x.get("localizable_axial", 0) for x in rows])
    md += ["", "Rank correlation with volume: old dof %+.2f, localizable axial %+.2f; between old dof and localizable axial %+.2f"
           % (spearmanr(v, d).statistic, spearmanr(v, la).statistic, spearmanr(d, la).statistic), "",
           "Top 5 by localizable 3D:", ""]
    for x in sorted(rows, key=lambda x: -x.get("localizable_3d", 0))[:5]:
        md.append("- %.3f 3D, %.3f axial, dof %.2f: %s %s; twins %s" % (x.get("localizable_3d", 0), x.get("localizable_axial", 0),
                  x["dof"], x["family"], json.dumps(x["spec"].get("params")), x.get("diagnostics", {}).get("twin_share_by_symmetry")))
    (REPO / "results" / (a.out + ".md")).write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
