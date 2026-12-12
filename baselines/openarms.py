r"""openarms.py -- brief D6: the no-agent arms in the OPEN primitive vocabulary.

A D6 design is a revolved base plus up to 8 free metal primitives (rod, plate, cut, bump:
cavity/open3d.py).  Every arm here spends the same number of charged solver calls (default 48)
starting from nothing, with no model in the loop, and is scored by the brief's objective (the
score under frequency jitter, cavity/briefs.py).

  fixed3      the three-pin family of the earlier briefs written as rods: two standing pins and one
              hanging pin, parallel to the axis.  `explore` random printable designs, then a (1+1)
              hill climb from the best one.  The bar a search has to clear without any new idea.
  randgram    the same recipe in the open space: every explored design draws its STRUCTURE at
              random (1-8 primitives; rods at any tilt from an end or the wall, wall fins and bars,
              wall bumps, tilted end cuts; each primitive is redrawn until the design so far
              passes the print check), then the hill climb moves every number of the best one.
              fixed3 vs randgram = whether the open space is simply easy.
  predgreedy  a short script with the SAME free predictor an agent is given (cavity/predict.py):
              explore three-pin designs, then repeatedly add the wall bump or wall fin whose
              predicted gain is largest, solve it, keep it if the solved score improved; then hill
              climb.  The predictor is not reliable for rods or cuts (results/D6_predict_check.md),
              so this arm does not place them by prediction.

Charging (brief D6, the same for every arm and for the agent): a design that fails BEFORE the eigen
solve starts (mesher failure after the nudge retries, mesh over the cap, mesher crash or hang) is
not charged, for the first `free_fails` (20) such designs of a run; after that it costs a call.  A
failure in the eigen solve is always charged.  An unprintable design never reaches the solver.

The hill climb is the one of baselines/varpins.py (first step 0.05 of each range, x1.5 after a
success, x0.8 after a failure; angles wrap).

    python -m baselines.openarms --arm randgram --seed 0

Writes runs/D6_<arm>_s<seed>/ : evals.jsonl and summary.json.  A killed run can simply be started
again: solved designs come back from the cache, in order.
"""
from __future__ import annotations

import argparse
import json
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np

from cavity import open3d
from cavity.briefs import BRIEFS, brief_volume, print_rules
from cavity.forecast import objective

REPO = Path(__file__).resolve().parents[1]
BRIEF = "D6"
BUDGET = 48
ARMS = ("fixed3", "randgram", "predgreedy")
ENDS3 = ("bottom", "bottom", "top")
SIGMA0, SIG_MAX, SIG_MIN = 0.05, 0.25, 0.005
EVAL_TIMEOUT_S = 40 * 60
R_BODY = (18.0, 40.0)                                # body radii, as in the earlier briefs


# ------------------------------------------------------------------- a design as numbers --
def _coord(key):
    return [((key, 0), open3d.T_RANGE, False), ((key, 1), (0.0, open3d.RHO_MAX), False), ((key, 2), (0.0, 360.0), True)]


SLOTS = {     # per primitive type: (where in the primitive, range, wraps around)
    "rod": _coord("a") + _coord("b") + [(("ra",), (1.5, 8.0), False), (("rb",), (1.5, 8.0), False)],
    "plate": _coord("a") + _coord("b") + [(("width",), (3.0, 40.0), False), (("thick",), (3.0, 10.0), False),
                                          (("roll_deg",), (0.0, 180.0), True)],
    "cut": [(("t",), (0.0, 1.0), False), (("tilt_deg",), (0.0, 75.0), False), (("toward_deg",), (0.0, 360.0), True)],
    "bump": _coord("c") + [(("r",), (3.0, 12.0), False)],
}


class Free:
    """Any open design as a point of the unit cube.  The STRUCTURE (which primitives, which end a
    cut fills, the base family) is taken from a spec and stays fixed; every number of the base and
    of the primitives is one coordinate.  spec(x0) is the spec it was made from."""

    def __init__(self, spec):
        self.tpl = json.loads(json.dumps(spec))
        self.tpl.setdefault("metal", [])
        self.slots = []
        p = self.tpl["params"]
        for k in sorted(p):
            if isinstance(p[k], list):
                self.slots += [(("params", k, j), R_BODY, False) for j in range(len(p[k]))]
            else:
                self.slots.append((("params", k), R_BODY, False))
        for i, ft in enumerate(self.tpl["metal"]):
            if ft["type"] == "plate":
                ft.setdefault("roll_deg", 0.0)
            if ft["type"] == "cut":
                ft.setdefault("toward_deg", 0.0)
            self.slots += [(("metal", i) + where, lim, wrap) for where, lim, wrap in SLOTS[ft["type"]]]
        self.n = len(self.slots)
        self.wrap = np.array([s[2] for s in self.slots], bool)
        self.kinds = [ft["type"] for ft in self.tpl["metal"]]
        self.x0 = np.array([self._unit(self._get(self.tpl, w), lim, wr) for w, lim, wr in self.slots])

    @staticmethod
    def _get(obj, where):
        for k in where:
            obj = obj[k]
        return float(obj)

    @staticmethod
    def _unit(v, lim, wrap):
        u = (v - lim[0]) / (lim[1] - lim[0])
        return float(u % 1.0) if wrap else float(np.clip(u, 0.0, 1.0))

    def spec(self, x):
        s = json.loads(json.dumps(self.tpl))
        for u, (where, lim, _) in zip(np.asarray(x, float), self.slots):
            obj = s
            for k in where[:-1]:
                obj = obj[k]
            obj[where[-1]] = round(lim[0] + float(u) * (lim[1] - lim[0]), 4)
        return s


PIN = (("rho", (0.1, 0.95)), ("phi", (0.0, 360.0)), ("r", (1.5, 6.0)), ("len", (0.08, 0.9)))
NB, NP = 2, len(PIN)


class Pins:
    """The fixed family of the earlier briefs, as rods: a frustum with axis-parallel pins, each
    standing on the bottom or hanging from the top.  Numbers: r_bot, r_top, then per pin its radial
    position (fraction of the wall radius where it is rooted), azimuth, radius (mm) and length
    (fraction of the barrel)."""

    def __init__(self, ends=ENDS3):
        self.ends = tuple(ends)
        self.n = NB + NP * len(self.ends)
        self.wrap = np.zeros(self.n, bool)
        self.wrap[NB + 1::NP] = True
        self.kinds = ["rod"] * len(self.ends)

    def spec(self, x):
        x = np.asarray(x, float)

        def val(u, lim):
            return lim[0] + float(u) * (lim[1] - lim[0])
        rb, rt = val(x[0], R_BODY), val(x[1], R_BODY)
        metal = []
        for i, end in enumerate(self.ends):
            rho, phi, r, ln = (val(x[NB + NP * i + j], lim) for j, (_, lim) in enumerate(PIN))
            ta, tb = (0.0, ln) if end == "bottom" else (1.0, 1.0 - ln)
            # the frustum's wall radius is linear in t, so this keeps the pin parallel to the axis
            rho_b = rho * (rb + ta * (rt - rb)) / (rb + tb * (rt - rb))
            metal.append({"type": "rod", "a": [ta, round(rho, 4), round(phi, 4)],
                          "b": [round(tb, 4), round(rho_b, 4), round(phi, 4)], "ra": round(r, 4), "rb": round(r, 4)})
        return {"family": "frustum", "params": {"r_bot": round(rb, 4), "r_top": round(rt, 4)}, "metal": metal}


# ----------------------------------------------------------------- one evaluation (child) --
_CHILD = ("import json,sys; from pathlib import Path; from cavity.evaluate import evaluate; "
          "a=json.loads(sys.argv[1]); r=evaluate(a['spec'], a['brief'], log_path=Path(a['log']), run_tag=a['tag']); "
          "print('@@RESULT@@'+json.dumps(r, default=str))")


def before_solve(res):
    """True if a failed result never reached the eigen solve (see the charging rule above)."""
    return (not res.get("ok")) and (res.get("failed_stage") in ("mesh", "cap") or not res.get("solver_called"))


def run_eval(spec, brief, log, run_id, timeout_s=EVAL_TIMEOUT_S):
    """cavity.evaluate.evaluate in a child process (a native mesher crash or a hung mesher kills only
    the child).  The result gains `before_solve`: for a crash or a timeout, whether the child had
    printed evaluate's "@@MESHED@@" line, i.e. whether the mesh existed when it died."""
    arg = json.dumps(dict(spec=spec, brief=brief, log=str(log), tag=run_id))
    p = subprocess.Popen([sys.executable, "-c", _CHILD, arg], cwd=REPO, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True)
    try:
        out, _ = p.communicate(timeout=timeout_s)
        reason = "solver process crashed (exit %d)" % p.returncode
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)   # venv shim + interpreter
        out = p.communicate()[0] or ""
        reason = "solver timed out after %d min (killed)" % (timeout_s // 60)
    for line in reversed(out.splitlines()):
        if line.startswith("@@RESULT@@"):
            res = json.loads(line[len("@@RESULT@@"):])
            res["before_solve"] = before_solve(res)
            return res
    reached = "@@MESHED@@" in out
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(dict(ok=False, reason=reason, spec=spec, brief=brief, run_tag=run_id,
                                 before_solve=not reached)) + "\n")
    print("   " + reason, flush=True)
    return dict(ok=False, reason=reason, before_solve=not reached, solver_called=True)


def printable_now(spec, brief=BRIEF):
    """The full print check (base audit + voxel check), no solver: about 1 s."""
    try:
        return not open3d.layout(spec, brief_volume(spec, brief), print_rules(brief)).issues
    except (ValueError, KeyError, TypeError):
        return False


_CHECK_CHILD = ("import sys, json\n"
                "from baselines.openarms import printable_now\n"
                "for line in sys.stdin:\n"
                "    a = json.loads(line)\n"
                "    try:\n"
                "        r = printable_now(a['spec'], a['brief'])\n"
                "    except Exception:\n"
                "        r = False\n"
                "    print('@@CHECK@@%d' % int(r), flush=True)\n")


class _Checker:
    """printable_now in a helper process with a time limit.  The geometry kernel is native code and has
    been seen to loop forever on a degenerate body (2026-12-02); a hang must cost one design, not the
    run.  A design whose check does not return in time counts as unprintable and the helper is
    replaced.  The helper is a plain child (one JSON line in, one answer line out), so it does not
    depend on how the calling program was started."""

    def __init__(self):
        self.proc = self.answers = None

    def _start(self):
        self.proc = subprocess.Popen([sys.executable, "-c", _CHECK_CHILD], cwd=REPO, stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        self.answers = queue.Queue()
        threading.Thread(target=self._pump, args=(self.proc, self.answers), daemon=True).start()

    @staticmethod
    def _pump(proc, answers):
        for line in proc.stdout:
            if line.startswith("@@CHECK@@"):
                answers.put(line.strip().endswith("1"))
        answers.put(None)                              # the helper ended

    def ask(self, spec, brief, timeout_s):
        if self.proc is None or self.proc.poll() is not None:
            self._start()
        try:
            self.proc.stdin.write(json.dumps(dict(spec=spec, brief=brief)) + "\n")
            self.proc.stdin.flush()
            r = self.answers.get(timeout=timeout_s)
            if r is not None:
                return r
            why = "ended the helper process"
        except queue.Empty:
            why = "did not return in %g s" % timeout_s
        except OSError:
            why = "ended the helper process"
        print("   print check %s: the design counts as unprintable" % why, flush=True)
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(self.proc.pid)], capture_output=True)   # venv shim + interpreter
        self.proc = None
        return False


CHECK_TIMEOUT_S = 120
_checker = _Checker()


def printable(spec, brief=BRIEF):
    """The print check, guarded against a hung or crashed geometry kernel."""
    return _checker.ask(spec, brief, CHECK_TIMEOUT_S)


# ------------------------------------------------------------------------------- a run --
class Search:
    """One run: the budget, the evaluation log, the history and the best design so far."""

    def __init__(self, arm, seed, budget, run_id, out_dir, brief=BRIEF):
        self.arm, self.seed, self.budget, self.run_id, self.brief = arm, int(seed), int(budget), run_id, brief
        self.max_prims = int((BRIEFS[brief].get("print_rules") or {}).get("max_prims", open3d.MAX_PRIMS))
        self.free_max = int(BRIEFS[brief].get("free_fails", 0))
        self.out = Path(out_dir); self.out.mkdir(parents=True, exist_ok=True)
        self.log = self.out / "evals.jsonl"
        self.rng = np.random.default_rng([self.seed, ARMS.index(arm) if arm in ARMS else len(ARMS), 6])
        self.history, self.seen, self.best, self.t0 = [], set(), None, time.time()
        self.charged, self.free_fails, self._printable = 0, 0, {}

    @property
    def left(self):
        return self.budget - self.charged

    def printable(self, spec):
        k = json.dumps(spec, sort_keys=True)
        if k not in self._printable:
            self._printable[k] = printable(spec, self.brief)
        return self._printable[k]

    def fresh(self, fam, x):
        """Printable (not charged) and not evaluated before in this run."""
        spec = fam.spec(x)
        return json.dumps(spec, sort_keys=True) not in self.seen and self.printable(spec)

    def evaluate(self, fam, x, **meta):
        """One solver call.  Returns (objective, result, charged)."""
        if self.left <= 0:
            raise RuntimeError("budget spent")
        spec = fam.spec(x)
        self.seen.add(json.dumps(spec, sort_keys=True))
        res = run_eval(spec, self.brief, self.log, self.run_id)
        ok = bool(res.get("ok"))
        sc = res.get("score") or {}
        y = objective(sc) if ok else 0.0
        free = (not ok) and bool(res.get("before_solve")) and self.free_fails < self.free_max
        if free:
            self.free_fails += 1
        else:
            self.charged += 1
        if self.best is None or y > self.best["y"]:
            self.best = dict(fam=fam, x=np.array(x, float), y=y, res=res)
        self.history.append(dict(i=len(self.history) + 1, call=None if free else self.charged, charged=not free,
                                 spec=spec, ok=ok, reason=res.get("reason"), dof=y if ok else None,
                                 nominal=sc.get("objective_nominal"), n_trackable=sc.get("n_trackable_windows"),
                                 eval_id=res.get("eval_id"), seconds=res.get("seconds"), cached=res.get("cached"),
                                 n_dofs=(res.get("solver") or {}).get("n_dofs"), failed_stage=res.get("failed_stage"),
                                 n_prims=len(spec.get("metal", [])), kinds=[m["type"] for m in spec.get("metal", [])],
                                 mode=self.arm, **meta))
        print("[%s] %2d/%d %-8s prims=%d obj=%.3f best=%.3f%s" % (
            self.run_id, self.charged, self.budget, meta.get("phase", ""), len(spec.get("metal", [])), y, self.best["y"],
            "" if ok else "  %s: %s" % ("FAILED, not charged (%d of %d)" % (self.free_fails, self.free_max) if free
                                        else "FAILED", str(res.get("reason"))[:60])), flush=True)
        return y, res, not free

    def summary(self, params):
        H = self.history
        ys = [h["dof"] or 0.0 for h in H]
        ib = int(np.argmax(ys))
        paid = [h["dof"] or 0.0 for h in H if h["charged"]]
        return dict(run_id=self.run_id, arm=self.arm, mode=self.arm, brief=self.brief, budget=self.budget,
                    seed=self.seed, params=params, best=H[ib], best_dof=ys[ib], best_nominal=H[ib].get("nominal"),
                    best_n_prims=H[ib]["n_prims"], best_kinds=H[ib]["kinds"],
                    best_so_far=[float(np.max(paid[:i + 1])) for i in range(len(paid))],
                    n_failed=sum(1 for h in H if h["charged"] and not h["ok"]), n_free_fails=self.free_fails,
                    history=H, wall_s=round(time.time() - self.t0, 1))


# --------------------------------------------------------------------------- building blocks
def _u(rng, lo, hi):
    return round(float(rng.uniform(lo, hi)), 4)


KINDS, KIND_P = ("rod", "plate", "bump", "cut"), (0.45, 0.2, 0.25, 0.1)


def draw_primitive(rng, metal=()):
    """One random primitive in a pose that has a chance of printing (the print check decides).

    rod    standing on the bottom or hanging from the top (tilted by drawing the tip's radial position
           and azimuth near the root's), or rooted in the wall and pointing inward at any slope
    plate  a fin on the wall along the axis (0.7), or a bar between two places on the wall
    bump   a sphere centred near the wall
    cut    a tilted end (bottom: 5-45 deg; top: 45-70 deg, a flatter ceiling cannot print); at most
           one per end
    """
    kind = KINDS[int(rng.choice(len(KINDS), p=KIND_P))]
    phi = _u(rng, 0.0, 360.0)
    if kind == "cut":
        end = "bottom" if rng.random() < 0.5 else "top"
        if any(m["type"] == "cut" and m.get("end") == end for m in metal):
            kind = "rod"
        elif end == "bottom":
            return {"type": "cut", "end": end, "t": _u(rng, 0.02, 0.25), "tilt_deg": _u(rng, 5.0, 45.0), "toward_deg": phi}
        else:
            return {"type": "cut", "end": end, "t": _u(rng, 0.75, 0.98), "tilt_deg": _u(rng, 45.0, 70.0), "toward_deg": phi}
    if kind == "rod":
        ra = _u(rng, 1.5, 5.0)
        rb = ra if rng.random() < 0.5 else _u(rng, 1.5, ra)
        mode = rng.random()
        if mode < 0.3:                                             # rooted in the wall
            ta = _u(rng, 0.05, 0.95)
            tb = round(float(np.clip(ta + rng.uniform(-0.6, 0.6), 0.05, 0.95)), 4)
            return {"type": "rod", "a": [ta, 1.0, phi], "b": [tb, _u(rng, 0.0, 0.7), round((phi + rng.normal(0, 30)) % 360.0, 4)],
                    "ra": ra, "rb": rb}
        rho, ln = _u(rng, 0.1, 0.9), _u(rng, 0.1, 0.85)
        ta, tb = (0.0, ln) if mode < 0.65 else (1.0, round(1.0 - ln, 4))
        return {"type": "rod", "a": [ta, rho, phi],
                "b": [tb, round(float(np.clip(rho + rng.normal(0, 0.15), 0.05, 0.9)), 4), round((phi + rng.normal(0, 20)) % 360.0, 4)],
                "ra": ra, "rb": rb}
    if kind == "plate":
        if rng.random() < 0.7:
            t1 = _u(rng, 0.05, 0.7)
            t2 = round(min(0.95, t1 + float(rng.uniform(0.15, 0.5))), 4)
            return {"type": "plate", "a": [t1, 1.1, phi], "b": [t2, 1.1, phi], "width": _u(rng, 10.0, 30.0),
                    "thick": _u(rng, 3.0, 6.0), "roll_deg": 0.0}
        return {"type": "plate", "a": [_u(rng, 0.05, 0.95), 1.05, phi],
                "b": [_u(rng, 0.05, 0.95), 1.05, round((phi + rng.uniform(60, 180)) % 360.0, 4)],
                "width": _u(rng, 3.0, 12.0), "thick": _u(rng, 3.0, 6.0), "roll_deg": _u(rng, 0.0, 180.0)}
    return {"type": "bump", "c": [_u(rng, 0.05, 0.95), _u(rng, 0.85, 1.05), phi], "r": _u(rng, 3.0, 10.0)}


def random_pins(S, ends=ENDS3, tries=3000):
    """A printable three-pin design not seen before in this run."""
    fam = Pins(ends)
    for _ in range(tries):
        x = S.rng.random(fam.n)
        if S.fresh(fam, x):
            return fam, x
    raise RuntimeError("no printable %d-pin design in %d draws" % (len(ends), tries))


def random_grammar(S, n=None, per_prim=40, restarts=40):
    """A printable random design.  The number of primitives is drawn first (uniform in 1..max) and
    kept; the design is then grown one primitive at a time, each redrawn until the design so far
    passes the print check, so the count stays uniform although a design drawn all at once would
    rarely print."""
    n = int(S.rng.integers(1, S.max_prims + 1)) if n is None else int(n)
    for _ in range(restarts):
        spec = {"family": "frustum", "params": {"r_bot": _u(S.rng, *R_BODY), "r_top": _u(S.rng, *R_BODY)}, "metal": []}
        if not S.printable(spec):
            continue
        for _ in range(n):
            for _ in range(per_prim):
                cand = dict(spec, metal=spec["metal"] + [draw_primitive(S.rng, spec["metal"])])
                if S.printable(cand):
                    spec = cand
                    break
            else:
                break
        if len(spec["metal"]) == n:
            fam = Free(spec)
            if S.fresh(fam, fam.x0):
                return fam, fam.x0
    raise RuntimeError("no printable design with %d primitives in %d restarts" % (n, restarts))


def step(rng, x, sig, wrap):
    """Gaussian step in the unit cube; angles wrap, everything else is clipped."""
    c = np.asarray(x, float) + sig * rng.standard_normal(len(x))
    c[wrap] = np.mod(c[wrap], 1.0)
    return np.clip(c, 0.0, 1.0)


def climb(S, fam, x, y, steps, sig=SIGMA0, phase="climb", tries=60):
    """(1+1) hill climb on the numbers of one structure, at most `steps` charged calls.
    Returns (x, y, sigma, charged calls made); fewer than asked means no printable neighbour is left."""
    x, done = np.array(x, float), 0
    while done < steps and S.left > 0:
        cand = None
        for _ in range(tries):
            c = step(S.rng, x, sig, fam.wrap)
            if S.fresh(fam, c):
                cand = c; break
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


def explore(S, n, draw):
    """`n` charged calls on designs from draw(S)."""
    target = min(S.budget, S.charged + n)
    while S.charged < target:
        fam, x = draw(S)
        S.evaluate(fam, x, phase="explore")


def finish(S, draw):
    """Spend whatever is left (only if a climb ran out of printable neighbours) on new random
    designs, so that every run uses exactly its budget."""
    while S.left > 0:
        fam, x = draw(S)
        S.evaluate(fam, x, phase="fill")


def addition_candidates():
    """What predgreedy may add: wall bumps (5 heights x 8 azimuths x 2 sizes) and axial wall fins
    (3 heights x 8 azimuths), the two kinds the predictor was validated for."""
    out = []
    for k in range(8):
        phi = 45.0 * k
        for t in (0.1, 0.3, 0.5, 0.7, 0.9):
            out += [{"type": "bump", "c": [t, 1.0, phi], "r": r} for r in (4.0, 7.0)]
        out += [{"type": "plate", "a": [round(t - 0.18, 2), 1.1, phi], "b": [round(t + 0.18, 2), 1.1, phi],
                 "width": 21.0, "thick": 3.0, "roll_deg": 0.0} for t in (0.3, 0.5, 0.7)]
    return out


def rank(eval_id, candidates):
    """[(predicted gain, primitive)] best first, from the solved design's cached fields (no solver)."""
    from cavity import evaluate as ev, predict
    _, gains = predict.rank_additions(eval_id, candidates, ev.CACHE_DIR)
    order = sorted((i for i, g in enumerate(gains) if g is not None), key=lambda i: -gains[i])
    return [(gains[i], candidates[i]) for i in order]


# ------------------------------------------------------------------------------------- arms
def arm_fixed3(S, n_explore=16):
    explore(S, n_explore, random_pins)
    b = S.best
    climb(S, b["fam"], b["x"], b["y"], S.left)
    finish(S, random_pins)


def arm_randgram(S, n_explore=16):
    explore(S, n_explore, random_grammar)
    b = S.best
    climb(S, b["fam"], b["x"], b["y"], S.left)
    finish(S, random_grammar)


def arm_predgreedy(S, n_explore=12, add_calls=16, give_up=3):
    """Explore three-pin designs; then up to `add_calls` charged calls on predicted additions (stop
    after `give_up` additions in a row that did not improve the solved score, when the predictor
    sees no gain anywhere, or at 8 primitives); then hill climb every number of the best design."""
    explore(S, n_explore, random_pins)
    b = S.best
    spec, y0, res0, used, fails = b["fam"].spec(b["x"]), b["y"], b["res"], 0, 0
    cands = addition_candidates()

    def can_add():
        return S.left > 0 and used < add_calls and fails < give_up and len(spec["metal"]) < S.max_prims

    while can_add() and res0.get("ok"):
        improved = False
        for gain, prim in rank(res0["eval_id"], cands):
            if not can_add() or gain <= 0.0:
                break
            fam = Free(dict(spec, metal=spec["metal"] + [prim]))
            if not S.fresh(fam, fam.x0):
                continue
            y, res, paid = S.evaluate(fam, fam.x0, phase="add", predicted_gain=gain, added=prim)
            used += int(paid)
            S.history[-1]["accepted"] = bool(y > y0)
            if y > y0:
                spec, y0, res0, fails, improved = fam.spec(fam.x0), y, res, 0, True
                break
            fails += 1
        if not improved:
            break
    b = S.best
    fam = Free(b["fam"].spec(b["x"]))                  # from here every number is free, the pins included
    climb(S, fam, fam.x0, b["y"], S.left)
    finish(S, random_pins)


def run(arm, seed, budget=BUDGET, run_id=None, out_dir=None, brief=BRIEF, n_explore=None):
    run_id = run_id or run_id_for(arm, seed, budget, brief)
    S = Search(arm, seed, budget, run_id, out_dir or REPO / "runs" / run_id, brief)
    if arm == "fixed3":
        params = dict(explore=n_explore or 16, ends=list(ENDS3)); arm_fixed3(S, params["explore"])
    elif arm == "randgram":
        params = dict(explore=n_explore or 16); arm_randgram(S, params["explore"])
    elif arm == "predgreedy":
        params = dict(explore=n_explore or 12, add_calls=16, give_up=3)
        arm_predgreedy(S, params["explore"], params["add_calls"], params["give_up"])
    else:
        raise ValueError("unknown arm %r (known: %s)" % (arm, ", ".join(ARMS)))
    s = S.summary(params)
    (S.out / "summary.json").write_text(json.dumps(s, indent=1))
    return s


def run_id_for(arm, seed, budget=BUDGET, brief=BRIEF):
    return "%s_%s_s%d%s" % (brief, arm, seed, "" if budget == BUDGET else "_b%d" % budget)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arm", choices=ARMS, required=True)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--budget", type=int, default=BUDGET, help="charged solver calls")
    ap.add_argument("--explore", type=int, default=None, help="random designs before the climb / the additions")
    ap.add_argument("--run-id", default=None)
    a = ap.parse_args()
    s = run(a.arm, a.seed, a.budget, a.run_id, n_explore=a.explore)
    print(json.dumps({k: s[k] for k in ("run_id", "best_dof", "best_nominal", "best_n_prims", "n_failed", "n_free_fails", "wall_s")}))


if __name__ == "__main__":
    main()
