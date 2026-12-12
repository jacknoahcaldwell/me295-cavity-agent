r"""open3d.py -- tier 4: a revolved base plus free METAL PRIMITIVES (brief D6).

Earlier tiers fix what a feature is (a coaxial post, an axis-parallel pin).  Here a design is a
revolved base and a list of up to 8 solid metal primitives that may sit anywhere in it:

    {"family": "frustum", "params": {"r_bot": 30, "r_top": 24},
     "metal": [{"type": "rod",   "a": [-0.1, 0.4, 20], "b": [0.45, 0.5, 35], "ra": 3.5, "rb": 2.5},
               {"type": "plate", "a": [0.2, 1.1, 200], "b": [0.6, 1.1, 250], "width": 24, "thick": 4,
                "roll_deg": 0},
               {"type": "cut",   "end": "bottom", "t": 0.08, "tilt_deg": 20, "toward_deg": 90},
               {"type": "bump",  "c": [0.5, 1.0, 120], "r": 6}]}

Coordinates are in the BODY FRAME, [t, rho, phi]: t runs 0..1 along the barrel (bottom to top,
where the 45 deg end cones meet the wall), rho is the fraction of the wall radius at that height,
phi is the azimuth in degrees.  t < 0, t > 1 and rho > 1 are inside the metal of the ends and of
the wall: that is how a primitive is rooted.  A design keeps its meaning when the base is re-sized
to hold the brief's fluid volume.

    rod    from its root a to its tip b, radius ra at a and rb at b (mm); the tip is rounded.  The rod
           continues straight for ROOT_MM behind a at radius ra (into the end or the wall it grows
           from, as the pins of the earlier tiers continue into the end metal): put a on or near
           the surface the rod grows from.  A rod rooted at both ends has b in the metal too.
    plate  a rectangular bar from a to b: `width` across, `thick` through (mm).  With roll_deg = 0 the
           width direction is the cavity axis made perpendicular to a->b (a radial direction at a's
           azimuth when the bar is itself parallel to the axis); roll_deg turns it about a->b.
    cut    everything beyond a plane becomes metal, except a channel of the port's radius along the
           axis: the plane crosses the axis at height t and is tilted by tilt_deg toward azimuth
           toward_deg; `end` says which side ("bottom" or "top") is filled.
    bump   a sphere of radius r (mm) centred at c.

Every primitive has TWO implementations that must agree: an OCC solid (the mesh) and a vectorised
inside-test (print check, volume, field sample points).  tests/test_open3d.py compares them.

Volume: as in the earlier tiers the brief fixes the FLUID volume, so the base is re-solved until
the void left after removing the metal holds exactly that volume (measured on the OCC solid).
"""
from __future__ import annotations

import hashlib
import json

import numpy as np

from . import design, geometry, printcheck, probes

MAX_PRIMS = 8
MIN_ROD_R = 1.5            # mm, minimum printable pin radius (as MIN_POST_R in the earlier tiers)
MIN_PLATE = 3.0            # mm, minimum plate thickness and width
MIN_BUMP_R = 3.0
T_RANGE = (-0.5, 1.5)          # the 45 deg end cones reach about 0.3 barrel lengths beyond t = 0 and t = 1
RHO_MAX = 1.4
ROOT_MM = 40.0             # a rod continues this far behind its root
NUDGE_MM = 0.03            # retry size after a mesher failure; print tolerance is about 0.15 mm
VOL_TOL_ML = 0.02
TYPES = ("rod", "plate", "cut", "bump")


class Frame:
    """Body frame of a revolved profile: [t, rho, phi_deg] <-> xyz (mm)."""

    def __init__(self, prof):
        p = np.asarray(prof, float)
        wall = p[p[:, 0] > geometry.R_PORT + 1e-6]
        self.y_bot, self.y_top = float(wall[:, 1].min()), float(wall[:, 1].max())
        self.H = self.y_top - self.y_bot
        self._ys = np.linspace(self.y_bot, self.y_top, 201)
        rs = np.array([probes.outer_radius(p, y) for y in self._ys])
        self._rs = np.where(np.isfinite(rs), rs, np.nanmin(rs))
        self.r_min, self.r_max = float(self._rs.min()), float(self._rs.max())

    def wall_r(self, y):
        return np.interp(y, self._ys, self._rs)                # the end value outside the barrel

    def point(self, c):
        t, rho, phi = (float(x) for x in c)
        y = self.y_bot + t * self.H
        R, a = rho * float(self.wall_r(y)), np.radians(phi)
        return np.array([R * np.cos(a), y, R * np.sin(a)])

    def body(self, xyz):
        x, y, z = (float(v) for v in xyz)
        return [round((y - self.y_bot) / self.H, 3), round(float(np.hypot(x, z) / self.wall_r(y)), 3),
                round(float(np.degrees(np.arctan2(z, x)) % 360.0), 1)]


# --------------------------------------------------------------------------- spec -> mm --
def _num(ft, k):
    v = ft.get(k)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not np.isfinite(v):
        raise ValueError("%s needs a number for %r" % (ft.get("type"), k))
    return float(v)


def _coord(ft, k):
    c = ft.get(k)
    if not (isinstance(c, (list, tuple)) and len(c) == 3 and
            all(isinstance(v, (int, float)) and not isinstance(v, bool) and np.isfinite(v) for v in c)):
        raise ValueError("%s needs %r as [t, rho, phi_deg]" % (ft.get("type"), k))
    if not T_RANGE[0] <= c[0] <= T_RANGE[1] or not 0.0 <= c[1] <= RHO_MAX:
        raise ValueError("%s %r is outside the body frame (t in %g..%g, rho in 0..%g)"
                         % (ft.get("type"), k, T_RANGE[0], T_RANGE[1], RHO_MAX))
    return [float(v) for v in c]


def resolve(ft, frame):
    """One spec primitive -> (geometry in mm, issues).  Raises ValueError if it is malformed."""
    if not isinstance(ft, dict) or ft.get("type") not in TYPES:
        raise ValueError("unknown metal primitive %r (known: %s)" % (ft.get("type") if isinstance(ft, dict) else ft,
                                                                     ", ".join(TYPES)))
    kind, issues = ft["type"], []
    if kind == "rod":
        a, b = frame.point(_coord(ft, "a")), frame.point(_coord(ft, "b"))
        ra, rb = _num(ft, "ra"), _num(ft, "rb")
        L = float(np.linalg.norm(b - a))
        if L < 2.0:
            raise ValueError("rod: a and b are less than 2 mm apart")
        if min(ra, rb) < MIN_ROD_R:
            issues.append("rod radius %.2f mm < %.1f mm minimum printable" % (min(ra, rb), MIN_ROD_R))
        return _rod(a, b, ra, rb), issues
    if kind == "plate":
        a, b = frame.point(_coord(ft, "a")), frame.point(_coord(ft, "b"))
        w, th, roll = _num(ft, "width"), _num(ft, "thick"), float(ft.get("roll_deg", 0.0))
        L = float(np.linalg.norm(b - a))
        if L < MIN_PLATE:
            raise ValueError("plate: a and b are less than %g mm apart" % MIN_PLATE)
        e1 = (b - a) / L
        ref = np.array([0.0, 1.0, 0.0])
        if abs(e1 @ ref) > 0.996:                              # the bar is parallel to the axis
            ph = np.radians(float(ft["a"][2]))
            ref = np.array([np.cos(ph), 0.0, np.sin(ph)])
        e2 = ref - (ref @ e1) * e1
        e2 /= np.linalg.norm(e2)
        e3 = np.cross(e1, e2)
        c, s = np.cos(np.radians(roll)), np.sin(np.radians(roll))
        e2, e3 = c * e2 + s * e3, -s * e2 + c * e3
        if min(w, th) < MIN_PLATE:
            issues.append("plate width/thickness %.2f mm < %.1f mm minimum printable" % (min(w, th), MIN_PLATE))
        return dict(kind="plate", c=0.5 * (a + b), e1=e1, e2=e2, e3=e3, half=np.array([L / 2, w / 2, th / 2])), issues
    if kind == "cut":
        end = ft.get("end")
        if end not in ("bottom", "top"):
            raise ValueError("cut needs end = 'bottom' or 'top'")
        t, tilt, toward = _num(ft, "t"), _num(ft, "tilt_deg"), float(ft.get("toward_deg", 0.0))
        if not 0.0 <= t <= 1.0 or not 0.0 <= tilt <= 75.0:
            raise ValueError("cut needs t in 0..1 and tilt_deg in 0..75")
        p = np.array([0.0, frame.y_bot + t * frame.H, 0.0])
        ti, to = np.radians(tilt), np.radians(toward)
        n = np.array([np.sin(ti) * np.cos(to), (1.0 if end == "top" else -1.0) * np.cos(ti), np.sin(ti) * np.sin(to)])
        return dict(kind="cut", p=p, n=n, r_ch=float(geometry.R_PORT)), issues
    c, r = frame.point(_coord(ft, "c")), _num(ft, "r")
    if r < MIN_BUMP_R:
        issues.append("bump radius %.2f mm < %.1f mm minimum printable" % (r, MIN_BUMP_R))
    return dict(kind="bump", c=c, r=r), issues


def _rod(a, b, ra, rb):
    L = float(np.linalg.norm(b - a))
    d = (b - a) / L
    return dict(kind="rod", a=a, b=b, d=d, L=L, ra=float(ra), rb=float(rb), root=a - ROOT_MM * d)


def _nudged(prims, key, k):
    """The same primitives moved by about NUDGE_MM (deterministic in the design and in k)."""
    rng = np.random.default_rng([int(hashlib.sha256(key.encode()).hexdigest()[:12], 16), int(k)])
    out = []
    for pg in prims:
        q = dict(pg)
        if q["kind"] == "rod":
            q = _rod(q["a"] + rng.normal(0, NUDGE_MM, 3), q["b"] + rng.normal(0, NUDGE_MM, 3),
                     q["ra"] + rng.normal(0, NUDGE_MM), q["rb"] + rng.normal(0, NUDGE_MM))
        elif q["kind"] == "plate":
            q["c"] = q["c"] + rng.normal(0, NUDGE_MM, 3)
            q["half"] = q["half"] + rng.normal(0, NUDGE_MM, 3)
        elif q["kind"] == "cut":
            q["p"] = q["p"] + np.array([0.0, rng.normal(0, NUDGE_MM), 0.0])
        else:
            q["c"] = q["c"] + rng.normal(0, NUDGE_MM, 3)
            q["r"] = q["r"] + rng.normal(0, NUDGE_MM)
        out.append(q)
    return out


# ------------------------------------------------------------------ the two implementations --
def inside(prims, X, margin=0.0):
    """Boolean mask: point (N, 3; mm) lies in a metal primitive grown by `margin` mm."""
    X = np.asarray(X, float)
    m = np.zeros(len(X), bool)
    for pg in prims:
        if pg["kind"] == "rod":
            v = X - pg["a"]
            s = v @ pg["d"]
            perp = np.linalg.norm(v - np.outer(s, pg["d"]), axis=1)
            rad = pg["ra"] + (pg["rb"] - pg["ra"]) * np.clip(s / pg["L"], 0.0, 1.0)     # ra along the root
            m |= (s >= -ROOT_MM - margin) & (s <= pg["L"] + margin) & (perp <= rad + margin)
            m |= np.linalg.norm(X - pg["b"], axis=1) <= pg["rb"] + margin
        elif pg["kind"] == "plate":
            v = X - pg["c"]
            q = np.abs(np.c_[v @ pg["e1"], v @ pg["e2"], v @ pg["e3"]])
            m |= np.all(q <= pg["half"] + margin, axis=1)
        elif pg["kind"] == "cut":
            m |= ((X - pg["p"]) @ pg["n"] >= -margin) & (np.hypot(X[:, 0], X[:, 2]) >= pg["r_ch"] - margin)
        else:
            m |= np.linalg.norm(X - pg["c"], axis=1) <= pg["r"] + margin
    return m


def _rod_occ(pg):
    """A rod as ONE solid of revolution: its (radius, distance along the rod) outline, revolved.

    The first version fused a cylinder (and cone) with a tip sphere.  The sphere touches the cylinder
    tangentially along its rim, and OCC's boolean can loop forever on that (seen 2026-12-02 on a
    three-pin design: the print check of a search run never returned).  A revolved outline needs no
    boolean.  The shape is the same as inside(): root cylinder, taper from a to b, sphere at b; with
    rb > ra the sphere also bulges back over the taper, so the outline follows it from where the two
    meet."""
    from netgen.occ import ArcOfCircle, Axis, Dir, Face, Pnt, Segment, Wire
    s = 1e-3
    a, d, L, ra, rb = pg["a"], pg["d"], pg["L"], pg["ra"], pg["rb"]
    e = np.cross(d, [0.0, 1.0, 0.0])
    if np.linalg.norm(e) < 1e-6:                               # the rod is parallel to the cavity axis
        e = np.array([1.0, 0.0, 0.0])
    e = e / np.linalg.norm(e)

    def P(r, z):
        return Pnt(*((a + z * d + r * e) * s))
    pts = [(0.0, -ROOT_MM), (ra, -ROOT_MM)]
    if rb <= ra + 1e-9:
        if ra - rb > 1e-9:
            pts.append((ra, 0.0))
        pts.append((rb, L))
    else:
        k = (rb - ra) / L
        u0 = 2.0 * rb * k / (1.0 + k * k)                      # how far behind b the taper leaves the sphere
        if u0 < L - 1e-6:
            pts += [(ra, 0.0), (rb - u0 * k, L - u0)]
        else:                                                  # the sphere reaches back to the root cylinder
            pts.append((ra, L - float(np.sqrt(rb * rb - ra * ra))))
    ang0 = float(np.arctan2(pts[-1][1] - L, pts[-1][0]))       # 0 at the tip sphere's equator
    mid = 0.5 * (ang0 + np.pi / 2.0)
    edges = [Segment(P(*p), P(*q)) for p, q in zip(pts[:-1], pts[1:])]
    edges.append(ArcOfCircle(P(*pts[-1]), P(rb * np.cos(mid), L + rb * np.sin(mid)), P(0.0, L + rb)))
    edges.append(Segment(P(0.0, L + rb), P(0.0, -ROOT_MM)))
    return Face(Wire(edges)).Revolve(Axis(Pnt(*(a * s)), Dir(*d)), 360)


def _occ(pg, base_solid, frame):
    from netgen.occ import Axis, Box, Cylinder, Dir, HalfSpace, Pnt, Sphere, Vec
    s = 1e-3
    if pg["kind"] == "rod":
        return _rod_occ(pg)
    if pg["kind"] == "plate":
        h = pg["half"] * s
        box = Box(Pnt(-h[0], -h[1], -h[2]), Pnt(h[0], h[1], h[2]))
        R = np.c_[pg["e1"], pg["e2"], pg["e3"]]               # local axes as columns
        ang = np.arccos(np.clip((np.trace(R) - 1.0) / 2.0, -1.0, 1.0))
        if ang > 1e-9:
            if abs(ang - np.pi) < 1e-6:                        # half turn: axis from R + I
                M = R + np.eye(3)
                ax = M[:, int(np.argmax(np.linalg.norm(M, axis=0)))]
            else:
                ax = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
            ax = ax / np.linalg.norm(ax)
            box = box.Rotate(Axis((0, 0, 0), Dir(*ax)), float(np.degrees(ang)))
        return box.Move(Vec(*(pg["c"] * s)))
    if pg["kind"] == "cut":
        block = base_solid * HalfSpace(Pnt(*(pg["p"] * s)), Vec(*(-pg["n"])))
        y0 = (frame.y_bot - 60.0) * s
        return block - Cylinder(Pnt(0.0, y0, 0.0), Dir(0, 1, 0), pg["r_ch"] * s, (frame.H + 120.0) * s)
    return Sphere(Pnt(*(pg["c"] * s)), pg["r"] * s)


def solid_from(prof, prims):
    """OCC solid of the fluid void (metres)."""
    from .fem import build_revolved_solid
    base = build_revolved_solid(prof)
    frame, solid = Frame(prof), base
    for pg in prims:
        solid = solid - _occ(pg, base, frame)
    return solid


# ----------------------------------------------------------------------------- layout --
class Layout:
    """A resolved design: profile, primitives in mm, build info, print issues, print-check stats."""

    def __init__(self, prof, prims, info, issues, stats):
        self.prof, self.prims, self.info, self.issues, self.stats = prof, prims, info, issues, stats
        self._solid = None

    def solid(self):
        if self._solid is None:
            self._solid = solid_from(self.prof, self.prims)
        return self._solid

    def sample_points(self, pitch=2.0, clearance=0.5):
        pts, dV = geometry.sample_grid(self.prof, pitch=pitch, clearance=clearance)
        return pts[~inside(self.prims, pts, margin=clearance)], dV


def _spec_key(spec):
    return json.dumps(spec, sort_keys=True, separators=(",", ":"))


def layout(spec, volume_mL, rules=None, nudge=0, check=True):
    """spec -> Layout.  Raises ValueError if the spec is malformed or the base cannot be built;
    print problems come back as issues.  nudge > 0 moves every primitive by about NUDGE_MM (the
    retry after a mesher failure).  check=False skips the voxel print check (tests, retries)."""
    rules = rules or {}
    if spec.get("family") not in ("frustum", "wall"):
        raise ValueError("an open design needs a revolved base: family 'frustum' or 'wall'")
    if spec.get("features") or spec.get("features3d"):
        raise ValueError("an open design lists its metal under 'metal' (rod, plate, cut, bump); "
                         "'features' and 'features3d' are not used")
    feats = spec.get("metal", []) or []
    max_prims = int(rules.get("max_prims", MAX_PRIMS))
    if not isinstance(feats, list) or len(feats) > max_prims:
        raise ValueError("metal must be a list of at most %d primitives" % max_prims)
    base = {k: v for k, v in spec.items() if k not in ("metal", "features", "features3d")}
    key = _spec_key(spec)

    def at(v_base):
        prof, info = design.build(base, v_base)
        frame, prims, issues = Frame(prof), [], []
        for ft in feats:
            pg, iss = resolve(ft, frame)
            prims.append(pg); issues += iss
        if nudge:
            prims = _nudged(prims, key, nudge)
        return prof, info, frame, prims, issues

    v_base = float(volume_mL)
    prof, info, frame, prims, issues = at(v_base)
    fluid = float(volume_mL)
    if prims:
        for _ in range(6):                                     # the fluid volume must match the brief
            fluid = solid_from(prof, prims).mass * 1e6
            if abs(fluid - volume_mL) <= VOL_TOL_ML:
                break
            v_base += volume_mL - fluid
            prof, info, frame, prims, issues = at(v_base)
    aspect = float(rules.get("max_aspect", 0.0) or 0.0)
    for i, pg in enumerate(prims):
        if pg["kind"] == "rod" and aspect:
            ss = np.linspace(-ROOT_MM, pg["L"], 121)
            pts = pg["a"] + np.outer(ss, pg["d"])
            free = float(np.mean(_in_base(prof, pts))) * (ROOT_MM + pg["L"])   # the length that is in the fluid
            if free / (pg["ra"] + pg["rb"]) > aspect + 1e-9:
                issues.append("metal[%d] rod too slender: free length / diameter = %.1f > %g"
                              % (i, free / (pg["ra"] + pg["rb"]), aspect))
    issues = geometry.printability(prof) + issues
    stats = {}
    if check and prims:
        more, stats = printcheck.check(prof, lambda X, margin=0.0: inside(prims, X, margin), frame, rules)
        issues = issues + more
    info = dict(info, volume_mL=round(float(volume_mL), 4), fluid_mL=round(fluid, 4),
                metal_mL=round(v_base - float(volume_mL), 4), n_prims=len(prims), nudge=int(nudge),
                kinds=[pg["kind"] for pg in prims])
    return Layout(prof, prims, info, issues, stats)


def _in_base(prof, pts):
    from matplotlib.path import Path as MplPath
    v = np.asarray(prof, float)
    return MplPath(np.vstack([v, v[:1]])).contains_points(np.c_[np.hypot(pts[:, 0], pts[:, 2]), pts[:, 1]])


def audit(spec, volume_mL, rules=None):
    """Same shape as solid3d.audit: (profile, primitives, info, issues)."""
    lay = layout(spec, volume_mL, rules)
    return lay.prof, lay.prims, lay.info, lay.issues
