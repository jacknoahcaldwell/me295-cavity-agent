r"""varpins.py -- brief D5: no-agent searches when the NUMBER and arrangement of pins is free.

D4's three-pin family fixes the structure (two standing pins, one hanging).  D5 frees it: a frustum
with 1-6 off-axis pins, each standing or hanging (cavity/briefs.py).  Every arm here spends the same
number of solver calls (default 48) starting from nothing, with no model in the loop.  A failed
solve is charged and scores 0, as everywhere else.

  fixed3      the D4 three-pin structure: `explore` random printable designs, then a (1+1) hill
              climb from the best one for the rest of the budget.
  randstruct  the same recipe, but every explored design also draws its STRUCTURE at random (pin
              count uniform in 1-6, each pin standing or hanging); the climb keeps the structure of
              the best one.  fixed3 vs randstruct = what freeing the structure buys by itself.
  evo         (1+1) evolutionary search over structure AND numbers: `init` random-structure
              designs, then mutate the best design: with probability 0.3 a structure move (add a
              pin, remove one, flip one's end, or re-place one), otherwise a hill-climb step.
  greedy      a rule a person could write from the diagnostics an agent is shown: start with one
              pin, then repeatedly add a pin in the 60 deg sector and height fifth where a blob is
              least localizable, and hill climb `block - 1` steps after each addition.

The hill climb is the one of baselines/local_search.py (first step 0.05 of each range, x1.5 after
a success, x0.8 after a failure), except that a pin's azimuth wraps around instead of being clipped.

    python -m baselines.varpins --arm randstruct --seed 0

Writes runs/D5_<arm>_s<seed>/ : evals.jsonl and summary.json (optimizer format plus arm fields).
A killed run can simply be started again: solved designs come back from the cache, in order.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

import baselines.run_baseline as rb
from cavity import solid3d
from cavity.briefs import BRIEFS, brief_volume, print_rules
from cavity.forecast import objective

REPO = Path(__file__).resolve().parents[1]
BRIEF = "D5"
BUDGET = 48
BODY = (("r_bot", (18.0, 40.0)), ("r_top", (18.0, 40.0)))             # ranges of template.posts3_template
PIN = (("r_frac", (0.0, 1.0)), ("angle_deg", (0.0, 360.0)), ("post_r", (1.5, 6.0)), ("post_len", (5.0, 60.0)))
NB, NP = len(BODY), len(PIN)
ENDS3 = ("bottom", "bottom", "top")                                   # the D4 three-pin family
ARMS = ("fixed3", "randstruct", "evo", "greedy")
SIGMA0, SIG_MAX, SIG_MIN = 0.05, 0.25, 0.005
EVAL_TIMEOUT_S = 30 * 60        # D5's larger meshes: 30 min per solve (20 min for the earlier briefs)


def to_spec(ends, x):
    """Design = (ends, x): one 'bottom'/'top' per pin and the numbers in the unit cube, 2 for the
    body then 4 per pin.  With ends = ENDS3 this is exactly a posts3_template spec."""
    x = np.asarray(x, float)
    if len(x) != NB + NP * len(ends):
        raise ValueError("x has %d numbers, the structure needs %d" % (len(x), NB + NP * len(ends)))

    def val(u, lim):
        return round(lim[0] + float(u) * (lim[1] - lim[0]), 4)
    feats = []
    for i, end in enumerate(ends):
        ft = {"type": "offaxis_post", "end": end}
        ft.update({k: val(x[NB + NP * i + j], lim) for j, (k, lim) in enumerate(PIN)})
        feats.append(ft)
    return {"family": "frustum", "params": {k: val(x[j], lim) for j, (k, lim) in enumerate(BODY)},
            "features3d": feats}


def from_spec(spec, max_pins=6):
    """Inverse of to_spec: a pin design written out by hand -> (ends, x).  Raises ValueError with a
    readable reason if it is not a frustum with 1..max_pins off-axis pins inside the search ranges."""
    if not isinstance(spec, dict) or spec.get("family") != "frustum":
        raise ValueError("the body must be {\"family\": \"frustum\", \"params\": {\"r_bot\": .., \"r_top\": ..}}")
    extra = sorted(set(spec) - {"family", "params", "features3d"})
    if extra:
        raise ValueError("not allowed in this brief: %s (the volume is fixed; only off-axis pins as features)"
                         % ", ".join(extra))

    def unit(v, lim, what):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ValueError("%s must be a number" % what)
        if not lim[0] - 1e-9 <= v <= lim[1] + 1e-9:
            raise ValueError("%s = %g is outside %g..%g" % (what, v, lim[0], lim[1]))
        return float(np.clip((v - lim[0]) / (lim[1] - lim[0]), 0.0, 1.0))
    p = spec.get("params") or {}
    if set(p) != {k for k, _ in BODY}:
        raise ValueError("params must be exactly r_bot and r_top")
    x = [unit(p[k], lim, k) for k, lim in BODY]
    feats = spec.get("features3d")
    if not isinstance(feats, list) or not 1 <= len(feats) <= max_pins:
        raise ValueError("features3d must list 1 to %d off-axis pins" % max_pins)
    ends = []
    for i, ft in enumerate(feats):
        if not isinstance(ft, dict) or ft.get("type") != "offaxis_post":
            raise ValueError("pin %d: type must be \"offaxis_post\"" % (i + 1))
        if ft.get("end") not in ("bottom", "top"):
            raise ValueError("pin %d: end must be \"bottom\" (standing) or \"top\" (hanging)" % (i + 1))
        if "r_frac" not in ft or "r_center" in ft:
            raise ValueError("pin %d: give the radial position as r_frac in 0..1 (not r_center)" % (i + 1))
        extra = sorted(set(ft) - {"type", "end"} - {k for k, _ in PIN})
        if extra:
            raise ValueError("pin %d: unknown field %s" % (i + 1, ", ".join(extra)))
        ends.append(ft["end"])
        for k, lim in PIN:
            v = ft.get(k)
            if k == "angle_deg" and isinstance(v, (int, float)) and not isinstance(v, bool):
                v = float(v) % 360.0
            x.append(unit(v, lim, "pin %d %s" % (i + 1, k)))
    return tuple(ends), np.array(x, float)


def pin_unit(**mm):
    """Unit-cube numbers of one pin from physical values (clipped to the ranges)."""
    return np.array([np.clip((mm[k] - lim[0]) / (lim[1] - lim[0]), 0.0, 1.0) for k, lim in PIN])


def barrel_mm(spec, brief):
    """Length of the barrel the pins stand in (mm); 60 if the design cannot be built."""
    try:
        prof = solid3d.audit(spec, brief_volume(spec, brief), rules=print_rules(brief))[0]
        y_bot, y_top, _ = solid3d._barrel_extent(prof)
        return float(y_top - y_bot)
    except (ValueError, KeyError, TypeError):
        return 60.0


class Search:
    """One run: the budget, the evaluation log, the history and the best design so far."""

    def __init__(self, arm, seed, budget, run_id, out_dir, brief=BRIEF):
        self.arm, self.seed, self.budget, self.run_id, self.brief = arm, int(seed), int(budget), run_id, brief
        self.max_pins = int((BRIEFS[brief].get("print_rules") or {}).get("max_posts", solid3d.MAX_POSTS))
        self.max_aspect = float((BRIEFS[brief].get("print_rules") or {}).get("max_aspect", 0.0))
        self.out = Path(out_dir); self.out.mkdir(parents=True, exist_ok=True)
        self.log = self.out / "evals.jsonl"
        # one stream per (seed, arm): arms that draw from the same sampler (randstruct, evo) would otherwise
        # start on the same designs and solve them twice when they run side by side
        self.rng = np.random.default_rng([self.seed, ARMS.index(arm) if arm in ARMS else len(ARMS)])
        self.history, self.xs, self.seen, self.best, self.t0 = [], [], set(), None, time.time()

    @property
    def left(self):
        return self.budget - len(self.history)

    def fresh(self, ends, x):
        """Printable (cheap audit, not charged) and not evaluated before in this run."""
        spec = to_spec(ends, x)
        return json.dumps(spec, sort_keys=True) not in self.seen and rb.feasible(spec, self.brief)

    def evaluate(self, ends, x, **meta):
        """One charged solver call.  Returns (objective, result)."""
        if self.left <= 0:
            raise RuntimeError("budget spent")
        spec = to_spec(ends, x)
        self.seen.add(json.dumps(spec, sort_keys=True))
        res = rb.evaluate_isolated(spec, self.brief, self.log, self.run_id, fn=rb.evaluate, timeout_s=EVAL_TIMEOUT_S)
        sc = res.get("score") or {}
        y = objective(sc) if res.get("ok") else 0.0
        if self.best is None or y > self.best["y"]:
            self.best = dict(ends=tuple(ends), x=np.array(x, float), y=y, res=res)
        self.history.append(dict(i=len(self.history) + 1, spec=spec, ok=res.get("ok"), reason=res.get("reason"),
                                 dof=y if res.get("ok") else None, n_resolvable=sc.get("n_resolvable"),
                                 n_trackable=sc.get("n_trackable_windows"), eval_id=res.get("eval_id"),
                                 seconds=res.get("seconds"), cached=res.get("cached"),
                                 n_dofs=(res.get("solver") or {}).get("n_dofs"),
                                 n_pins=len(ends), ends=list(ends), mode=self.arm, **meta))
        self.xs.append([float(v) for v in x])
        print("[%s] %2d/%d %-9s pins=%d obj=%.3f best=%.3f%s" % (
            self.run_id, len(self.history), self.budget, meta.get("phase", ""), len(ends), y, self.best["y"],
            "" if res.get("ok") else "  FAILED: %s" % str(res.get("reason"))[:70]), flush=True)
        return y, res

    def summary(self, params):
        ys = [h["dof"] or 0.0 for h in self.history]
        ib = int(np.argmax(ys))
        return dict(run_id=self.run_id, arm=self.arm, mode=self.arm, brief=self.brief, budget=self.budget,
                    seed=self.seed, params=params, best=self.history[ib], best_dof=ys[ib],
                    best_n_pins=self.history[ib]["n_pins"],
                    best_so_far=[float(np.max(ys[:i + 1])) for i in range(len(ys))],
                    n_failed=sum(1 for h in self.history if not h["ok"]),
                    history=self.history, x_unit=self.xs, wall_s=round(time.time() - self.t0, 1))


# --------------------------------------------------------------------------- building blocks
def random_design(S, ends=None, n=None, tries=40000):
    """A printable design not seen before.  With no structure given, the pin count is drawn first
    (uniform in 1..max) and then ends and numbers are redrawn until the audit passes: the count stays
    uniform although a random 6-pin layout passes only about 1 time in 100."""
    if ends is None and n is None:
        n = int(S.rng.integers(1, S.max_pins + 1))
    for _ in range(tries):
        e = tuple(ends) if ends is not None else tuple("bottom" if S.rng.random() < 0.5 else "top" for _ in range(n))
        x = S.rng.random(NB + NP * len(e))
        if S.fresh(e, x):
            return e, x
    raise RuntimeError("no printable design with %s pins in %d draws" % (len(ends) if ends is not None else n, tries))


def step(rng, x, sig):
    """Gaussian step in the unit cube; azimuths wrap, everything else is clipped."""
    c = np.asarray(x, float) + sig * rng.standard_normal(len(x))
    ang = np.arange(NB + 1, len(c), NP)
    c[ang] = np.mod(c[ang], 1.0)
    return np.clip(c, 0.0, 1.0)


def climb(S, ends, x, y, steps, sig=SIGMA0, phase="climb"):
    """(1+1) hill climb on the numbers of one structure, at most `steps` charged calls.
    Returns (x, y, sigma, calls made); fewer calls than asked means no printable neighbour is left."""
    x, done = np.array(x, float), 0
    while done < steps and S.left > 0:
        cand = None
        for _ in range(400):
            c = step(S.rng, x, sig)
            if S.fresh(ends, c):
                cand = c; break
        if cand is None:
            sig *= 0.5
            if sig < 1e-3:
                break
            continue
        yc, _ = S.evaluate(ends, cand, phase=phase, sigma=round(sig, 5))
        done += 1
        S.history[-1]["accepted"] = bool(yc > y)
        if yc > y:
            x, y, sig = cand, yc, min(sig * 1.5, SIG_MAX)
        else:
            sig = max(sig * 0.8, SIG_MIN)
    return x, y, sig, done


def finish(S):
    """Spend whatever is left (only if a climb ran out of printable neighbours) on random designs
    with the best design's structure, so that every run uses exactly its budget."""
    while S.left > 0:
        e, x = random_design(S, ends=S.best["ends"])
        S.evaluate(e, x, phase="fill")


def structure_move(S, ends, x, tries=200):
    """One printable structural mutation of a design: (ends, x, name of the move) or None."""
    n = len(ends)
    moves = [m for m, ok in (("add", n < S.max_pins), ("remove", n > 1), ("flip", True), ("move", True)) if ok]
    for m in S.rng.permutation(moves):
        for _ in range(tries if m in ("add", "move") else 2 * n):
            i = int(S.rng.integers(n))
            e, c = list(ends), np.array(x, float)
            if m == "add":
                e.append("bottom" if S.rng.random() < 0.5 else "top")
                c = np.concatenate([c, S.rng.random(NP)])
            elif m == "remove":
                del e[i]
                c = np.delete(c, slice(NB + NP * i, NB + NP * (i + 1)))
            elif m == "flip":
                e[i] = "top" if e[i] == "bottom" else "bottom"
            else:
                c[NB + NP * i: NB + NP * (i + 1)] = S.rng.random(NP)
            if S.fresh(tuple(e), c):
                return tuple(e), c, str(m)
    return None


def add_by_rule(S, ends, x, res, skip=0):
    """The greedy rule: one more pin where a blob is least localizable.

    From the result's blob diagnostics (the share of each 60 deg sector and of each height fifth
    that is localizable), sectors and fifths are ranked worst first and (sector, fifth) pairs are
    tried in order of rank sum, skipping the first `skip` (additions that already failed for this
    design).  The pin goes at the sector's centre, standing if the fifth is in the lower half and
    hanging otherwise, long enough to reach the middle of that fifth, 3 mm in radius or thicker if
    the slenderness rule needs it, halfway between the port and the wall (then nearer, then
    farther; then shorter) until the print audit passes.  Returns (ends, x, why) or None."""
    blob = ((res or {}).get("diagnostics") or {}).get("blob") or {}
    sec = [0.0 if v is None else float(v) for v in (blob.get("localizable_3d_by_60deg_sector") or [0.0] * 6)]
    fif = [1.0 if v is None else float(v) for v in (blob.get("localizable_3d_by_height_fifth") or [0.0] * 5)]
    rs = np.argsort(np.argsort(sec, kind="stable"), kind="stable")          # rank 0 = worst
    rf = np.argsort(np.argsort(fif, kind="stable"), kind="stable")
    pairs = sorted((int(rs[s] + rf[f]), int(rs[s]), s, f) for s in range(len(sec)) for f in range(len(fif)))
    barrel = barrel_mm(to_spec(ends, x), S.brief)
    lo_len, hi_len = PIN[3][1]
    for _, _, s, f in pairs[skip:]:
        h = (f + 0.5) / len(fif)
        end = "bottom" if h <= 0.5 else "top"
        reach = (h if end == "bottom" else 1.0 - h) * barrel
        for scale in (1.0, 0.7, 0.5):
            L = float(np.clip(reach * scale, lo_len, hi_len))
            r = max(3.0, L / (2.0 * S.max_aspect) + 0.05) if S.max_aspect else 3.0
            for r_frac in (0.5, 0.25, 0.75):
                u = pin_unit(r_frac=r_frac, angle_deg=360.0 / len(sec) * (s + 0.5), post_r=r, post_len=L)
                e2, x2 = tuple(ends) + (end,), np.concatenate([np.asarray(x, float), u])
                if S.fresh(e2, x2):
                    return e2, x2, dict(sector=s, height_fifth=f, sector_localizable=sec[s],
                                        fifth_localizable=fif[f], skipped=skip)
    return None


# ------------------------------------------------------------------------------------- arms
def arm_explore_climb(S, explore=16, ends=None):
    """fixed3 (ends = ENDS3) and randstruct (ends = None)."""
    for _ in range(min(explore, S.left)):
        e, x = random_design(S, ends=ends)
        S.evaluate(e, x, phase="explore")
    b = S.best
    climb(S, b["ends"], b["x"], b["y"], S.left)
    finish(S)


def arm_evo(S, init=8, p_struct=0.3):
    for _ in range(min(init, S.left)):
        e, x = random_design(S)
        S.evaluate(e, x, phase="init")
    sig = SIGMA0
    while S.left > 0:
        b = S.best
        mv = structure_move(S, b["ends"], b["x"]) if S.rng.random() < p_struct else None
        if mv is None:
            _, _, sig, done = climb(S, b["ends"], b["x"], b["y"], 1, sig=sig, phase="numbers")
            if done:
                continue
            sig = SIGMA0
            mv = structure_move(S, b["ends"], b["x"])            # no printable neighbour: change structure
            if mv is None:
                break
        y, _ = S.evaluate(mv[0], mv[1], phase="structure", move=mv[2])
        S.history[-1]["accepted"] = bool(y > b["y"])
    finish(S)


def arm_greedy(S, init=4, block=8):
    for _ in range(min(init, S.left)):
        e, x = random_design(S, n=1)
        S.evaluate(e, x, phase="init")
    fails = 0
    while S.left > 0:
        b = S.best
        y0 = b["y"]
        add = add_by_rule(S, b["ends"], b["x"], b["res"], skip=fails) if len(b["ends"]) < S.max_pins else None
        if add is None:                                           # full, or nowhere printable to add
            climb(S, b["ends"], b["x"], y0, S.left)
            break
        e2, x2, why = add
        y2, _ = S.evaluate(e2, x2, phase="add", rule=why)
        climb(S, e2, x2, y2, min(block - 1, S.left))
        fails = 0 if S.best["y"] > y0 else fails + 1
    finish(S)


def run(arm, seed, budget=BUDGET, run_id=None, out_dir=None, brief=BRIEF, explore=16, init_evo=8, p_struct=0.3,
        init_greedy=4, block=8):
    run_id = run_id or run_id_for(arm, seed, budget, brief)
    S = Search(arm, seed, budget, run_id, out_dir or REPO / "runs" / run_id, brief)
    if arm == "fixed3":
        params = dict(explore=explore, ends=list(ENDS3)); arm_explore_climb(S, explore, ENDS3)
    elif arm == "randstruct":
        params = dict(explore=explore); arm_explore_climb(S, explore, None)
    elif arm == "evo":
        params = dict(init=init_evo, p_struct=p_struct); arm_evo(S, init_evo, p_struct)
    elif arm == "greedy":
        params = dict(init=init_greedy, block=block); arm_greedy(S, init_greedy, block)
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
    ap.add_argument("--budget", type=int, default=BUDGET, help="solver calls")
    ap.add_argument("--explore", type=int, default=16, help="fixed3 / randstruct: random designs before the climb")
    ap.add_argument("--run-id", default=None)
    a = ap.parse_args()
    s = run(a.arm, a.seed, a.budget, a.run_id, explore=a.explore)
    print(json.dumps({k: s[k] for k in ("run_id", "best_dof", "best_n_pins", "n_failed", "wall_s")}))


if __name__ == "__main__":
    main()
