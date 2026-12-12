r"""preview_cached.py -- geometry pictures of every design already solved under a brief (from the
evaluation cache, no solver calls), sorted by objective, plus a one-scale gallery.

    python -m analysis.preview_cached D2 [--family loft]

Writes results/<brief>_preview/*.png and results/<brief>_preview_gallery.png
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from analysis import geometry_figs as g
from cavity import solid3d
from cavity.briefs import BRIEFS, brief_volume
from cavity.forecast import objective

REPO = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("brief")
    ap.add_argument("--family", default=None)
    a = ap.parse_args()
    out = REPO / "results" / ("%s_preview" % a.brief)
    out.mkdir(parents=True, exist_ok=True)
    items = []
    for j in sorted((REPO / "cache" / "evals").glob("*.json")):
        r = json.loads(j.read_text())
        if not r.get("ok") or r.get("brief") != a.brief:
            continue
        if a.family and r["spec"]["family"] != a.family:
            continue
        items.append(r)
    items.sort(key=lambda r: -objective(r["score"]))
    built = []
    for k, r in enumerate(items):
        from cavity.briefs import print_rules
        prof, posts, info, issues = solid3d.audit(r["spec"], brief_volume(r["spec"], a.brief), rules=print_rules(a.brief))
        tips = g.probe_tips(prof, r) if BRIEFS[a.brief].get("probes") else []
        sc = r["score"]
        blob = sc.get("blob") or {}
        head = "objective %.1f%% localizable in 3D | %d trackable modes | dof %.2f | %.0f mL, length %.0f mm" % (
            objective(sc), sc["n_trackable_windows"], sc["dof"], info["volume_mL"], info["length_mm"]) \
            if "objective" in sc else "dof %.2f" % sc["dof"]
        twins = ((r.get("diagnostics") or {}).get("blob") or {}).get("twin_share_by_symmetry")
        fig = plt.figure(figsize=(10, 4.4))
        fig.suptitle("%s\n%s%s" % (head, g.describe(r["spec"]), ("\ntwins: %s" % twins) if twins else ""), fontsize=8)
        if g._is_loft(prof):
            g._loft_section(fig.add_subplot(1, 3, 1), prof, tips, "cross-section")
            g._loft_top(fig.add_subplot(1, 3, 2), prof, tips)
            g._loft_3d(fig.add_subplot(1, 3, 3, projection="3d"), prof, tips)
        else:
            g._section(fig.add_subplot(1, 3, 1), prof, posts, tips, "axial cross-section")
            g._top(fig.add_subplot(1, 3, 2), prof, posts, tips)
            g._view3d(fig.add_subplot(1, 3, 3, projection="3d"), prof, posts, tips)
        fig.tight_layout()
        fig.savefig(out / ("%02d_%s_%s.png" % (k, r["spec"]["family"], r["eval_id"])), dpi=130)
        plt.close(fig)
        built.append((r, prof))
    if not built:
        print("nothing cached for", a.brief); return
    n = len(built); ncol = min(n, 6); nrow = int(np.ceil(n / ncol))
    fig = plt.figure(figsize=(3.2 * ncol, 3.4 * nrow))
    for i, (r, prof) in enumerate(built):
        ax = fig.add_subplot(nrow, ncol, i + 1, projection="3d")
        if g._is_loft(prof):
            g._loft_3d(ax, prof, g.probe_tips(prof, r))
        else:
            g._view3d(ax, prof, [], g.probe_tips(prof, r))
        ax.set_title("%.1f%%  %s" % (objective(r["score"]), r["spec"]["family"]), fontsize=8)
    fig.suptitle("Brief %s: every solved design so far, sorted by objective" % a.brief, fontsize=9)
    fig.tight_layout()
    fig.savefig(REPO / "results" / ("%s_preview_gallery.png" % a.brief), dpi=130)
    print("drew %d designs -> %s" % (n, out))


if __name__ == "__main__":
    main()
