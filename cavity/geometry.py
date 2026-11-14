r"""geometry.py -- cavity geometry: polygon convention, families, volume, printability.

Conventions (shared by the agent, the optimizer baselines and the solver):

* Tier 1 (revolved): the FLUID VOID is a closed polygon in the (r, y) half-plane,
  revolved 360 deg about the y axis (the print axis, vertical).  Units are mm.
  Vertices run from the bottom of the axis, up the outer boundary, and back down
  the axis; the first and last vertices lie on the axis (r = 0).
* Tier 2 (revolved base + features): a tier-1 polygon plus a short list of
  analytic primitives (see `features.py`).

EOS M290 metal laser powder-bed fusion rules used by `printability()`:
  * every internal ceiling (void below material) is inclined at >= 45 deg from
    horizontal; flat or shallow internal ceilings are unprintable in a sealed volume;
  * both ends carry an axial port of radius >= 3 mm (powder escape, fill, drain);
  * the part fits the build envelope with a 20 mm margin.

Only generic families live here.  A new family is any function returning a
polygon that passes `printability()`.
"""
from __future__ import annotations

import numpy as np
from matplotlib.path import Path as MplPath

R_PORT = 3.0        # mm, axial port radius (EOS powder-escape minimum)
STUB_LEN = 6.0      # mm, port stub length
CONE_DEG = 45.0     # deg from horizontal, EOS self-supporting limit
BUILD_XY = 250.0    # mm, EOS M290 build plate
BUILD_Z = 325.0     # mm, EOS M290 build height

EPS_OIL = 2.1393    # mineral oil (bench-fitted, June 11 series)
EPS_HEPTANE = 1.9301


# ------------------------------------------------------------------ families --
def frustum_profile(r_bot, r_top, barrel_len, r_port=R_PORT, stub=STUB_LEN,
                    cone_deg=CONE_DEG):
    """Port stub, 45 deg floor cone, tapered barrel (r_bot -> r_top), 45 deg
    ceiling cone, port stub.  Barrel axial centre at y = 0."""
    t = np.tan(np.radians(cone_deg))
    rise_b = (r_bot - r_port) * t
    rise_t = (r_top - r_port) * t
    total = stub + rise_b + barrel_len + rise_t + stub
    y0 = -(rise_b + barrel_len / 2.0 + stub)
    v = [
        (0.0, y0),
        (r_port, y0),
        (r_port, y0 + stub),
        (r_bot, y0 + stub + rise_b),
        (r_top, y0 + stub + rise_b + barrel_len),
        (r_port, y0 + stub + rise_b + barrel_len + rise_t),
        (r_port, y0 + total),
        (0.0, y0 + total),
    ]
    return np.array(v)


def post_profile(r, barrel_len, post_r, post_len, r_port=R_PORT, stub=STUB_LEN,
                 cone_deg=CONE_DEG):
    """Straight barrel (radius r) with a coaxial TUBE post rising post_len above
    the floor-cone apex.  The post bore (r_port) continues the bottom drain, so
    powder escape and drainage survive.  The post top faces up (printable)."""
    t = np.tan(np.radians(cone_deg))
    rise = (r - r_port) * t
    total = stub + rise + barrel_len + rise + stub
    y0 = -(rise + barrel_len / 2.0 + stub)
    y_floor0 = y0 + stub
    y_post_top = y_floor0 + post_len
    y_post_root = y_floor0 + (post_r - r_port) * t
    if y_post_top <= y_post_root:
        raise ValueError("post shorter than its own floor intersection")
    v = [
        (0.0, y0),
        (r_port, y0),
        (r_port, y_post_top),
        (post_r, y_post_top),
        (post_r, y_post_root),
        (r, y_floor0 + rise),
        (r, y0 + stub + rise + barrel_len),
        (r_port, y0 + stub + rise + barrel_len + rise),
        (r_port, y0 + total),
        (0.0, y0 + total),
    ]
    return np.array(v)


FAMILIES = {
    "frustum": frustum_profile,
    "post": post_profile,
}


# -------------------------------------------------------------------- volume --
def _closed(v):
    return np.vstack([v, v[:1]])


def volume_mm3(profile):
    """Exact revolved volume, V = pi * closed-boundary integral of r^2 dy."""
    v = _closed(np.asarray(profile, float))
    r1, y1 = v[:-1, 0], v[:-1, 1]
    r2, y2 = v[1:, 0], v[1:, 1]
    return float(abs(np.pi * np.sum((y2 - y1) * (r1 ** 2 + r1 * r2 + r2 ** 2) / 3.0)))


def solve_for_volume(make, v_target_mm3, lo, hi, tol=1e-6, iters=80):
    """Bisection on a scalar so that volume_mm3(make(x)) == v_target_mm3.
    Assumes volume increases with x on [lo, hi].  Returns x, or None if the
    target is outside the bracket."""
    vlo, vhi = volume_mm3(make(lo)), volume_mm3(make(hi))
    if not (vlo <= v_target_mm3 <= vhi):
        return None
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if volume_mm3(make(mid)) < v_target_mm3:
            lo = mid
        else:
            hi = mid
        if hi - lo < tol:
            break
    return 0.5 * (lo + hi)


# ------------------------------------------------------------- sample points --
def _seg_dist(pts, a, b):
    ab = b - a
    tt = np.clip(((pts - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
    proj = a + tt[:, None] * ab
    return np.linalg.norm(pts - proj, axis=1)


def wall_distance_rz(profile, ry):
    """Distance in the (r, y) half-plane from points ry (N,2) to the profile's
    walls (the axis closure is not a wall)."""
    v = _closed(np.asarray(profile, float))
    dmin = np.full(len(ry), np.inf)
    for a, b in zip(v[:-1], v[1:]):
        if a[0] < 1e-9 and b[0] < 1e-9:
            continue
        dmin = np.minimum(dmin, _seg_dist(ry, a, b))
    return dmin


def sample_grid(profile, pitch=2.0, clearance=0.5):
    """Cartesian (x, y, z) mm grid inside the revolved void, `clearance` off every
    wall.  The grid is centred on the axis and the axial midpoint so the point
    cloud is mirror-symmetric (an off-centre grid fakes antisymmetric signal)."""
    v = _closed(np.asarray(profile, float))
    path = MplPath(v)
    rmax = v[:, 0].max()
    ymid = 0.5 * (v[:, 1].min() + v[:, 1].max())
    ny = int(np.floor((v[:, 1].max() - ymid) / pitch))
    ys = ymid + np.arange(-ny, ny + 1) * pitch
    nx = int(np.floor(rmax / pitch))
    xs = np.arange(-nx, nx + 1) * pitch
    X, Y, Z = np.meshgrid(xs, ys, xs, indexing="ij")
    pts = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
    ry = np.c_[np.hypot(pts[:, 0], pts[:, 2]), pts[:, 1]]
    keep = path.contains_points(ry)
    keep &= wall_distance_rz(profile, ry) >= clearance
    return pts[keep], float(pitch ** 3)


# -------------------------------------------------------------- printability --
def printability(profile, cone_deg=CONE_DEG, tol_deg=0.5):
    """Revolved-profile print audit.  Returns a list of issue strings (empty
    means printable): internal ceilings shallower than the self-supporting
    limit, missing/undersized end ports, and build-envelope violations."""
    p = np.asarray(profile, float)
    v = _closed(p)
    path = MplPath(v)
    issues = []
    if abs(p[0, 0]) > 1e-9 or abs(p[-1, 0]) > 1e-9:
        issues.append("first and last vertices must lie on the axis (r = 0)")
    if np.any(p[:, 0] < -1e-9):
        issues.append("negative radius in profile")
    for a, b in zip(v[:-1], v[1:]):
        if a[0] < 1e-9 and b[0] < 1e-9:
            continue
        if max(a[0], b[0]) <= R_PORT + 0.1:
            continue                                   # open port face, not a ceiling
        dr, dyy = b[0] - a[0], b[1] - a[1]
        ang = np.degrees(np.arctan2(abs(dyy), abs(dr)))
        if ang >= cone_deg - tol_deg:
            continue
        mid = 0.5 * (a + b)
        if path.contains_point(mid + [0.0, -0.5]):     # void below -> internal ceiling
            issues.append("ceiling edge (%.1f,%.1f)-(%.1f,%.1f) at %.0f deg < %.0f deg"
                          % (a[0], a[1], b[0], b[1], ang, cone_deg))
    # end ports: the void must reach both axial extremes with radius >= R_PORT
    ymin, ymax = p[:, 1].min(), p[:, 1].max()
    for name, yy in (("bottom", ymin), ("top", ymax)):
        at_end = p[np.abs(p[:, 1] - yy) < 1e-6]
        if at_end[:, 0].max() < R_PORT - 1e-6:
            issues.append("%s port radius %.2f mm < %.1f mm" % (name, at_end[:, 0].max(), R_PORT))
    length = ymax - ymin
    dia = 2 * p[:, 0].max()
    if length > BUILD_Z - 20:
        issues.append("length %.0f mm exceeds build height margin" % length)
    if dia > BUILD_XY - 20:
        issues.append("diameter %.0f mm exceeds build plate margin" % dia)
    return issues
