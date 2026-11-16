r"""probes.py -- probe placement: which tracker windows can a pair of probes actually SEE?

A mode is only measurable if the probes couple to it.  An electric probe (a short monopole
pushed DEPTH_MM into the fluid through a hole) couples to a mode in proportion to the
squared field component along the probe at its tip, with the mode normalised to unit energy:

    c_p(mode) = (E(tip_p) . n_p)^2          n_p = probe axis (inward)

For a window (a singlet, or a doublet tracked as one line) the coupling is the sum over its
modes, so it is independent of how a degenerate pair happens to be rotated.  In transmission
between probes a and b the peak |S21| scales as c_a c_b, so a window is OBSERVABLE if

    10 log10( c_a c_b / max over trackable windows of c_a c_b ) >= -DR_DB.

Candidates (sampled in the same FEM solve, no extra solver call):
  * wall probes: N_HEIGHTS heights over the barrel x AZIMUTHS, radial, tip DEPTH_MM inside the wall;
  * end probes: on the axis through the bottom / top port, axial, tip DEPTH_MM into the fluid.
Every probe pair is scored (exhaustively; it is cheap linear algebra), and the design's score
is that of the best pair.  The pull of the probe on the frequencies is not modelled.
"""
from __future__ import annotations

import itertools

import numpy as np

from . import forecast
from . import trackability as trk
from .geometry import R_PORT, STUB_LEN

DEPTH_MM = 3.0
N_HEIGHTS = 16
AZIMUTHS_DEG = (0, 60, 120, 180, 240, 300)
DR_DB = 30.0        # 20 dB loses windows even for the best pair; 40 dB is generous
END_MARGIN_MM = 4.0


def outer_radius(prof, y):
    """Largest wall radius of the (r, y) half-section polygon at height y (nan if none)."""
    v = np.asarray(prof, float)
    r_best = np.nan
    for (r0, y0), (r1, y1) in zip(v, np.roll(v, -1, axis=0)):
        if (y0 - y) * (y1 - y) <= 0 and y0 != y1:
            r = r0 + (r1 - r0) * (y - y0) / (y1 - y0)
            r_best = r if np.isnan(r_best) else max(r_best, r)
    return r_best


def candidates(prof):
    """Candidate probe tips: (pts_mm (N, 3), axes (N, 3), labels [dict])."""
    if hasattr(prof, "probe_candidates"):                      # a loft (cavity/loft.py)
        return prof.probe_candidates(N_HEIGHTS, AZIMUTHS_DEG, DEPTH_MM, END_MARGIN_MM)
    v = np.asarray(prof, float)
    ymin, ymax = v[:, 1].min(), v[:, 1].max()
    lo, hi = ymin + STUB_LEN, ymax - STUB_LEN               # fluid body, without the port stubs
    ys = np.linspace(lo, hi, 400)
    rs = np.array([outer_radius(v, y) for y in ys])
    wide = ys[rs >= R_PORT + DEPTH_MM + 2.0]                # where a wall probe fits
    pts, axes, labels = [], [], []
    if len(wide):
        a, b = wide.min() + END_MARGIN_MM, wide.max() - END_MARGIN_MM
        for y in np.linspace(a, b, N_HEIGHTS):
            r = outer_radius(v, y) - DEPTH_MM
            for az in AZIMUTHS_DEG:
                t = np.radians(az)
                pts.append((r * np.cos(t), y, r * np.sin(t)))
                axes.append((-np.cos(t), 0.0, -np.sin(t)))
                labels.append(dict(kind="wall", height_frac=round(float((y - lo) / (hi - lo)), 3),
                                   angle_deg=az))
    for end, y, ax in (("bottom", lo + DEPTH_MM, 1.0), ("top", hi - DEPTH_MM, -1.0)):
        pts.append((0.0, y, 0.0)); axes.append((0.0, ax, 0.0))
        labels.append(dict(kind="end", end=end))
    return np.array(pts, float), np.array(axes, float), labels


def _windows(basis, band_GHz=forecast.F_BAND_GHZ, iso_MHz=trk.ISO_MHZ):
    f_all = np.asarray(basis["freq_GHz"], float)
    inb = (f_all >= band_GHz[0]) & (f_all <= band_GHz[1])
    f = f_all[inb]
    w = trk.basis_weights(basis, inb)
    kinds = trk.azimuthal_kind(np.asarray(basis["pts_mm"], float), w)
    wins = trk.make_windows(f, kinds, basis.get("track_model"))
    if basis.get("track_model") == "linewidth":             # decided per probe pair (best_pair)
        track = np.ones(len(wins), bool)
    else:
        track = trk.window_isolation_MHz(f, wins) >= iso_MHz
    return inb, f, w, wins, track


def window_coupling(basis, axes):
    """cw (n_windows, n_candidates): summed coupling of each window to each candidate tip;
    candidates whose tip fell outside the mesh (inside a post, say) get nan."""
    inb, f, w, wins, track = _windows(basis)
    Ex = np.asarray(basis["E_extra"], float)[inb]                   # (M, N, 3)
    c = np.einsum("mnk,nk->mn", Ex, axes) ** 2                      # (M, N)
    cw = np.array([c[idxs].sum(axis=0) for idxs, _ in wins])        # (W, N)
    return cw, wins, track, f, w


def observable(cw_a, cw_b, track, dr_db=DR_DB):
    s = cw_a * cw_b
    ref = np.max(np.where(track, s, 0.0))
    if not ref > 0:
        return np.zeros_like(track)
    with np.errstate(divide="ignore"):
        return 10 * np.log10(np.maximum(s, 1e-300) / ref) >= -dr_db


def best_pair(basis, ymid, axes, zones, n_rel=forecast.N_REL, sigma=forecast.SIGMA_MHZ, dr_db=DR_DB):
    """Exhaustive search over candidate pairs.  Returns (best (a, b), dof, mask, cw, track)."""
    cw, wins, track, f, w = window_coupling(basis, axes)
    valid = [j for j in range(cw.shape[1]) if np.all(np.isfinite(cw[:, j]))]
    zid, _ = forecast.zone_index(np.asarray(basis["pts_mm"], float), ymid, zones, n_rel=n_rel)
    rows = np.array([w[idxs].mean(axis=0) for idxs, _ in wins])
    fw = np.array([f[idxs].mean() for idxs, _ in wins])
    Z, _ = forecast.zone_matrix(rows, zid)
    S_all = (forecast.K * fw[:, None] * 1e3) * Z

    def dof(mask):
        idx = np.flatnonzero(mask)
        if len(idx) < 2:
            return 0.0
        fs = fw[idx]
        P = np.eye(len(idx)) - np.outer(fs, fs) / (fs @ fs)
        sv = np.linalg.svd(P @ S_all[idx], compute_uv=False)
        return float(np.sum(sv ** 2 / (sv ** 2 + sigma ** 2)))

    best = (None, -1.0, None)
    lw_mode = basis.get("track_model") == "linewidth"
    if lw_mode:
        beta = trk.LW["c_probe"] * 1e6 * cw                         # (W, N) coupling per probe
        any_vis = np.zeros(len(wins), bool)
    for a, b in itertools.combinations(valid, 2):
        if lw_mode:
            vis, m, _, _, _ = trk.lw_trackable(f, wins, beta[:, a], beta[:, b])
            any_vis |= vis
        else:
            m = track & observable(cw[:, a], cw[:, b], track, dr_db)
        d = dof(m)
        if d > best[1] + 1e-9:
            best = ((a, b), d, m)
    if lw_mode:                     # "track" = windows that SOME probe pair makes visible
        track = any_vis
    return best[0], best[1], best[2], cw, track, dof(track)


def score_with_probes(basis, ymid, zones="axial_rel", n_rel=forecast.N_REL, dr_db=DR_DB):
    """The localization score of the best probe pair, with probe diagnostics."""
    axes, labels = basis["probe_axes"], basis["probe_labels"]
    pair, d, mask, cw, track, dof_all = best_pair(basis, ymid, axes, zones, n_rel=n_rel, dr_db=dr_db)
    if pair is None:
        sc = forecast.localization_score(basis, ymid, zones=zones, n_rel=n_rel,
                                         window_mask=np.zeros(len(track), bool))
        sc["probes"] = dict(error="no valid probe pair (no candidate tips in the fluid)")
        return sc
    sc = forecast.localization_score(basis, ymid, zones=zones, n_rel=n_rel, window_mask=mask)
    a, b = pair
    if basis.get("track_model") == "linewidth":
        return _lw_report(sc, basis, labels, a, b, cw, mask, track)
    # which trackable windows NO pair could see well: best pairwise coupling over all candidates
    valid = np.all(np.isfinite(cw), axis=0)
    cwv = np.where(valid[None, :], cw, 0.0)
    top2 = np.sort(cwv, axis=1)[:, -2:]
    reach = top2[:, 0] * top2[:, 1]
    ref = np.max(np.where(track, cw[:, a] * cw[:, b], 0.0))
    unreach = track & (reach < ref * 10 ** (-dr_db / 10))
    sc["n_observable_windows"] = int(mask.sum())
    sc["_mask"] = mask                       # popped by evaluate (used by the D2 blob score)
    sc["dof_if_every_trackable_window_were_seen"] = round(dof_all, 4)
    sc["probes"] = dict(
        pair=[labels[a], labels[b]],
        dynamic_range_dB=dr_db, depth_mm=DEPTH_MM,
        n_candidates=int(valid.sum()),
        blind_windows_GHz=[round(float(np.mean(fq)), 4) for fq, m, t in
                           zip(_window_freqs(basis), mask, track) if t and not m],
        windows_no_probe_pair_reaches_GHz=[round(float(np.mean(fq)), 4) for fq, u in
                                           zip(_window_freqs(basis), unreach) if u],
    )
    return sc


def _lw_report(sc, basis, labels, a, b, cw, mask, any_vis):
    """D4 diagnostics: why each window is (not) tracked by the chosen pair."""
    inb, f, w, wins, _ = _windows(basis)
    beta = trk.LW["c_probe"] * 1e6 * cw
    vis, trk_ok, s21_db, lw, iso = trk.lw_trackable(f, wins, beta[:, a], beta[:, b])
    rows = []
    for k, (idxs, kind) in enumerate(wins):
        status = "tracked" if trk_ok[k] else ("dark" if not vis[k] else "crowded")
        rows.append(dict(f_GHz=round(float(np.mean([f[j] for j in idxs])), 4), kind=kind, status=status,
                         beta_a=round(float(beta[k, a]), 3), beta_b=round(float(beta[k, b]), 3),
                         s21_peak_dB=round(float(s21_db[k]), 1), linewidth_MHz=round(float(lw[k]), 1),
                         isolation_linewidths=round(float(iso[k]), 2) if np.isfinite(iso[k]) else None,
                         visible_to_some_pair=bool(any_vis[k])))
    sc["n_observable_windows"] = int(mask.sum())
    sc["_mask"] = mask
    sc["probes"] = dict(pair=[labels[a], labels[b]], depth_mm=DEPTH_MM, track_model="linewidth",
                        rule=("visible: peak S21 >= %g dB with beta = %g x 1e6 x (E.n)^2; tracked: visible and >= %g "
                              "linewidths (Q0 %g / (1 + beta_a + beta_b)) from every other visible window"
                              % (trk.LW["s21_min_db"], trk.LW["c_probe"], trk.LW["iso_lw"], trk.LW["q0"])),
                        n_windows=len(wins), n_tracked=int(trk_ok.sum()), n_dark=int((~vis).sum()),
                        n_crowded=int((vis & ~trk_ok).sum()),
                        n_windows_dark_to_every_pair=int((~any_vis).sum()),
                        windows=rows)
    return sc


def _window_freqs(basis):
    inb, f, w, wins, track = _windows(basis)
    return [[f[j] for j in idxs] for idxs, _ in wins]
