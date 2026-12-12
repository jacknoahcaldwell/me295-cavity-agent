r"""search.py -- solver calls, budget and the hill climb for free designs.

The counterparts of baselines/openarms.py for the free brief, with the same rules:
  * every evaluation runs in a child process (a mesher crash or a hang kills only the child);
  * a design that fails before its field solve starts is not charged, for the first
    `free_fails` such designs of a run; any failure during the solve costs its call;
  * the hill climb is the same (1+1) climb on the numbers of ONE structure: a Gaussian step in the
    unit cube, kept only if the objective rises, step size adapted; the structure never changes.

`Family` turns a design AS WRITTEN (freeform/spec.py: grid or terms, repeats not written out) into a
point of the unit cube, so a design written with three wall terms is climbed on those few numbers,
and one written as a grid on its radii.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from . import spec as spec_mod

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SIGMA0, SIG_MAX, SIG_MIN = 0.05, 0.25, 0.005
EVAL_TIMEOUT_S = 40 * 60
CRASH_RETRIES = 2
T_RANGE, RHO_MAX = (-0.5, 1.5), 1.4                 # as cavity.open3d
R_WALL, C_WALL, H_BODY = (10.0, 45.0), (-30.0, 30.0), (30.0, 160.0)
COORD = (("t", T_RANGE, False), ("rho", (0.0, RHO_MAX), False), ("phi", (0.0, 360.0), True))
PRIM = {      # per primitive: (key, range, wraps); "@" marks a body-frame position
    "rod": [("a", "@", None), ("b", "@", None), ("ra", (1.5, 8.0), False), ("rb", (1.5, 8.0), False)],
    "plate": [("a", "@", None), ("b", "@", None), ("width", (3.0, 40.0), False), ("thick", (3.0, 10.0), False),
              ("roll_deg", (0.0, 180.0), True)],
    "cut": [("t", (0.0, 1.0), False), ("tilt_deg", (0.0, 75.0), False), ("toward_deg", (0.0, 360.0), True)],
    "bump": [("c", "@", None), ("r", (3.0, 12.0), False)],
}
TERM = {
    "lobes": [("amp", (0.0, 0.35), False), ("phase_deg", (0.0, 360.0), True), ("twist_deg", (-540.0, 540.0), False),
              ("from", (0.0, 1.0), False), ("to", (0.0, 1.0), False)],
    "ribs": [("amp", (0.0, 0.2), False), ("phase_deg", (0.0, 360.0), True)],
    "dimple": [("t", (0.0, 1.0), False), ("phi_deg", (0.0, 360.0), True), ("depth", (-0.35, 0.35), False),
               ("size_t", (0.05, 0.5), False), ("size_deg", (10.0, 120.0), False)],
}
REPEAT = [("dt", (-0.3, 0.3), False), ("drho", (-0.3, 0.3), False), ("dphi", (-180.0, 180.0), False)]


class Family:
    """A design as written, as a point of the unit cube.  The structure stays fixed; every number
    is one coordinate with a range.  spec(x0) is the design it was made from, with its numbers
    rounded to 4 decimals (the canonical form: the same design always gets the same cache entry).
    Raises ValueError for a number outside its range."""

    def __init__(self, spec, free=None):
        self.tpl = json.loads(json.dumps(spec))
        self.tpl.setdefault("metal", [])
        self.slots = []                                           # (path, name, range, wraps)
        b = self.tpl.get("body")
        if not isinstance(b, dict):
            raise ValueError("a design is {\"body\": {...}, \"metal\": [...]}")
        self._add(("body", "height_mm"), "body.height_mm", H_BODY, False)
        if "stations" in b:
            for i, st in enumerate(b["stations"]):
                st.setdefault("c", [0.0, 0.0])
                for j, ax in enumerate("xz"):
                    self._add(("body", "stations", i, "c", j), "body.stations[%d].c.%s" % (i, ax), C_WALL, False)
                if isinstance(st["r"], list):
                    for j in range(len(st["r"])):
                        self._add(("body", "stations", i, "r", j), "body.stations[%d].r[%d]" % (i, j), R_WALL, False)
                else:
                    self._add(("body", "stations", i, "r"), "body.stations[%d].r" % i, R_WALL, False)
        else:
            if isinstance(b.get("radius"), list):
                for j in range(len(b["radius"])):
                    self._add(("body", "radius", j), "body.radius[%d]" % j, R_WALL, False)
            else:
                self._add(("body", "radius"), "body.radius", R_WALL, False)
            for i in range(len(b.get("centre") or [])):
                for j, ax in enumerate("xz"):
                    self._add(("body", "centre", i, j), "body.centre[%d].%s" % (i, ax), C_WALL, False)
            for k, term in enumerate(b.get("terms") or []):
                for key, lim, wrap in TERM.get(term.get("type"), []):
                    if key in term:
                        self._add(("body", "terms", k, key), "body.terms[%d].%s" % (k, key), lim, wrap)
        for i, ft in enumerate(self.tpl["metal"]):
            kind = ft.get("type")
            if kind not in PRIM:
                raise ValueError("unknown metal primitive %r (known: %s)" % (kind, ", ".join(PRIM)))
            if kind == "plate":
                ft.setdefault("roll_deg", 0.0)
            if kind == "cut":
                ft.setdefault("toward_deg", 0.0)
            for key, lim, wrap in PRIM[kind]:
                if lim == "@":
                    for j, (cn, cl, cw) in enumerate(COORD):
                        self._add(("metal", i, key, j), "metal[%d].%s.%s" % (i, key, cn), cl, cw)
                else:
                    self._add(("metal", i, key), "metal[%d].%s" % (i, key), lim, wrap)
            if ft.get("repeat"):
                for key, lim, wrap in REPEAT:
                    if key in ft["repeat"]:
                        self._add(("metal", i, "repeat", key), "metal[%d].repeat.%s" % (i, key), lim, wrap)
        self.n = len(self.slots)
        self.names = [s[1] for s in self.slots]
        self.wrap = np.array([s[3] for s in self.slots], bool)
        self.x0 = np.array([self._unit(self._get(s[0]), s[2], s[3], s[1]) for s in self.slots])
        self.free = np.ones(self.n, bool)
        if free:
            sel = [f.strip() for f in free if f.strip()]
            self.free = np.array([any(nm == f or nm.startswith(f + ".") or nm.startswith(f + "[") for f in sel) for nm in self.names])
            unknown = [f for f in sel if not any(nm == f or nm.startswith(f + ".") or nm.startswith(f + "[") for nm in self.names)]
            if unknown or not self.free.any():
                raise ValueError("--free: nothing matches %s; names look like %s" % (unknown or sel, ", ".join(self.names[:6]) + ", ..."))
        self.structure = spec_mod.structure(self.tpl)

    def _add(self, path, name, lim, wrap):
        self.slots.append((path, name, lim, wrap))

    def _get(self, path):
        obj = self.tpl
        for k in path:
            obj = obj[k]
        if isinstance(obj, bool) or not isinstance(obj, (int, float)) or not np.isfinite(obj):
            raise ValueError("%s needs a number" % ".".join(str(p) for p in path))
        return float(obj)

    @staticmethod
    def _unit(v, lim, wrap, name):
        if wrap:
            return float(((v - lim[0]) / (lim[1] - lim[0])) % 1.0)
        if not lim[0] - 1e-9 <= v <= lim[1] + 1e-9:
            raise ValueError("%s = %g is outside its range %g..%g" % (name, v, lim[0], lim[1]))
        return float(np.clip((v - lim[0]) / (lim[1] - lim[0]), 0.0, 1.0))

    def spec(self, x):
        s = json.loads(json.dumps(self.tpl))
        for u, (path, _, lim, _) in zip(np.asarray(x, float), self.slots):
            obj = s
            for k in path[:-1]:
                obj = obj[k]
            obj[path[-1]] = round(lim[0] + float(u) * (lim[1] - lim[0]), 4)
        return s


def canonical(spec):
    """The design as written with its numbers range-checked and rounded: what gets evaluated."""
    fam = Family(spec)
    return fam.spec(fam.x0)


# ---------------------------------------------------------------------- one evaluation --
def _child(arg):
    a = json.loads(arg)
    from freeform import evaluate as fe
    r = fe.evaluate(spec_mod.expand(a["spec"]), log_path=Path(a["log"]) if a.get("log") else None, run_tag=a.get("tag"),
                    cache_dir=Path(a["cache"]) if a.get("cache") else fe.CACHE_DIR)
    print("@@RESULT@@" + json.dumps(r, default=str), flush=True)


def before_solve(res):
    """True if a failed result never reached the eigen solve (not charged, within the allowance)."""
    return (not res.get("ok")) and (res.get("failed_stage") in ("mesh", "cap") or not res.get("solver_called"))


def run_eval(spec, log=None, run_id=None, timeout_s=EVAL_TIMEOUT_S, cache=None):
    """freeform.evaluate.evaluate of a design as written, in a child process.  A child that the
    mesher takes down before the mesh exists is started again from the next sampling of the body
    (CRASH_RETRIES times).  The result gains `before_solve`."""
    try:
        spec_mod.expand(spec)
    except (ValueError, KeyError, TypeError) as e:
        return dict(ok=False, reason="build: %s" % e, solver_called=False, before_solve=True, spec=spec)
    arg = json.dumps(dict(spec=spec, log=str(log) if log else None, tag=run_id, cache=str(cache) if cache else None))
    reason = "no result"
    for k in range(1 + CRASH_RETRIES):
        env = dict(os.environ, FREEFORM_ATTEMPT0=str(k), PYTHONIOENCODING="utf-8")
        p = subprocess.Popen([sys.executable, "-c", "import sys; from freeform.search import _child; _child(sys.argv[1])", arg],
                             cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env=env)
        try:
            out, _ = p.communicate(timeout=timeout_s)
            reason = "solver process crashed (exit %d)" % p.returncode
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
            out = p.communicate()[0] or ""
            reason = "solver timed out after %d min (killed)" % (timeout_s // 60)
        for line in reversed(out.splitlines()):
            if line.startswith("@@RESULT@@"):
                res = json.loads(line[len("@@RESULT@@"):])
                res["before_solve"] = before_solve(res)
                return res
        if "@@MESHED@@" in out or "timed out" in reason:
            break                                                 # it died in the solve (charged), or hung: not again
    reached = "@@MESHED@@" in out
    return dict(ok=False, reason=reason, solver_called=True, failed_stage="solve" if reached else "mesh",
                before_solve=not reached, spec=spec)


def printable(spec):
    """(ok, issues, layout info) of a design as written: the free print check, no solver."""
    from . import design, evaluate as fe, printcheck
    try:
        lay = design.layout(spec_mod.expand(spec), fe.BRIEF["volume_mL"], rules=fe.BRIEF["print_rules"])
    except (ValueError, KeyError, TypeError) as e:
        return False, ["build: %s" % e], {}, {}
    more, stats = printcheck.check(lay, fe.BRIEF["print_rules"])
    return not (lay.issues + more), lay.issues + more, stats, lay.info


class Search:
    """One run: the budget, the evaluation log, the history and the best design so far."""

    def __init__(self, run_id, out_dir, budget, seed=0, free_fails=None, arm="free", cache=None):
        from . import evaluate as fe
        self.run_id, self.budget, self.seed, self.arm, self.cache = run_id, int(budget), int(seed), arm, cache
        self.free_max = int(fe.BRIEF["free_fails"] if free_fails is None else free_fails)
        self.out = Path(out_dir); self.out.mkdir(parents=True, exist_ok=True)
        self.log = self.out / "evals.jsonl"
        self.rng = np.random.default_rng([self.seed, 77])
        self.history, self.seen, self.best, self.t0 = [], set(), None, time.time()
        self.charged, self.free_fails, self._printable = 0, 0, {}

    @property
    def left(self):
        return self.budget - self.charged

    def printable(self, spec):
        k = json.dumps(spec, sort_keys=True)
        if k not in self._printable:
            self._printable[k] = printable(spec)[0]
        return self._printable[k]

    def fresh(self, fam, x):
        s = fam.spec(x)
        return json.dumps(s, sort_keys=True) not in self.seen and self.printable(s)

    def evaluate(self, fam, x, **meta):
        """One solver call.  Returns (objective, result, charged)."""
        if self.left <= 0:
            raise RuntimeError("budget spent")
        spec = fam.spec(x)
        self.seen.add(json.dumps(spec, sort_keys=True))
        res = run_eval(spec, self.log, self.run_id, cache=self.cache)
        ok = bool(res.get("ok"))
        sc = res.get("score") or {}
        y = float(sc.get("objective") or 0.0) if ok else 0.0
        free = (not ok) and bool(res.get("before_solve")) and self.free_fails < self.free_max
        if free:
            self.free_fails += 1
        else:
            self.charged += 1
        if self.best is None or y > self.best["y"]:
            self.best = dict(fam=fam, x=np.array(x, float), y=y, res=res)
        self.history.append(dict(i=len(self.history) + 1, call=None if free else self.charged, charged=not free, spec=spec, ok=ok,
                                 reason=res.get("reason"), dof=y if ok else None, nominal=sc.get("objective_nominal"),
                                 n_trackable=sc.get("n_trackable_windows"), eval_id=res.get("eval_id"), seconds=res.get("seconds"),
                                 cached=res.get("cached"), n_dofs=(res.get("solver") or {}).get("n_dofs"),
                                 failed_stage=res.get("failed_stage"), structure=fam.structure, mode=self.arm, **meta))
        print("[%s] %2d/%d %-7s obj=%.3f best=%.3f  %s%s" % (
            self.run_id, self.charged, self.budget, meta.get("phase", ""), y, self.best["y"], fam.structure[:60],
            "" if ok else "  %s: %s" % ("FAILED, not charged (%d of %d)" % (self.free_fails, self.free_max) if free else "FAILED",
                                        str(res.get("reason"))[:70])), flush=True)
        return y, res, not free

    def summary(self, params=None):
        H = self.history
        ys = [h["dof"] or 0.0 for h in H]
        ib = int(np.argmax(ys)) if ys else 0
        paid = [h["dof"] or 0.0 for h in H if h["charged"]]
        return dict(run_id=self.run_id, arm=self.arm, brief="F1", budget=self.budget, seed=self.seed, params=params or {},
                    best=H[ib] if H else None, best_dof=ys[ib] if ys else 0.0, best_nominal=H[ib].get("nominal") if H else None,
                    best_so_far=[float(np.max(paid[:i + 1])) for i in range(len(paid))],
                    n_failed=sum(1 for h in H if h["charged"] and not h["ok"]), n_free_fails=self.free_fails, history=H,
                    wall_s=round(time.time() - self.t0, 1))


def step(rng, x, sig, wrap, free):
    """Gaussian step in the unit cube on the free numbers; angles wrap, the rest is clipped."""
    c = np.asarray(x, float).copy()
    c[free] = c[free] + sig * rng.standard_normal(int(free.sum()))
    c[wrap] = np.mod(c[wrap], 1.0)
    return np.clip(c, 0.0, 1.0)


def climb(S, fam, x, y, steps, sig=SIGMA0, phase="climb", tries=40):
    """(1+1) hill climb on the free numbers of one structure, at most `steps` charged calls.
    Returns (x, y, sigma, charged calls made)."""
    x, done = np.array(x, float), 0
    while done < steps and S.left > 0:
        cand = None
        for _ in range(tries):
            c = step(S.rng, x, sig, fam.wrap, fam.free)
            if S.fresh(fam, c):
                cand = c
                break
        if cand is None:
            sig *= 0.5
            if sig < 1e-3:
                break
            continue
        yc, _, paid = S.evaluate(fam, cand, phase=phase, sigma=round(sig, 5))
        done += int(paid)
        S.history[-1]["accepted"] = bool(yc > y)
        if yc > y:
            x, y, sig = cand, yc, min(sig * 1.5, SIG_MAX)
        else:
            sig = max(sig * 0.8, SIG_MIN)
    return x, y, sig, done
