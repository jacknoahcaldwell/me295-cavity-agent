r"""loft.py -- tier 3: fully non-symmetric cavities, lofted through elliptical cross-sections.

Spec:
    {"family": "loft", "params": {"sections": [[a, b, dx, dz, rot_deg], ...]}}     (2..6 sections)

Each section is an ellipse with semi-axes a (along its own x) and b, centred at (dx, dz) off the
print axis and rotated by rot_deg about it.  Sections sit at equally spaced heights over the
barrel; the barrel length is solved so the fluid volume matches the brief.  Every design has
the usual 3 mm axial ports (6 mm stubs) at both ends, joined to the first / last section by a
cap whose height makes every cap line at least 45 deg steep.

Construction: every section is a polygon with N_POLY vertices, vertex k of every section
corresponding (same ellipse parameter), and consecutive sections are joined by RULED surfaces
(straight lines between corresponding vertices).  That makes the print rule exact and cheap:

  a ruled surface contains its rulings, so if every ruling rises at >= 45 deg the surface is at
  least that steep everywhere, and no internal ceiling (void below metal) is shallower than
  45 deg (EOS M290 self-supporting limit).  Rulings are the only lines checked.

So the audit requires, for every pair of consecutive sections, every vertex to move
horizontally by no more than the height step (slope >= 45 deg), which also bounds twist.
This is conservative: an outward flare going UP (a floor, not a ceiling) is printable at any
angle but is held to the same rule.  Offsets are limited so the axis stays inside every
section (the ports and the probe-candidate rays start on the axis).
"""
from __future__ import annotations

import numpy as np
from matplotlib.path import Path as MplPath

from . import geometry as g

N_POLY = 36
MAX_SECTIONS = 6
MIN_SEMI = 6.0            # mm: semi-axes below this make ports/probes meaningless
OFFSET_FRAC = 0.5         # |offset| <= OFFSET_FRAC * min(a, b): the axis stays well inside
BARREL_RANGE = (2.0, 260.0)


def _ellipse(a, b, dx, dz, rot_deg, n=N_POLY):
    t = 2 * np.pi * np.arange(n) / n
    c, s = np.cos(np.radians(rot_deg)), np.sin(np.radians(rot_deg))
    x, z = a * np.cos(t), b * np.sin(t)
    return np.c_[dx + c * x - s * z, dz + s * x + c * z]


def _chord_resample(p, m=144):
    """Points at uniform chord-length fractions of the closed polygon p, starting at p[0].
    OCC's periodic spline through p is parametrised (close to) this way, and ThruSections joins
    two such curves by straight rulings between equal parameters, so this is the correspondence
    the printed surface actually has."""
    q = np.vstack([p, p[:1]])
    seg = np.linalg.norm(np.diff(q, axis=0), axis=1)
    c = np.r_[0, np.cumsum(seg)] / seg.sum()
    u = np.arange(m) / m
    return np.c_[np.interp(u, c, q[:, 0]), np.interp(u, c, q[:, 1])]


RULING_MARGIN = 0.9       # rulings must rise at >= 45 deg with a 10 % margin (spline vs model)


def _port(n=N_POLY):
    return _ellipse(g.R_PORT, g.R_PORT, 0.0, 0.0, 0.0, n)


def _area(p):
    x, z = p[:, 0], p[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(z, -1)) - np.dot(z, np.roll(x, -1)))


def _seg_volume(p0, p1, h):
    """Volume between two corresponding polygons joined by rulings (Simpson: exact, area is
    quadratic in height)."""
    return h / 6.0 * (_area(p0) + 4 * _area(0.5 * (p0 + p1)) + _area(p1))


class Loft:
    def __init__(self, sections, volume_mm3):
        self.sections = [list(map(float, s)) for s in sections]
        raw = [_ellipse(*s) for s in self.sections]                  # the splines' data points
        polys = [_chord_resample(_ellipse(*s, n=720)) for s in self.sections]   # the true ellipse
        self._assemble(raw, polys, volume_mm3)

    def _assemble(self, raw, polys, volume_mm3):
        """Barrel rings (equally spaced; length solved for the volume) + 45 deg caps + port stubs.
        raw: each ring's spline data points; polys: the model of that spline (chord-resampled)."""
        self.raw = raw
        port_raw = _port()
        port = _chord_resample(_port(720))
        # cap heights: every ruling from the port to the end section >= 45 deg (with margin)
        h_bot = max(np.linalg.norm(polys[0] - port, axis=1).max() / RULING_MARGIN, 1.0)
        h_top = max(np.linalg.norm(polys[-1] - port, axis=1).max() / RULING_MARGIN, 1.0)
        fixed = (2 * _area(port) * g.STUB_LEN + _seg_volume(port, polys[0], h_bot)
                 + _seg_volume(polys[-1], port, h_top))
        n = len(polys)
        per_len = sum(_seg_volume(polys[i], polys[i + 1], 1.0) for i in range(n - 1)) / (n - 1)
        L = (volume_mm3 - fixed) / per_len                       # barrel volume is linear in L
        self.barrel_len = L
        self.ok_length = BARREL_RANGE[0] <= L <= BARREL_RANGE[1]
        L = float(np.clip(L, *BARREL_RANGE))
        y_b = -(L / 2)
        ys = [y_b - h_bot - g.STUB_LEN, y_b - h_bot] + list(y_b + np.linspace(0, L, n)) + \
             [y_b + L + h_top, y_b + L + h_top + g.STUB_LEN]
        self.rings = [(ys[0], port), (ys[1], port)] + [(y, p) for y, p in zip(ys[2:2 + n], polys)] + \
                     [(ys[-2], port), (ys[-1], port)]
        self.raw_rings = [(ys[0], port_raw), (ys[1], port_raw)] + \
                         [(y, p) for y, p in zip(ys[2:2 + n], self.raw)] + \
                         [(ys[-2], port_raw), (ys[-1], port_raw)]
        self.ymin, self.ymax = ys[0], ys[-1]
        self.ymid = 0.5 * (self.ymin + self.ymax)
        self.volume_mm3 = sum(_seg_volume(p0, p1, y1 - y0) for (y0, p0), (y1, p1) in zip(self.rings, self.rings[1:]))

    # ---------------------------------------------------------------- geometry queries
    def slice(self, y):
        """Cross-section polygon (N, 2) in (x, z) at height y (None outside)."""
        if y < self.ymin or y > self.ymax:
            return None
        for (y0, p0), (y1, p1) in zip(self.rings, self.rings[1:]):
            if y0 <= y <= y1:
                t = 0.0 if y1 == y0 else (y - y0) / (y1 - y0)
                return (1 - t) * p0 + t * p1
        return None

    def wall_distance(self, y, ray_deg):
        """Distance from the axis to the wall along a horizontal ray at height y."""
        p = self.slice(y)
        d = np.array([np.cos(np.radians(ray_deg)), np.sin(np.radians(ray_deg))])
        best = np.nan
        for q0, q1 in zip(p, np.roll(p, -1, axis=0)):
            e = q1 - q0
            M = np.array([d, -e]).T
            if abs(np.linalg.det(M)) < 1e-12:
                continue
            s, u = np.linalg.solve(M, q0)
            if s > 0 and 0 <= u <= 1:
                best = s if np.isnan(best) else min(best, s)
        return best

    def sample_grid(self, pitch=2.0, clearance=0.5):
        """Regular lattice inside the fluid (centred on the axis and the mid-height), with
        `clearance` from the wall measured in the horizontal slice."""
        xmax = max(np.abs(p).max() for _, p in self.rings) + pitch
        nx = int(np.ceil(xmax / pitch))
        xs = np.arange(-nx, nx + 1) * pitch
        ny = int(np.floor((self.ymax - self.ymid) / pitch))
        ys = self.ymid + np.arange(-ny, ny + 1) * pitch
        X, Z = np.meshgrid(xs, xs, indexing="ij")
        xz = np.c_[X.ravel(), Z.ravel()]
        out = []
        for y in ys:
            p = self.slice(y)
            if p is None:
                continue
            path = MplPath(p)
            inside = path.contains_points(xz)
            if not inside.any():
                continue
            q = xz[inside]
            dmin = np.full(len(q), np.inf)
            for a, b in zip(p, np.roll(p, -1, axis=0)):
                ab = b - a
                t = np.clip(((q - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
                dmin = np.minimum(dmin, np.linalg.norm(q - (a + t[:, None] * ab), axis=1))
            q = q[dmin >= clearance]
            out.append(np.c_[q[:, 0], np.full(len(q), y), q[:, 1]])
        return np.vstack(out), float(pitch ** 3)

    def solid(self):
        """OCC solid (metres): each section a smooth periodic spline through its ellipse points,
        consecutive sections joined by ruled lofts, fused."""
        from netgen.occ import Pnt, Wire, ThruSections, SplineInterpolation

        def wire(y, p):
            return Wire([SplineInterpolation([Pnt(x * 1e-3, y * 1e-3, z * 1e-3) for x, z in p], periodic=True)])
        pieces = [ThruSections([wire(y0, p0), wire(y1, p1)], solid=True)
                  for (y0, p0), (y1, p1) in zip(self.raw_rings, self.raw_rings[1:])]
        s = pieces[0]
        for q in pieces[1:]:
            s = s + q
        return s

    # ---------------------------------------------------------------- print audit
    def printability(self):
        issues = []
        for i, s in enumerate(self.sections):
            a, b, dx, dz, rot = s
            if min(a, b) < MIN_SEMI:
                issues.append("section %d: semi-axes must be >= %.0f mm" % (i, MIN_SEMI))
            if np.hypot(dx, dz) > OFFSET_FRAC * min(a, b) + 1e-9:
                issues.append("section %d: offset %.1f mm > %.0f%% of the smaller semi-axis (the axis must stay inside)"
                              % (i, np.hypot(dx, dz), 100 * OFFSET_FRAC))
        if not self.ok_length:
            issues.append("barrel length %.1f mm needed for the volume is outside %g..%g mm: change the section sizes"
                          % (self.barrel_len, *BARREL_RANGE))
        # every ruling >= 45 deg: horizontal move <= rise, between all consecutive rings
        for (y0, p0), (y1, p1) in zip(self.rings, self.rings[1:]):
            mv = np.linalg.norm(p1 - p0, axis=1).max()
            if mv > RULING_MARGIN * (y1 - y0) * np.tan(np.radians(g.CONE_DEG)) + 1e-6:
                issues.append("wall between heights %.0f and %.0f mm is shallower than 45 deg (a vertex moves %.1f mm "
                              "sideways over %.1f mm of height): smaller change between consecutive sections"
                              % (y0, y1, mv, y1 - y0))
        rmax = max(np.linalg.norm(p, axis=1).max() for _, p in self.rings)
        if 2 * rmax > g.BUILD_XY - 20:                     # same margins as geometry.printability
            issues.append("wider than the build envelope (%.0f mm)" % (2 * rmax))
        if self.ymax - self.ymin > g.BUILD_Z - 20:
            issues.append("taller than the build envelope (%.0f mm)" % (self.ymax - self.ymin))
        return issues

    def info(self):
        return dict(barrel_len_mm=round(float(self.barrel_len), 4), length_mm=round(float(self.ymax - self.ymin), 3),
                    max_radius_mm=round(float(max(np.linalg.norm(p, axis=1).max() for _, p in self.rings)), 3),
                    volume_mL=round(self.volume_mm3 / 1e3, 4))

    # ---------------------------------------------------------------- probes
    def probe_candidates(self, n_heights, azimuths_deg, depth_mm, end_margin_mm):
        y0, y1 = self.rings[2][0], self.rings[-3][0]                      # barrel + caps region
        lo, hi = self.ymin + g.STUB_LEN, self.ymax - g.STUB_LEN
        pts, axes, labels = [], [], []
        for y in np.linspace(y0 + end_margin_mm, y1 - end_margin_mm, n_heights):
            for az in azimuths_deg:
                r = self.wall_distance(y, az) - depth_mm
                if not np.isfinite(r) or r < g.R_PORT:
                    continue
                t = np.radians(az)
                pts.append((r * np.cos(t), y, r * np.sin(t))); axes.append((-np.cos(t), 0.0, -np.sin(t)))
                labels.append(dict(kind="wall", height_frac=round(float((y - lo) / (hi - lo)), 3), angle_deg=az))
        for end, y, ax in (("bottom", lo + depth_mm, 1.0), ("top", hi - depth_mm, -1.0)):
            pts.append((0.0, y, 0.0)); axes.append((0.0, ax, 0.0)); labels.append(dict(kind="end", end=end))
        return np.array(pts, float), np.array(axes, float), labels


def audit(spec, volume_mL):
    """spec -> (Loft, [], info, issues).  Raises ValueError for a malformed spec."""
    secs = (spec.get("params") or {}).get("sections")
    if not isinstance(secs, list) or not 2 <= len(secs) <= MAX_SECTIONS:
        raise ValueError("loft needs params.sections: a list of 2..%d sections [a, b, dx, dz, rot_deg]" % MAX_SECTIONS)
    for s in secs:
        if not (isinstance(s, list) and len(s) == 5 and all(isinstance(v, (int, float)) for v in s)):
            raise ValueError("each loft section is [a, b, dx, dz, rot_deg] (5 numbers)")
    lf = Loft(secs, volume_mL * 1e3)
    return lf, [], lf.info(), lf.printability()
