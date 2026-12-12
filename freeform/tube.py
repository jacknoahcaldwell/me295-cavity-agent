r"""tube.py -- the "free tube" body: a fluid void that is NOT a body of revolution.

A tube is a stack of cross-sections ("stations") from bottom to top.  Every station has a centre
(x, z) and radii at N equally spaced angles; between stations the centre and the radii are
interpolated smoothly.  So the wall can bulge, wave and rib in both directions, the sections can be
lobed or polygonal and turn with height (twist), and the centreline can wander (bend).  Each end
closes onto a round port with a self-supporting 45 deg cap; the ports are vertical and sit at the
centre of the end stations, so they need not share an axis.

    spec = {"kind": "tube", "height_mm": 80.0,
            "stations": [{"c": [0, 0], "r": [26, 27, ...]}, ...]}        # bottom -> top, 2 or more
    a station's "r" is one number (round) or a list of radii, the same length in every station;
    stations are equally spaced in height unless each carries "t" in [0, 1] (0 and 1 at the ends).

Limits of the form (by construction): every horizontal slice is ONE region that is star-shaped
about its centre, so no branches, handles or shelves; those come from metal placed inside (stage 2).

Two implementations of the same body, as in cavity/open3d.py:
  Tube.inside(X)   analytic, vectorised (print check, sample points, volume)
  Tube.solid()     OCC solid in metres (the mesh)
`Tube.deviation(solid)` measures how far the OCC surface is from the analytic one.

Axis convention as everywhere: the cavity / print axis is y; the barrel runs from y = 0 to
y = height_mm, the caps and port stubs extend beyond.  Lengths in mm.
"""
from __future__ import annotations

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

from cavity.geometry import CONE_DEG, R_PORT, STUB_LEN

N_TH = 180                 # angles of the analytic radius table (2 deg)
DY = 0.5                   # mm, height step of the analytic radius table
R_MIN, R_MAX = 8.0, 60.0   # mm, sanity range of a wall radius
N_TH_OCC = 32              # points round a section handed to OCC
DY_OCC = 2.5               # mm between the sections of the OCC loft, plus END_OCC near both ends
END_OCC = (0.6, 1.25)      # mm from each end of the barrel: extra sections that pin the loft's free ends
# Measured on wavy, twisted, bent tubes: sections every 2.5 mm alone leave the loft up to 0.7 mm off
# the analytic wall near its ends (and rippled, so a LARGER mesh); with the two extra sections at
# each end it is 0.006 mm off in the mean and 0.05 mm at worst, the same as sections every 1.25 mm,
# and every boolean on the body takes a third of the time (9 s against 29 s).
# The mesher sometimes cannot triangulate a lofted wall ("OCC-Triangulation could not be built").
# The same wall sampled slightly differently usually works, so a failed build is tried again with
# the next (points round a section, angle of the first point in deg): the shape is the same to
# well under the print tolerance.
ATTEMPTS = [(32, 0.0), (32, 5.6), (40, 0.0), (28, 3.0), (48, 1.0)]


class Tube:
    def __init__(self, spec, r_port=R_PORT, stub=STUB_LEN, cone_deg=CONE_DEG):
        if spec.get("kind") != "tube":
            raise ValueError("a free body needs kind 'tube'")
        st = spec.get("stations") or []
        if len(st) < 2:
            raise ValueError("a tube needs at least 2 stations (bottom and top)")
        self.H = float(spec.get("height_mm", 0.0))
        if not 10.0 <= self.H <= 300.0:
            raise ValueError("height_mm must be 10..300")
        n = {1 if np.isscalar(s["r"]) else len(s["r"]) for s in st}
        n.discard(1)
        if len(n) > 1:
            raise ValueError("every station must list the same number of radii")
        self.n_theta = n.pop() if n else 1
        if self.n_theta != 1 and self.n_theta < 4:
            raise ValueError("a station lists one radius (round) or at least 4")
        ts = [s.get("t") for s in st]
        if all(t is None for t in ts):
            ts = list(np.linspace(0.0, 1.0, len(st)))
        elif any(t is None for t in ts) or abs(ts[0]) > 1e-9 or abs(ts[-1] - 1.0) > 1e-9 or np.any(np.diff(ts) <= 0):
            raise ValueError("station heights 't' must be given for all stations, rise, and run from 0 to 1")
        self.t = np.array(ts, float)
        self.r_port, self.stub, self.tan = float(r_port), float(stub), float(np.tan(np.radians(cone_deg)))
        C = np.array([s.get("c", [0.0, 0.0]) for s in st], float)
        Rs = np.array([np.full(max(self.n_theta, 1), float(s["r"])) if np.isscalar(s["r"]) else np.array(s["r"], float)
                       for s in st])
        if Rs.min() < R_MIN or Rs.max() > R_MAX:
            raise ValueError("wall radii must be %g..%g mm" % (R_MIN, R_MAX))
        self.spec, self.stations_c, self.stations_r = spec, C, Rs
        # ---- the analytic table: radii at N_TH angles and every DY of height
        th = np.linspace(0.0, 2 * np.pi, N_TH, endpoint=False)
        if self.n_theta == 1:
            Rth = np.repeat(Rs[:, :1], N_TH, axis=1)
        else:
            a = np.linspace(0.0, 2 * np.pi, self.n_theta + 1)
            Rth = np.array([CubicSpline(a, np.r_[r, r[0]], bc_type="periodic")(th) for r in Rs])
        ny = max(2, int(round(self.H / DY)) + 1)
        self.y = np.linspace(0.0, self.H, ny)
        ys = self.t * self.H
        # monotone interpolation in height: no radius between two stations overshoots them
        self.R = PchipInterpolator(ys, Rth, axis=0)(self.y) if len(st) > 2 else \
            Rth[0] + np.outer(self.y / self.H, Rth[1] - Rth[0])
        self.C = PchipInterpolator(ys, C, axis=0)(self.y) if len(st) > 2 else C[0] + np.outer(self.y / self.H, C[1] - C[0])
        if self.R.min() < self.r_port + 2.0:
            raise ValueError("the wall comes within 2 mm of the port radius")
        self.th = th
        # ---- caps: from the end section straight to the port circle, 45 deg at the widest angle
        self.h_bot = (self.R[0].max() - self.r_port) * self.tan
        self.h_top = (self.R[-1].max() - self.r_port) * self.tan
        self.y_min, self.y_max = -self.h_bot - self.stub, self.H + self.h_top + self.stub

    # ------------------------------------------------------------------ analytic body --
    def _barrel(self, th, y):
        """Radius and centre of the barrel at angles th (rad) and heights y (0..H), bilinear in the table."""
        fy = np.clip(y / self.H, 0.0, 1.0) * (len(self.y) - 1)
        i = np.minimum(fy.astype(int), len(self.y) - 2); wy = fy - i
        ft = (np.mod(th, 2 * np.pi) / (2 * np.pi)) * N_TH
        j = ft.astype(int) % N_TH; wt = ft - np.floor(ft); j2 = (j + 1) % N_TH
        r = ((1 - wy) * ((1 - wt) * self.R[i, j] + wt * self.R[i, j2])
             + wy * ((1 - wt) * self.R[i + 1, j] + wt * self.R[i + 1, j2]))
        c = (1 - wy)[..., None] * self.C[i] + wy[..., None] * self.C[i + 1]
        return r, c

    def radius(self, th, y):
        """(wall radius, centre) at angle th and height y, anywhere from stub to stub; radius 0 outside."""
        th, y = np.broadcast_arrays(np.asarray(th, float), np.asarray(y, float))
        r, c = self._barrel(th, np.clip(y, 0.0, self.H))
        s_b = np.clip((y + self.h_bot) / self.h_bot, 0.0, 1.0)            # 0 at the port end of the bottom cap
        s_t = np.clip((self.H + self.h_top - y) / self.h_top, 0.0, 1.0)
        r = np.where(y < 0.0, self.r_port + s_b * (r - self.r_port), r)
        r = np.where(y > self.H, self.r_port + s_t * (r - self.r_port), r)
        r = np.where((y < self.y_min) | (y > self.y_max), 0.0, r)
        return r, c

    def inside(self, X, margin=0.0):
        """Mask: point (N, 3; mm) lies in the fluid, at least `margin` mm from the wall (radially)."""
        X = np.asarray(X, float)
        y = X[:, 1]
        _, c = self.radius(np.zeros(len(X)), y)
        d = X[:, [0, 2]] - c
        r, _ = self.radius(np.arctan2(d[:, 1], d[:, 0]), y)
        return (np.hypot(d[:, 0], d[:, 1]) <= r - margin) & (y >= self.y_min + margin) & (y <= self.y_max - margin)

    def area(self, y):
        """Cross-section area (mm2) at heights y."""
        y = np.atleast_1d(np.asarray(y, float))
        r, _ = self.radius(self.th[None, :], y[:, None])
        return 0.5 * (r ** 2).sum(1) * (2 * np.pi / N_TH)

    def volume_mL(self):
        yy = np.linspace(self.y_min, self.y_max, int((self.y_max - self.y_min) / 0.1) + 1)
        a = self.area(yy)
        return float(np.sum(0.5 * (a[1:] + a[:-1]) * np.diff(yy))) * 1e-3

    def sharpest(self):
        """Smallest radius of curvature of the wall, in the section planes, over the barrel:
        (radius mm, t in 0..1, angle deg).  A crease sharper than a few mm cannot be meshed at a
        sensible size (measured: 2-3 mm gives millions of unknowns or no mesh) and would not print
        or clean well either; the brief sets the limit."""
        d = self.th[1] - self.th[0]
        R = self.R
        R1 = (np.roll(R, -1, 1) - np.roll(R, 1, 1)) / (2 * d)
        R2 = (np.roll(R, -1, 1) - 2 * R + np.roll(R, 1, 1)) / d ** 2
        kap = np.abs(R ** 2 + 2 * R1 ** 2 - R * R2) / (R ** 2 + R1 ** 2) ** 1.5
        i, j = np.unravel_index(int(np.argmax(kap)), kap.shape)
        return float(1.0 / max(kap[i, j], 1e-12)), float(self.y[i] / self.H), float(np.degrees(self.th[j]))

    def bbox(self):
        r, c = self.R.max(1), self.C
        return (np.array([(c[:, 0] - r).min(), self.y_min, (c[:, 1] - r).min()]),
                np.array([(c[:, 0] + r).max(), self.y_max, (c[:, 1] + r).max()]))

    # ---------------------------------------------------------------------- OCC solid --
    def _wire(self, y, r=None, n_th=N_TH_OCC, seam_deg=0.0):
        from netgen.occ import Edge, Pnt, SplineInterpolation, Wire
        th = np.radians(seam_deg) + np.linspace(0.0, 2 * np.pi, n_th, endpoint=False)
        rr, c = self.radius(th, np.full(n_th, min(max(y, 0.0), self.H)))
        if r is not None:
            rr = np.full(n_th, float(r))
        pts = [Pnt((c[k, 0] + rr[k] * np.cos(th[k])) * 1e-3, y * 1e-3, (c[k, 1] + rr[k] * np.sin(th[k])) * 1e-3)
               for k in range(n_th)]
        return Wire([Edge(SplineInterpolation(pts, periodic=True))])

    def solid(self, dy=DY_OCC, attempt=0):
        """OCC solid of the void, metres: stub + cap + barrel + cap + stub.  The barrel is one smooth
        loft through closely spaced sections; each cap is a loft between two sections (the end of the
        barrel and the port circle), so the edge between cap and barrel stays an edge.
        attempt: which entry of ATTEMPTS samples the sections (the retry after a mesher failure)."""
        from netgen.occ import Cylinder, Dir, Pnt, ThruSections
        n_th, seam = ATTEMPTS[attempt % len(ATTEMPTS)]
        kw = dict(n_th=n_th, seam_deg=seam)
        ys = set(np.round(np.linspace(0.0, self.H, max(9, int(np.ceil(self.H / dy)) + 1)), 6))
        for e in END_OCC:
            if e < 0.2 * self.H:
                ys |= {round(e, 6), round(self.H - e, 6)}
        barrel = ThruSections([self._wire(y, **kw) for y in sorted(ys)], True)
        bot = ThruSections([self._wire(-self.h_bot, r=self.r_port, **kw), self._wire(0.0, **kw)], True)
        top = ThruSections([self._wire(self.H, **kw), self._wire(self.H + self.h_top, r=self.r_port, **kw)], True)
        c0, c1 = self.C[0], self.C[-1]
        s0 = Cylinder(Pnt(c0[0] * 1e-3, self.y_min * 1e-3, c0[1] * 1e-3), Dir(0, 1, 0), self.r_port * 1e-3, self.stub * 1e-3)
        s1 = Cylinder(Pnt(c1[0] * 1e-3, (self.H + self.h_top) * 1e-3, c1[1] * 1e-3), Dir(0, 1, 0), self.r_port * 1e-3,
                      self.stub * 1e-3)
        return s0 + bot + barrel + top + s1

    def deviation(self, mesh_points_m):
        """How far points on the OCC surface (metres, e.g. the boundary vertices of its mesh) are
        from the analytic wall: (mean, max) of |rho - r(theta, y)| in mm, barrel and caps only."""
        X = np.asarray(mesh_points_m, float) * 1e3
        y = X[:, 1]
        keep = (y > -self.h_bot + 0.5) & (y < self.H + self.h_top - 0.5)       # not the stubs and their rims
        X, y = X[keep], y[keep]
        _, c = self.radius(np.zeros(len(X)), y)
        d = X[:, [0, 2]] - c
        r, _ = self.radius(np.arctan2(d[:, 1], d[:, 0]), y)
        e = np.abs(np.hypot(d[:, 0], d[:, 1]) - r)
        return float(e.mean()), float(e.max())


def scaled(spec, factor):
    """The same shape with every length multiplied by `factor`."""
    out = dict(spec, height_mm=float(spec["height_mm"]) * factor, stations=[])
    for s in spec["stations"]:
        t = dict(s, c=[float(v) * factor for v in s.get("c", [0.0, 0.0])],
                 r=float(s["r"]) * factor if np.isscalar(s["r"]) else [float(v) * factor for v in s["r"]])
        out["stations"].append(t)
    return out


def to_volume(spec, volume_mL, tol_mL=0.02, **kw):
    """Scale the whole shape so that its fluid volume is volume_mL (ports keep their size, so two or
    three passes).  Returns (spec, Tube)."""
    cur = spec
    for _ in range(12):
        tb = Tube(cur, **kw)
        v = tb.volume_mL()
        if abs(v - volume_mL) <= tol_mL:
            return cur, tb
        cur = scaled(cur, (volume_mL / v) ** (1.0 / 3.0))
    return cur, Tube(cur, **kw)


def from_function(height_mm, n_stations, n_theta, r_of, c_of=None):
    """A spec from functions of (theta in rad, t in 0..1): r_of -> radius mm, c_of(t) -> (x, z) mm."""
    th = np.linspace(0.0, 2 * np.pi, n_theta, endpoint=False)
    st = []
    for t in np.linspace(0.0, 1.0, n_stations):
        c = [0.0, 0.0] if c_of is None else [float(v) for v in c_of(t)]
        st.append(dict(c=c, r=[float(r_of(a, t)) for a in th]))
    return dict(kind="tube", height_mm=float(height_mm), stations=st)


def random_tube(rng, level=0.2, volume_mL=150.0):
    """A random free tube for robustness tests: `level` is the size of the wall relief and of the
    centreline wander as a fraction of the mean radius (0.1 mild, 0.3 wild).  Scaled to volume_mL."""
    n_st, n_th = int(rng.integers(5, 13)), int(rng.choice([12, 16]))
    H, R0 = float(rng.uniform(50, 110)), float(rng.uniform(20, 34))
    terms = [(int(rng.integers(1, 7)), rng.uniform(0, 2 * np.pi), rng.uniform(-3, 3), rng.uniform(0.2, 1.0)) for _ in range(int(rng.integers(2, 6)))]
    wsum = sum(t[3] for t in terms)
    rip_n, rip_a, taper = int(rng.integers(0, 5)), rng.uniform(0, 0.5) * level, rng.uniform(-0.2, 0.2)
    bend, ph, shear = rng.uniform(0, 1.5) * level * R0, rng.uniform(0, 2 * np.pi), rng.uniform(-1, 1) * level * R0

    def r_of(th, t):
        f = sum(w / wsum * np.cos(m * (th - tw * t) + p0) for m, p0, tw, w in terms)
        return R0 * (1 + taper * (t - 0.5)) * (1 + level * f + rip_a * np.sin(2 * np.pi * rip_n * t + ph))

    def c_of(t):
        return (bend * np.sin(np.pi * t + ph) - bend * np.sin(ph) + shear * (t - 0.5), bend * 0.6 * np.sin(2 * np.pi * t))
    spec = from_function(H, n_st, n_th, r_of, c_of)
    return to_volume(spec, volume_mL)
