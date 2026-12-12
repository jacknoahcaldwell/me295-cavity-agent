r"""robust.py -- how much of a design's score survives what the bench does to it?

The score of a design is computed from simulated mode frequencies and fields.  Two things move
between the simulation and a printed cavity, and an optimizer that only sees the nominal score can
exploit either one:

1. FREQUENCY JITTER (no solver call).  On the printed tapered cavity the measured lines sat within
   about 0.2 % rms of the simulated ones after one common scale factor (10 matched modes,
   sim2real/REPORT.md: ratios 0.9907-0.9971), and near-degenerate pairs were split by 8-12 MHz
   where the simulation gave 0.07 MHz.  The linewidth model (cavity/trackability.py) counts a line
   only if it sits >= 2 linewidths (about 20-30 MHz) from every other visible line, so a score that
   rests on lines 25 MHz apart is fragile.  jitter_score() shifts every mode by an independent
   N(0, sigma) relative error, keeps the fields and the probe pair chosen for the nominal design
   (the probe ports are printed, they cannot move afterwards), recounts which windows are
   trackable and rescores.  It reads only the cached basis of a solved design.

2. PRINT TOLERANCE (solver calls).  perturbed_spec() moves every dimension of a pin design by
   N(0, tol) mm (EOS M290 class: about +/-0.15 mm); the caller re-solves the copies.  This also
   exposes how much of a score is mesh noise, since a 0.15 mm move re-meshes the cavity.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np

from . import forecast, localize, probes, solid3d
from . import trackability as trk
from .briefs import BRIEFS, brief_volume, print_rules
from .evaluate import CACHE_DIR, SOLVER

FREQ_SIGMA = 0.002          # relative, per mode, independent (after a common scale): see the module text
TOL_MM = 0.15


def load_basis(eval_id, cache_dir=CACHE_DIR):
    """(result, basis, ymid) of a solved design from the cache; raises FileNotFoundError if absent."""
    cache_dir = Path(cache_dir)
    res = json.loads((cache_dir / (eval_id + ".json")).read_text())
    z = np.load(cache_dir / ((res.get("reused_from") or eval_id) + "_w.npz"))
    basis = dict(pts_mm=z["pts_mm"].astype(float), w=z["w"].astype(float),
                 freq_GHz=np.asarray(z["freq_GHz"], float), E_extra=z["E_extra"],
                 extra_pts_mm=z["probe_pts_mm"], probe_axes=z["probe_axes"],
                 track_model=BRIEFS[res["brief"]].get("track_model"),
                 exact_lattice=BRIEFS[res["brief"]].get("exact_lattice"))
    return res, basis, float(z["ymid"])


def pair_mask(basis, a, b):
    """Trackable windows of the FIXED probe pair (a, b) under the linewidth model."""
    cw, wins, _, f, _ = probes.window_coupling(basis, basis["probe_axes"])
    beta = trk.LW["c_probe"] * 1e6 * cw
    return trk.lw_trackable(f, wins, beta[:, a], beta[:, b])[1]


def recorded_pair(res, basis):
    """Candidate indices of the probe pair stored with the solved design, or None.  The pair is the
    one the design was scored with; searching for it again from the cached (float32) weights can
    land on a different, numerically tied pair and so on a different nominal score."""
    pr = ((res.get("diagnostics") or {}).get("probes") or {}).get("pair")
    if not pr or len(pr) != 2:
        return None
    try:
        prof = solid3d.audit(res["spec"], brief_volume(res["spec"], res["brief"]), rules=print_rules(res["brief"]))[0]
        labels = probes.candidates(prof)[2]
        a, b = labels.index(pr[0]), labels.index(pr[1])
    except (ValueError, KeyError, TypeError):
        return None
    return (a, b) if len(labels) == len(basis["probe_axes"]) else None


def _objective(basis, brief, vol_mL, mask):
    b = localize.blob_score(basis, vol_mL * 1e3, pitch=SOLVER["pitch"], window_mask=mask,
                            ell_frac=brief.get("blob_ell_frac", localize.ELL_FRAC), diagnostics=False)
    return 100.0 * b["localizable_3d"]


def jitter_score(eval_id, sigma=FREQ_SIGMA, draws=32, seed=0, cache_dir=CACHE_DIR):
    """Objective of a solved design under independent relative frequency errors (no solver call)."""
    res, basis, ymid = load_basis(eval_id, cache_dir)
    brief = BRIEFS[res["brief"]]
    if brief.get("track_model") != "linewidth" or brief.get("objective") != "blob3d":
        raise ValueError("jitter_score is defined for the linewidth-model blob briefs (D4, D5)")
    vol = brief_volume(res["spec"], res["brief"])
    pair = recorded_pair(res, basis)
    if pair is not None:
        mask = pair_mask(basis, *pair)
    else:                                                # no pair stored (or a synthetic basis): search for it
        pair, _, mask, _, _, _ = probes.best_pair(basis, ymid, basis["probe_axes"], brief["zones"],
                                                   n_rel=brief.get("n_rel", forecast.N_REL))
    out = dict(eval_id=eval_id, sigma=sigma, draws=draws, cached_objective=(res.get("score") or {}).get("objective"))
    if pair is None:
        out.update(nominal=0.0, mean=0.0, p10=0.0, min=0.0, max=0.0, std=0.0, tracked_nominal=0, tracked_mean=0.0)
        return out
    nominal = _objective(basis, brief, vol, mask)
    rng = np.random.default_rng([int(seed), int(eval_id[:8], 16)])        # the same draws whenever it is rescored
    f0, ys, nt = basis["freq_GHz"], [], []
    for _ in range(draws):
        b2 = dict(basis, freq_GHz=f0 * (1.0 + sigma * rng.standard_normal(len(f0))))
        m = pair_mask(b2, *pair)
        ys.append(_objective(b2, brief, vol, m)); nt.append(int(m.sum()))
    ys = np.array(ys) if ys else np.array([nominal])
    out.update(nominal=round(nominal, 3), mean=round(float(ys.mean()), 3), p10=round(float(np.percentile(ys, 10)), 3),
               min=round(float(ys.min()), 3), max=round(float(ys.max()), 3), std=round(float(ys.std()), 3),
               tracked_nominal=int(np.sum(mask)), tracked_mean=round(float(np.mean(nt)), 2) if nt else float(np.sum(mask)),
               pair=[int(pair[0]), int(pair[1])])
    return out


# ------------------------------------------------- briefs whose OBJECTIVE is the jitter mean (D6) --
def label_pair(labels, pair_labels):
    """Indices of a stored probe pair (two label dicts) in the candidate list, or None."""
    try:
        return labels.index(pair_labels[0]), labels.index(pair_labels[1])
    except (ValueError, TypeError, IndexError):
        return None


def stored_pair(res):
    """The probe pair a solved result was scored with, as candidate indices, from the profile stored
    in the result (works for any revolved base, whatever metal is inside it); None if there is none."""
    if res.get("profile") is None:
        return None
    labels = probes.candidates(np.asarray(res["profile"], float))[2]
    return label_pair(labels, ((res.get("diagnostics") or {}).get("probes") or {}).get("pair"))


def jitter_basis(basis, brief, vol_mL, pair, eval_id, sigma=FREQ_SIGMA, draws=16, seed=0):
    """jitter_score for a basis that is already in hand (in memory during an evaluation, or loaded):
    the objective under independent relative frequency errors with the probe pair (a, b) kept."""
    out = dict(sigma=sigma, draws=draws)
    if pair is None:
        out.update(nominal=0.0, mean=0.0, p10=0.0, min=0.0, std=0.0, tracked_nominal=0, tracked_mean=0.0)
        return out
    mask = pair_mask(basis, *pair)
    nominal = _objective(basis, brief, vol_mL, mask)
    rng = np.random.default_rng([int(seed), int(eval_id[:8], 16)])        # the same draws whenever it is rescored
    f0, ys, nt = np.asarray(basis["freq_GHz"], float), [], []
    for _ in range(draws):
        b2 = dict(basis, freq_GHz=f0 * (1.0 + sigma * rng.standard_normal(len(f0))))
        m = pair_mask(b2, *pair)
        ys.append(_objective(b2, brief, vol_mL, m)); nt.append(int(m.sum()))
    ys = np.array(ys) if ys else np.array([nominal])
    out.update(nominal=round(nominal, 3), mean=round(float(ys.mean()), 3), p10=round(float(np.percentile(ys, 10)), 3),
               min=round(float(ys.min()), 3), std=round(float(ys.std()), 3), tracked_nominal=int(np.sum(mask)),
               tracked_mean=round(float(np.mean(nt)), 2) if nt else float(np.sum(mask)))
    return out


def jitter_objective(basis, brief, vol_mL, pair, eval_id, nominal):
    """Score fields of a brief whose objective is the jitter mean (brief["jitter"]): `objective`
    becomes the mean over the draws, the nominal value moves to `objective_nominal`."""
    j = brief["jitter"]
    r = jitter_basis(basis, brief, vol_mL, pair, eval_id, sigma=j["sigma"], draws=j["draws"], seed=j.get("seed", 0))
    return dict(objective=r["mean"], objective_nominal=nominal, jitter=r)


def upgrade_cached(res, cache_dir=CACHE_DIR):
    """A solved result that was cached before its brief scored under jitter: score it again from the
    cached fields (no solver) with the brief's current rules.  Returns the updated result."""
    brief = BRIEFS[res["brief"]]
    _, basis, _ = load_basis(res["eval_id"], cache_dir)
    vol = brief_volume(res["spec"], res["brief"])
    pair = stored_pair(res)
    sc, diag = dict(res.get("score") or {}), dict(res.get("diagnostics") or {})
    if pair is not None:
        b = localize.blob_score(basis, vol * 1e3, pitch=SOLVER["pitch"], window_mask=pair_mask(basis, *pair),
                                ell_frac=brief.get("blob_ell_frac", localize.ELL_FRAC))
        diag["blob"] = b.pop("diagnostics", {})
        sc["blob"] = b
        sc["objective"] = round(100.0 * b["localizable_3d"], 3)
    sc.update(jitter_objective(basis, brief, vol, pair, res["eval_id"], sc.get("objective", 0.0)))
    sc["rescored_from_cache"] = True
    return dict(res, score=sc, diagnostics=diag)


def perturbed_spec(spec, brief_name, rng, tol_mm=TOL_MM, tries=200):
    """A copy of a frustum + off-axis-pin design with every dimension moved by N(0, tol_mm): body
    radii, and each pin's radial position, tangential position, radius and length.  Pins are written
    with an absolute r_center.  Redrawn until the copy passes the brief's print audit (a design that
    sits exactly on a clearance limit would otherwise fail half the time); None if none does."""
    rules = print_rules(brief_name)
    vol = brief_volume(spec, brief_name)
    posts = solid3d.audit(spec, vol, rules=rules)[1]
    for _ in range(tries):
        s = copy.deepcopy(spec)
        for k, v in s["params"].items():
            if isinstance(v, (int, float)):
                s["params"][k] = round(float(v) + tol_mm * rng.standard_normal(), 4)
        for ft, pg in zip(s.get("features3d", []), posts):
            rc = float(np.hypot(pg["cx"], pg["cz"]))
            ft.pop("r_frac", None)
            ft["r_center"] = round(rc + tol_mm * rng.standard_normal(), 4)
            ft["angle_deg"] = round(float(ft.get("angle_deg", 0.0))
                                    + float(np.degrees(tol_mm * rng.standard_normal() / max(rc, 1.0))), 4)
            ft["post_r"] = round(float(ft["post_r"]) + tol_mm * rng.standard_normal(), 4)
            ft["post_len"] = round(float(ft["post_len"]) + tol_mm * rng.standard_normal(), 4)
        try:
            if not solid3d.audit(s, vol, rules=rules)[3]:
                return s
        except (ValueError, KeyError, TypeError):
            pass
    return None
