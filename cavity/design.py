r"""design.py -- typed design specs -> revolved (r, y) polygons at the brief's fluid volume.

A design spec is plain JSON, the same for the optimizer and the agent:

    {"family": "frustum", "volume_mL": 150.0, "params": {"r_bot": 24.0, "r_top": 18.0}}
    {"family": "wall",    "params": {"knots": [22, 26, 25, 18]}}
    {"family": "frustum", "params": {...},
     "features": [{"type": "coax_post", "end": "bottom", "post_r": 6.0, "post_len": 40.0}]}

Every family has one hidden length knob, the barrel length, which is solved so the void
volume equals the brief's volume.  The free parameters are the radii (and feature sizes).

Families (all bodies of revolution, all with 45 deg floor/ceiling cones and 3 mm ports):
  frustum  r_bot, r_top                straight taper
  wall     knots = [r_0 .. r_n-1]      wall radius at n equally spaced barrel stations
                                       (piecewise linear; n = 2..8), the general tier-1 family
Features (applied to any family):
  coax_post  end = bottom | top, post_r, post_len
             a tube post on the axis whose bore continues the end port; a post hanging
             from the top gets a 45 deg coned tip (a hanging flat annulus is unprintable).
"""
from __future__ import annotations

import numpy as np

from . import geometry as g

BARREL_RANGE_MM = (2.0, 260.0)


def _wall_profile(knots, barrel_len, r_port=g.R_PORT, stub=g.STUB_LEN, cone_deg=g.CONE_DEG):
    """Port stub, 45 deg floor cone to knots[0], piecewise-linear wall through the knots
    over barrel_len, 45 deg ceiling cone from knots[-1], port stub.  Barrel centred at y=0."""
    knots = [float(k) for k in knots]
    t = np.tan(np.radians(cone_deg))
    rise_b = (knots[0] - r_port) * t
    rise_t = (knots[-1] - r_port) * t
    y0 = -(rise_b + barrel_len / 2.0 + stub)
    yb = y0 + stub + rise_b
    ys = yb + np.linspace(0.0, barrel_len, len(knots))
    v = [(0.0, y0), (r_port, y0), (r_port, y0 + stub)]
    v += [(r, y) for r, y in zip(knots, ys)]
    yt = ys[-1] + rise_t
    v += [(r_port, yt), (r_port, yt + stub), (0.0, yt + stub)]
    return np.array(v)


def base_profile(family, params, barrel_len):
    if family == "frustum":
        return _wall_profile([params["r_bot"], params["r_top"]], barrel_len)
    if family == "wall":
        k = list(params["knots"])
        if not 2 <= len(k) <= 8:
            raise ValueError("wall family needs 2..8 knots")
        return _wall_profile(k, barrel_len)
    raise ValueError("unknown family %r (known: frustum, wall)" % family)


def _add_bottom_post(v, post_r, post_len, coned_tip, r_port=g.R_PORT, cone_deg=g.CONE_DEG):
    """Insert a coaxial tube post on the bottom end of a profile built by _wall_profile."""
    t = np.tan(np.radians(cone_deg))
    y_floor0 = v[2, 1]                    # top of the bottom port stub = floor-cone apex
    r_first = v[3, 0]                     # first wall radius (end of the floor cone)
    if not r_port < post_r < r_first - 0.5:
        raise ValueError("post_r must be between the port radius and the first wall radius")
    y_root = y_floor0 + (post_r - r_port) * t
    y_top = y_floor0 + post_len
    drop = (post_r - r_port) * t if coned_tip else 0.0
    if y_top - drop <= y_root + 0.5:
        raise ValueError("post too short for its root and tip cones")
    if y_top >= v[-3, 1] - 1.0:
        raise ValueError("post reaches the opposite end")
    tip = [(r_port, y_top), (post_r, y_top - drop)] if coned_tip else [(r_port, y_top), (post_r, y_top)]
    return np.array([tuple(v[0]), tuple(v[1])] + tip + [(post_r, y_root)] + [tuple(p) for p in v[3:]])


def apply_features(v, features):
    feats = list(features or [])
    if sum(1 for ft in feats if ft.get("type") == "coax_post") > 1:
        raise ValueError("at most one coax_post per design")
    for ft in feats:
        if ft.get("type") != "coax_post":
            raise ValueError("unknown revolved feature %r (known: coax_post)" % ft.get("type"))
        end = ft.get("end", "bottom")
        if end == "bottom":
            v = _add_bottom_post(v, ft["post_r"], ft["post_len"], coned_tip=False)
        elif end == "top":
            m = v[::-1] * [1.0, -1.0]                      # mirror so the top becomes the bottom
            m = _add_bottom_post(m, ft["post_r"], ft["post_len"], coned_tip=True)
            v = m[::-1] * [1.0, -1.0]
        else:
            raise ValueError("coax_post end must be 'bottom' or 'top'")
    return v


def _buildable(make, L):
    try:
        make(L)
        return True
    except ValueError:
        return False


def build(spec, volume_mL):
    """spec -> (profile, info).  Solves the barrel length for the target volume.
    Raises ValueError with a human-readable reason if the spec cannot be built."""
    fam, params, feats = spec["family"], spec.get("params", {}), spec.get("features", [])

    def make(L):
        return apply_features(base_profile(fam, params, L), feats)

    lo, hi = BARREL_RANGE_MM
    make(hi)                                    # raises with the reason if never buildable
    # features (e.g. a long coaxial post) need a minimum barrel length: find the shortest
    # buildable barrel by a geometric scan, then refine by bisection
    try:
        make(lo)
    except ValueError:
        grid = np.geomspace(lo, hi, 40)
        ok = [L for L in grid if _buildable(make, L)]
        if not ok:
            raise
        a, b = grid[max(0, int(np.searchsorted(grid, ok[0])) - 1)], ok[0]
        for _ in range(40):
            m = 0.5 * (a + b)
            if _buildable(make, m):
                b = m
            else:
                a = m
        lo = b
    L = g.solve_for_volume(make, volume_mL * 1e3, lo, hi)
    if L is None:
        vlo, vhi = g.volume_mm3(make(lo)) / 1e3, g.volume_mm3(make(hi)) / 1e3
        raise ValueError("cannot reach %.2f mL by barrel length: %.1f..%.1f mL over %g..%g mm; "
                         "change the radii" % (volume_mL, vlo, vhi, lo, hi))
    prof = make(L)
    info = dict(barrel_len_mm=round(float(L), 4),
                length_mm=round(float(prof[:, 1].max() - prof[:, 1].min()), 3),
                max_radius_mm=round(float(prof[:, 0].max()), 3),
                volume_mL=round(g.volume_mm3(prof) / 1e3, 4))
    return prof, info
