r"""forecast.py -- the design objective: how much can this cavity LOCALIZE heptane in oil?

First-order cavity perturbation, two fluids (heptane eps 1.9301 in mineral oil eps 2.1393):

    df_i = K * f_i * sum_k Z[i, k] * c_k,      K = -1/2 (eps_hep - eps_oil) / eps_oil = +4.89 %

Z[i, k] is the fraction of mode (window) i's electric energy in zone k, and c_k is the
heptane volume fraction in zone k, so S = K f Z is in MHz per unit concentration.

Score, with every threshold taken from the physics or the bench (none set by eye):
  * only modes in the instrument band (2-6 GHz, oil frame);
  * only TRACKABLE windows (>= 15 MHz to the nearest foreign mode; degenerate doublets
    count as one window, i.e. one measured line);
  * the common mode (equal df/f on every line) is projected out: it cannot be told apart
    from a temperature change or a uniform concentration change;
  * line noise sigma = 0.3 MHz rms per tracked line (bench tracker evidence).

Outputs:
  * n_resolvable: singular values of P S above sigma (independent localization components);
  * dof: sum s^2 / (s^2 + sigma^2), the Tikhonov effective degrees of freedom at noise sigma.
    It is a smooth version of n_resolvable and is what the optimizers maximise.

Zones: "axial" = 6 mm slabs symmetric about the cavity midplane (brief D0, a body of
revolution can only localize along its axis); "3d" = axial x angular x radial zones for
briefs that score azimuthal localization (tier 2).

"axial_rel" (brief D1) = a FIXED number of equal-height slabs spanning the fluid length, so
resolution is relative to the cavity ("which 1/K-th of the cavity is the heptane in") and the
score is capped at K - 1 whatever the size.  With absolute 6 mm slabs a longer cavity simply
has more zones to resolve, and with 20 calls every D0 optimizer seed ran to the 250 mL cap.
"""
from __future__ import annotations

import numpy as np

from . import geometry
from . import trackability as trk

EPS1, EPS2 = geometry.EPS_OIL, geometry.EPS_HEPTANE
K = -0.5 * (EPS2 - EPS1) / EPS1
SIGMA_MHZ = 0.3
F_BAND_GHZ = (2.0, 6.0)
SLAB_MM = 6.0
N_REL = 24                       # slabs for zones="axial_rel"
ZONES_3D = dict(axial_mm=12.0, n_sectors=6, n_rings=2)


def objective(score):
    """The number every optimizer maximises: score["objective"] if the brief defines one (D2:
    percent of the cavity where a heptane blob is localizable), else the localization dof."""
    score = score or {}
    v = score.get("objective", score.get("dof"))
    return 0.0 if v is None else float(v)


def zone_index(pts_mm, ymid, zones="axial", slab_mm=SLAB_MM, zones_3d=None, n_rel=N_REL):
    """Integer zone id per point (or -1).  Axial slab edges sit at ymid + slab*(k + 1/2),
    symmetric about the midplane, so the slab layout mirrors exactly.  axial_rel: n_rel
    equal slabs over the sampled fluid length (also mirror-symmetric about its centre)."""
    y = pts_mm[:, 1] - ymid
    if zones == "axial":
        return np.round(y / slab_mm).astype(int), None
    if zones == "axial_rel":
        y0, y1 = pts_mm[:, 1].min(), pts_mm[:, 1].max()
        u = (pts_mm[:, 1] - y0) / max(y1 - y0, 1e-9)
        return np.minimum((u * n_rel).astype(int), n_rel - 1), None
    z3 = dict(ZONES_3D, **(zones_3d or {}))
    ka = np.round(y / z3["axial_mm"]).astype(int)
    th = np.mod(np.arctan2(pts_mm[:, 2], pts_mm[:, 0]), 2 * np.pi)
    ks = np.floor(th / (2 * np.pi / z3["n_sectors"])).astype(int)
    r = np.hypot(pts_mm[:, 0], pts_mm[:, 2])
    rmax = r.max() + 1e-9
    ring_edges = rmax * np.sqrt(np.arange(1, z3["n_rings"]) / z3["n_rings"])   # equal-area rings
    kr = np.searchsorted(ring_edges, r)
    return (ka * z3["n_sectors"] + ks) * z3["n_rings"] + kr, z3


def zone_matrix(w, zid):
    """Z[i, k]: energy fraction of row i in zone k (zones relabelled 0..nz-1)."""
    labels, inv = np.unique(zid, return_inverse=True)
    Z = np.zeros((w.shape[0], len(labels)))
    np.add.at(Z.T, inv, w.T)
    return Z, labels


def localization_score(basis, ymid, zones="axial", sigma_MHz=SIGMA_MHZ, iso_MHz=trk.ISO_MHZ,
                       band_GHz=F_BAND_GHZ, zones_3d=None, diagnostics=True, n_rel=N_REL,
                       window_mask=None):
    """Noise-aware localization score of a mode basis dict (pts_mm, E, freq_GHz)."""
    pts = np.asarray(basis["pts_mm"], float)
    f_all = np.asarray(basis["freq_GHz"], float)
    inb = (f_all >= band_GHz[0]) & (f_all <= band_GHz[1])
    f = f_all[inb]
    w = trk.basis_weights(basis, inb)
    kinds = trk.azimuthal_kind(pts, w)
    tm = basis.get("track_model")
    wins = trk.make_windows(f, kinds, tm)
    iso = trk.window_isolation_MHz(f, wins)
    track = iso >= iso_MHz
    if tm == "linewidth" and window_mask is not None:   # D4: the probe-pair mask IS the trackability
        track = np.asarray(window_mask, bool)
    elif window_mask is not None:               # e.g. windows a probe pair cannot see
        track = track & np.asarray(window_mask, bool)
    zid, z3 = zone_index(pts, ymid, zones, zones_3d=zones_3d, n_rel=n_rel)

    rows, fw = [], []
    for (idxs, _), ok in zip(wins, track):
        if ok:
            rows.append(w[idxs].mean(axis=0))
            fw.append(f[idxs].mean())
    out = dict(zones=zones, sigma_MHz=sigma_MHz, iso_MHz=iso_MHz,
               n_modes_in_band=int(len(f)), n_windows=len(wins),
               n_trackable_windows=int(track.sum()))
    if len(rows) >= 2:
        W = np.array(rows); fw = np.array(fw)
        Z, labels = zone_matrix(W, zid)
        S = (K * fw[:, None] * 1e3) * Z                      # MHz per unit concentration
        P = np.eye(len(fw)) - np.outer(fw, fw) / (fw @ fw)    # remove common mode
        sv = np.linalg.svd(P @ S, compute_uv=False)
        out.update(n_resolvable=int((sv > sigma_MHz).sum()),
                   dof=float(np.sum(sv ** 2 / (sv ** 2 + sigma_MHz ** 2))),
                   singular_values_MHz=[round(float(s), 4) for s in sv[:16]],
                   n_zones=int(len(labels)))
    else:
        out.update(n_resolvable=0, dof=0.0, singular_values_MHz=[], n_zones=0)
        S = P = None

    if diagnostics:
        out["diagnostics"] = _diagnostics(pts, ymid, f, kinds, wins, iso, track, w, iso_MHz,
                                          S, P, zid, zones)
    return out


def _diagnostics(pts, ymid, f, kinds, wins, iso, track, w, iso_MHz, S, P, zid, zones):
    """Structured, physics-level reasons a design scores the way it does (for the agent)."""
    d = {}
    d["windows"] = [dict(freq_GHz=[round(float(f[j]), 4) for j in idxs], kind=kind,
                         isolation_MHz=round(float(g), 2), trackable=bool(ok))
                    for (idxs, kind), g, ok in zip(wins, iso, track)]
    d["n_m0"] = int(kinds.count("m0"))
    d["n_doublet_windows"] = int(sum(1 for _, k in wins if k == "doublet"))
    d["untrackable_reason"] = ("windows closer than %.0f MHz to a neighbour are dropped; "
                               "they carry no measurable information" % iso_MHz)
    # axial mirror (top/bottom) information: antisymmetric share of each trackable window
    y = pts[:, 1] - ymid
    up, dn = y > 1e-6, y < -1e-6
    asym = []
    for (idxs, _), ok in zip(wins, track):
        if ok:
            ww = w[idxs].mean(axis=0)
            asym.append(abs(ww[up].sum() - ww[dn].sum()))
    d["top_bottom_asymmetry_per_window"] = [round(float(a), 3) for a in asym]
    d["n_windows_with_top_bottom_asymmetry_gt_0p05"] = int(sum(a > 0.05 for a in asym))
    # azimuthal information: a body of revolution has none
    th = np.arctan2(pts[:, 2], pts[:, 0])
    az = np.abs(w @ np.exp(1j * th)) if len(w) else np.array([])
    d["max_first_azimuthal_harmonic"] = round(float(az.max()) if len(az) else 0.0, 4)
    # zone coverage: sensitivity reaching each zone after common-mode removal
    if S is not None and zones == "axial":
        col = np.linalg.norm(P @ S, axis=0)
        labels = np.unique(zid)
        d["axial_zone_sensitivity_MHz"] = {"%+.0f mm" % (lab * SLAB_MM): round(float(c), 3)
                                           for lab, c in zip(labels, col)}
        weak = [lab * SLAB_MM for lab, c in zip(labels, col) if c < 3 * SIGMA_MHZ]
        d["axial_zones_below_3sigma_mm"] = [float(x) for x in weak]
    if S is not None and zones == "axial_rel":
        col = np.linalg.norm(P @ S, axis=0)
        labels = np.unique(zid)
        n = int(labels.max()) + 1
        # position of each slab as a fraction of the fluid length (0 = bottom, 1 = top)
        d["axial_zone_sensitivity_MHz"] = {"%.2f-%.2f" % (lab / n, (lab + 1) / n): round(float(c), 3)
                                           for lab, c in zip(labels, col)}
        d["axial_zones_below_3sigma"] = ["%.2f-%.2f" % (lab / n, (lab + 1) / n)
                                         for lab, c in zip(labels, col) if c < 3 * SIGMA_MHZ]
    return d
