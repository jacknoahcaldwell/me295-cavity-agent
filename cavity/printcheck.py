r"""printcheck.py -- a GENERIC print check for a revolved base with arbitrary metal added inside it.

The earlier tiers audit each feature type with its own exact rule.  With free primitives
(cavity/open3d.py) that is no longer possible, so the body is voxelised (0.5 mm) and checked as a
shape.  Build direction is +y, as everywhere in this project.  No solver, about a second.

Rules (the thresholds can be overridden by a brief's print rules):

  flow path     both ports lie in one fluid region, and a ball of min_gap_mm diameter can travel
                from one port to the other;
  no pockets    no fluid cut off from the ports (trapped powder);
  no thin gaps  the metal does not add fluid gaps narrower than min_gap_mm (a gap is either closed
                or wide enough to clear powder and to mesh).  A gap is fluid that a ball of that
                diameter cannot reach AND that has metal on two opposite sides; the rounded-off
                corner where a primitive meets the wall is not a gap;
  attached      every piece of added metal is connected to the wall;
  overhang      down-facing surfaces of the added metal are at 45 deg or steeper.  Measured as the
                horizontal area of down-facing surface whose (smoothed) normal is within
                OVERHANG_DEG of straight down.  A patch smaller than max_start_mm2 is accepted: a
                rounded or pointed start, as the hanging pin tip of the earlier tiers (this
                exemption is inherited, not verified with a print shop);
  metal share   added metal is at most max_metal_frac of the fluid volume.

A voxel check is an approximation: angles within a few degrees of 45 and gaps within one voxel of
the limit can fall either way.
"""
from __future__ import annotations

import time

import numpy as np
from matplotlib.path import Path as MplPath
from scipy import ndimage as ndi

from . import geometry

DEFAULTS = dict(min_gap_mm=2.0, max_start_mm2=30.0, max_metal_frac=0.35,
                thin_tol_mL=0.05, pocket_tol_mL=0.02, floating_tol_mL=0.01)
VOXEL_MM = 0.5
OVERHANG_DEG = 42.0        # a surface shallower than this is an overhang; exact 45 deg cones pass
MAX_VOXELS = 14e6


def _open(mask, r_vox):
    """Morphological opening with a Euclidean ball of radius r_vox voxels."""
    eroded = ndi.distance_transform_edt(mask) > r_vox
    return ndi.distance_transform_edt(~eroded) <= r_vox


def _where(frame, grid, mask):
    xs, ys, zs = grid
    i, j, k = np.nonzero(mask)
    return frame.body((xs[i].mean(), ys[j].mean(), zs[k].mean()))


def check(prof, inside_metal, frame, rules=None, h=VOXEL_MM):
    """prof: the (r, y) polygon; inside_metal(X, margin) -> mask of added metal; frame: open3d.Frame.
    Returns (issues, stats)."""
    R = dict(DEFAULTS, **{k: v for k, v in (rules or {}).items() if k in DEFAULTS})
    t0 = time.time()
    v = np.asarray(prof, float)
    rmax, ymin, ymax = v[:, 0].max(), v[:, 1].min(), v[:, 1].max()
    n_est = (2 * (rmax + 1) / h) ** 2 * ((ymax - ymin + 2) / h)
    if n_est > MAX_VOXELS:
        h = h * (n_est / MAX_VOXELS) ** (1.0 / 3.0)
    nx = int(np.ceil((rmax + 1.0) / h))
    xs = (np.arange(-nx, nx + 1) * h).astype(np.float32)
    ys = np.arange(ymin - 1.0, ymax + 1.0 + h, h).astype(np.float32)
    X, Y, Z = np.meshgrid(xs, ys, xs, indexing="ij")
    shape = X.shape
    pts = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
    del X, Y, Z
    base = MplPath(np.vstack([v, v[:1]])).contains_points(np.c_[np.hypot(pts[:, 0], pts[:, 2]), pts[:, 1]])
    idx = np.nonzero(base)[0]
    added = np.zeros(len(pts), bool)
    added[idx] = inside_metal(pts[idx].astype(float), 0.0)
    del pts
    base, added = base.reshape(shape), added.reshape(shape)
    fluid = base & ~added
    grid, vox = (xs, ys, xs), h ** 3 / 1e3                      # mL per voxel
    issues, stats = [], dict(voxel_mm=round(float(h), 3), fluid_mL=round(float(fluid.sum()) * vox, 2),
                             metal_mL=round(float(added.sum()) * vox, 2))

    # flow path and pockets
    j_bot, j_top = int(np.argmin(np.abs(ys - (ymin + 1.5)))), int(np.argmin(np.abs(ys - (ymax - 1.5))))
    lab, _ = ndi.label(fluid)
    lb, lt = int(lab[nx, j_bot, nx]), int(lab[nx, j_top, nx])
    if not lb or not lt:
        issues.append("a port is blocked by metal")
    elif lb != lt:
        issues.append("the two ports are not connected through the fluid")
    main = (lab == lb) if lb else fluid
    pockets = fluid & ~main & (lab != lt)
    stats["pocket_mL"] = round(float(pockets.sum()) * vox, 3)
    if stats["pocket_mL"] > R["pocket_tol_mL"]:
        issues.append("%.2f mL of fluid is cut off from the ports near [t, rho, phi] = %s (trapped powder)"
                      % (stats["pocket_mL"], _where(frame, grid, pockets)))

    # passage width and thin gaps
    r_vox = 0.5 * R["min_gap_mm"] / h
    opened = _open(main, r_vox)
    if lb and lt and lb == lt:
        lab2, _ = ndi.label(opened)
        if not lab2[nx, j_bot, nx] or lab2[nx, j_bot, nx] != lab2[nx, j_top, nx]:
            issues.append("no passage at least %g mm wide connects the two ports" % R["min_gap_mm"])
    metal = ~fluid
    n_gap = int(np.ceil(R["min_gap_mm"] / h))
    cand = main & ~opened & ndi.binary_dilation(added, iterations=n_gap)
    thin = np.zeros_like(cand)
    if cand.any():
        dist, near = ndi.distance_transform_edt(fluid, return_indices=True)
        P = np.array(np.nonzero(cand))                              # (3, n) voxel indices
        u = (P - near[:, P[0], P[1], P[2]]).astype(float)            # from the nearest metal to the voxel
        u /= np.maximum(np.linalg.norm(u, axis=0), 1e-9)
        hit = np.zeros(P.shape[1], bool)
        lim = np.array(shape)[:, None] - 1
        for step in np.arange(1.0, n_gap + 1.0):                    # metal straight across, within the gap width
            Q = np.clip(np.rint(P + u * step).astype(int), 0, lim)
            hit |= metal[Q[0], Q[1], Q[2]] & (dist[P[0], P[1], P[2]] + step <= n_gap + 0.5)
        thin[P[0][hit], P[1][hit], P[2][hit]] = True
    # judged per connected gap, like the overhang patches: the rounded-off leftovers at each junction
    # are a few hundredths of a mL each and would otherwise add up with the number of primitives
    stats["thin_gap_mL"], stats["thin_gap_worst_mL"] = round(float(thin.sum()) * vox, 3), 0.0
    if thin.any():
        labt, nt = ndi.label(thin, structure=np.ones((3, 3, 3), bool))
        sizes = ndi.sum(thin, labt, range(1, nt + 1)) * vox
        big = 1 + int(np.argmax(sizes))
        stats["thin_gap_worst_mL"] = round(float(sizes[big - 1]), 3)
        if stats["thin_gap_worst_mL"] > R["thin_tol_mL"]:
            issues.append("fluid gaps narrower than %g mm: the largest is %.2f mL (%.2f mL in all) near [t, rho, phi] "
                          "= %s: close the gap or widen it" % (R["min_gap_mm"], stats["thin_gap_worst_mL"],
                                                               stats["thin_gap_mL"], _where(frame, grid, labt == big)))

    # attached
    labm, _ = ndi.label(metal)
    floating = added & (labm != labm[0, 0, 0])
    stats["floating_mL"] = round(float(floating.sum()) * vox, 3)
    if stats["floating_mL"] > R["floating_tol_mL"]:
        issues.append("%.2f mL of metal near [t, rho, phi] = %s is not attached to the wall"
                      % (stats["floating_mL"], _where(frame, grid, floating)))

    # overhang: down-facing faces of the added metal whose surface is shallower than OVERHANG_DEG
    below_fluid = np.zeros_like(metal)
    below_fluid[:, 1:, :] = fluid[:, :-1, :]
    face = added & below_fluid                                      # one horizontal face of area h^2 each
    worst, where, total = 0.0, None, 0.0
    if face.any():
        occ = metal.astype(np.float32)
        g = [ndi.gaussian_filter(occ, 1.5, order=o, mode="nearest") for o in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
        F = np.nonzero(face)
        gx, gy, gz = (a[F] for a in g)                               # the gradient points into the metal
        up = gy / np.maximum(np.sqrt(gx ** 2 + gy ** 2 + gz ** 2), 1e-9)
        shallow = np.zeros_like(face)
        keep = up > np.cos(np.radians(OVERHANG_DEG))
        shallow[F[0][keep], F[1][keep], F[2][keep]] = True
        labu, nu = ndi.label(shallow, structure=np.ones((3, 3, 3), bool))
        if nu:
            areas = ndi.sum(shallow, labu, range(1, nu + 1)) * h * h
            k = int(np.argmax(areas))
            worst = float(areas[k])
            total = float(areas[areas > R["max_start_mm2"]].sum())
            where = _where(frame, grid, labu == k + 1)
    stats["overhang_worst_mm2"], stats["overhang_flagged_mm2"] = round(worst, 1), round(total, 1)
    if worst > R["max_start_mm2"]:
        issues.append("down-facing metal shallower than 45 deg: %.0f mm2 in all, the largest patch (%.0f mm2) near "
                      "[t, rho, phi] = %s (limit %g mm2 per patch): tilt it, taper it or round it"
                      % (total, worst, where, R["max_start_mm2"]))

    # metal share
    frac = float(added.sum()) / max(float(fluid.sum()), 1.0)
    stats["metal_frac"] = round(frac, 3)
    if frac > R["max_metal_frac"]:
        issues.append("added metal is %.0f %% of the fluid volume (limit %.0f %%)" % (100 * frac, 100 * R["max_metal_frac"]))
    stats["seconds"] = round(time.time() - t0, 2)
    return issues, stats
