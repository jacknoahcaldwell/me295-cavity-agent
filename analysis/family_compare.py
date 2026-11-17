r"""family_compare.py -- three ways to make a non-symmetric cavity, compared on brief D2 at an equal
solver budget (same optimizer, same seeds, 20 calls each):

    loft3     3 elliptical sections, offset and rotated (15 numbers)
    harmonic  cylinder with a low-order harmonic wall perturbation (15 numbers)
    posts3    symmetric frustum + 3 off-axis metal posts (14 numbers)

    python -m analysis.family_compare

Writes results/D3_family_compare.md, results/D3_family_curves.png, results/D3_family_gallery.png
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
FAMS = {"loft3": ("3-section loft", "tab:blue"), "harmonic": ("harmonic cylinder", "tab:orange"),
        "posts3": ("frustum + 3 posts", "tab:green")}


def load():
    out = {}
    for fam in FAMS:
        for mode in ("bo", "random"):
            rs = [json.loads(p.read_text()) for p in sorted(RUNS.glob("D2_%s_%s_s*/summary.json" % (mode, fam)))]
            if rs:
                out[(fam, mode)] = rs
    return out


def load_variants():
    """Labelled variant sets from run_remote.py --max-dofs: {(label, fam, mode): [summaries]}."""
    import re
    out = {}
    for p in sorted(RUNS.glob("D2cap*_*_s*/summary.json")):
        m = re.match(r"D2(cap\d+k)_(bo|random)_(\w+)_s\d+$", p.parent.name)
        if m and m.group(3) in FAMS:
            out.setdefault((m.group(1), m.group(3), m.group(2)), []).append(json.loads(p.read_text()))
    return out


def _too_large(rs):
    return sum(1 for r in rs for h in r["history"] if "mesh too large" in str(h.get("reason")))


def raised_cap_section(data):
    """Same seeds re-run with the mesh-size cap raised (a separate set; the tables above are the
    default cap).  Random search draws the same 20 designs at either cap, so that row is an exact
    pairing; Bayesian optimization diverges after the first design the default cap refused."""
    var = load_variants()
    if not var:
        return []
    md = ["", "## Raised mesh-size cap (separate set, not part of the comparison above)", "",
          "The default cap (260 000 unknowns) was sized for a 7.7 GB machine; a design above it is "
          "refused and scores 0. These runs repeat the same seeds on a larger machine with the cap "
          "raised. Random search draws the same 20 designs at either cap.", "",
          "| family | search | cap | seeds | best %: median (min-max) | per seed: default cap -> raised | "
          "failed evals | of which too large | default cap: failed / too large |",
          "|---|---|---|---|---|---|---|---|---|"]
    for (label, fam, mode), rs in sorted(var.items(), key=lambda kv: (kv[0][0], list(FAMS).index(kv[0][1]), kv[0][2])):
        base = {r["seed"]: r for r in data.get((fam, mode), [])}
        bests = [r["best_dof"] for r in rs]
        pairs = ", ".join("s%d %s -> %.1f" % (r["seed"], "%.1f" % base[r["seed"]]["best_dof"] if r["seed"] in base else "?",
                                              r["best_dof"]) for r in rs)
        fails = sum(1 for r in rs for h in r["history"] if not h["ok"])
        n_ev = sum(len(r["history"]) for r in rs)
        bs = [base[r["seed"]] for r in rs if r["seed"] in base]
        md.append("| %s | %s | %s | %d | %.1f (%.1f-%.1f) | %s | %d / %d | %d | %d / %d |" % (
            FAMS[fam][0], "Bayesian opt." if mode == "bo" else "random", label[3:], len(rs),
            np.median(bests), min(bests), max(bests), pairs, fails, n_ev, _too_large(rs),
            sum(1 for r in bs for h in r["history"] if not h["ok"]), _too_large(bs)))
    return md


def main():
    OUT.mkdir(exist_ok=True)
    data = load()
    md = ["# Which way of breaking symmetry localizes best? (brief D2, objective = % of the fluid "
          "localizable in 3D, 150 mL, 2 probes)", "",
          "Same optimizer, same seeds, 20 solver calls per run. Bounds of each family were sized so "
          "that 20-30 % of random draws pass the print audit.", "",
          "| family | search | seeds | best %: median (min-max) | per seed | failed evals | median run time (min) |",
          "|---|---|---|---|---|---|---|"]
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    for (fam, mode), rs in sorted(data.items(), key=lambda kv: (list(FAMS).index(kv[0][0]), kv[0][1])):
        name, col = FAMS[fam]
        bests = [r["best_dof"] for r in rs]
        fails = sum(1 for r in rs for h in r["history"] if not h["ok"])
        n_ev = sum(len(r["history"]) for r in rs)
        md.append("| %s | %s | %d | %.1f (%.1f-%.1f) | %s | %d / %d | %.0f |" % (
            name, "Bayesian opt." if mode == "bo" else "random", len(rs), np.median(bests), min(bests), max(bests),
            ", ".join("s%d %.1f" % (r["seed"], r["best_dof"]) for r in rs), fails, n_ev,
            np.median([r.get("wall_s", 0) for r in rs]) / 60))
        curves = np.array([r["best_so_far"] for r in rs])
        x = np.arange(1, curves.shape[1] + 1)
        ls = "-" if mode == "bo" else "--"
        for c in curves:
            ax.plot(x, c, color=col, alpha=0.2, lw=1, ls=ls)
        ax.plot(x, np.median(curves, axis=0), color=col, lw=2.2, ls=ls,
                label="%s, %s (median of %d)" % (name, "BO" if mode == "bo" else "random", len(rs)))
    ax.set_xlabel("solver calls")
    ax.set_ylabel("best % localizable in 3D so far")
    ax.set_title("Non-symmetric families at an equal budget (brief D2)")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(OUT / "D3_family_curves.png", dpi=140)
    plt.close(fig)

    # gallery: the best design of each family (any search, any seed)
    from analysis import geometry_figs as g
    from cavity import solid3d
    from cavity.briefs import brief_volume
    best = {}
    for (fam, mode), rs in data.items():
        for r in rs:
            if r["best"]["spec"] and (fam not in best or r["best_dof"] > best[fam][0]):
                best[fam] = (r["best_dof"], r["best"], "%s s%d" % (mode, r["seed"]))
    if best:
        fams = [f for f in FAMS if f in best]
        fig = plt.figure(figsize=(10, 3.6 * len(fams)))
        md += ["", "## Best design of each family", "", "| family | best % | from | design |", "|---|---|---|---|"]
        for i, fam in enumerate(fams):
            score, h, src = best[fam]
            ev = g.load_eval(REPO / "cache" / "evals", h.get("eval_id"))
            prof, posts, info, _ = solid3d.audit(h["spec"], brief_volume(h["spec"], "D2"))
            tips = g.probe_tips(prof, ev) if ev else []
            md.append("| %s | %.1f | %s | %s |" % (FAMS[fam][0], score, src, g.describe(h["spec"])))
            if g._is_loft(prof):
                g._loft_section(fig.add_subplot(len(fams), 3, 3 * i + 1), prof, tips, "%s: %.1f %%" % (FAMS[fam][0], score))
                g._loft_top(fig.add_subplot(len(fams), 3, 3 * i + 2), prof, tips)
                g._loft_3d(fig.add_subplot(len(fams), 3, 3 * i + 3, projection="3d"), prof, tips)
            else:
                g._section(fig.add_subplot(len(fams), 3, 3 * i + 1), prof, posts, tips, "%s: %.1f %%" % (FAMS[fam][0], score))
                g._top(fig.add_subplot(len(fams), 3, 3 * i + 2), prof, posts, tips)
                g._view3d(fig.add_subplot(len(fams), 3, 3 * i + 3, projection="3d"), prof, posts, tips)
        fig.tight_layout()
        fig.savefig(OUT / "D3_family_gallery.png", dpi=120)
        plt.close(fig)
    md += raised_cap_section(data)
    (OUT / "D3_family_compare.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
