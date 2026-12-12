r"""geometry_figs.py -- pictures of the best design of every run (no solver calls: build only).

For every baseline run, agent round (agent best and its control) and structural arm under
<runs>, the best design is rebuilt from its spec and drawn as
  * an axial cross-section (the cut through the cavity axis and the first off-axis pin),
  * a top view (wall radii, port, pins, probe holes),
  * a 3D view of the fluid volume (the wall surface of revolution plus the pins),
with the score and, for briefs with probes, the chosen probe pair marked.  A gallery puts
every cross-section side by side on one scale, sorted by score.

    python -m analysis.geometry_figs D1                       # this worktree's runs/
    python -m analysis.geometry_figs D0 --runs ..\me295-cavity-agent\runs --cache ..\me295-cavity-agent\cache\evals

Writes results/geometry/<brief>/*.png, results/<brief>_gallery.png, results/<brief>_geometry.md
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
from matplotlib.patches import Circle, Polygon, Rectangle

from cavity import probes, solid3d
from cavity.briefs import BRIEFS, brief_volume
from cavity.geometry import STUB_LEN

REPO = Path(__file__).resolve().parents[1]
FLUID = "#9ecae1"
METAL = "#636363"
PROBE = "#d62728"


def collect(runs, brief):
    """[(label, kind, spec, dof, n_res, eval_id)] best design per run."""
    out = []
    for p in sorted(runs.glob(brief + "_*_s*/summary.json")):
        if re.fullmatch(brief + r"_(bo|random)_[a-z0-9]+_s\d+", p.parent.name):
            s = json.loads(p.read_text())
            b = s["best"]
            out.append(("%s s%d" % ("optimizer" if s["mode"] == "bo" else "random", s["seed"]), "baseline",
                        b["spec"], b.get("dof"), b.get("n_resolvable"), b.get("eval_id")))
    for p in sorted(runs.glob(brief + "_*_agent_*/round_summary.json")):
        r = json.loads(p.read_text())
        seed = re.search(r"_s(\d+)_agent_", r["run_id"]).group(1)
        tag = r["run_id"].split("_agent_")[-1]
        ab = r.get("agent_best")
        if ab:
            out.append(("agent %s (%s/%s) s%s" % (tag, r.get("prompt_version", "v1"), r.get("variant", "full"), seed),
                        "agent", ab["spec"], ab.get("dof"), ab.get("n_resolvable"), ab.get("eval_id")))
        cb = r.get("control_best")
        if cb:
            out.append(("control for %s s%s" % (tag, seed), "control", cb["spec"], cb.get("dof"),
                        cb.get("n_resolvable"), cb.get("eval_id")))
    for p in sorted(runs.glob(brief + "_bo_*_s*_*/arm_summary.json")):
        a = json.loads(p.read_text())
        seed = re.search(r"_s(\d+)_", a["run_id"]).group(1)
        b = a["best"]
        out.append(("%s arm s%s (%s)" % (a["arm"], seed, b.get("family", a.get("family"))), "arm",
                    b["spec"], b.get("dof"), b.get("n_resolvable"), b.get("eval_id")))
    return out


# ------------------------------------------------------------------ lofts (tier 3)
def _is_loft(prof):
    return hasattr(prof, "sections")


def _loft_xcut(lf, ny=300):
    """Left/right wall of the cut through the x-y plane (z = 0): (ys, x_left, x_right)."""
    ys = np.linspace(lf.ymin, lf.ymax, ny)
    xl, xr = [], []
    for y in ys:
        p = lf.slice(y)
        xs = []
        for (x0, z0), (x1, z1) in zip(p, np.roll(p, -1, axis=0)):
            if (z0 <= 0 <= z1 or z1 <= 0 <= z0) and z0 != z1:
                xs.append(x0 + (x1 - x0) * (0 - z0) / (z1 - z0))
        xl.append(min(xs) if xs else np.nan)
        xr.append(max(xs) if xs else np.nan)
    return ys, np.array(xl), np.array(xr)


def _loft_section(ax, lf, tips, title, lim=None):
    ys, xl, xr = _loft_xcut(lf)
    ax.fill_betweenx(ys, xl, xr, color=FLUID, lw=0)
    ax.plot(xl, ys, "k", lw=0.9)
    ax.plot(xr, ys, "k", lw=0.9)
    for y, p in lf.rings[2:-2]:
        ax.axhline(y, color="k", lw=0.3, ls=":")
    for tp in tips:
        if tp["kind"] == "wall":
            x, xi = tp["r_wall"] * np.cos(tp["t"]), (tp["r_wall"] - tp["depth"]) * np.cos(tp["t"])
            ax.plot([x * 1.25, xi], [tp["y"], tp["y"]], color=PROBE, lw=2.2)
            ax.plot(xi, tp["y"], "o", color=PROBE, ms=3)
        else:
            d = -1 if tp["end"] == "bottom" else 1
            ax.plot([0, 0], [tp["y"] + d * (STUB_LEN + 6), tp["y"]], color=PROBE, lw=2.2)
    ax.set_aspect("equal")
    ax.set_title(title + (" (cut at z = 0; dotted: section heights)" if title else ""), fontsize=8)
    ax.tick_params(labelsize=6)
    if lim:
        ax.set_xlim(-lim[0], lim[0])
        ax.set_ylim(-lim[1], lim[1])


def _loft_top(ax, lf, tips):
    cmap = plt.get_cmap("viridis")
    secs = lf.rings[2:-2]
    big = max(np.linalg.norm(p, axis=1).max() for _, p in secs)
    for i, (y, p) in enumerate(secs):
        c = cmap(i / max(len(secs) - 1, 1))
        ax.add_patch(Polygon(p, closed=True, fc="none", ec=c, lw=1.6, label="section %d (y=%.0f)" % (i, y)))
    ax.add_patch(Circle((0, 0), 3.0, fc="white", ec="k", lw=0.6))
    ax.plot(0, 0, "k+", ms=6)
    for tp in tips:
        if tp["kind"] == "wall":
            c, s = np.cos(tp["t"]), np.sin(tp["t"])
            ax.plot([big * 1.25 * c, (tp["r_wall"] - tp["depth"]) * c],
                    [big * 1.25 * s, (tp["r_wall"] - tp["depth"]) * s], color=PROBE, lw=2)
    lim = big * 1.35
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    ax.legend(fontsize=5, loc="lower right")
    ax.set_title("top view: the sections (+ = print axis)", fontsize=8)
    ax.tick_params(labelsize=6)


def _loft_3d(ax, lf, tips):
    ys = np.linspace(lf.ymin, lf.ymax, 90)
    P = np.array([lf.slice(y) for y in ys])
    P = np.concatenate([P, P[:, :1]], axis=1)
    Y = np.repeat(ys[:, None], P.shape[1], axis=1)
    ax.plot_surface(P[..., 0], P[..., 1], Y, color=FLUID, alpha=0.4, linewidth=0, shade=True)
    for tp in tips:
        if tp["kind"] == "wall":
            c, s = np.cos(tp["t"]), np.sin(tp["t"])
            ax.plot([tp["r_wall"] * 1.3 * c, (tp["r_wall"] - tp["depth"]) * c],
                    [tp["r_wall"] * 1.3 * s, (tp["r_wall"] - tp["depth"]) * s], [tp["y"], tp["y"]],
                    color=PROBE, lw=2.5)
    m = max(np.abs(P).max(), (lf.ymax - lf.ymin) / 2)
    ax.set_xlim(-m, m)
    ax.set_ylim(-m, m)
    ax.set_zlim(lf.ymin, lf.ymin + 2 * m)
    ax.set_box_aspect((1, 1, 1))
    ax.set_axis_off()
    ax.view_init(elev=18, azim=-60)
    ax.set_title("3D (fluid volume)", fontsize=8)


def probe_tips(prof, ev):
    """Probe tip positions (x, y, z) of the chosen pair, from the evaluation's diagnostics."""
    pr = ((ev or {}).get("diagnostics") or {}).get("probes") or {}
    if _is_loft(prof):
        lo, hi = prof.ymin + STUB_LEN, prof.ymax - STUB_LEN
        tips = []
        for lab in pr.get("pair", []):
            if lab.get("kind") == "wall":
                y = lo + lab["height_frac"] * (hi - lo)
                tips.append(dict(kind="wall", y=y, r_wall=prof.wall_distance(y, lab["angle_deg"]),
                                 t=np.radians(lab["angle_deg"]), depth=probes.DEPTH_MM))
            elif lab.get("kind") == "end":
                tips.append(dict(kind="end", end=lab["end"], y=lo if lab["end"] == "bottom" else hi))
        return tips
    v = np.asarray(prof, float)
    lo, hi = v[:, 1].min() + STUB_LEN, v[:, 1].max() - STUB_LEN
    tips = []
    for lab in pr.get("pair", []):
        if lab.get("kind") == "wall":
            y = lo + lab["height_frac"] * (hi - lo)
            r = probes.outer_radius(v, y)
            t = np.radians(lab["angle_deg"])
            tips.append(dict(kind="wall", y=y, r_wall=r, t=t, depth=probes.DEPTH_MM))
        elif lab.get("kind") == "end":
            tips.append(dict(kind="end", end=lab["end"], y=lo if lab["end"] == "bottom" else hi))
    return tips


def _section(ax, prof, posts, tips, title, lim=None):
    v = np.asarray(prof, float)
    # fluid half-sections, mirrored; the polygon is the fluid region of the (r, y) half plane
    for sgn in (1, -1):
        ax.add_patch(Polygon(np.c_[sgn * v[:, 0], v[:, 1]], closed=True, fc=FLUID, ec="none"))
        # outline = every edge except the ones lying on the axis (r = 0), which are not walls
        for (r0, y0), (r1, y1) in zip(v, np.roll(v, -1, axis=0)):
            if r0 > 1e-9 or r1 > 1e-9:
                ax.plot([sgn * r0, sgn * r1], [y0, y1], color="k", lw=0.9)
    # off-axis pins cut by the section plane through the first pin (others are drawn dashed)
    th0 = np.arctan2(posts[0]["cz"], posts[0]["cx"]) if posts else 0.0
    for i, pg in enumerate(posts):
        th = np.arctan2(pg["cz"], pg["cx"])
        x = np.hypot(pg["cx"], pg["cz"]) * np.cos(th - th0)
        y0 = pg["y_bot"] if pg["end"] == "bottom" else pg["y_top"] - pg["L"]
        if pg["end"] == "top" and pg["tip"] > 0:
            poly = [(x - pg["r"], pg["y_top"]), (x + pg["r"], pg["y_top"]), (x + pg["r"], y0 + pg["tip"]),
                    (x, y0), (x - pg["r"], y0 + pg["tip"])]
        else:
            poly = [(x - pg["r"], y0), (x + pg["r"], y0), (x + pg["r"], y0 + pg["L"]), (x - pg["r"], y0 + pg["L"])]
        ax.add_patch(Polygon(poly, closed=True, fc=METAL if i == 0 or abs(np.sin(th - th0)) < 1e-6 else "none",
                             ec="k", lw=0.8, ls="-" if abs(np.sin(th - th0)) < 1e-6 else "--"))
    for tp in tips:
        if tp["kind"] == "wall":
            x = tp["r_wall"] * np.cos(tp["t"] - th0)
            xi = (tp["r_wall"] - tp["depth"]) * np.cos(tp["t"] - th0)
            ax.plot([x * 1.25, xi], [tp["y"], tp["y"]], color=PROBE, lw=2.2, solid_capstyle="butt")
            ax.plot(xi, tp["y"], "o", color=PROBE, ms=3)
        else:
            d = -1 if tp["end"] == "bottom" else 1
            ax.plot([0, 0], [tp["y"] + d * (STUB_LEN + 6), tp["y"]], color=PROBE, lw=2.2)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=8)
    ax.set_xlabel("x (mm)", fontsize=7); ax.set_ylabel("height (mm)", fontsize=7)
    ax.tick_params(labelsize=6)
    if lim:
        ax.set_xlim(-lim[0], lim[0]); ax.set_ylim(-lim[1], lim[1])
    else:
        ax.autoscale_view()


def _top(ax, prof, posts, tips):
    v = np.asarray(prof, float)
    ow, _ = _outer_wall(v)
    ow = ow[ow > 3.0 + 1e-6]
    rmax, rmin = ow.max(), ow.min()
    ax.add_patch(Circle((0, 0), rmax, fc=FLUID, ec="k", lw=1))
    ax.add_patch(Circle((0, 0), rmin, fc="none", ec="k", lw=0.6, ls=":"))
    # a coaxial post shows as a metal ring between its bore (the port, r = 3 mm) and post_r
    inner = v[(v[:, 0] > 3.0 + 1e-6)]
    post_r = None
    for i in range(1, len(v) - 1):                           # post outer surface: a vertical edge
        ym = 0.5 * (v[i, 1] + v[i + 1, 1])
        if abs(v[i, 0] - v[i + 1, 0]) < 1e-9 and v[i, 0] > 3.0 + 1e-6 and abs(v[i, 1] - v[i + 1, 1]) > 2                 and v[i, 0] < probes.outer_radius(v, ym) - 0.5:
            post_r = v[i, 0]
    if post_r:
        ax.add_patch(Circle((0, 0), post_r, fc=METAL, ec="k", lw=0.6))
    ax.add_patch(Circle((0, 0), 3.0, fc="white", ec="k", lw=0.6))
    for pg in posts:
        ax.add_patch(Circle((pg["cx"], pg["cz"]), pg["r"], fc=METAL, ec="k", lw=0.6))
    for tp in tips:
        if tp["kind"] == "wall":
            c, s = np.cos(tp["t"]), np.sin(tp["t"])
            ax.plot([rmax * 1.25 * c, (tp["r_wall"] - tp["depth"]) * c], [rmax * 1.25 * s, (tp["r_wall"] - tp["depth"]) * s],
                    color=PROBE, lw=2)
        else:
            ax.plot(0, 0, "x", color=PROBE, ms=7, mew=2)
    lim = rmax * 1.35
    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_aspect("equal")
    ax.set_title("top view (dotted: narrowest wall)", fontsize=8)
    ax.tick_params(labelsize=6)


def _outer_wall(prof):
    """Outer wall polyline (r, y) bottom -> top, for the surface of revolution."""
    v = np.asarray(prof, float)
    ys = np.linspace(v[:, 1].min(), v[:, 1].max(), 160)
    rs = np.array([probes.outer_radius(v, y) for y in ys])
    ok = np.isfinite(rs)
    return rs[ok], ys[ok]


def _view3d(ax, prof, posts, tips):
    r, y = _outer_wall(prof)
    t = np.linspace(0, 2 * np.pi, 48)
    R, T = np.meshgrid(r, t); Y = np.meshgrid(y, t)[0]
    ax.plot_surface(R * np.cos(T), R * np.sin(T), Y, color=FLUID, alpha=0.35, linewidth=0, shade=True)
    for pg in posts:
        y0 = pg["y_bot"] if pg["end"] == "bottom" else pg["y_top"] - pg["L"]
        yy = np.linspace(y0, y0 + pg["L"], 2)
        TT, YY = np.meshgrid(t, yy)
        ax.plot_surface(pg["cx"] + pg["r"] * np.cos(TT), pg["cz"] + pg["r"] * np.sin(TT), YY, color=METAL, alpha=0.9,
                        linewidth=0)
    for tp in tips:
        if tp["kind"] == "wall":
            c, s = np.cos(tp["t"]), np.sin(tp["t"])
            ax.plot([tp["r_wall"] * 1.3 * c, (tp["r_wall"] - tp["depth"]) * c],
                    [tp["r_wall"] * 1.3 * s, (tp["r_wall"] - tp["depth"]) * s], [tp["y"], tp["y"]], color=PROBE, lw=2.5)
    m = max(r.max(), (y.max() - y.min()) / 2)
    ax.set_xlim(-m, m); ax.set_ylim(-m, m); ax.set_zlim(y.min(), y.min() + 2 * m)
    ax.set_box_aspect((1, 1, 1)); ax.set_axis_off()
    ax.view_init(elev=18, azim=-60)
    ax.set_title("3D (fluid volume; grey = metal pins)", fontsize=8)


def load_eval(cache, eid):
    if not eid:
        return None
    p = Path(cache) / (eid + ".json")
    return json.loads(p.read_text()) if p.exists() else None


def describe(spec):
    s = spec["family"]
    if s == "harmonic":
        p = spec["params"]
        return "harmonic r0 %.0f taper %+.2f bulge %+.2f; " % (p["r0"], p.get("taper", 0), p.get("bulge", 0)) + \
            " ".join("%s[%s]" % (m, ",".join("%+.2f" % v for v in p[m])) for m in ("m1", "m2", "m3") if m in p)
    if s == "loft":
        return "loft, %d sections: " % len(spec["params"]["sections"]) + "; ".join(
            "%.0fx%.0f off(%.0f,%.0f) %.0fdeg" % tuple(sec) for sec in spec["params"]["sections"])
    if s == "frustum":
        s += " r %.1f->%.1f" % (spec["params"]["r_bot"], spec["params"]["r_top"])
    elif s == "wall":
        s += " knots " + ",".join("%.0f" % k for k in spec["params"]["knots"])
    for f in spec.get("features") or []:
        s += " + %s coax post r%.1f L%.0f" % (f["end"], f["post_r"], f["post_len"])
    for f in spec.get("features3d") or []:
        where = ("%.0fmm" % f["r_center"]) if "r_center" in f else ("%.0f%% of gap" % (100 * f["r_frac"]))
        s += " + %s pin r%.1f at %s/%.0fdeg L%.0f" % ("standing" if f["end"] == "bottom" else "hanging",
                                                      f["post_r"], where, f.get("angle_deg", 0.0), f["post_len"])
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("brief")
    ap.add_argument("--runs", default=str(REPO / "runs"))
    ap.add_argument("--cache", default=str(REPO / "cache" / "evals"))
    ap.add_argument("--out", default=str(REPO / "results"))
    a = ap.parse_args()
    runs, out = Path(a.runs), Path(a.out)
    gdir = out / "geometry" / a.brief
    gdir.mkdir(parents=True, exist_ok=True)
    items = collect(runs, a.brief)
    built = []
    for label, kind, spec, dof, nres, eid in items:
        try:
            from cavity.briefs import print_rules
            prof, posts, info, issues = solid3d.audit(spec, brief_volume(spec, a.brief), rules=print_rules(a.brief))
        except (ValueError, KeyError, TypeError) as e:
            print("skip %s: %s" % (label, e)); continue
        ev = load_eval(a.cache, eid)
        tips = probe_tips(prof, ev) if BRIEFS[a.brief].get("probes") else []
        built.append((label, kind, spec, dof, nres, prof, posts, info, tips))
        fig = plt.figure(figsize=(10, 4.2))
        title = "%s: dof %.2f, %s resolvable, %.0f mL, length %.0f mm" % (label, dof or 0, nres, info["volume_mL"], info["length_mm"])
        fig.suptitle(title + "\n" + describe(spec), fontsize=9)
        if _is_loft(prof):
            _loft_section(fig.add_subplot(1, 3, 1), prof, tips, "cross-section")
            _loft_top(fig.add_subplot(1, 3, 2), prof, tips)
            _loft_3d(fig.add_subplot(1, 3, 3, projection="3d"), prof, tips)
        else:
            _section(fig.add_subplot(1, 3, 1), prof, posts, tips, "axial cross-section" + (" (red: probes)" if tips else ""))
            _top(fig.add_subplot(1, 3, 2), prof, posts, tips)
            _view3d(fig.add_subplot(1, 3, 3, projection="3d"), prof, posts, tips)
        fig.tight_layout()
        fname = re.sub(r"[^A-Za-z0-9]+", "_", label).strip("_") + ".png"
        fig.savefig(gdir / fname, dpi=130); plt.close(fig)
    if not built:
        print("nothing to draw"); return
    # gallery: one shared scale, sorted by score
    built.sort(key=lambda b: -(b[3] or 0))
    def _ext(prof):
        if _is_loft(prof):
            return max(np.abs(p).max() for _, p in prof.rings), max(abs(prof.ymin), abs(prof.ymax))
        v = np.asarray(prof)
        return v[:, 0].max(), np.abs(v[:, 1]).max()
    rx = max(_ext(b[5])[0] for b in built) * 1.3
    ry = max(_ext(b[5])[1] for b in built) * 1.05
    n = len(built); ncol = min(n, 8); nrow = int(np.ceil(n / ncol))
    fig, axs = plt.subplots(nrow, ncol, figsize=(1.9 * ncol, 3.6 * nrow), squeeze=False)
    colors = {"agent": "tab:red", "control": "tab:blue", "baseline": "k", "arm": "tab:green"}
    for ax, (label, kind, spec, dof, nres, prof, posts, info, tips) in zip(axs.flat, built):
        if _is_loft(prof):
            _loft_section(ax, prof, tips, "", lim=(rx, ry))
        else:
            _section(ax, prof, posts, tips, "", lim=(rx, ry))
        ax.set_title("%s\ndof %.2f" % (label, dof or 0), fontsize=6.5, color=colors.get(kind, "k"))
        ax.set_xlabel(""); ax.set_ylabel("")
    for ax in list(axs.flat)[n:]:
        ax.axis("off")
    fig.suptitle("Brief %s: best design of every run, axial cross-sections on one scale, sorted by score "
                 "(red title = agent, blue = optimizer control, green = no-agent structural arm)" % a.brief, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(out / ("%s_gallery.png" % a.brief), dpi=140); plt.close(fig)
    md = ["# Brief %s: best designs" % a.brief, "", "Gallery: `%s_gallery.png`. One figure per design in `geometry/%s/`." % (a.brief, a.brief), "",
          "| run | dof | resolvable | volume mL | length mm | design | probes |", "|---|---|---|---|---|---|---|"]
    for label, kind, spec, dof, nres, prof, posts, info, tips in built:
        y0, y1 = (prof.ymin, prof.ymax) if _is_loft(prof) else (np.asarray(prof)[:, 1].min(), np.asarray(prof)[:, 1].max())
        pr = "; ".join(("wall h=%.2f %d deg" % ((t["y"] - (y0 + STUB_LEN)) / (y1 - y0 - 2 * STUB_LEN), np.degrees(t["t"])))
                       if t["kind"] == "wall" else "%s port" % t["end"] for t in tips) or "-"
        md.append("| %s | %.2f | %s | %.0f | %.0f | %s | %s |" % (label, dof or 0, nres, info["volume_mL"],
                                                              info["length_mm"], describe(spec), pr))
    (out / ("%s_geometry.md" % a.brief)).write_text("\n".join(md) + "\n", encoding="utf-8")
    print("drew %d designs -> %s" % (len(built), gdir))


if __name__ == "__main__":
    main()
