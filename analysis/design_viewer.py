r"""design_viewer.py -- one HTML page to look at the D5 and D6 designs in 3D.

    python -m analysis.design_viewer            -> results/design_viewer.html   (open it in a browser)
    python -m analysis.design_viewer --open     the same, then open the page
    python -m analysis.design_viewer --briefs D6 --all-structures

What is in it:
  * the best design of every finished D5 and D6 run (all arms, trial runs `_b<n>` left out);
  * for D6 agent rounds, finished or still running: the round's best design so far and the best
    design of every other structure the agent tried (read from the round's ledger).
Pick a design from the list, orbit / zoom / pan, cut it open with the section plane, overlay a
second design.  The pale surface is the revolved body (the fluid volume's outer wall); the dark solids
are the added metal (pins, rods, plates, cuts, bumps), clipped to the body.  The page is the one of analysis/cavity_viewer.py
(three.js from a CDN, so the browser needs the internet).

No solver call: each design is rebuilt from its spec (OCC solid + a surface mesh, a few seconds)
in a process of its own, so a geometry the mesher crashes on costs one design, not the page.
Built surfaces are kept in cache/viewer/, so a rerun while rounds are going only builds what is new.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
RUNS, CACHE, VCACHE = REPO / "runs", REPO / "cache" / "evals", REPO / "cache" / "viewer"
ARMS = {"fixed3": "fixed three pins", "randstruct": "random structure", "evo": "evolution", "greedy": "greedy",
        "randgram": "random grammar", "predgreedy": "predictor greedy", "agent": "agent",
        "agentscore": "agent (scores only)", "agentnopred": "agent (no predictor)", "agentscalar": "agent (scores only)"}


# ----------------------------------------------------------------------------- collect --
def structure(spec):
    if spec.get("metal") is not None:
        c = Counter(p["type"] for p in spec["metal"])
        return "%s + %s" % (spec["family"], ", ".join("%d %s" % (c[k], k) for k in ("rod", "plate", "cut", "bump") if c[k])
                            or "no metal")
    n = len(spec.get("features3d") or [])
    return "%s + %d pin%s" % (spec["family"], n, "" if n == 1 else "s")


def family(spec):
    n = len(spec.get("metal") if spec.get("metal") is not None else spec.get("features3d") or [])
    return "%d %s" % (n, "primitives" if spec.get("metal") is not None else "pins")


def describe(spec):
    if spec.get("metal") is None:
        from analysis.geometry_figs import describe as d5
        return d5(spec)
    p = spec["params"]
    s = "frustum r %.1f->%.1f" % (p["r_bot"], p["r_top"]) if spec["family"] == "frustum" else \
        "wall knots " + ",".join("%.0f" % k for k in p["knots"])
    for m in spec["metal"]:
        if m["type"] == "rod":
            s += " + rod %s -> %s r %.1f/%.1f" % (m["a"], m["b"], m["ra"], m["rb"])
        elif m["type"] == "plate":
            s += " + plate %s -> %s %.0fx%.0f" % (m["a"], m["b"], m["width"], m["thick"])
        elif m["type"] == "cut":
            s += " + %s cut t %.2f tilt %.0f toward %.0f" % (m["end"], m["t"], m["tilt_deg"], m.get("toward_deg", 0))
        else:
            s += " + bump %s r %.1f" % (m["c"], m["r"])
    return s


def inert_note(spec, inert, lost=None):
    prims = spec.get("metal") or spec.get("features3d") or []
    names = lambda ks: ", ".join("#%d %s" % (k + 1, prims[k].get("type", "pin")) for k in ks)   # noqa: E731
    out = ""
    if lost:
        out += ("  [WARNING: %s is drawn whole but was MISSING from the solved cavity: the geometry kernel dropped it "
                "without an error (mostly bumps near the wall; all cases are listed in results/D6_dropped.md)]" % names(lost))
    if inert:
        out += "  [not drawn, no metal in the fluid (wholly inside the wall or an end): %s]" % names(inert)
    return out


def collect(briefs, all_structures):
    """[dict(brief, run, role, label, row)]: row is a history row (spec, dof, eval_id, ...)."""
    out = []
    for brief in briefs:
        for p in sorted(RUNS.glob(brief + "_*/summary.json")):
            m = re.fullmatch(brief + r"_([a-z0-9]+)_s(\d+)", p.parent.name)
            if not m or (brief == "D6" and m.group(1).startswith("agent")):
                continue                                  # D6 agent rounds come from their ledgers, below
            s = json.loads(p.read_text())
            if s.get("best") and s["best"].get("spec"):
                role = ARMS.get(m.group(1), m.group(1))
                out.append(dict(brief=brief, run=p.parent.name, role=role, row=s["best"],
                                label="%s s%s: %s" % (role, m.group(2), structure(s["best"]["spec"]))))
        if brief != "D6":
            continue
        for p in sorted(RUNS.glob("D6_agent*_s*/ledger.json")):
            m = re.fullmatch(r"D6_(agent[a-z]*)_s(\d+)(_b\d+)?", p.parent.name)
            try:
                led = json.loads(p.read_text())
            except ValueError:
                continue                                  # being written this instant: next run of the viewer
            rows = [h for h in led.get("history", []) if h.get("dof") is not None and h.get("spec")]
            if not m or not rows:
                continue
            done = (p.parent / "summary.json").exists()
            used = sum(1 for h in led["history"] if h.get("charged"))
            role = ARMS.get(m.group(1), m.group(1))
            tag = "%s s%s%s" % (role, m.group(2), " (%d-call pilot)" % led["budget"] if m.group(3) else "")
            state = "" if done else " [running, call %d of %d]" % (used, led["budget"])
            best = max(rows, key=lambda h: h["dof"])
            out.append(dict(brief=brief, run=p.parent.name, role=role, row=best,
                            label="%s%s: %s" % (tag, state, structure(best["spec"]))))
            by = {}
            for h in rows:
                k = structure(h["spec"]) if not all_structures else h["eval_id"]
                if k not in by or h["dof"] > by[k]["dof"]:
                    by[k] = h
            for h in sorted(by.values(), key=lambda h: -h["dof"]):
                if h["eval_id"] != best["eval_id"]:
                    out.append(dict(brief=brief, run=p.parent.name, role=role + ", other designs of a round", row=h,
                                    label="%s, call %s: %s" % (tag, h.get("call"), structure(h["spec"]))))
    return out


# ------------------------------------------------------------------------- one surface --
def _dist_to_polyline(P, poly):
    """Distance of points P (n,2) to the closed polygon poly (m,2)."""
    a, b = poly, np.roll(poly, -1, axis=0)
    ab = b - a
    t = np.clip(((P[:, None, :] - a) * ab).sum(-1) / np.maximum((ab * ab).sum(-1), 1e-12), 0, 1)
    return np.linalg.norm(P[:, None, :] - (a + t[..., None] * ab), axis=-1).min(1)


def tessellate(solid):
    """OCC's own display triangulation of a solid: verts mm (3n,3), a triangle soup."""
    d = solid._webgui_data()
    P = [np.asarray(a, float).reshape(-1, 4)[:, :3] for a in d["Bezier_trig_points"][:3]]
    return np.stack(P, axis=1).reshape(-1, 3) * 1e3


def build(spec, brief):
    """spec -> dict(v, t, m, volume_mL, length_mm, prof) for the page (mm, y = print axis).

    Drawn from its parts: the revolved body, and every piece of metal clipped to the body.  The
    fluid solid itself (body minus metal) is not triangulated: on its cut-up wall face both netgen's
    surface mesher at a coarse size and OCC's display triangulation can fail, which showed as stray
    shards or a missing wall.  (The solver meshes the fluid solid with its own settings and retries.)"""
    from cavity.briefs import brief_volume, print_rules
    from cavity.fem import build_revolved_solid
    if spec.get("metal") is not None:
        from cavity import open3d
        lay = open3d.layout(spec, brief_volume(spec, brief), print_rules(brief), check=False)
        prof, info = lay.prof, lay.info
        base = build_revolved_solid(prof)
        frame = open3d.Frame(prof)
        pieces = [open3d._occ(pg, base, frame) for pg in lay.prims]
    else:
        from cavity import solid3d
        prof, posts, info, _ = solid3d.audit(spec, brief_volume(spec, brief), rules=print_rules(brief))
        base = build_revolved_solid(prof)
        pieces = [solid3d._occ_post(pg) for pg in posts]
    from cavity.open3d import _in_base
    parts, flags, inert, lost = [tessellate(base)], [False], [], []
    for k, pc in enumerate(pieces):
        try:
            v = tessellate(base * pc)                      # the part of the piece inside the body
        except Exception:                                 # noqa: BLE001 -- a failed clip: draw the piece whole
            v = tessellate(pc)
        if not len(v):                                    # OCC found nothing in common with the body
            w = tessellate(pc)
            if len(w) and _in_base(prof, w).any():        # ... although the piece reaches into it: the boolean
                lost.append(k)                            # failed silently, as it did when the design was solved
                v = w
            else:
                inert.append(k)                           # wholly inside the wall or an end: no metal in the fluid
                continue
        parts.append(v); flags.append(True)
    V = np.vstack(parts)
    metal = np.concatenate([np.full(len(v) // 3, f) for v, f in zip(parts, flags)])
    return dict(v=np.round(V, 2).ravel().tolist(), t=list(range(len(V))), m=np.flatnonzero(metal).tolist(),
                volume_mL=info.get("volume_mL"), length_mm=info.get("length_mm"), inert=inert, lost=lost,
                prof=np.asarray(prof, float).round(3).tolist())


def _key(spec, brief):
    return hashlib.sha256(json.dumps(["v5", brief, spec], sort_keys=True).encode()).hexdigest()[:20]


def surface_cached(spec, brief):
    """Built in a process of its own; None if the build failed (the reason is printed)."""
    f = VCACHE / (_key(spec, brief) + ".json")
    if f.exists():
        try:
            return json.loads(f.read_text())
        except ValueError:
            pass
    VCACHE.mkdir(parents=True, exist_ok=True)
    job = VCACHE / (_key(spec, brief) + ".job")
    job.write_text(json.dumps(dict(spec=spec, brief=brief)))
    try:
        p = subprocess.run([sys.executable, "-m", "analysis.design_viewer", "--build", str(job), str(f)], cwd=REPO,
                           capture_output=True, text=True, timeout=300)
        if p.returncode != 0 or not f.exists():
            return dict(error=(p.stderr.strip().splitlines() or ["exit %d" % p.returncode])[-1][:200])
        return json.loads(f.read_text())
    except subprocess.TimeoutExpired:
        return dict(error="surface build timed out")
    finally:
        job.unlink(missing_ok=True)


def probes3d(prof, ev, brief):
    if prof is None or ev is None:
        return []
    from analysis import cavity_viewer as cv
    try:
        return [[[round(float(x), 2) for x in p] for p in seg] for seg in cv.probes3d(np.asarray(prof, float), ev, brief)]
    except Exception:                                     # noqa: BLE001 -- probes are decoration
        return []


# -------------------------------------------------------------------------------- main --
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--briefs", default="D6,D5")
    ap.add_argument("--all-structures", action="store_true", help="agent rounds: every solved design, not one per structure")
    ap.add_argument("--jobs", type=int, default=3, help="surface builds at once (each is one thread)")
    ap.add_argument("--out", default=str(REPO / "results" / "design_viewer.html"))
    ap.add_argument("--open", action="store_true", help="open the page when it is written")
    ap.add_argument("--build", nargs=2, metavar=("JOB", "OUT"), help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.build:
        job = json.loads(Path(a.build[0]).read_text())
        tmp = Path(a.build[1] + ".part")
        tmp.write_text(json.dumps(build(job["spec"], job["brief"]), separators=(",", ":")))
        tmp.replace(a.build[1])
        return

    from analysis import cavity_viewer as cv
    items = collect([b.strip() for b in a.briefs.split(",") if b.strip()], a.all_structures)
    print("%d designs to show; building surfaces that are not in cache/viewer yet ..." % len(items), flush=True)
    t0 = time.time()
    with ThreadPoolExecutor(max(1, a.jobs)) as ex:
        surfs = list(ex.map(lambda it: surface_cached(it["row"]["spec"], it["brief"]), items))
    designs = []
    for it, sf in zip(items, surfs):
        row, spec = it["row"], it["row"]["spec"]
        if sf.get("error"):
            print("   skipped %s (%s): %s" % (it["run"], it["label"], sf["error"]))
            continue
        ev = cv.load_eval([CACHE], row.get("eval_id"))
        sc = (ev or {}).get("score") or {}
        pr = ((ev or {}).get("diagnostics") or {}).get("probes") or {}
        nominal = row.get("nominal", sc.get("objective_nominal"))
        designs.append(dict(
            id="%s/%s/%s" % (it["brief"], it["run"], row.get("eval_id")), brief=it["brief"], run=it["run"], role=it["role"],
            label=it["label"] + (" (nominal %.1f)" % nominal if nominal is not None and it["brief"] == "D6" else "")
            + (" [a primitive is missing from the solve]" if sf.get("lost") else ""),
            family=family(spec), score=row.get("dof"), n_resolvable=row.get("n_resolvable", sc.get("n_resolvable")),
            n_trackable=row.get("n_trackable", sc.get("n_trackable_windows")), n_modes=sc.get("n_modes_in_band"),
            blob={k: v for k, v in (sc.get("blob") or {}).items()
                  if k in ("precise_3d", "ambiguous_3d", "median_error_3d_mm", "localizable_axial")},
            eval_id=row.get("eval_id"), describe=describe(spec) + inert_note(spec, sf.get("inert"), sf.get("lost")), volume_mL=sf.get("volume_mL"), length_mm=sf.get("length_mm"),
            probes=probes3d(sf.get("prof"), ev, it["brief"]),
            probe_pair=[{k: v for k, v in q.items() if k in ("kind", "end", "height_frac", "angle_deg")}
                        for q in pr.get("pair", [])],
            spec=spec, v=sf["v"], t=sf["t"], m=sf["m"]))
    order = {b: i for i, b in enumerate(a.briefs.split(","))}
    designs.sort(key=lambda d: (order.get(d["brief"], 9), "other designs" in d["role"], -(d["score"] or 0)))
    html = ((REPO / "analysis" / "cavity_viewer_template.html").read_text(encoding="utf-8")
            .replace("/*__DATA__*/null", json.dumps(designs, separators=(",", ":")))
            .replace("__STAMP__", time.strftime("%Y-%m-%d %H:%M")))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print("%d designs -> %s (%.1f MB, %.0f s)" % (len(designs), out, out.stat().st_size / 2**20, time.time() - t0))
    if a.open:
        import webbrowser
        webbrowser.open(out.as_uri())


if __name__ == "__main__":
    main()
