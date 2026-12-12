r"""predict.py -- what would this piece of metal do to the modes?  From cached fields, no solver.

For a SOLVED open design (brief D6) the cache keeps the E and H vectors of every mode on half of
the sample points.  Putting a small piece of metal into the fluid moves each mode by Slater's
perturbation theorem,

    df / f = 1/2 * integral over the metal of ( |H|^2 - |E|^2 ) dV        (fields normalised so
                                                                            that each integrates to 1)

so metal where a mode's electric field is strong lowers that mode, metal where its magnetic field
is strong raises it.  Modes that are close in frequency (twins, crowded lines) mix, so the estimate
is made in the subspace of all cached modes: with K = diag(k_i^2) and

    M_ij = 1/2 * integral over the metal of ( H_i . H_j - E_i . E_j ) dV,

the new k^2 are the eigenvalues of K^(1/2) (1 + 2 g M) K^(1/2).  g = 1 is plain Slater; a
protruding object concentrates the field around itself, so real shifts are larger (GAIN, fitted
once on solved pairs: see results/D6_predict_check.md).  The fluid volume is then restored by
growing the body, which lowers every mode by roughly dV / (3 V).

This is FIRST ORDER.  It ranks where and what to add; it does not replace a solve, and it cannot
predict the new field patterns (so not the new score).  Checked against solved pairs on 2026-12-02
(analysis/predict_check.py -> results/D6_predict_check.md):

    wall bumps        good: correlation 0.8-0.9 with the solved shifts, sign right on 40 of 42 shifts
                      over 5 MHz; real shifts are about 2.5 times the estimate
    wall fins         usable for ranking (correlation 0.7, sign right on 20 of 24)
    rods, cuts        NOT reliable (correlation 0.1-0.6, sign right on about 2 of 3): a rod of
                      20-35 mm is itself resonant in the band, moves modes by 100-200 MHz and can add
                      a line of its own; a cut removes a fifth of the fluid.  predict() says so in
                      its notes (RELIABILITY).

    F = load(eval_id)                      cached fields + the body frame of that design
    predict(F, primitive_spec)             mode table before / after, twins, crowding
    mode_maps(F)                           per mode: where it lives, where metal would move it most
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from . import open3d
from . import trackability as trk
from .forecast import F_BAND_GHZ

GAIN = 2.5                 # multiplies M: fitted on the wall-bump pairs of the validation (2.3-2.9)
RELIABILITY = {"bump": "good for ranking (validated on wall bumps)",
               "plate": "rough: usable for ranking a wall fin, not for a bar across the fluid",
               "rod": "NOT reliable: a rod is resonant in the band; expect shifts of 100-200 MHz, possibly a new "
                      "line, and signs wrong about one time in three. Solve it.",
               "cut": "NOT reliable: a cut is far too large for a first-order estimate. Solve it."}
T_BINS, PHI_BINS = 5, 6
RHO_EDGES = (0.0, 0.5, 1.01)


def load(eval_id, cache_dir):
    """Cached fields of a solved D6 design.  Raises ValueError if the design has none."""
    cache_dir = Path(cache_dir)
    js = cache_dir / (eval_id + ".json")
    if not js.exists():
        raise ValueError("no cached result for %s" % eval_id)
    res = json.loads(js.read_text())
    if not res.get("ok"):
        raise ValueError("%s did not solve (%s): nothing to predict from" % (eval_id, res.get("reason")))
    z = np.load(cache_dir / (eval_id + "_w.npz"))
    if "fld_E" not in z:
        raise ValueError("%s has no cached field vectors (only briefs with cache_fields keep them)" % eval_id)
    sc = float(z["fld_scale"])
    pts = np.asarray(z["pts_mm"], float)[z["fld_idx"]]
    prof = np.asarray(res["profile"], float)
    return dict(eval_id=eval_id, spec=res["spec"], brief=res["brief"], prof=prof, frame=open3d.Frame(prof),
                pts=pts, dV=float(z["fld_dV_mm3"]), E=z["fld_E"].astype(np.float32) / sc,
                H=z["fld_H"].astype(np.float32) / sc, f=np.asarray(z["fld_freq_GHz"], float),
                fluid_mm3=float(res["build"].get("fluid_mL", res["build"].get("volume_mL"))) * 1e3)


def _mask(F, primitive):
    """Sample points the new primitive would occupy (it is placed in the solved design's body frame)."""
    pg, issues = open3d.resolve(primitive, F["frame"])
    return open3d.inside([pg], F["pts"]), issues


def shift_matrix(F, mask):
    E, H = F["E"][:, mask].astype(float), F["H"][:, mask].astype(float)
    return 0.5 * F["dV"] * (np.einsum("ink,jnk->ij", H, H) - np.einsum("ink,jnk->ij", E, E))


def shifted(F, mask, gain=None, restore_volume=True):
    """New mode frequencies (GHz, sorted) with the masked points turned into metal."""
    g = GAIN if gain is None else float(gain)
    k = np.asarray(F["f"], float)
    S = k[:, None] * (np.eye(len(k)) + 2.0 * g * shift_matrix(F, mask)) * k[None, :]
    f_new = np.sqrt(np.clip(np.linalg.eigvalsh(0.5 * (S + S.T)), 0.0, None))
    if restore_volume:
        f_new = f_new * (1.0 - float(mask.sum()) * F["dV"] / (3.0 * F["fluid_mm3"]))
    return np.sort(f_new)


def _isolation(f, ql=trk.LW["ql_nom"], iso_lw=trk.LW["iso_lw"]):
    """Per line: gap to its nearest neighbour (MHz) and whether that is at least iso_lw linewidths."""
    f = np.asarray(f, float)
    gap = np.full(len(f), np.inf)
    if len(f) > 1:
        d = np.diff(f) * 1e3
        gap[:-1] = np.minimum(gap[:-1], d)
        gap[1:] = np.minimum(gap[1:], d)
    need = iso_lw * f * 1e3 / ql
    return gap, gap >= need


def predict(F, primitive, gain=None):
    """Mode table before / after adding one primitive to a solved design."""
    mask, issues = _mask(F, primitive)
    vol = float(mask.sum()) * F["dV"]
    f0, f1 = np.sort(F["f"]), shifted(F, mask, gain)
    inb = (f0 >= F_BAND_GHZ[0]) & (f0 <= F_BAND_GHZ[1])
    g0, ok0 = _isolation(f0)
    g1, ok1 = _isolation(f1)
    twins0 = int(np.sum(np.diff(f0[inb]) * 1e3 < trk.PAIR_TOL_MHZ))
    twins1 = int(np.sum(np.diff(f1[inb]) * 1e3 < trk.PAIR_TOL_MHZ))
    modes = [dict(mode=int(i), f_GHz=round(float(f0[i]), 4), f_pred_GHz=round(float(f1[i]), 4),
                  shift_MHz=round(float(f1[i] - f0[i]) * 1e3, 1),
                  gap_MHz=round(float(g0[i]), 1), gap_pred_MHz=round(float(g1[i]), 1),
                  isolated=bool(ok0[i]), isolated_pred=bool(ok1[i]))
             for i in np.nonzero(inb)[0]]
    notes = ["first-order estimate: use it to rank options, then solve",
             "%s: %s" % (primitive["type"], RELIABILITY[primitive["type"]])]
    if vol < 4 * F["dV"]:
        notes.append("the primitive covers under 4 sample points in the fluid: the estimate is noise")
    if vol > 0.05 * F["fluid_mm3"]:
        notes.append("the primitive is over 5 % of the fluid: first order is unreliable at this size")
    return dict(eval_id=F["eval_id"], primitive=primitive["type"], metal_in_fluid_mL=round(vol / 1e3, 3), print_issues=issues,
                isolated_lines=int(ok0[inb].sum()), isolated_lines_pred=int(ok1[inb].sum()),
                twin_pairs=twins0, twin_pairs_pred=twins1, modes=modes, notes=notes)


def rank_additions(eval_id, candidates, cache_dir, draws=3):
    """Predicted change of the OBJECTIVE for each candidate primitive added to a solved design.

    The predictor gives new mode frequencies, not new field patterns.  So the design's objective is
    recomputed with the predicted frequencies and the UNCHANGED fields and probe pair, as the mean
    over `draws` frequency-jitter draws that are the same for the baseline and for every candidate.
    What it can see is therefore only what a frequency move does to the tracked lines (twins split,
    crowded lines freed or newly crowded); it cannot see that the metal also changes where the
    modes are sensitive.  Returns (baseline value, [gain or None per candidate]); None = the
    candidate is malformed or touches under 4 sample points."""
    from . import robust
    from .briefs import BRIEFS, brief_volume
    res, basis, _ = robust.load_basis(eval_id, cache_dir)
    F = load(eval_id, cache_dir)
    brief = BRIEFS[res["brief"]]
    vol = brief_volume(res["spec"], res["brief"])
    pair = robust.stored_pair(res)
    if pair is None or not np.allclose(F["f"], basis["freq_GHz"]):
        return 0.0, [None] * len(candidates)
    sigma = float((brief.get("jitter") or {}).get("sigma", robust.FREQ_SIGMA))
    Z = np.random.default_rng([int(eval_id[:8], 16), 77]).standard_normal((int(draws), len(F["f"])))
    order = np.argsort(F["f"])

    def value(f):                                    # f in the cached mode order
        ys = []
        for z in Z:
            b2 = dict(basis, freq_GHz=f * (1.0 + sigma * z))
            ys.append(robust._objective(b2, brief, vol, robust.pair_mask(b2, *pair)))
        return float(np.mean(ys))

    base, gains = value(np.asarray(basis["freq_GHz"], float)), []
    for prim in candidates:
        try:
            mask, _ = _mask(F, prim)
        except ValueError:
            gains.append(None); continue
        if mask.sum() < 4:
            gains.append(None); continue
        f = np.empty(len(order))
        f[order] = shifted(F, mask)                  # sorted new lines go to the modes in their old order
        gains.append(round(value(f) - base, 3))
    return round(base, 3), gains


def mode_maps(F, top=2):
    """Per in-band mode: where its electric energy is (by height fifth and by 60 deg sector) and the
    cells where a little metal would lower or raise it most (MHz per mL of metal)."""
    fr, pts = F["frame"], F["pts"]
    t = np.clip((pts[:, 1] - fr.y_bot) / fr.H, 0.0, 0.999)
    rr = np.hypot(pts[:, 0], pts[:, 2])
    rho = np.clip(rr / fr.wall_r(pts[:, 1]), 0.0, 1.0)
    phi = np.degrees(np.arctan2(pts[:, 2], pts[:, 0])) % 360.0
    it = (t * T_BINS).astype(int)
    ip = (phi / (360.0 / PHI_BINS)).astype(int) % PHI_BINS
    ir = np.digitize(rho, RHO_EDGES[1:-1])
    cell = (it * PHI_BINS + ip) * (len(RHO_EDGES) - 1) + ir
    ncell = T_BINS * PHI_BINS * (len(RHO_EDGES) - 1)
    count = np.maximum(np.bincount(cell, minlength=ncell), 1)

    def where(c):
        ir_, rest = c % (len(RHO_EDGES) - 1), c // (len(RHO_EDGES) - 1)
        ip_, it_ = rest % PHI_BINS, rest // PHI_BINS
        return [round((it_ + 0.5) / T_BINS, 2), round(0.5 * (RHO_EDGES[ir_] + min(RHO_EDGES[ir_ + 1], 1.0)), 2),
                round((ip_ + 0.5) * 360.0 / PHI_BINS, 0)]

    f = np.asarray(F["f"], float)
    order = np.argsort(f)
    gap, ok = _isolation(f[order])
    out = []
    for rank, j in enumerate(order):
        if not F_BAND_GHZ[0] <= f[j] <= F_BAND_GHZ[1]:
            continue
        e2 = np.sum(F["E"][j].astype(float) ** 2, axis=1)
        h2 = np.sum(F["H"][j].astype(float) ** 2, axis=1)
        tot = max(e2.sum(), 1e-30)
        dens = 0.5 * (np.bincount(cell, weights=h2 - e2, minlength=ncell) / count)        # df/f per mm3 of metal
        mhz_per_mL = dens * f[j] * 1e3 * 1e3
        lo, hi = np.argsort(mhz_per_mL)[:top], np.argsort(mhz_per_mL)[::-1][:top]
        out.append(dict(mode=int(rank), f_GHz=round(float(f[j]), 4), gap_MHz=round(float(gap[rank]), 1),
                        isolated=bool(ok[rank]),
                        E_by_height=[round(float(e2[it == b].sum() / tot), 2) for b in range(T_BINS)],
                        E_by_sector=[round(float(e2[ip == b].sum() / tot), 2) for b in range(PHI_BINS)],
                        lowers_most=[dict(at=where(int(c)), MHz_per_mL=round(float(mhz_per_mL[c]), 1)) for c in lo],
                        raises_most=[dict(at=where(int(c)), MHz_per_mL=round(float(mhz_per_mL[c]), 1)) for c in hi]))
    return dict(eval_id=F["eval_id"], cells="at = [t, rho, phi_deg] of the cell centre; %d height fifths x %d sectors x "
                "inner/outer half" % (T_BINS, PHI_BINS), modes=out)
