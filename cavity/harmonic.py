r"""harmonic.py -- tier 3b: a cylinder whose wall radius is perturbed by low-order harmonics.

Spec:
    {"family": "harmonic",
     "params": {"r0": 25.0, "taper": 0.05, "bulge": -0.1,
                "m1": [a0, b0, a1, b1], "m2": [a0, b0, a1, b1], "m3": [a0, b0, a1, b1]}}

Wall radius at azimuth phi and normalised barrel height t in [0, 1] (P1 = 2t - 1, P2 = (3 P1^2 - 1) / 2):

    r(phi, t) = r0 * (1 + taper*P1 + bulge*P2
                      + sum_m [(a0 + a1*P1) cos(m phi) + (b0 + b1*P1) sin(m phi)])

m = 1 tilts / offsets the cross-section, m = 2 makes it oval, m = 3 trefoil-like; the a1, b1 terms
make each pattern change (and rotate) along the height.  Unlike the elliptical loft, the
cross-sections can be concave (dimples), and the shape is one smooth global function rather than
a few independent sections.  15 numbers, like loft3.

Construction reuses the loft machinery: N_RINGS equally spaced rings (each a periodic spline), ruled
between consecutive rings, 45 deg caps to the 3 mm ports, barrel length solved for the volume, and
the same exact ruling check for the 45 deg print rule.  The axis is always inside (r > 0).
"""
from __future__ import annotations

import numpy as np

from .loft import Loft, MIN_SEMI, N_POLY, _chord_resample

N_RINGS = 7
COEF_KEYS = ("m1", "m2", "m3")


def radius(params, phi, t):
    p1 = 2.0 * t - 1.0
    p2 = 0.5 * (3.0 * p1 ** 2 - 1.0)
    rel = 1.0 + params.get("taper", 0.0) * p1 + params.get("bulge", 0.0) * p2
    for m, k in enumerate(COEF_KEYS, start=1):
        a0, b0, a1, b1 = params.get(k, (0.0, 0.0, 0.0, 0.0))
        rel = rel + (a0 + a1 * p1) * np.cos(m * phi) + (b0 + b1 * p1) * np.sin(m * phi)
    return params["r0"] * rel


def _ring(params, t, n):
    phi = 2 * np.pi * np.arange(n) / n
    r = radius(params, phi, t)
    return np.c_[r * np.cos(phi), r * np.sin(phi)]


class Harmonic(Loft):
    def __init__(self, params, volume_mm3):
        self.params = {k: (list(map(float, v)) if isinstance(v, (list, tuple)) else float(v)) for k, v in params.items()}
        self.sections = []                         # marks a ring-built body (figures, evaluate)
        ts = np.linspace(0.0, 1.0, N_RINGS)
        raw = [_ring(self.params, t, N_POLY) for t in ts]
        polys = [_chord_resample(_ring(self.params, t, 720)) for t in ts]
        phi = np.linspace(0, 2 * np.pi, 720, endpoint=False)
        self.r_min = float(min(radius(self.params, phi, t).min() for t in np.linspace(0, 1, 41)))
        self._assemble(raw, polys, volume_mm3)

    def printability(self):
        issues = []
        if self.r_min < MIN_SEMI:
            issues.append("wall comes within %.1f mm of the axis (minimum %.0f mm): smaller harmonic coefficients"
                          % (self.r_min, MIN_SEMI))
        return issues + super().printability()


def audit(spec, volume_mL):
    """spec -> (Harmonic, [], info, issues).  Raises ValueError for a malformed spec."""
    p = spec.get("params") or {}
    if not isinstance(p.get("r0"), (int, float)):
        raise ValueError("harmonic needs params.r0 (mm)")
    for k in ("taper", "bulge"):
        if k in p and not isinstance(p[k], (int, float)):
            raise ValueError("harmonic params.%s must be a number" % k)
    for k in COEF_KEYS:
        if k in p and not (isinstance(p[k], list) and len(p[k]) == 4 and all(isinstance(v, (int, float)) for v in p[k])):
            raise ValueError("harmonic params.%s must be [a0, b0, a1, b1] (4 numbers)" % k)
    extra = set(p) - {"r0", "taper", "bulge", *COEF_KEYS}
    if extra:
        raise ValueError("unknown harmonic params: %s" % ", ".join(sorted(extra)))
    h = Harmonic(p, volume_mL * 1e3)
    return h, [], h.info(), h.printability()
