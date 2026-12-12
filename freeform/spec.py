r"""spec.py -- the free design language, and its expansion to what freeform.design builds.

A design is {"body": BODY, "metal": [PRIMITIVE, ...]}.

BODY, either of
  grid    {"kind": "tube", "height_mm": H, "stations": [{"c": [x, z], "r": [r0, r1, ...]}, ...]}
          the raw form of freeform/tube.py: every station's centre and its radii at equally spaced
          angles, bottom to top;
  terms   {"kind": "tube", "height_mm": H, "radius": R, "centre": [[x, z], ...], "terms": [...],
           "n_stations": 12, "n_theta": 16}
          R is one radius or a list of radii at equally spaced heights (bottom to top); "centre" is
          a list of centreline points at equally spaced heights (default: straight on the axis);
          every term multiplies the wall radius by (1 + something):
            {"type": "lobes", "m": 3, "amp": 0.12, "phase_deg": 0, "twist_deg": 120}
                  amp * cos(m * (theta - phase - twist * t)):  m lobes round the section, turning
                  by twist_deg from bottom to top;  optional "from" / "to" (t) fade it in and out
            {"type": "ribs", "n": 4, "amp": 0.05, "phase_deg": 0}
                  amp * sin(2 pi n t + phase):  n rings along the height
            {"type": "dimple", "t": 0.4, "phi_deg": 90, "depth": 0.2, "size_t": 0.15, "size_deg": 40}
                  -depth * a smooth patch at (t, phi) of that size:  a dent (depth > 0) or a boss (< 0)
          and the result is sampled on n_stations x n_theta.

PRIMITIVE: a D6 primitive (rod, plate, bump, cut) in the body frame, optionally with
  "repeat": {"n": 5, "dt": 0.1, "dphi": 40, "drho": 0.0}
          n copies, each moved on from the last by (dt, drho, dphi) in the body frame: a ladder, a
          comb, a spiral staircase, a ring of bumps.  Not for cuts.

`expand(spec)` returns the grid form with every repeat written out; that is what is built, checked,
solved and cached.  Searches keep the form the design was written in and move ITS numbers.
"""
from __future__ import annotations

import json

import numpy as np

MAX_ENTRIES = 16          # primitives as written
MAX_SOLIDS = 24           # after the repeats are written out
N_STATIONS, N_THETA = 12, 16
POS_KEYS = {"rod": ("a", "b"), "plate": ("a", "b"), "bump": ("c",)}


def _knots(v, t, name):
    """A number or a list of knots at equally spaced heights -> its value at heights t."""
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return np.full(len(t), float(v))
    a = np.asarray(v, float)
    if a.ndim != 1 or len(a) < 2:
        raise ValueError("%s is a number or a list of at least 2 numbers" % name)
    return np.interp(t, np.linspace(0.0, 1.0, len(a)), a)


def expand_body(body):
    """BODY -> the grid form (a copy if it already is one)."""
    if not isinstance(body, dict) or body.get("kind") != "tube":
        raise ValueError("the body is {\"kind\": \"tube\", ...}")
    if "stations" in body:
        if "terms" in body or "radius" in body:
            raise ValueError("a body gives either 'stations' (the grid) or 'radius' / 'terms', not both")
        return json.loads(json.dumps(body))
    if "radius" not in body:
        raise ValueError("a body needs 'stations' or 'radius'")
    ns, nt = int(body.get("n_stations", N_STATIONS)), int(body.get("n_theta", N_THETA))
    if not 2 <= ns <= 24 or not 8 <= nt <= 32:
        raise ValueError("n_stations is 2..24 and n_theta 8..32")
    t = np.linspace(0.0, 1.0, ns)
    th = np.linspace(0.0, 2 * np.pi, nt, endpoint=False)
    R = _knots(body["radius"], t, "radius")
    cen = body.get("centre")
    if cen is None:
        C = np.zeros((ns, 2))
    else:
        c = np.asarray(cen, float)
        if c.ndim != 2 or c.shape[1] != 2 or len(c) < 2:
            raise ValueError("centre is a list of at least 2 points [x, z]")
        k = np.linspace(0.0, 1.0, len(c))
        C = np.c_[np.interp(t, k, c[:, 0]), np.interp(t, k, c[:, 1])]
    F = np.ones((ns, nt))
    T, TH = t[:, None], th[None, :]
    for term in body.get("terms", []) or []:
        kind = term.get("type") if isinstance(term, dict) else None
        if kind == "lobes":
            m = int(term["m"])
            if not 1 <= m <= 8:
                raise ValueError("lobes: m is 1..8")
            lo, hi = float(term.get("from", 0.0)), float(term.get("to", 1.0))
            fade = np.clip((T - lo) / 0.1 + 1.0, 0.0, 1.0) * np.clip((hi - T) / 0.1 + 1.0, 0.0, 1.0) if (lo > 0 or hi < 1) else 1.0
            F = F + fade * float(term["amp"]) * np.cos(m * (TH - np.radians(float(term.get("phase_deg", 0.0)))
                                                         - np.radians(float(term.get("twist_deg", 0.0))) * T))
        elif kind == "ribs":
            n = int(term["n"])
            if not 1 <= n <= 8:
                raise ValueError("ribs: n is 1..8")
            F = F + float(term["amp"]) * np.sin(2 * np.pi * n * T + np.radians(float(term.get("phase_deg", 0.0)))) * np.ones_like(TH)
        elif kind == "dimple":
            dth = np.angle(np.exp(1j * (TH - np.radians(float(term["phi_deg"])))))
            st, sp = float(term.get("size_t", 0.15)), np.radians(float(term.get("size_deg", 40.0)))
            F = F - float(term["depth"]) * np.exp(-((T - float(term["t"])) / st) ** 2 - (dth / sp) ** 2)
        else:
            raise ValueError("unknown wall term %r (known: lobes, ribs, dimple)" % (kind,))
    r = R[:, None] * F
    return dict(kind="tube", height_mm=float(body["height_mm"]),
                stations=[dict(c=[round(float(C[i, 0]), 4), round(float(C[i, 1]), 4)], r=[round(float(v), 4) for v in r[i]])
                          for i in range(ns)])


def expand_metal(metal):
    """The primitive list with every repeat written out."""
    if not isinstance(metal, list) or len(metal) > MAX_ENTRIES:
        raise ValueError("metal is a list of at most %d primitives" % MAX_ENTRIES)
    out = []
    for i, ft in enumerate(metal):
        if not isinstance(ft, dict):
            raise ValueError("metal[%d] is not a primitive" % i)
        rep = ft.get("repeat")
        base = {k: v for k, v in ft.items() if k != "repeat"}
        if rep is None:
            out.append(base)
            continue
        if ft.get("type") not in POS_KEYS:
            raise ValueError("metal[%d]: only rods, plates and bumps can be repeated" % i)
        n = rep.get("n")
        if not isinstance(n, int) or not 2 <= n <= 12:
            raise ValueError("metal[%d]: repeat n is 2..12" % i)
        d = [float(rep.get("dt", 0.0)), float(rep.get("drho", 0.0)), float(rep.get("dphi", 0.0))]
        for k in range(n):
            cp = json.loads(json.dumps(base))
            for key in POS_KEYS[ft["type"]]:
                p = cp[key]
                cp[key] = [round(p[0] + k * d[0], 4), round(p[1] + k * d[1], 4), round((p[2] + k * d[2]) % 360.0, 4)]
            out.append(cp)
    if len(out) > MAX_SOLIDS:
        raise ValueError("the repeats make %d primitives; the limit is %d" % (len(out), MAX_SOLIDS))
    return out


def expand(spec):
    """A design as written -> {"body": grid, "metal": [primitives]}: what is built and cached."""
    if not isinstance(spec, dict) or "body" not in spec:
        raise ValueError("a design is {\"body\": {...}, \"metal\": [...]}")
    extra = set(spec) - {"body", "metal"}
    if extra:
        raise ValueError("unknown keys in the design: %s" % ", ".join(sorted(extra)))
    return dict(body=expand_body(spec["body"]), metal=expand_metal(spec.get("metal", []) or []))


def structure(spec):
    """One line that names the structure of a design as written (not its numbers)."""
    b = spec.get("body", {})
    if "stations" in b:
        st = b["stations"]
        n = 1 if not st or np.isscalar(st[0].get("r", 0)) else len(st[0]["r"])
        body = "grid %dx%d" % (len(st), n)
    else:
        parts = []
        for term in b.get("terms", []) or []:
            k = term.get("type")
            parts.append({"lobes": "lobes m%s" % term.get("m"), "ribs": "ribs n%s" % term.get("n"), "dimple": "dimple"}.get(k, str(k)))
        if isinstance(b.get("radius"), list):
            parts.insert(0, "radius x%d" % len(b["radius"]))
        if b.get("centre"):
            parts.insert(0, "bent x%d" % len(b["centre"]))
        body = "tube" + (" (" + ", ".join(parts) + ")" if parts else " (round, straight)")
    kinds = []
    for ft in spec.get("metal", []) or []:
        rep = (ft.get("repeat") or {}).get("n")
        kinds.append("%s%s" % (ft.get("type"), " x%d" % rep if rep else ""))
    names = []
    for k in dict.fromkeys(kinds):
        c = kinds.count(k)
        names.append("%d %s" % (c, k) if c > 1 or " x" not in k else k)
    return body + (" + " + ", ".join(names) if names else "")
