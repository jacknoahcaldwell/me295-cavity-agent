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
import os
import re
import time
from pathlib import Path

import numpy as np

from . import fem, forecast, localize, probes, solid3d
from .briefs import BRIEFS, brief_volume

CODE_VERSION = "eval-v3"   # v3: fixed-volume briefs, axial_rel zones, probe placement (D1)
SOLVER = dict(maxh_mm=5.0, order=2, pitch=2.0, clearance=0.5)
DEFAULT_MAX_DOFS_3D = 260000   # off-axis designs above this exhaust 7.7 GB RAM (largest solved so far: 216k, 513 s)
# A machine with more RAM may RAISE the cap with the environment variable ME295_MAX_DOFS_3D
# (run_remote.py --max-dofs).  The cap is not part of the cache key, so raised-cap results go to
# their own cache folder: cache/evals stays exactly what the default cap produces, and a run at
# the default cap never sees a design that only solved because the cap was raised.
MAX_DOFS_3D = max(DEFAULT_MAX_DOFS_3D, int(os.environ.get("ME295_MAX_DOFS_3D") or DEFAULT_MAX_DOFS_3D))
RAISED_CAP = MAX_DOFS_3D > DEFAULT_MAX_DOFS_3D
REPO = Path(__file__).resolve().parents[1]
CACHE_DIR = REPO / "cache" / "evals"
CACHE_DIR_RAISED = REPO / "cache" / "evals_raised_cap"
_TOO_LARGE = re.compile(r"mesh too large for this machine: (\d+) unknowns")


def _cap_refusal_dofs(res):
    """Unknown count if this cached result is a 'mesh too large' refusal, else None."""
    m = None if res.get("ok") else _TOO_LARGE.search(str(res.get("reason")))
    return int(m.group(1)) if m else None


def _cache_lookup(cache_dir, key):
    """Cached result for `key`, or None.  With a raised cap the raised-cap folder is read first and
    a refusal the current cap would now admit counts as a miss (it has to be solved)."""
    dirs = [CACHE_DIR_RAISED, cache_dir] if RAISED_CAP and cache_dir == CACHE_DIR else [cache_dir]
    for d in dirs:
        p = d / (key + ".json")
        if not p.exists():
            continue
        res = json.loads(p.read_text())
        n = _cap_refusal_dofs(res)
        if RAISED_CAP and n is not None and n <= MAX_DOFS_3D:
            continue
        return res
    return None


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
    res = _cache_lookup(cache_dir, key)
    if RAISED_CAP and cache_dir == CACHE_DIR:
        cache_dir = CACHE_DIR_RAISED                    # new results of a raised-cap run are kept apart
    cache_dir.mkdir(parents=True, exist_ok=True)
    cpath = cache_dir / (key + ".json")
    t0 = time.time()
    if res is not None:
        res["cached"] = True
        _log(log_path, run_tag, res, 0.0)
        return res

    res = dict(eval_id=key, spec=spec, brief=brief_name, cached=False, solver_called=False)
    if RAISED_CAP:
        res["max_dofs_3d"] = MAX_DOFS_3D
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
    try:
        if hasattr(prof, "solid"):                                   # loft (tier 3)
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
    res.update(ok=True, solver_called=True,
               freq_GHz=[round(float(x), 5) for x in f if forecast.F_BAND_GHZ[0] <= x <= forecast.F_BAND_GHZ[1]],
               freq_below_band_GHz=[round(float(x), 5) for x in f if x < forecast.F_BAND_GHZ[0]],
               score=sc, diagnostics=diag,
               solver=dict(SOLVER, n_tets=basis["n_tets"], n_dofs=basis["n_dofs"],
                           eigen_residual_max=basis["eigen_residual_max"]),
               seconds=round(time.time() - t0, 2))
    _save(cpath, res)
    np.savez_compressed(cache_dir / (key + "_w.npz"), pts_mm=basis["pts_mm"].astype(np.float32),
                        w=np.sum(basis["E"].astype(float) ** 2, axis=2).astype(np.float32),
                        freq_GHz=basis["freq_GHz"], ymid=ymid,
                        **({"E_extra": basis["E_extra"], "probe_pts_mm": basis["extra_pts_mm"],
                            "probe_axes": paxes} if use_probes else {}))
    _log(log_path, run_tag, res, res["seconds"])
    return res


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
