r"""design.py -- a free design: a free-tube body (freeform/tube.py) with metal primitives inside.

    spec = {"body": {"kind": "tube", "height_mm": ..., "stations": [...]},
            "metal": [{"type": "rod", ...}, {"type": "plate", ...}, {"type": "bump", ...}, {"type": "cut", ...}]}

The primitives are those of brief D6 (cavity/open3d.py: rod, plate, cut, bump) and are placed in the
same kind of body frame, [t, rho, phi_deg]:
    t    0..1 along the barrel, bottom to top (beyond 0 or 1: in the end caps and the metal behind them)
    rho  fraction of the wall radius at that height AND that angle (0 = the centreline, 1 = the wall)
    phi  azimuth about the centreline at that height
so a position keeps its meaning when the body is re-shaped or re-sized, and for a round, straight
tube the frame is exactly D6's.  Rod, plate and bump geometry is D6's own code (imported, not
copied).  The `cut` is re-done here: its plane goes through the centreline and its port channel sits
at the port of that end, which is off the y axis when the tube is bent.

`layout` scales the whole body until the FLUID holds the brief's volume (ports keep their size).
`Layout.solid` builds the OCC void and CHECKS it: OCC's booleans can silently do nothing or return
nonsense (the D6 "dropped primitive" defect; on a lofted body also a negative volume), so
  * all primitives are fused into one tool and subtracted in one operation (subtracting them one
    after the other from a lofted body went wrong on the first design tried: after a cut, the rods
    removed nothing);
  * the metal volume the kernel removed must match the analytic one;
  * every primitive must, on its own, remove from the body the fluid it should.
A solid that fails raises GeometryError; the caller builds it again with the tube's sections sampled
differently (tube.ATTEMPTS).  The print check is freeform/printcheck.py.
"""
from __future__ import annotations

import hashlib
import json

import numpy as np

from cavity import open3d
from cavity.geometry import R_PORT, STUB_LEN
from cavity.probes import AZIMUTHS_DEG, DEPTH_MM, END_MARGIN_MM, N_HEIGHTS

from . import tube as tube_mod

RULES = dict(max_prims=16, max_aspect=10.0, min_gap_mm=2.0, max_start_mm2=30.0, max_metal_frac=1.0)
VOL_PITCH = 0.5            # mm, lattice for the metal volume and for what each primitive should remove
VOL_TOL_ML = 0.15          # the scaled body's fluid volume against the brief's
DROP_MIN_MM3 = 15.0        # a primitive that should remove less than this is not checked (it is in the wall)
DROP_FRAC = 0.5            # ... and one that removed less than this share of what it should was dropped
METAL_TOL = (0.10, 0.003)  # mL + share of the metal: how far the kernel's metal volume may be from the analytic one
_DIRS = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]
                 + [[a, b, c] for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], float)
_DIRS /= np.linalg.norm(_DIRS, axis=1)[:, None]


class GeometryError(RuntimeError):
    """The geometry kernel's solid is not the design (a primitive not removed, or a nonsense volume)."""
    stage = "mesh"


class Frame:
    """Body frame of a tube: [t, rho, phi_deg] <-> xyz (mm).  The interface of cavity.open3d.Frame."""

    def __init__(self, tb):
        self.tb, self.y_bot, self.y_top, self.H = tb, 0.0, tb.H, tb.H

    def _wall(self, phi_deg, y):
        r, c = self.tb._barrel(np.atleast_1d(np.radians(float(phi_deg))), np.atleast_1d(np.clip(float(y), 0.0, self.H)))
        return float(r[0]), c[0]

    def point(self, c):
        t, rho, phi = (float(x) for x in c)
        y = t * self.H
        r, ctr = self._wall(phi, y)
        a = np.radians(phi)
        return np.array([ctr[0] + rho * r * np.cos(a), y, ctr[1] + rho * r * np.sin(a)])

    def body(self, xyz):
        x, y, z = (float(v) for v in xyz)
        _, ctr = self._wall(0.0, y)
        phi = float(np.degrees(np.arctan2(z - ctr[1], x - ctr[0])) % 360.0)
        r, _ = self._wall(phi, y)
        return [round(y / self.H, 3), round(float(np.hypot(x - ctr[0], z - ctr[1]) / r), 3), round(phi, 1)]


def resolve(ft, frame):
    """One spec primitive -> (geometry in mm, issues).  ValueError if it is malformed."""
    if isinstance(ft, dict) and ft.get("type") == "cut":
        end = ft.get("end")
        if end not in ("bottom", "top"):
            raise ValueError("cut needs end = 'bottom' or 'top'")
        t, tilt, toward = open3d._num(ft, "t"), open3d._num(ft, "tilt_deg"), float(ft.get("toward_deg", 0.0))
        if not 0.0 <= t <= 1.0 or not 0.0 <= tilt <= 75.0:
            raise ValueError("cut needs t in 0..1 and tilt_deg in 0..75")
        tb = frame.tb
        _, ctr = frame._wall(0.0, t * frame.H)
        port = tb.C[0] if end == "bottom" else tb.C[-1]
        ti, to = np.radians(tilt), np.radians(toward)
        n = np.array([np.sin(ti) * np.cos(to), (1.0 if end == "top" else -1.0) * np.cos(ti), np.sin(ti) * np.sin(to)])
        return dict(kind="cut", p=np.array([ctr[0], t * frame.H, ctr[1]]), n=n, r_ch=float(tb.r_port),
                    port=np.array(port, float)), []
    return open3d.resolve(ft, frame)


def inside_metal(prims, X, margin=0.0):
    """Mask: point (N, 3; mm) lies in an added metal primitive grown by `margin` mm."""
    X = np.asarray(X, float)
    m = np.zeros(len(X), bool)
    for pg in prims:
        if pg["kind"] == "cut":
            m |= ((X - pg["p"]) @ pg["n"] >= -margin) & (np.hypot(X[:, 0] - pg["port"][0], X[:, 2] - pg["port"][1]) >= pg["r_ch"] - margin)
        else:
            m |= open3d.inside([pg], X, margin)
    return m


def _piece(pg, base, frame):
    """OCC solid of one primitive (metres)."""
    if pg["kind"] != "cut":
        return open3d._occ(pg, base, frame)
    from netgen.occ import Cylinder, Dir, HalfSpace, Pnt, Vec
    s, tb = 1e-3, frame.tb
    block = base * HalfSpace(Pnt(*(pg["p"] * s)), Vec(*(-pg["n"])))
    return block - Cylinder(Pnt(pg["port"][0] * s, (tb.y_min - 60.0) * s, pg["port"][1] * s), Dir(0, 1, 0), pg["r_ch"] * s,
                            (tb.y_max - tb.y_min + 120.0) * s)


def _key(spec):
    return hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()


class Layout:
    """A resolved free design: the tube, its frame, the primitives in mm, build info, issues."""

    def __init__(self, spec, body, tb, prims, info, issues, expected, alone):
        self.spec, self.body, self.tb, self.frame, self.prims = spec, body, tb, Frame(tb), prims
        # expected[k]: mm3 of fluid primitive k removes after those before it; alone[k]: on its own
        self.info, self.issues, self.expected, self.alone, self.stats = info, issues, expected, alone, {}
        self.ymid = 0.5 * (tb.y_min + tb.y_max)

    def inside_metal(self, X, margin=0.0):
        return inside_metal(self.prims, X, margin)

    def fluid(self, X, margin=0.0):
        """Mask: point lies in the fluid, at least about `margin` mm from every surface."""
        X = np.asarray(X, float)
        keep = self.tb.inside(X) & ~self.inside_metal(X, margin)
        if margin > 0:                                           # the wall: the point's neighbours must be inside too
            idx = np.nonzero(keep)[0]
            for d in _DIRS:
                idx = idx[self.tb.inside(X[idx] + margin * d)]
            keep = np.zeros(len(X), bool)
            keep[idx] = True
        return keep

    def sample_points(self, pitch=2.0, clearance=0.5):
        """Cartesian lattice of pitch `pitch` in the fluid, centred on the y axis and the axial middle
        (the lattice of cavity.geometry.sample_grid, so a round straight tube gets D6's points)."""
        lo, hi = self.tb.bbox()
        nx, nz = int(np.floor(max(abs(lo[0]), abs(hi[0])) / pitch)), int(np.floor(max(abs(lo[2]), abs(hi[2])) / pitch))
        ny = int(np.floor((hi[1] - self.ymid) / pitch))
        X, Y, Z = np.meshgrid(np.arange(-nx, nx + 1) * pitch, self.ymid + np.arange(-ny, ny + 1) * pitch,
                              np.arange(-nz, nz + 1) * pitch, indexing="ij")
        pts = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
        return pts[self.fluid(pts, clearance)], float(pitch ** 3)

    def probe_candidates(self):
        """Candidate probe tips (pts (N, 3), axes (N, 3), labels): the wall holes and end ports of
        cavity.probes.candidates, on the tube's own wall and at its own ports."""
        tb = self.tb
        lo, hi = tb.y_min + STUB_LEN, tb.y_max - STUB_LEN
        ys = np.linspace(lo, hi, 400)
        az = np.radians(AZIMUTHS_DEG)
        rs = np.array([tb.radius(az, np.full(len(az), y))[0].min() for y in ys])
        wide = ys[rs >= R_PORT + DEPTH_MM + 2.0]
        pts, axes, labels = [], [], []
        if len(wide):
            for y in np.linspace(wide.min() + END_MARGIN_MM, wide.max() - END_MARGIN_MM, N_HEIGHTS):
                r, c = tb.radius(az, np.full(len(az), y))
                for k, a in enumerate(az):
                    pts.append((c[k, 0] + (r[k] - DEPTH_MM) * np.cos(a), y, c[k, 1] + (r[k] - DEPTH_MM) * np.sin(a)))
                    axes.append((-np.cos(a), 0.0, -np.sin(a)))
                    labels.append(dict(kind="wall", height_frac=round(float((y - lo) / (hi - lo)), 3), angle_deg=int(AZIMUTHS_DEG[k])))
        for end, y, ax, c in (("bottom", lo + DEPTH_MM, 1.0, tb.C[0]), ("top", hi - DEPTH_MM, -1.0, tb.C[-1])):
            pts.append((c[0], y, c[1])); axes.append((0.0, ax, 0.0))
            labels.append(dict(kind="end", end=end))
        return np.array(pts, float), np.array(axes, float), labels

    def solid(self, attempt=0):
        """OCC solid of the fluid (metres).  attempt: which sampling of the tube's sections
        (tube.ATTEMPTS); a later attempt also moves the primitives by about 0.03 mm.  Raises
        GeometryError if the metal volume the kernel removed is not the design's.  Each primitive is
        then checked on the MESH (`verify`): one boolean on a lofted body takes 10-60 s, so the
        primitives are not tested with a boolean each."""
        base = self.tb.solid(attempt=attempt)
        if not self.prims:
            return base
        prims = self.prims if attempt == 0 else open3d._nudged(self.prims, _key(self.spec), attempt)
        pieces = [_piece(pg, base, self.frame) for pg in prims]
        tool = pieces[0]
        for p in pieces[1:]:
            tool = tool + p
        solid = base - tool
        metal, want = (base.mass - solid.mass) * 1e6, self.info["metal_mL"]
        if abs(metal - want) > METAL_TOL[0] + METAL_TOL[1] * want:
            raise GeometryError("the geometry kernel did not build this design: it removed %.2f mL of metal, the design "
                                "has %.2f mL" % (metal, want))
        return solid

    def verify(self, mesh, pitch=1.5):
        """Is the mesh the design?  Points well inside each primitive must lie OUTSIDE the mesh, points
        well inside the fluid INSIDE it.  Returns a list of problems (empty: verified).  This is the
        check for a primitive the kernel silently did not cut out (the D6 "dropped primitive")."""
        lo, hi = self.tb.bbox()
        g = [np.arange(lo[i] + pitch / 2, hi[i], pitch) for i in range(3)]
        X, Y, Z = np.meshgrid(*g, indexing="ij")
        P = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
        P = P[self.tb.inside(P, margin=0.6)]

        def in_mesh(Q):
            if not len(Q):
                return np.zeros(0, bool)
            return np.asarray(mesh(Q[:, 0] * 1e-3, Q[:, 1] * 1e-3, Q[:, 2] * 1e-3)["nr"]) >= 0
        problems = []
        for k, pg in enumerate(self.prims):
            Q = P[inside_metal([pg], P, margin=-0.6)]              # at least 0.6 mm inside the primitive
            if len(Q) < 8:
                continue                                           # too small or in the wall: nothing to test
            share = float(in_mesh(Q[:: max(1, len(Q) // 400)]).mean())
            if share > 0.15:
                problems.append("metal[%d] (%s) is not in the solved body: %.0f %% of its test points are fluid" % (k, pg["kind"], 100 * share))
        F = P[~inside_metal(self.prims, P, margin=0.8)] if self.prims else P
        if len(F):
            share = float(in_mesh(F[:: max(1, len(F) // 1500)]).mean())
            if share < 0.97:
                problems.append("only %.0f %% of the fluid test points are in the solved body" % (100 * share))
        return problems


def layout(spec, volume_mL=150.0, rules=None):
    """spec -> Layout, with the body scaled so that the fluid holds volume_mL.  Raises ValueError if
    the spec is malformed; print problems are found by freeform.printcheck."""
    R = dict(RULES, **(rules or {}))
    if not isinstance(spec, dict) or not isinstance(spec.get("body"), dict):
        raise ValueError("a free design needs a 'body' (a tube) and may list 'metal'")
    feats = spec.get("metal", []) or []
    if not isinstance(feats, list) or len(feats) > int(R["max_prims"]):
        raise ValueError("metal must be a list of at most %d primitives" % R["max_prims"])
    def measure(body, pitch):
        tb = tube_mod.Tube(body)
        frame, prims, issues = Frame(tb), [], []
        for ft in feats:
            pg, iss = resolve(ft, frame)
            prims.append(pg); issues += iss
        lo, hi = tb.bbox()
        g = [np.arange(lo[i] + pitch / 2, hi[i], pitch) for i in range(3)]
        X, Y, Z = np.meshgrid(*g, indexing="ij")
        P = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
        P = P[tb.inside(P)]
        taken, expected, alone = np.zeros(len(P), bool), [], []
        for pg in prims:                                        # what each primitive should remove
            m = inside_metal([pg], P)
            expected.append(float((m & ~taken).sum()) * pitch ** 3)
            alone.append(float(m.sum()) * pitch ** 3)
            taken |= m
        metal = float(taken.sum()) * pitch ** 3 * 1e-3
        return tb, prims, issues, metal, tb.volume_mL() - metal, expected, alone

    body, factor = spec["body"], 1.0
    for _ in range(12):                                         # coarse lattice while the scale is being found
        fluid = measure(body, 2 * VOL_PITCH)[4]
        if abs(fluid - volume_mL) <= VOL_TOL_ML:
            break
        f = (volume_mL / max(fluid, 1.0)) ** (1.0 / 3.0)
        body, factor = tube_mod.scaled(body, f), factor * f
    for _ in range(3):                                          # the fine lattice for the numbers that are kept
        tb, prims, issues, metal, fluid, expected, alone = measure(body, VOL_PITCH)
        if abs(fluid - volume_mL) <= VOL_TOL_ML:
            break
        f = (volume_mL / max(fluid, 1.0)) ** (1.0 / 3.0)
        body, factor = tube_mod.scaled(body, f), factor * f
    aspect = float(R.get("max_aspect") or 0.0)
    for i, pg in enumerate(prims):
        if pg["kind"] == "rod" and aspect:
            ss = np.linspace(-open3d.ROOT_MM, pg["L"], 121)
            free = float(np.mean(tb.inside(pg["a"] + np.outer(ss, pg["d"])))) * (open3d.ROOT_MM + pg["L"])
            if free / (pg["ra"] + pg["rb"]) > aspect + 1e-9:
                issues.append("metal[%d] rod too slender: free length / diameter = %.1f > %g" % (i, free / (pg["ra"] + pg["rb"]), aspect))
    sharp = tb.sharpest()
    info = dict(volume_mL=round(float(volume_mL), 4), fluid_mL=round(fluid, 3), metal_mL=round(metal, 3), n_prims=len(prims),
                kinds=[pg["kind"] for pg in prims], scale=round(factor, 5), height_mm=round(tb.H, 2),
                length_mm=round(tb.y_max - tb.y_min, 2), r_min_mm=round(float(tb.R.min()), 2), r_max_mm=round(float(tb.R.max()), 2),
                wander_mm=round(float(np.hypot(*(tb.C - tb.C[0]).T).max()), 2), sharpest_crease_mm=round(sharp[0], 2),
                n_stations=len(body["stations"]), n_theta=tb.n_theta,
                ports_mm=[[round(float(v), 2) for v in tb.C[0]], [round(float(v), 2) for v in tb.C[-1]]])
    return Layout(spec, body, tb, prims, info, issues, expected, alone)


def from_d6(profile, metal):
    """The free design that is a D6 frustum design: `profile` is the D6 (r, y) polygon of the base
    (after its volume solve), `metal` its primitive list.  For checks against D6."""
    p = np.asarray(profile, float)
    wall = p[p[:, 0] > R_PORT + 1e-6]
    i0, i1 = int(np.argmin(wall[:, 1])), int(np.argmax(wall[:, 1]))
    if len(wall) != 2:
        raise ValueError("only a frustum base (two wall points) maps to a two-station tube")
    return dict(body=dict(kind="tube", height_mm=float(wall[i1, 1] - wall[i0, 1]),
                          stations=[dict(c=[0.0, 0.0], r=float(wall[i0, 0])), dict(c=[0.0, 0.0], r=float(wall[i1, 0]))]),
                metal=[dict(m) for m in metal])
