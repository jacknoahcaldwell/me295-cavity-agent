r"""gallery.py -- pictures and a table of what a free-exploration round found.

    python -m freeform.gallery --run F1_free_s0        -> freeform/results/gallery/F1_free_s0/gallery.md + one PNG per concept
    python -m freeform.gallery                         every round under freeform/runs

The concepts are the ones the agent delivered (round_summary.json); for a round without a decision,
or with --top N, the best design of each of the N best structures in the ledger.  Each picture shows
the body from two sides and from above with the metal drawn in, and cross-sections at five heights.
Reads the round folder and the evaluation cache; no solver.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
OUT = HERE / "results" / "gallery"


def _layout(spec):
    from . import design, evaluate as fe, spec as spec_mod
    return design.layout(spec_mod.expand(spec), fe.BRIEF["volume_mL"], rules=fe.BRIEF["print_rules"])


def render(spec, path, title=""):
    """One PNG of a design as written."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    lay = _layout(spec)
    tb = lay.tb
    lo, hi = tb.bbox()
    fig = plt.figure(figsize=(13, 6.2))
    th = np.linspace(0, 2 * np.pi, 121)
    ys = np.linspace(tb.y_min, tb.y_max, 160)
    TH, Y = np.meshgrid(th, ys)
    Rr, C = tb.radius(TH, Y)
    X, Z = C[..., 0] + Rr * np.cos(TH), C[..., 1] + Rr * np.sin(TH)
    # metal as a cloud of points inside the primitives (inside the body only)
    g = [np.arange(lo[i], hi[i], 1.0) for i in range(3)]
    P = np.stack(np.meshgrid(*g, indexing="ij"), -1).reshape(-1, 3)
    P = P[tb.inside(P)]
    M = P[lay.inside_metal(P)] if lay.prims else np.zeros((0, 3))
    for k, (elev, azim, name) in enumerate(((12, -60, "side"), (12, 30, "other side"), (88, -90, "from above"))):
        ax = fig.add_subplot(2, 4, (1, 5) if k == 0 else (2, 6) if k == 1 else 3, projection="3d")
        ax.plot_surface(X, Z, Y, color="#8fb7d9", alpha=0.22, linewidth=0, rstride=4, cstride=4)
        for j in range(0, len(ys), 16):
            ax.plot(X[j], Z[j], Y[j], color="#3b6e9c", lw=0.5)
        for j in range(0, 121, 15):
            ax.plot(X[:, j], Z[:, j], Y[:, j], color="#3b6e9c", lw=0.4)
        if len(M):
            ax.scatter(M[::2, 0], M[::2, 2], M[::2, 1], s=3, color="#b5651d", alpha=0.6, linewidths=0)
        ax.view_init(elev=elev, azim=azim)
        r = float(max(hi[0] - lo[0], hi[2] - lo[2], hi[1] - lo[1])) / 2
        mid = (lo + hi) / 2
        ax.set_xlim(mid[0] - r, mid[0] + r); ax.set_ylim(mid[2] - r, mid[2] + r); ax.set_zlim(mid[1] - r, mid[1] + r)
        ax.set_box_aspect((1, 1, 1), zoom=1.75)
        ax.set_axis_off(); ax.set_title(name, fontsize=9)
    for k, t in enumerate((0.05, 0.3, 0.5, 0.7, 0.95)):                  # cross-sections
        ax = fig.add_subplot(2, 4, 4 if k < 2 else 7 if k < 4 else 8) if k in (0, 2, 4) else ax
        y = t * tb.H
        r, c = tb.radius(th, np.full(len(th), y))
        col = ["#1b4f72", "#2e86c1", "#7f8c8d", "#ca6f1e", "#922b21"][k]
        ax.plot(c[:, 0] + r * np.cos(th), c[:, 1] + r * np.sin(th), color=col, lw=1.4, label="t = %.2f" % t)
        if len(M):
            m = M[np.abs(M[:, 1] - y) < 0.6]
            ax.scatter(m[:, 0], m[:, 2], s=4, color=col, alpha=0.5, linewidths=0)
        ax.set_aspect("equal"); ax.legend(fontsize=7, loc="upper right"); ax.tick_params(labelsize=6)
        ax.set_xlabel("x (mm)", fontsize=7); ax.set_ylabel("z (mm)", fontsize=7)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return lay


def concepts_of(rdir, top=None):
    """[(name, idea, evidence, history row)] for a round."""
    led = json.loads((rdir / "ledger.json").read_text())
    solved = {h["eval_id"]: h for h in led["history"] if h.get("dof") is not None}
    rs = json.loads((rdir / "round_summary.json").read_text()) if (rdir / "round_summary.json").exists() else {}
    out = []
    if not top and (rs.get("decision") or {}).get("concepts"):
        for c in rs["decision"]["concepts"]:
            if c.get("eval_id") in solved:
                out.append((c.get("name", ""), c.get("idea", ""), c.get("evidence", ""), solved[c["eval_id"]]))
        return out, rs, led
    best = {}
    for h in solved.values():
        if h.get("structure") not in best or h["dof"] > best[h["structure"]]["dof"]:
            best[h.get("structure")] = h
    for h in sorted(best.values(), key=lambda h: -h["dof"])[:top or 6]:
        out.append((h.get("structure") or "", "", "", h))
    return out, rs, led


def gallery(run, top=None):
    from . import evaluate as fe
    rdir = RUNS / run
    cons, rs, led = concepts_of(rdir, top)
    out = OUT / run
    out.mkdir(parents=True, exist_ok=True)
    used = sum(1 for h in led["history"] if h["charged"])
    rb = json.loads((rdir / "robust.json").read_text()) if (rdir / "robust.json").exists() else {}
    tol = rb.get("designs") or {}

    def copies(h):
        d = tol.get(h["eval_id"])
        if not d:
            return "-", "-"
        cs = [("%.1f" % c["objective"]) if c["objective"] is not None else "failed" for c in d["copies"]]
        return ("%.1f (%s)" % (d["mean"], "%.1f" % d["min"]) if d["mean"] is not None else "all failed"), ", ".join(cs)
    L = ["# Free exploration: %s" % run, "",
         "Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; "
         "localization performance is model-only. %d of %d solver calls used, %d designs solved, %d structures tried%s." % (
             used, led["budget"], sum(1 for h in led["history"] if h.get("dof") is not None),
             len({h.get("structure") for h in led["history"]}),
             ", cost $%.2f" % rs["cost_usd"] if rs.get("cost_usd") else ""), ""]
    if (rs.get("decision") or {}).get("summary"):
        L += ["**Agent's summary.** " + rs["decision"]["summary"], "", "**Lessons.** " + rs["decision"].get("lessons", ""), "",
              "Decision check: %s%s" % ((rs.get("validator") or {}).get("verdict"), "" if not (rs.get("validator") or {}).get("errors")
                                        else " (" + "; ".join(rs["validator"]["errors"]) + ")"), ""]
    if tol:
        L += ["Print-tolerance copies: every dimension moved by about %.2f mm, %d copies per design (`freeform/post.py`). "
              "The mean of the solved copies, the lowest in brackets." % (rb.get("tol_mm", 0.15), rb.get("copies", 0)), ""]
    L += ["| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |",
          "|---|---|---|---|---|---|---|---|"]
    for i, (name, idea, ev, h) in enumerate(cons, 1):
        L.append("| %d | %s | %.1f | %s | %s | %s | %s | %s |" % (i, name, h["dof"], "%.1f" % h["nominal"] if h.get("nominal") is not None else "-",
                                                              copies(h)[0], h.get("n_trackable"), h.get("structure"), h.get("call")))
    best = max((h for h in led["history"] if h.get("dof") is not None), key=lambda h: h["dof"], default=None)
    if best is not None and best["eval_id"] not in {h["eval_id"] for _, _, _, h in cons}:
        L += ["", "Round best (not among the concepts): %s, objective %.1f, tolerance copies %s, %s." % (
            best["eval_id"], best["dof"], copies(best)[0], best.get("structure"))]
    for i, (name, idea, ev, h) in enumerate(cons, 1):
        png = "%02d_%s.png" % (i, h["eval_id"])
        res = None
        p = Path(led.get("cache") or fe.CACHE_DIR) / ("%s.json" % h["eval_id"])
        if p.exists():
            res = json.loads(p.read_text())
        lay = render(h["spec"], out / png, "%s  (objective %.1f, eval %s)" % (name, h["dof"], h["eval_id"]))
        pc = (res or {}).get("print_check") or {}
        L += ["", "## %d. %s" % (i, name), "", "![%s](%s)" % (name, png), ""]
        if idea:
            L += ["**Idea.** " + idea, ""]
        if ev:
            L += ["**Evidence (agent).** " + ev, ""]
        L += ["Objective %.2f (nominal %s), %s tracked lines, %s unknowns. Body scaled by %.3f: %.0f mm long, radii %.1f-%.1f mm, "
              "centreline wander %.1f mm, sharpest wall crease %.1f mm; %.1f mL of metal in %d solids. Print check: overhang %s mm2 "
              "(wall %s mm2), air trapped %s mL, not draining %s mL." % (
                  h["dof"], h.get("nominal"), h.get("n_trackable"), h.get("n_dofs"), lay.info["scale"], lay.info["length_mm"],
                  lay.info["r_min_mm"], lay.info["r_max_mm"], lay.info["wander_mm"], lay.info["sharpest_crease_mm"], lay.info["metal_mL"],
                  lay.info["n_prims"], pc.get("overhang_worst_mm2"), pc.get("wall_overhang_worst_mm2"), pc.get("air_trap_mL"),
                  pc.get("undrained_mL")), "",
              "Tolerance copies: %s." % copies(h)[1], "",
              "<details><summary>design as written</summary>", "", "```json", json.dumps(h["spec"]), "```", "", "</details>"]
    (out / "gallery.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote %s (%d concepts)" % (out / "gallery.md", len(cons)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", default=None)
    ap.add_argument("--top", type=int, default=None, help="ignore the agent's concepts: the best design of the N best structures")
    ap.add_argument("--suffix", default=None, help="(ignored; the link worker passes it)")
    ap.add_argument("--no-post", action="store_true", help="do not make the print-tolerance copies of a finished round")
    ap.add_argument("--copies", type=int, default=6)
    a = ap.parse_args()
    if a.run and not a.no_post and (RUNS / a.run / "summary.json").exists() and not (RUNS / a.run / "robust.json").exists():
        try:                                                      # the link worker calls this when a round ends
            from . import post
            post.tolerance_for_run(a.run, copies=a.copies)
        except Exception as e:                                    # noqa: BLE001  (never at the price of the gallery)
            print("tolerance copies not made: %r" % (e,))
    runs = [a.run] if a.run else sorted(p.parent.name for p in RUNS.glob("F1_*/ledger.json"))
    for r in runs:
        if (RUNS / r / "ledger.json").exists():
            gallery(r, a.top)


if __name__ == "__main__":
    main()
