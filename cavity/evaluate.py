r"""evaluate.py -- ONE design evaluation: spec -> build -> audit -> FEM -> localization score.

This is the only function that spends solver budget.  Both the optimizer baselines and the
agent call it, so the comparison is at equal cost by construction.  Every call is:
  * cached by a hash of (spec, brief, solver settings, code version): a repeated design is
    free and is NOT charged to the budget again;
  * appended to a JSONL evaluation log with its inputs, result and wall time.

Result dict (JSON-serialisable):
  ok, reason (if not ok), spec, brief, build info, printable, print_issues,
  freq_GHz (in band), score {n_resolvable, dof, ...}, diagnostics, seconds, cached, eval_id
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import numpy as np

from . import fem, forecast, localize, probes, solid3d
from .briefs import BRIEFS, brief_volume

CODE_VERSION = "eval-v3"   # v3: fixed-volume briefs, axial_rel zones, probe placement (D1)
SOLVER = dict(maxh_mm=5.0, order=2, pitch=2.0, clearance=0.5)
MAX_DOFS_3D = 260000      # off-axis designs above this exhaust 7.7 GB RAM (largest solved so far: 216k, 513 s)
REPO = Path(__file__).resolve().parents[1]
CACHE_DIR = REPO / "cache" / "evals"


def _canon(obj):
    """Canonical JSON with floats rounded to 1e-6 (hash stability)."""
    def rnd(x):
        if isinstance(x, float):
            return round(x, 6)
        if isinstance(x, dict):
            return {k: rnd(v) for k, v in sorted(x.items())}
        if isinstance(x, (list, tuple)):
            return [rnd(v) for v in x]
        return x
    return json.dumps(rnd(obj), sort_keys=True, separators=(",", ":"))


def eval_key(spec, brief_name):
    return hashlib.sha256(_canon(dict(spec=spec, brief=brief_name, solver=SOLVER,
                                      code=CODE_VERSION)).encode()).hexdigest()[:16]


def evaluate(spec, brief_name="D0", log_path=None, run_tag=None, cache_dir=CACHE_DIR):
    """Evaluate a design spec on a brief.  Never raises on a bad design: returns ok=False
    with a reason (an invalid design costs no solver time and is logged as such)."""
    brief = BRIEFS[brief_name]
    key = eval_key(spec, brief_name)
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    cpath = cache_dir / (key + ".json")
    t0 = time.time()
    if cpath.exists():
        res = json.loads(cpath.read_text())
        res["cached"] = True
        _log(log_path, run_tag, res, 0.0)
        return res

    res = dict(eval_id=key, spec=spec, brief=brief_name, cached=False, solver_called=False)
    try:
        vol = brief_volume(spec, brief_name)
        prof, posts, info, issues = solid3d.audit(spec, float(vol))
    except (ValueError, KeyError, TypeError) as e:
        res.update(ok=False, reason="build: %s" % e, seconds=round(time.time() - t0, 3))
        _save(cpath, res); _log(log_path, run_tag, res, res["seconds"])
        return res
    is_loft = hasattr(prof, "sections")
    res.update(build=info, printable=not issues, print_issues=issues, tier=3 if is_loft else (2 if posts else 1),
               profile=None if is_loft else [[round(float(r), 4), round(float(y), 4)] for r, y in prof])
    if brief.get("max_length_mm") and info["length_mm"] > brief["max_length_mm"]:
        issues = issues + ["length %.1f mm exceeds brief limit %.1f mm"
                           % (info["length_mm"], brief["max_length_mm"])]
        res.update(printable=False, print_issues=issues)
    if issues:
        res.update(ok=False, reason="audit: " + "; ".join(issues), seconds=round(time.time() - t0, 3))
        _save(cpath, res); _log(log_path, run_tag, res, res["seconds"])
        return res

    use_probes = bool(brief.get("probes"))
    kw = {}
    if use_probes:
        ppts, paxes, plabels = probes.candidates(prof)
        kw["extra_pts_mm"] = ppts
    basis = _reuse_basis(spec, brief, cache_dir, ppts if use_probes else None)
    if isinstance(basis, dict) and basis.get("_failed"):              # the same solve already failed
        res.update(ok=False, solver_called=False, reason=basis["reason"], reused_from=basis["eval_id"],
                   seconds=round(time.time() - t0, 3))
        _save(cpath, res); _log(log_path, run_tag, res, res["seconds"])
        return res
    try:
        if basis is not None:
            pass
        elif hasattr(prof, "solid"):                                   # loft (tier 3)
            pts, dV = prof.sample_grid(pitch=SOLVER["pitch"], clearance=SOLVER["clearance"])
            basis = fem.solve_solid(prof.solid(), pts, dV, maxh_mm=SOLVER["maxh_mm"], order=SOLVER["order"],
                                    max_dofs=MAX_DOFS_3D, **kw)
        elif posts:
            pts, dV = solid3d.sample_points(prof, posts, pitch=SOLVER["pitch"], clearance=SOLVER["clearance"])
            basis = fem.solve_solid(solid3d.solid_from(prof, posts), pts, dV,
                                    maxh_mm=SOLVER["maxh_mm"], order=SOLVER["order"],
                                    max_dofs=MAX_DOFS_3D, **kw)
        else:
            basis = fem.solve_profile(prof, **SOLVER, **kw)
    except Exception as e:                                  # solver failure is a result, not a crash
        res.update(ok=False, solver_called=True, reason="solver: %r" % e,
                   seconds=round(time.time() - t0, 3))
        _save(cpath, res); _log(log_path, run_tag, res, res["seconds"])
        return res
    ymid = prof.ymid if hasattr(prof, "ymid") else 0.5 * (prof[:, 1].min() + prof[:, 1].max())
    reused = basis.pop("_reused_from", None)
    if brief.get("track_model"):
        basis["track_model"] = brief["track_model"]
    if use_probes:
        basis.update(probe_axes=paxes, probe_labels=plabels)
        sc = probes.score_with_probes(basis, ymid, zones=brief["zones"], n_rel=brief.get("n_rel", forecast.N_REL))
    else:
        sc = forecast.localization_score(basis, ymid, zones=brief["zones"],
                                         n_rel=brief.get("n_rel", forecast.N_REL))
    mask = sc.pop("_mask", None)
    if brief.get("objective") == "blob3d":
        b = localize.blob_score(basis, vol * 1e3, pitch=SOLVER["pitch"], window_mask=mask,
                                ell_frac=brief.get("blob_ell_frac", localize.ELL_FRAC))
        bdiag = b.pop("diagnostics", {})
        sc["blob"] = b
        sc["objective"] = round(100.0 * b["localizable_3d"], 3)     # percent of the fluid
    diag = sc.pop("diagnostics", {})
    if brief.get("objective") == "blob3d":
        diag["blob"] = bdiag
    if "probes" in sc:
        diag["probes"] = sc.pop("probes")
    f = np.sort(np.asarray(basis["freq_GHz"], float))
    res.update(ok=True, solver_called=reused is None, reused_from=reused,
               freq_GHz=[round(float(x), 5) for x in f if forecast.F_BAND_GHZ[0] <= x <= forecast.F_BAND_GHZ[1]],
               freq_below_band_GHz=[round(float(x), 5) for x in f if x < forecast.F_BAND_GHZ[0]],
               score=sc, diagnostics=diag,
               solver=dict(SOLVER, n_tets=basis["n_tets"], n_dofs=basis["n_dofs"],
                           eigen_residual_max=basis["eigen_residual_max"]),
               seconds=round(time.time() - t0, 2))
    _save(cpath, res)
    if reused:                                    # the basis file already exists under its D2 key
        _log(log_path, run_tag, res, res["seconds"])
        return res
    np.savez_compressed(cache_dir / (key + "_w.npz"), pts_mm=basis["pts_mm"].astype(np.float32),
                        w=np.sum(basis["E"].astype(float) ** 2, axis=2).astype(np.float32),
                        freq_GHz=basis["freq_GHz"], ymid=ymid,
                        **({"E_extra": basis["E_extra"], "probe_pts_mm": basis["extra_pts_mm"],
                            "probe_axes": paxes} if use_probes else {}))
    _log(log_path, run_tag, res, res["seconds"])
    return res


def _reuse_basis(spec, brief, cache_dir, probe_pts):
    """The basis of the SAME geometry solved under another brief (brief['reuse_basis_from']):
    a dict with pts_mm, w, freq_GHz (+ probe fields), {'_failed': ...} if that solve failed,
    or None (solve it).  Only the scoring differs between those briefs, never the solve."""
    src = brief.get("reuse_basis_from")
    if not src:
        return None
    k = eval_key(spec, src)
    js, nz = cache_dir / (k + ".json"), cache_dir / (k + "_w.npz")
    if not js.exists():
        return None
    old = json.loads(js.read_text())
    if not old.get("ok"):
        if old.get("solver_called") or str(old.get("reason", "")).startswith("solver"):
            return dict(_failed=True, reason=old.get("reason"), eval_id=k)
        return None
    if not nz.exists():
        return None
    z = np.load(nz)
    if probe_pts is not None and ("E_extra" not in z or z["probe_pts_mm"].shape != np.shape(probe_pts)
                                  or not np.allclose(z["probe_pts_mm"], probe_pts, atol=1e-6)):
        return None
    sv = old.get("solver", {})
    b = dict(pts_mm=z["pts_mm"].astype(float), w=z["w"].astype(float), freq_GHz=z["freq_GHz"],
             n_tets=sv.get("n_tets"), n_dofs=sv.get("n_dofs"), eigen_residual_max=sv.get("eigen_residual_max"),
             _reused_from=k)
    if probe_pts is not None:
        b.update(E_extra=z["E_extra"], extra_pts_mm=z["probe_pts_mm"])
    return b


def _save(path, res):
    path.write_text(json.dumps(res, indent=1))


def _log(log_path, run_tag, res, seconds):
    if not log_path:
        return
    rec = dict(t=time.strftime("%Y-%m-%dT%H:%M:%S"), run=run_tag, eval_id=res["eval_id"],
               cached=res.get("cached", False), solver_called=res.get("solver_called", False),
               ok=res.get("ok"), reason=res.get("reason"), spec=res["spec"],
               n_resolvable=(res.get("score") or {}).get("n_resolvable"),
               dof=(res.get("score") or {}).get("dof"), objective=(res.get("score") or {}).get("objective"),
               seconds=seconds)
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")
