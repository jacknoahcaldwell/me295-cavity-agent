r"""template.py -- parameterised design families as spec templates.

A template is a design spec in which free numbers are written as "$name" strings, plus
bounds {name: [lo, hi]}.  The optimizer searches the unit cube over the free names.

    template = {"family": "wall", "volume_mL": "$vol",
                "params": {"knots": ["$k0", "$k1", 25.0, "$k1"]},
                "features": [{"type": "coax_post", "end": "bottom", "post_r": 6.0, "post_len": "$pl"}]}
    bounds = {"vol": [100, 500], "k0": [12, 60], "k1": [12, 60], "pl": [10, 80]}
"""
from __future__ import annotations

import copy


def free_names(template):
    names = []

    def walk(x):
        if isinstance(x, str) and x.startswith("$"):
            if x[1:] not in names:
                names.append(x[1:])
        elif isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(template)
    return names


def check(template, bounds):
    """Return a list of problems (empty = usable)."""
    probs = []
    names = free_names(template)
    if not names:
        probs.append("template has no free parameters ($name strings)")
    for n in names:
        b = bounds.get(n)
        if not (isinstance(b, (list, tuple)) and len(b) == 2 and all(isinstance(v, (int, float)) for v in b)
                and b[0] < b[1]):
            probs.append("bounds for $%s must be [lo, hi] numbers with lo < hi" % n)
    extra = sorted(set(bounds) - set(names))
    if extra:
        probs.append("bounds given for names not in the template: %s" % ", ".join(extra))
    return probs


def instantiate(template, bounds, x):
    """x: values in [0, 1] for free_names(template), in that order."""
    names = free_names(template)
    val = {n: bounds[n][0] + float(xi) * (bounds[n][1] - bounds[n][0]) for n, xi in zip(names, x)}

    def sub(t):
        if isinstance(t, str) and t.startswith("$"):
            return round(val[t[1:]], 4)
        if isinstance(t, dict):
            return {k: sub(v) for k, v in t.items()}
        if isinstance(t, list):
            return [sub(v) for v in t]
        return t
    return sub(copy.deepcopy(template))


def for_brief(template, bounds, brief_name):
    """Drop the volume knob for briefs with a fixed reference volume (D1): the volume is the
    brief's, not a design variable."""
    from .briefs import BRIEFS
    if "volume_range_mL" in BRIEFS[brief_name] or template.get("volume_mL") != "$vol":
        return template, bounds
    t = {k: v for k, v in template.items() if k != "volume_mL"}
    return t, {k: v for k, v in bounds.items() if k != "vol"}


_SEC = {"a": [10.0, 40.0], "b": [10.0, 40.0], "dx": [-8.0, 8.0], "dz": [-8.0, 8.0], "rot": [0.0, 180.0]}


def loft_template(n):
    """A loft with n free elliptical sections: 5 free numbers each."""
    secs, bounds = [], {}
    for i in range(n):
        secs.append(["$%s%d" % (k, i) for k in ("a", "b", "dx", "dz", "rot")])
        bounds.update({"%s%d" % (k, i): list(v) for k, v in _SEC.items()})
    return {"family": "loft", "params": {"sections": secs}}, bounds


def harmonic_template():
    """Harmonic-perturbed cylinder: r0, taper, bulge + 3 azimuthal orders x 4 = 15 free numbers."""
    p = {"r0": "$r0", "taper": "$taper", "bulge": "$bulge"}
    bounds = {"r0": [15.0, 28.0], "taper": [-0.3, 0.3], "bulge": [-0.3, 0.3]}
    for m, lim in (("m1", 0.3), ("m2", 0.2), ("m3", 0.15)):
        p[m] = ["$%s%s" % (m, k) for k in ("a0", "b0", "a1", "b1")]
        bounds.update({"%s%s" % (m, k): [-lim, lim] for k in ("a0", "b0", "a1", "b1")})
    return {"family": "harmonic", "params": p}, bounds


def posts3_template():
    """Frustum (symmetric body) + 3 off-axis posts at free azimuths: two standing, one hanging.
    2 + 3 x 4 = 14 free numbers (fixed-volume briefs)."""
    feats, bounds = [], {"r_bot": [18.0, 40.0], "r_top": [18.0, 40.0]}      # sized for ~150 mL
    for i, end in enumerate(("bottom", "bottom", "top")):
        feats.append({"type": "offaxis_post", "end": end, "r_frac": "$rf%d" % i, "angle_deg": "$th%d" % i,
                      "post_r": "$pr%d" % i, "post_len": "$pl%d" % i})
        bounds.update({"rf%d" % i: [0.0, 1.0], "th%d" % i: [0.0, 360.0], "pr%d" % i: [1.5, 6.0],
                       "pl%d" % i: [5.0, 60.0]})
    return {"family": "frustum", "params": {"r_bot": "$r_bot", "r_top": "$r_top"}, "features3d": feats}, bounds


# Baseline families (the fixed-family optimizer arms)
FRUSTUM = ({"family": "frustum", "volume_mL": "$vol", "params": {"r_bot": "$r_bot", "r_top": "$r_top"}},
           {"vol": [100.0, 250.0], "r_bot": [12.0, 70.0], "r_top": [12.0, 70.0]})
