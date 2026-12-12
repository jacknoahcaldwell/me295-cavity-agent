r"""localize.py -- zone-free score: WHERE in the cavity can a small heptane blob be located?

A blob of heptane (radius a, volume v0) at point r shifts tracked window i by

    df_i(r) = K f_i * (fraction of window i's electric energy inside the blob at r)

(first-order perturbation, as in forecast.py).  After removing the common mode (temperature),
g(r) = P df(r) is the blob's SIGNATURE: what the instrument sees.  Two things decide whether a
blob at r can be located, both against the line noise sigma (0.3 MHz per window):

  1. local precision (Cramer-Rao): J = dg/dr (W x 3), Fisher F = J^T J / sigma^2, and the
     worst-direction position error e(r) = 1 / sqrt(lambda_min(F)).  A direction the
     signature does not change along (around the axis of a body of revolution, say) gives
     e = infinity;
  2. global ambiguity: some point r' farther than 2*ell away with |g(r) - g(r')| < 3 sigma
     (a "twin").  Every symmetry of the cavity creates twins (mirror images, rings).

LOCALIZABLE volume fraction = share of the fluid where e(r) < ell and r has no twin.
Scale-free: ell = ELL_FRAC * V^(1/3) and the blob radius a = ell, so a cavity scaled up or
down scores the same.  The axial variant only asks for the height (error along the axis, and
twins must differ in height), which is what a body of revolution can at best deliver.
"""
from __future__ import annotations

import numpy as np
from scipy.signal import fftconvolve

from . import forecast
from . import trackability as trk

ELL_FRAC = 0.10            # resolution goal: 10 % of the cavity's cube-root size
TWIN_SIGMA = 3.0           # signatures closer than this (in noise units) are confusable


def _lattice(pts, pitch, exact=False):
    """Integer lattice indices of grid points (the sample grids are regular, centred lattices).

    exact=False rounds the coordinates themselves.  That collapses when the grid sits on half-integer
    multiples of the pitch: the grid is centred on the axial midpoint, which for a frustum is
    (r_top - r_bot) / 2, so radii that differ by exactly 2, 6, 10 ... mm (round numbers written by
    hand) put every height on k + 1/2 and neighbouring layers round into each other (found
    2026-12-02; in D5 it lowered the score of 27 hand-written agent designs and of no other arm).
    exact=True (briefs with `exact_lattice`, D6 on) measures from the grid's own corner instead; for
    every other design the two give the same indices."""
    if exact:
        q = np.round((pts - pts.min(axis=0)) / pitch).astype(int)
        return q, q.max(axis=0) + 1
    q = np.round(pts / pitch).astype(int)
    lo = q.min(axis=0)
    return q - lo, q.max(axis=0) - lo + 1


def signatures(basis, window_mask=None, band_GHz=forecast.F_BAND_GHZ, iso_MHz=trk.ISO_MHZ):
    """Per-point energy fractions of the tracked (and observable) windows: rows (W, N), freqs (W,)."""
    f_all = np.asarray(basis["freq_GHz"], float)
    inb = (f_all >= band_GHz[0]) & (f_all <= band_GHz[1])
    f = f_all[inb]
    w = trk.basis_weights(basis, inb)
    kinds = trk.azimuthal_kind(np.asarray(basis["pts_mm"], float), w)
    tm = basis.get("track_model")
    wins = trk.make_windows(f, kinds, tm)
    keep = trk.window_isolation_MHz(f, wins) >= iso_MHz
    if tm == "linewidth" and window_mask is not None:    # D4: the probe-pair mask IS the trackability
        keep = np.asarray(window_mask, bool).copy()
    elif window_mask is not None:
        keep &= np.asarray(window_mask, bool)
    rows = np.array([w[idx].mean(axis=0) for (idx, _), k in zip(wins, keep) if k])
    fw = np.array([f[idx].mean() for (idx, _), k in zip(wins, keep) if k])
    return rows, fw


def blob_score(basis, volume_mm3, pitch=2.0, window_mask=None, sigma=forecast.SIGMA_MHZ,
               ell_frac=ELL_FRAC, twin_sigma=TWIN_SIGMA, sub=2, diagnostics=True):
    pts = np.asarray(basis["pts_mm"], float)
    rows, fw = signatures(basis, window_mask)
    ell = ell_frac * volume_mm3 ** (1.0 / 3.0)
    out = dict(ell_mm=round(ell, 3), blob_mL=round(4 / 3 * np.pi * ell ** 3 / 1e3, 4), n_windows=len(fw))
    if len(fw) < 3:
        out.update(localizable_3d=0.0, localizable_axial=0.0)
        return out
    idx, shape = _lattice(pts, pitch, exact=bool(basis.get("exact_lattice")))
    inside = np.zeros(shape, bool); inside[tuple(idx.T)] = True
    # blob = ball of radius ell: per-window energy fraction inside the ball, via FFT convolution
    rc = int(np.ceil(ell / pitch))
    g1 = np.arange(-rc, rc + 1) * pitch
    X, Y, Z = np.meshgrid(g1, g1, g1, indexing="ij")
    ball = (X ** 2 + Y ** 2 + Z ** 2 <= ell ** 2).astype(float)
    P = np.eye(len(fw)) - np.outer(fw, fw) / (fw @ fw)
    G = np.zeros((len(fw),) + tuple(shape))
    for i in range(len(fw)):
        a = np.zeros(shape); a[tuple(idx.T)] = rows[i]
        G[i] = fftconvolve(a, ball, mode="same")
    G *= (forecast.K * fw * 1e3)[:, None, None, None]                 # MHz
    G = np.tensordot(P, G, axes=(1, 0))                               # common mode removed
    # local precision: central differences where both lattice neighbours are fluid
    grads = np.gradient(G, pitch, axis=(1, 2, 3))                     # 3 x (W, nx, ny, nz)
    ok = inside.copy()
    for ax in range(3):
        ok &= np.roll(inside, 1, ax) & np.roll(inside, -1, ax)
    sel = tuple(idx.T)
    okp = ok[sel]
    J = np.stack([gr[(slice(None),) + sel] for gr in grads], axis=2)  # (W, N, 3)
    F = np.einsum("wni,wnj->nij", J, J) / sigma ** 2                  # (N, 3, 3)
    lam = np.linalg.eigvalsh(F)
    e3 = np.where(lam[:, 0] > 0, 1 / np.sqrt(np.maximum(lam[:, 0], 1e-300)), np.inf)
    Finv = np.linalg.pinv(F, hermitian=True)
    ey = np.sqrt(np.maximum(Finv[:, 1, 1], 0))
    ey[F[:, 1, 1] <= 0] = np.inf
    e3[~okp] = np.inf; ey[~okp] = np.inf
    # ambiguity on a coarser subset (every `sub`-th lattice point)
    S = G[(slice(None),) + sel].T / sigma                            # (N, W) in noise units
    cs = np.flatnonzero(np.all(idx % sub == 0, axis=1))
    A, Ap = S[cs].astype(np.float32), pts[cs]
    n2 = (A ** 2).sum(1)
    twin3 = np.zeros(len(cs), bool); twinax = np.zeros(len(cs), bool)
    twin_of = np.full(len(cs), -1)
    for s in range(0, len(cs), 400):
        d2 = n2[s:s + 400, None] + n2[None, :] - 2 * A[s:s + 400] @ A.T     # signature distance^2
        far = ((Ap[s:s + 400, None, :] - Ap[None, :, :]) ** 2).sum(-1) > (2 * ell) ** 2
        farax = np.abs(Ap[s:s + 400, None, 1] - Ap[None, :, 1]) > 2 * ell
        conf = d2 < twin_sigma ** 2
        twin3[s:s + 400] = (conf & far).any(1)
        twinax[s:s + 400] = (conf & farax).any(1)
        dd = np.where(conf & far, d2, np.inf)
        j = dd.argmin(1)
        twin_of[s:s + 400] = np.where(np.isfinite(dd[np.arange(len(j)), j]), j, -1)
    loc3 = (e3[cs] < ell) & ~twin3
    locax = (ey[cs] < ell) & ~twinax
    out.update(localizable_3d=round(float(loc3.mean()), 4), localizable_axial=round(float(locax.mean()), 4),
               precise_3d=round(float((e3[cs] < ell).mean()), 4), precise_axial=round(float((ey[cs] < ell).mean()), 4),
               ambiguous_3d=round(float(twin3.mean()), 4), ambiguous_axial=round(float(twinax.mean()), 4),
               median_error_3d_mm=_med(e3[cs]), median_error_axial_mm=_med(ey[cs]))
    if diagnostics:
        out["diagnostics"] = _diagnose(Ap, twin3, twin_of, e3[cs], ey[cs], ell, loc3)
    return out


def _med(e):
    m = float(np.median(e))
    return round(m, 3) if np.isfinite(m) else None


def _diagnose(Ap, twin, twin_of, e3, ey, ell, loc3):
    """Where the cavity is blind or ambiguous, and which symmetry the twins follow."""
    d = {}
    y = Ap[:, 1]
    lo, hi = y.min(), y.max()
    bands = np.linspace(lo, hi, 6)
    d["localizable_3d_by_height_fifth"] = [round(float(loc3[(y >= a) & (y <= b)].mean()), 3)
                                           if ((y >= a) & (y <= b)).any() else None
                                           for a, b in zip(bands, bands[1:])]
    th = np.degrees(np.arctan2(Ap[:, 2], Ap[:, 0])) % 360
    secs = np.arange(0, 361, 60)
    d["localizable_3d_by_60deg_sector"] = [round(float(loc3[(th >= a) & (th < b)].mean()), 3)
                                           for a, b in zip(secs, secs[1:])]
    pairs = np.flatnonzero(twin & (twin_of >= 0))
    kinds = dict(mirror_top_bottom=0, same_height_ring=0, mirror_left_right=0, other=0)
    ym = 0.5 * (lo + hi)
    for i in pairs:
        p, q = Ap[i], Ap[twin_of[i]]
        rp, rq = np.hypot(p[0], p[2]), np.hypot(q[0], q[2])
        if abs((p[1] - ym) + (q[1] - ym)) < ell and abs(rp - rq) < ell:
            kinds["mirror_top_bottom"] += 1
        elif abs(p[1] - q[1]) < ell and abs(rp - rq) < ell:
            kinds["same_height_ring"] += 1
        elif abs(p[1] - q[1]) < ell and (abs(p[0] + q[0]) < ell or abs(p[2] + q[2]) < ell):
            kinds["mirror_left_right"] += 1
        else:
            kinds["other"] += 1
    n = max(len(Ap), 1)
    d["twin_share_by_symmetry"] = {k: round(v / n, 3) for k, v in kinds.items()}
    d["imprecise_share_3d"] = round(float((e3 >= ell).mean()), 3)
    d["imprecise_share_axial"] = round(float((ey >= ell).mean()), 3)
    return d
