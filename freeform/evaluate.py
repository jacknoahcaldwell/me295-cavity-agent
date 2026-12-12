r"""evaluate.py -- one free design -> print check, solve, score.  The free-body counterpart of
cavity/evaluate.py for brief D6, with the same result layout, so that tools written for D6 results
read these too.

    from freeform.evaluate import evaluate
    res = evaluate({"body": {...tube...}, "metal": [...]})

Geometry, print check, mesh and solve are freeform's own (design.py, printcheck.py, solve.py).  The
SCORE is D6's code, imported and called on the solved fields: best probe pair with the linewidth
tracking model (cavity.probes), the 3D blob localization score (cavity.localize) and its mean over
frequency jitter as the objective (cavity.robust).  Those functions only see sample points, fields
and probe tips, never the body's shape.  Results are cached under freeform/cache/evals by a hash of
(spec, settings, code version).  Never raises on a bad design: ok=False with a reason and, like D6,
`failed_stage` = "mesh" | "cap" | "solve" for a failure after the print check.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path

import numpy as np

from cavity import forecast, localize, probes, robust

from . import design, printcheck, solve

HERE = Path(__file__).resolve().parent
CACHE_DIR = HERE / "cache" / "evals"
CODE_VERSION = "freeform-1"
FIELD_SCALE = 1.0e-3            # as cavity.evaluate: E and H stored as float16 after this scaling
# The exploration brief.  Scoring settings are brief D6's; geometry limits and mesh settings are its own.
BRIEF = dict(name="F1", volume_mL=150.0, zones="axial_rel", n_rel=24, probes=2, objective="blob3d", blob_ell_frac=0.07,
             track_model="linewidth", jitter=dict(sigma=0.002, draws=16, seed=0), exact_lattice=True,
             print_rules=dict(design.RULES), max_dofs=800_000, free_fails=30, attempts=5,
             mesh=dict(maxh_mm=5.0, curvaturesafety=None, minh_mm=1.5), pitch=2.0, clearance=0.5)
# Mesh: netgen's default curvature refinement (2), as D6.  Stage 1 found that a coarser setting (1 or
# 0.5) keeps the FREQUENCIES within 0.16 %, but stage 2 found that the SCORE is not converged there:
# it moved by up to 8 points on D6 designs, while at the default it stays within about 0.5 point
# from 5 mm down to 2.6 mm elements (results/stage2.md).  The smallest element only guards against
# a mesh blow-up on a sharp crease.


def _canon(obj):
    def rnd(x):
        if isinstance(x, float):
            return round(x, 6)
        if isinstance(x, dict):
            return {k: rnd(v) for k, v in sorted(x.items())}
        if isinstance(x, (list, tuple)):
            return [rnd(v) for v in x]
        return x
    return json.dumps(rnd(obj), sort_keys=True, separators=(",", ":"))


def eval_key(spec, brief=BRIEF):
    return hashlib.sha256(_canon(dict(spec=spec, brief=brief, code=CODE_VERSION)).encode()).hexdigest()[:16]


def _save(path, res):
    tmp = Path(str(path) + ".part")
    tmp.write_text(json.dumps(res, default=str))
    tmp.replace(path)


def _log(log_path, run_tag, res):
    if log_path is None:
        return
    sc = res.get("score") or {}
    row = dict(t=time.strftime("%Y-%m-%d %H:%M:%S"), run=run_tag, eval_id=res.get("eval_id"), ok=res.get("ok"),
               cached=res.get("cached", False), solver_called=res.get("solver_called", False), reason=res.get("reason"),
               failed_stage=res.get("failed_stage"), objective=sc.get("objective"), objective_nominal=sc.get("objective_nominal"),
               n_dofs=(res.get("solver") or {}).get("n_dofs"), seconds=res.get("seconds"), spec=res.get("spec"))
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, default=str) + "\n")


def _meshed(n_dofs):
    print("@@MESHED@@ %d" % n_dofs, flush=True)       # a parent process reads this: the mesh exists, the solve starts


def evaluate(spec, log_path=None, run_tag=None, cache_dir=CACHE_DIR, brief=BRIEF, jitter_key=None):
    """jitter_key: seed the frequency-jitter draws with this id, not the design's own (only for
    comparing with a D6 result, whose draws were seeded with ITS id)."""
    key = eval_key(spec, brief)
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    cpath = cache_dir / (key + ".json")
    t0 = time.time()
    if cpath.exists():
        res = json.loads(cpath.read_text())
        res["cached"] = True
        _log(log_path, run_tag, res)
        return res

    def done(**kw):
        res.update(seconds=round(time.time() - t0, 2), **kw)
        _save(cpath, res); _log(log_path, run_tag, res)
        return res

    res = dict(eval_id=key, spec=spec, brief=brief["name"], cached=False, solver_called=False)
    vol = float(brief["volume_mL"])
    try:
        lay = design.layout(spec, vol, rules=brief.get("print_rules"))
    except (ValueError, KeyError, TypeError) as e:
        return done(ok=False, reason="build: %s" % e)
    more, stats = printcheck.check(lay, brief.get("print_rules"))
    issues = lay.issues + more
    res.update(build=lay.info, body=lay.body, printable=not issues, print_issues=issues, print_check=stats, tier=5)
    if issues:
        return done(ok=False, reason="audit: " + "; ".join(issues))

    ppts, paxes, plabels = lay.probe_candidates()
    pts, dV = lay.sample_points(pitch=brief["pitch"], clearance=brief["clearance"])
    mesh, errs = None, []
    first = int(os.environ.get("FREEFORM_ATTEMPT0", "0") or 0)   # a restart after a mesher crash starts further on
    for att in range(first, first + int(brief.get("attempts", 1))):   # a kernel or mesher failure: sample the sections differently
        try:
            mesh = solve.mesh_solid(lay.solid(attempt=att), **brief["mesh"])
            bad = lay.verify(mesh)                             # is the mesh the design?  (a dropped primitive)
            if bad:
                mesh = None
                raise design.GeometryError("; ".join(bad))
            res["mesh_attempt"] = att
            break
        except Exception as e:                                 # noqa: BLE001
            errs.append("%r" % e)
    if mesh is None:
        return done(ok=False, solver_called=True, failed_stage="mesh", reason="solver: no mesh after %d samplings of the body: %s"
                    % (len(errs), errs[-1][:300]), mesh_errors=[x[:200] for x in errs])
    if errs:
        res["mesh_errors"] = [x[:200] for x in errs]
    try:
        basis = solve.solve(mesh, pts, dV, extra_pts_mm=ppts, with_curl=True, max_dofs=brief.get("max_dofs"), on_meshed=_meshed)
    except Exception as e:                                     # noqa: BLE001
        return done(ok=False, solver_called=True, reason="solver: %r" % e,
                    failed_stage="cap" if "mesh too large" in repr(e) else "solve")

    # ---- the score: brief D6's code on the solved fields
    ymid = lay.ymid
    basis["track_model"] = brief["track_model"]
    basis["exact_lattice"] = True
    basis.update(probe_axes=paxes, probe_labels=plabels)
    sc = probes.score_with_probes(basis, ymid, zones=brief["zones"], n_rel=brief["n_rel"])
    mask = sc.pop("_mask", None)
    b = localize.blob_score(basis, vol * 1e3, pitch=brief["pitch"], window_mask=mask, ell_frac=brief["blob_ell_frac"])
    bdiag = b.pop("diagnostics", {})
    sc["blob"] = b
    sc["objective"] = round(100.0 * b["localizable_3d"], 3)
    diag = sc.pop("diagnostics", {})
    diag["blob"] = bdiag
    if "probes" in sc:
        diag["probes"] = sc.pop("probes")
    pair = robust.label_pair(plabels, (diag.get("probes") or {}).get("pair"))
    sc.update(robust.jitter_objective(basis, brief, vol, pair, jitter_key or key, sc.get("objective", 0.0)))
    f = np.sort(np.asarray(basis["freq_GHz"], float))
    res.update(ok=True, solver_called=True,
               freq_GHz=[round(float(x), 5) for x in f if forecast.F_BAND_GHZ[0] <= x <= forecast.F_BAND_GHZ[1]],
               freq_below_band_GHz=[round(float(x), 5) for x in f if x < forecast.F_BAND_GHZ[0]],
               score=sc, diagnostics=diag,
               solver=dict(brief["mesh"], pitch=brief["pitch"], clearance=brief["clearance"], order=2, n_tets=basis["n_tets"],
                           n_dofs=basis["n_dofs"], eigen_residual_max=basis["eigen_residual_max"], inverse=basis["inverse"]),
               seconds=round(time.time() - t0, 2))
    _save(cpath, res)
    p = np.rint(np.asarray(basis["pts_mm"], float) / brief["pitch"]).astype(int)
    idx = np.nonzero(p.sum(axis=1) % 2 == 0)[0]
    np.savez_compressed(cache_dir / (key + "_w.npz"), pts_mm=basis["pts_mm"].astype(np.float32),
                        w=np.sum(basis["E"].astype(float) ** 2, axis=2).astype(np.float32), freq_GHz=basis["freq_GHz"], ymid=ymid,
                        fld_idx=idx.astype(np.int32), fld_scale=FIELD_SCALE,
                        fld_E=(basis["E"][:, idx] * FIELD_SCALE).astype(np.float16),
                        fld_H=(basis["H"][:, idx] * FIELD_SCALE).astype(np.float16),
                        fld_freq_GHz=np.asarray(basis["freq_GHz"], float),
                        fld_dV_mm3=float(basis["dV_mm3"]) * len(basis["pts_mm"]) / max(len(idx), 1),
                        E_extra=basis["E_extra"], probe_pts_mm=basis["extra_pts_mm"], probe_axes=paxes)
    _log(log_path, run_tag, res)
    return res
