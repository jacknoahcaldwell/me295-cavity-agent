r"""printcheck.py -- the voxel print check for a free design (free-tube body + metal primitives).

The rules of cavity/printcheck.py (flow path, pockets, thin gaps, attached metal, overhang, metal
share), re-done for a body that is not a body of revolution, plus what a free body makes necessary:

  wall overhang   in D6 the wall is a revolved profile with 45 deg cones and prints by construction.
                  A free tube's wall can lean over the fluid, so the overhang rule is applied to
                  ALL metal above fluid, wall included (the caps are 45 deg cones and pass);
  air traps       every bit of fluid must be able to rise to the top port: fluid from which a bubble
                  cannot get there by moving only upward or sideways is a trap (it fills with air
                  when the cavity is filled from below);
  drain           every bit of fluid must be able to run down to the bottom port (moving only
                  downward or sideways); what cannot stays in the cavity when it is emptied.
                  (Sideways is allowed, so a perfectly flat floor counts as draining.)

The ports are where the tube puts them: at the centre of its end sections, the bottom one at the
lowest point of the body and the top one at the highest.  Build direction and gravity are +y / -y.
`freeform/tests/test_printcheck.py` checks that a round tube with D6 metal gets D6's verdicts.
A voxel check is an approximation: angles within a few degrees of 45 and gaps within one voxel of
the limit can fall either way.
"""
from __future__ import annotations

import time

import numpy as np
from scipy import ndimage as ndi

DEFAULTS = dict(min_gap_mm=2.0, max_start_mm2=30.0, max_metal_frac=1.0, thin_tol_mL=0.05, pocket_tol_mL=0.02,
                floating_tol_mL=0.01, trap_tol_mL=0.05, wall_start_mm2=30.0)
VOXEL_MM = 0.5
OVERHANG_DEG = 42.0        # a surface shallower than this is an overhang; exact 45 deg cones pass
MAX_VOXELS = 14e6


def _open(mask, r_vox):
    eroded = ndi.distance_transform_edt(mask) > r_vox
    return ndi.distance_transform_edt(~eroded) <= r_vox


def _where(frame, grid, mask):
    xs, ys, zs = grid
    i, j, k = np.nonzero(mask)
    return frame.body((xs[i].mean(), ys[j].mean(), zs[k].mean()))


def _reach(fluid, seed_layer, seed_mask, upward):
    """Fluid voxels from which the seed (the port, a 2D mask in layer seed_layer) can be reached by
    moving only toward it in y or sideways.  upward=True: the seed is at the top (rising bubbles)."""
    ny = fluid.shape[1]
    out = np.zeros_like(fluid)
    order = range(seed_layer, -1, -1) if upward else range(seed_layer, ny)
    prev = None
    for j in order:
        lay = fluid[:, j, :]
        if not lay.any():
            prev = np.zeros_like(lay)
            continue
        lab, n = ndi.label(lay)
        src = (seed_mask & lay) if prev is None else (prev & lay)      # directly below (above) something that gets there
        ids = np.unique(lab[src])
        ids = ids[ids > 0]
        cur = np.isin(lab, ids) if len(ids) else np.zeros_like(lay)
        out[:, j, :] = cur
        prev = cur
    return out


def check(lay, rules=None, h=VOXEL_MM):
    """lay: freeform.design.Layout.  Returns (issues, stats)."""
    R = dict(DEFAULTS, **{k: v for k, v in (rules or {}).items() if k in DEFAULTS})
    t0 = time.time()
    tb, frame = lay.tb, lay.frame
    lo, hi = tb.bbox()
    lo, hi = lo - 1.0, hi + 1.0
    n_est = np.prod((hi - lo) / h)
    if n_est > MAX_VOXELS:
        h = h * (n_est / MAX_VOXELS) ** (1.0 / 3.0)
    xs, ys, zs = (np.arange(lo[i], hi[i] + h, h).astype(np.float32) for i in range(3))
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    shape = X.shape
    pts = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
    del X, Y, Z
    base = tb.inside(pts.astype(float))
    idx = np.nonzero(base)[0]
    added = np.zeros(len(pts), bool)
    if lay.prims:
        added[idx] = lay.inside_metal(pts[idx].astype(float), 0.0)
    del pts
    base, added = base.reshape(shape), added.reshape(shape)
    fluid = base & ~added
    metal = ~fluid
    grid, vox = (xs, ys, zs), h ** 3 / 1e3
    issues, stats = [], dict(voxel_mm=round(float(h), 3), fluid_mL=round(float(fluid.sum()) * vox, 2),
                             metal_mL=round(float(added.sum()) * vox, 2))

    def port(c, y):                                                # voxel index of a port's centre line
        return int(np.argmin(np.abs(xs - c[0]))), int(np.argmin(np.abs(ys - y))), int(np.argmin(np.abs(zs - c[1])))
    pb, pt = port(tb.C[0], tb.y_min + 1.5), port(tb.C[-1], tb.y_max - 1.5)

    # flow path and pockets
    lab, _ = ndi.label(fluid)
    lb, lt = int(lab[pb]), int(lab[pt])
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

    # passage width and thin gaps (gaps the ADDED metal makes, as in D6)
    r_vox = 0.5 * R["min_gap_mm"] / h
    opened = _open(main, r_vox)
    if lb and lt and lb == lt:
        lab2, _ = ndi.label(opened)
        if not lab2[pb] or lab2[pb] != lab2[pt]:
            issues.append("no passage at least %g mm wide connects the two ports" % R["min_gap_mm"])
    n_gap = int(np.ceil(R["min_gap_mm"] / h))
    stats["thin_gap_mL"], stats["thin_gap_worst_mL"] = 0.0, 0.0
    if added.any():
        cand = main & ~opened & ndi.binary_dilation(added, iterations=n_gap)
        thin = np.zeros_like(cand)
        if cand.any():
            dist, near = ndi.distance_transform_edt(fluid, return_indices=True)
            P = np.array(np.nonzero(cand))
            u = (P - near[:, P[0], P[1], P[2]]).astype(float)
            u /= np.maximum(np.linalg.norm(u, axis=0), 1e-9)
            hit = np.zeros(P.shape[1], bool)
            lim = np.array(shape)[:, None] - 1
            for step in np.arange(1.0, n_gap + 1.0):
                Q = np.clip(np.rint(P + u * step).astype(int), 0, lim)
                hit |= metal[Q[0], Q[1], Q[2]] & (dist[P[0], P[1], P[2]] + step <= n_gap + 0.5)
            thin[P[0][hit], P[1][hit], P[2][hit]] = True
        stats["thin_gap_mL"] = round(float(thin.sum()) * vox, 3)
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

    # overhang: metal directly above fluid whose surface is shallower than OVERHANG_DEG.  Added metal
    # and the wall are judged separately (the message tells which to change).
    below_fluid = np.zeros_like(metal)
    below_fluid[:, 1:, :] = fluid[:, :-1, :]
    face = metal & below_fluid
    face[:, ys > tb.y_max - 1.0, :] = False                       # the open end of the top port is not a ceiling
    occ = metal.astype(np.float32)
    g = [ndi.gaussian_filter(occ, 1.5, order=o, mode="nearest") for o in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    F = np.nonzero(face)
    gx, gy, gz = (a[F] for a in g)
    up = gy / np.maximum(np.sqrt(gx ** 2 + gy ** 2 + gz ** 2), 1e-9)
    shallow = np.zeros_like(face)
    keep = up > np.cos(np.radians(OVERHANG_DEG))
    shallow[F[0][keep], F[1][keep], F[2][keep]] = True
    # where added metal meets the wall the smoothed normal mixes the two surfaces: wall faces within
    # 1.5 mm of added metal are left out (a rod's root on a cap is not a leaning wall)
    near_added = ndi.binary_dilation(added, iterations=3) if added.any() else added
    for name, part, limit in (("overhang", shallow & added, R["max_start_mm2"]),
                              ("wall_overhang", shallow & ~added & ~near_added, R["wall_start_mm2"])):
        worst, where, total = 0.0, None, 0.0
        labu, nu = ndi.label(part, structure=np.ones((3, 3, 3), bool))
        if nu:
            areas = ndi.sum(part, labu, range(1, nu + 1)) * h * h
            k = int(np.argmax(areas))
            worst, total = float(areas[k]), float(areas[areas > limit].sum())
            where = _where(frame, grid, labu == k + 1)
        stats[name + "_worst_mm2"], stats[name + "_flagged_mm2"] = round(worst, 1), round(total, 1)
        if worst > limit:
            if name == "overhang":
                issues.append("down-facing metal shallower than 45 deg: %.0f mm2 in all, the largest patch (%.0f mm2) near "
                              "[t, rho, phi] = %s (limit %g mm2 per patch): tilt it, taper it or round it" % (total, worst, where, limit))
            else:
                issues.append("the wall leans over the fluid at less than 45 deg: %.0f mm2 in all, the largest patch "
                              "(%.0f mm2) near [t, rho, phi] = %s (limit %g mm2 per patch): narrow the body more gently "
                              "going up, or shift the centreline less per mm of height" % (total, worst, where, limit))

    # air traps and drain
    def seed(p):
        m = np.zeros((shape[0], shape[2]), bool)
        m[max(p[0] - 1, 0):p[0] + 2, max(p[2] - 1, 0):p[2] + 2] = True
        return m
    rise = _reach(fluid, pt[1], seed(pt), upward=True)
    drain = _reach(fluid, pb[1], seed(pb), upward=False)
    for name, part, text in (("air_trap", main & ~rise & (np.arange(shape[1])[None, :, None] <= pt[1]),
                              "of fluid cannot vent to the top port (a bubble there can only get out by going down): air trap"),
                             ("undrained", main & ~drain & (np.arange(shape[1])[None, :, None] >= pb[1]),
                              "of fluid cannot run down to the bottom port: it stays when the cavity is emptied")):
        stats[name + "_mL"], stats[name + "_worst_mL"] = round(float(part.sum()) * vox, 3), 0.0
        if part.any():
            labp, npk = ndi.label(part)
            sizes = ndi.sum(part, labp, range(1, npk + 1)) * vox
            big = 1 + int(np.argmax(sizes))
            stats[name + "_worst_mL"] = round(float(sizes[big - 1]), 3)
            if sizes[big - 1] > R["trap_tol_mL"]:
                issues.append("%.2f mL %s; the largest region (%.2f mL) is near [t, rho, phi] = %s"
                              % (stats[name + "_mL"], text, sizes[big - 1], _where(frame, grid, labp == big)))

    frac = float(added.sum()) / max(float(fluid.sum()), 1.0)
    stats["metal_frac"] = round(frac, 3)
    if frac > R["max_metal_frac"]:
        issues.append("added metal is %.0f %% of the fluid volume (limit %.0f %%)" % (100 * frac, 100 * R["max_metal_frac"]))
    stats["seconds"] = round(time.time() - t0, 2)
    return issues, stats
