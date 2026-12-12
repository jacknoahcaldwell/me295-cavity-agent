r"""cavity_viewer.py -- one self-contained HTML page to inspect the best cavities in 3D.

For every run (optimizer / random baseline, agent round: agent best and its control, structural
arm) the best design is rebuilt from its spec (no solver call: OCC build + a surface mesh, about
1-3 s each) and written into one HTML page: pick a design from the dropdown, orbit / zoom / pan,
cut it open with a section plane, and read its score and parameters.

    python -m analysis.cavity_viewer                    # D4 (this worktree) + D2 (me295-d2, me295-d3)
    python -m analysis.cavity_viewer --src D4=runs:cache/evals

Writes results/cavity_viewer.html (open it in a browser; three.js loads from a CDN).
Rerun it after new runs finish: finished designs are rebuilt in seconds.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import numpy as np

from cavity import solid3d
from cavity.briefs import BRIEFS, brief_volume
from cavity.geometry import STUB_LEN
from analysis.geometry_figs import describe, probe_tips

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO.parent
DEFAULT_SRC = [
    ("D4", REPO / "runs", [REPO / "cache" / "evals"]),
    ("D2", ROOT / "me295-d2" / "runs", [ROOT / "me295-d2" / "cache" / "evals", ROOT / "me295-d3" / "cache" / "evals"]),
    ("D2", ROOT / "me295-d3" / "runs", [ROOT / "me295-d3" / "cache" / "evals", ROOT / "me295-d2" / "cache" / "evals"]),
]
FAMILY_NAMES = {"loft": "loft3", "harmonic": "harmonic", "frustum": "posts3"}


def _fam(spec):
    f = spec.get("family")
    if f == "frustum" and not spec.get("features3d"):
        return "frustum"
    return FAMILY_NAMES.get(f, f)


def collect(runs: Path, brief: str):
    """[(run_dir, role, label, best)] for every finished run of this brief."""
    out = []
    for p in sorted(runs.glob(brief + "_*/summary.json")):
        m = re.fullmatch(brief + r"_(bo|random)_([a-z0-9]+)_s(\d+)", p.parent.name)
        if m:
            s = json.loads(p.read_text())
            out.append((p.parent.name, "optimizer" if m.group(1) == "bo" else "random",
                        "%s %s s%s" % ("optimizer" if m.group(1) == "bo" else "random", m.group(2), m.group(3)), s["best"]))
    for p in sorted(runs.glob(brief + "_*_agent_*/round_summary.json")):
        r = json.loads(p.read_text())
        if r.get("result_subtype") is None or r.get("control_best_dof") is None:
            continue                                     # round did not finish (crash, timeout): not a result
        m = re.search(r"_bo_([a-z0-9]+)_s(\d+)_agent_(.+)$", r["run_id"])
        if not m:
            continue
        fam, seed, tag = m.groups()
        if r.get("agent_best"):
            out.append((r["run_id"], "agent", "agent %s %s s%s (%s)" % (tag, fam, seed, r.get("variant", "full")),
                        r["agent_best"]))
        if r.get("control_best"):
            out.append((r["run_id"] + "_control", "control", "optimizer-alone for %s %s s%s" % (tag, fam, seed),
                        r["control_best"]))
    for p in sorted(runs.glob(brief + "_bo_*_s*_*/arm_summary.json")):
        a = json.loads(p.read_text())
        m = re.search(r"_bo_([a-z0-9]+)_s(\d+)_", a["run_id"])
        out.append((a["run_id"], "arm", "%s arm %s s%s" % (a["arm"], m.group(1) if m else "?", m.group(2) if m else "?"),
                    a["best"]))
    return out


def load_eval(caches, eid):
    for c in caches:
        f = Path(c) / ("%s.json" % eid)
        if eid and f.exists():
            try:
                return json.loads(f.read_text())
            except ValueError:
                pass
    return None


def surface(spec, brief):
    """spec -> (verts mm (n,3), tris (m,3), post-face flags per tri, prof, posts, info)."""
    from netgen.occ import OCCGeometry
    from netgen.meshing import MeshingStep
    from cavity.briefs import print_rules
    prof, posts, info, issues = solid3d.audit(spec, brief_volume(spec, brief), rules=print_rules(brief))
    solid = prof.solid() if hasattr(prof, "solid") else solid3d.solid_from(prof, posts)
    mesh = OCCGeometry(solid).GenerateMesh(maxh=0.004, perfstepsend=MeshingStep.MESHSURFACE)
    V = np.array([p.p for p in mesh.Points()]) * 1e3
    els = mesh.Elements2D()
    T = np.array([[v.nr - 1 for v in e.vertices] for e in els])
    face = np.array([e.index for e in els])
    metal = np.zeros(len(T), bool)
    for fi in np.unique(face):                 # a face is a post face if all its points hug a post axis
        idx = np.unique(T[face == fi])
        P = V[idx]
        for pg in posts:
            d = np.hypot(P[:, 0] - pg["cx"], P[:, 2] - pg["cz"])
            if np.all(d <= pg["r"] + 0.25):    # posts run into the end cones, so no height test
                metal[face == fi] = True
                break
    return V, T, metal, prof, posts, info


def probes3d(prof, ev, brief):
    """Probe segments [(outer xyz, tip xyz)] in mm, same axes as the mesh (y = print axis)."""
    if not BRIEFS[brief].get("probes") or ev is None:
        return []
    out = []
    for tp in probe_tips(prof, ev):
        if tp["kind"] == "wall":
            c, s = np.cos(tp["t"]), np.sin(tp["t"])
            ri = tp["r_wall"] - tp["depth"]
            out.append([[tp["r_wall"] * 1.3 * c, tp["y"], tp["r_wall"] * 1.3 * s], [ri * c, tp["y"], ri * s]])
        else:
            d = -1 if tp["end"] == "bottom" else 1
            out.append([[0, tp["y"] + d * (STUB_LEN + 8), 0], [0, tp["y"], 0]])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", action="append", default=[],
                    help="BRIEF=runs_dir:cache_dir[;cache_dir2] (repeatable; default D4 here + D2 in me295-d2/-d3)")
    ap.add_argument("--out", default=str(REPO / "results" / "cavity_viewer.html"))
    a = ap.parse_args()
    srcs = DEFAULT_SRC
    if a.src:
        srcs = []
        for s in a.src:
            b, rest = s.split("=", 1)
            runs, caches = rest.split(":", 1) if ":" in rest[2:] else (rest, "")
            srcs.append((b, Path(runs), [Path(c) for c in caches.split(";") if c]))
    designs, seen = [], set()
    t0 = time.time()
    for brief, runs, caches in srcs:
        if not runs.exists():
            print("missing %s, skipped" % runs); continue
        for run_id, role, label, best in collect(runs, brief):
            if (brief, run_id) in seen or not best or not best.get("spec"):
                continue
            seen.add((brief, run_id))
            spec = best["spec"]
            try:
                V, T, metal, prof, posts, info = surface(spec, brief)
            except Exception as e:                       # noqa: BLE001 -- one bad design must not stop the page
                print("skip %s: %r" % (run_id, e)); continue
            ev = load_eval(caches, best.get("eval_id"))
            diag = (ev or {}).get("diagnostics") or {}
            lw = diag.get("probes", {}) or {}
            designs.append(dict(
                id="%s/%s" % (brief, run_id), brief=brief, run=run_id, role=role, label=label, family=_fam(spec),
                score=best.get("dof"), n_resolvable=best.get("n_resolvable"),
                n_trackable=best.get("n_trackable", ((ev or {}).get("score") or {}).get("n_trackable_windows")),
                n_modes=((ev or {}).get("score") or {}).get("n_modes_in_band"),
                blob={k: v for k, v in (((ev or {}).get("score") or {}).get("blob") or {}).items()
                      if k in ("precise_3d", "ambiguous_3d", "median_error_3d_mm", "localizable_axial")},
                eval_id=best.get("eval_id"), describe=describe(spec),
                volume_mL=info.get("volume_mL"), length_mm=info.get("length_mm"),
                probes=[[[round(float(x), 2) for x in p] for p in seg] for seg in probes3d(prof, ev, brief)],
                probe_pair=[{k: v for k, v in q.items() if k in ("kind", "end", "height_frac", "angle_deg")}
                            for q in lw.get("pair", [])],
                spec=spec,
                v=np.round(V, 2).ravel().tolist(), t=T.ravel().tolist(),
                m=np.flatnonzero(metal).tolist()))
            print("%-48s %6s  %5d tris  %.0fs" % (designs[-1]["id"], designs[-1]["score"], len(T), time.time() - t0))
            sys.stdout.flush()
    designs.sort(key=lambda d: (d["brief"] != "D4", d["brief"], -(d["score"] or 0)))
    html = (Path(__file__).with_name("cavity_viewer_template.html").read_text(encoding="utf-8")
            .replace("/*__DATA__*/null", json.dumps(designs, separators=(",", ":")))
            .replace("__STAMP__", time.strftime("%Y-%m-%d %H:%M")))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print("%d designs -> %s (%.1f MB)" % (len(designs), out, out.stat().st_size / 2**20))


if __name__ == "__main__":
    main()
