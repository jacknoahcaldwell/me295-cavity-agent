r"""solid3d.py -- tier 2: non-axisymmetric cavities (a revolved base plus off-axis features).

A body of revolution can never localize azimuthally: every m >= 1 mode is a degenerate
doublet and the energy pattern carries no angle information.  Off-axis features break that
symmetry, split the doublets into separate lines, and give modes azimuthal lever arms.

Tier-2 spec = a tier-1 spec plus "features3d":

    {"family": "frustum", "volume_mL": 180, "params": {...},
     "features3d": [{"type": "offaxis_post", "end": "bottom", "r_center": 14.0,
                     "angle_deg": 0.0, "post_r": 4.0, "post_len": 35.0}]}

offaxis_post: a solid metal cylinder parallel to the print axis, centred at radius
  r_center (mm; or r_frac in 0..1 across the free gap from the port to the narrowest wall) and azimuth angle_deg, standing on the floor ("bottom") or hanging from the
  ceiling ("top").  post_len is measured from the end of the barrel (where the cone meets
  the wall) into the cavity.  A hanging post gets a 45 deg coned tip (a hanging flat disc
  is an unprintable ceiling); a standing post has an up-facing flat top (printable).

Volume: the revolved base is solved for the requested volume first; the posts then remove
metal-occupied volume, and the base is re-solved so the FLUID volume still matches.

Print audit (exact for this primitive): post fully inside the barrel wall with >= 1 mm metal
clearance to the wall, >= 1 mm clear of the axial port, post_r >= 1.5 mm (minimum printable
pin), the post stays inside the barrel (does not reach the opposite cone), and the
hanging-tip cone is generated automatically.
"""
from __future__ import annotations

import numpy as np

from . import design, geometry

MIN_POST_R = 1.5
CLEAR_MM = 1.0


def _barrel_extent(profile):
    """(y_bot, y_top, r_min_wall) of the barrel: where the 45 deg cones meet the wall."""
    p = np.asarray(profile, float)
    wall = p[p[:, 0] > geometry.R_PORT + 1e-6]
    return float(wall[:, 1].min()), float(wall[:, 1].max()), float(wall[:, 0].min())


def _post_geometry(ft, profile):
    y_bot, y_top, r_wall_min = _barrel_extent(profile)
    r, L = float(ft["post_r"]), float(ft["post_len"])
    th = np.radians(float(ft.get("angle_deg", 0.0)))
    issues = []
    if "r_frac" in ft:          # position across the free gap: 0 = just clear of the port, 1 = of the wall
        lo, hi = geometry.R_PORT + CLEAR_MM + r, r_wall_min - CLEAR_MM - r
        rc = lo + float(np.clip(ft["r_frac"], 0.0, 1.0)) * max(hi - lo, 0.0)
        if hi < lo:
            issues.append("offaxis_post too thick for the barrel: no room between the port and the wall")
    else:
        rc = float(ft["r_center"])
    if r < MIN_POST_R:
        issues.append("offaxis_post post_r %.2f mm < %.1f mm minimum printable pin" % (r, MIN_POST_R))
    if rc + r > r_wall_min - CLEAR_MM:
        issues.append("offaxis_post reaches the wall: r_center + post_r = %.1f mm > min wall radius "
                      "%.1f mm - %.0f mm clearance" % (rc + r, r_wall_min, CLEAR_MM))
    if rc - r < geometry.R_PORT + CLEAR_MM:
        issues.append("offaxis_post blocks the axial port: r_center - post_r = %.1f mm < %.1f mm"
                      % (rc - r, geometry.R_PORT + CLEAR_MM))
    if L >= (y_top - y_bot) - 2.0:
        issues.append("offaxis_post longer than the barrel (%.1f mm >= %.1f mm)" % (L, y_top - y_bot - 2.0))
    if L <= 1.0:
        issues.append("offaxis_post post_len must be > 1 mm")
    end = ft.get("end", "bottom")
    if end not in ("bottom", "top"):
        issues.append("offaxis_post end must be 'bottom' or 'top'")
    return dict(cx=rc * np.cos(th), cz=rc * np.sin(th), r=r, L=L, end=end,
                y_bot=y_bot, y_top=y_top, tip=r if end == "top" else 0.0), issues


def _post_metal_volume_mm3(pg):
    # cylinder (anchored deep into the cone so it fuses with the wall) counted only inside the
    # barrel; a coned tip of height r removes a cone of volume pi r^3 / 3 from a cylinder of
    # the same height
    vol = np.pi * pg["r"] ** 2 * pg["L"]
    if pg["tip"] > 0:
        vol -= np.pi * pg["r"] ** 2 * pg["tip"] * (2.0 / 3.0)
    return vol


def _occ_post(pg):
    from netgen.occ import Cylinder, Cone, Pnt, Dir, Axes
    s = 1e-3
    anchor = 30.0                                       # extend into the metal beyond the barrel end
    if pg["end"] == "bottom":
        y0 = pg["y_bot"] - anchor
        return Cylinder(Pnt(pg["cx"] * s, y0 * s, pg["cz"] * s), Dir(0, 1, 0), pg["r"] * s,
                        (pg["L"] + anchor) * s)
    y1 = pg["y_top"] + anchor
    body_len = pg["L"] + anchor - pg["tip"]
    cyl = Cylinder(Pnt(pg["cx"] * s, y1 * s, pg["cz"] * s), Dir(0, -1, 0), pg["r"] * s, body_len * s)
    tip = Cone(Axes((pg["cx"] * s, (y1 - body_len) * s, pg["cz"] * s), n=Dir(0, -1, 0)),
               pg["r"] * s, 0.0, pg["tip"] * s, 2 * np.pi)
    return cyl + tip


MAX_POSTS = 3              # default; a brief can raise it through its print rules (D5: 6)
FACING_GAP_MM = 2.0        # default axial gap between a standing and a hanging pin that overlap in plan


def audit(spec, volume_mL, rules=None):
    """Cheap (no OCC, no solver): spec -> (profile, posts, info, issues).  Raises ValueError
    if the base cannot be built; post problems are returned as issues.

    rules: a brief's optional print rules (briefs.print_rules), off-axis pins only:
      max_posts       how many pins a design may have (default 3)
      max_aspect      pin length / diameter limit (default: none)
      facing_gap_mm   axial gap between a standing and a hanging pin that overlap in plan (default 2)
    With rules=None the audit is exactly what briefs D0-D4 were scored with."""
    rules = rules or {}
    if spec.get("family") == "loft":
        from . import loft
        return loft.audit(spec, volume_mL)
    if spec.get("family") == "harmonic":
        from . import harmonic
        return harmonic.audit(spec, volume_mL)
    feats = spec.get("features3d", []) or []
    max_posts = int(rules.get("max_posts", MAX_POSTS))
    if not isinstance(feats, list) or len(feats) > max_posts:
        raise ValueError("features3d must be a list of at most %d features" % max_posts)
    base = {k: v for k, v in spec.items() if k != "features3d"}
    prof, info = design.build(base, volume_mL)
    posts, issues = [], []
    for ft in feats:
        if ft.get("type") != "offaxis_post":
            raise ValueError("unknown 3D feature %r (known: offaxis_post)" % ft.get("type"))
        for k in (("r_frac" if "r_frac" in ft else "r_center"), "post_r", "post_len"):
            if not isinstance(ft.get(k), (int, float)):
                raise ValueError("offaxis_post needs numeric %s (or r_frac in 0..1 instead of r_center)" % k)
        pg, iss = _post_geometry(ft, prof)
        posts.append(pg); issues += iss
    if posts and not issues:
        removed = sum(_post_metal_volume_mm3(pg) for pg in posts) / 1e3
        prof, info = design.build(base, volume_mL + removed)     # re-solve: fluid volume matches
        posts, issues = [], []
        for ft in feats:
            pg, iss = _post_geometry(ft, prof)
            posts.append(pg); issues += iss
        info = dict(info, posts_metal_mL=round(removed, 4), volume_mL=round(volume_mL, 4))
    gap = float(rules.get("facing_gap_mm", FACING_GAP_MM))
    for i, p in enumerate(posts):                                 # posts must not overlap
        for q in posts[i + 1:]:
            if np.hypot(p["cx"] - q["cx"], p["cz"] - q["cz"]) < p["r"] + q["r"] + CLEAR_MM and \
                    (p["end"] == q["end"] or p["L"] + q["L"] > p["y_top"] - p["y_bot"] - gap):
                issues.append("offaxis_posts overlap or nearly touch")
    if rules.get("max_aspect"):
        for p in posts:
            if p["L"] / (2.0 * p["r"]) > float(rules["max_aspect"]) + 1e-9:
                issues.append("offaxis_post too slender: length / diameter = %.1f > %g"
                              % (p["L"] / (2.0 * p["r"]), rules["max_aspect"]))
    issues = geometry.printability(prof) + issues
    return prof, posts, info, issues


def solid_from(prof, posts):
    from .fem import build_revolved_solid
    solid = build_revolved_solid(prof)
    for pg in posts:
        solid = solid - _occ_post(pg)
    return solid


def build(spec, volume_mL):
    """spec -> (solid, profile, posts, info, issues).  The solid is the fluid void (metres)."""
    prof, posts, info, issues = audit(spec, volume_mL)
    return solid_from(prof, posts), prof, posts, info, issues


def inside_posts(pts, posts, clearance=0.5):
    """Boolean mask: point lies inside a post (plus clearance)."""
    m = np.zeros(len(pts), bool)
    for pg in posts:
        d = np.hypot(pts[:, 0] - pg["cx"], pts[:, 2] - pg["cz"])
        if pg["end"] == "bottom":
            ylim = pts[:, 1] <= pg["y_bot"] + pg["L"] + clearance
        else:
            ylim = pts[:, 1] >= pg["y_top"] - pg["L"] - clearance
        m |= (d <= pg["r"] + clearance) & ylim
    return m


def sample_points(prof, posts, pitch=2.0, clearance=0.5):
    pts, dV = geometry.sample_grid(prof, pitch=pitch, clearance=clearance)
    return pts[~inside_posts(pts, posts, clearance)], dV


# ------------------------------------------------- exact check: rectangular box --
def box_solid(a, b, d):
    """PEC box a x b x d mm (x, y, z), corner at the origin (metres)."""
    from netgen.occ import Box, Pnt
    return Box(Pnt(0, 0, 0), Pnt(a * 1e-3, b * 1e-3, d * 1e-3))


def box_points(a, b, d, pitch=2.0, clearance=0.5):
    xs = np.arange(clearance, a - clearance + 1e-9, pitch)
    ys = np.arange(clearance, b - clearance + 1e-9, pitch)
    zs = np.arange(clearance, d - clearance + 1e-9, pitch)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    return np.c_[X.ravel(), Y.ravel(), Z.ravel()], float(pitch ** 3)


def box_analytic_GHz(a, b, d, eps, fmax_GHz, nmax=12):
    """All TE/TM resonances of a PEC rectangular box below fmax (with multiplicity)."""
    c = 299792458.0
    out = []
    for m in range(nmax + 1):
        for n in range(nmax + 1):
            for p in range(nmax + 1):
                if (m == 0) + (n == 0) + (p == 0) >= 2:
                    continue
                f = c / (2 * np.sqrt(eps)) * np.sqrt((m / (a * 1e-3)) ** 2 + (n / (b * 1e-3)) ** 2
                                                     + (p / (d * 1e-3)) ** 2) / 1e9
                if f > fmax_GHz:
                    continue
                count = 2 if (m and n and p) else 1        # TE and TM both exist iff all > 0
                out += [f] * count
    return np.sort(np.array(out))
