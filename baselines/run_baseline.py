r"""run_baseline.py -- no-agent baselines at a fixed solver budget.

Arms:
  bo      Bayesian optimization (GP + expected improvement) inside ONE family
  random  uniform random search inside the same family (sanity floor)

Budget = solver calls.  A design that fails the cheap build/print audit costs nothing and is
never proposed (candidates are pre-filtered); a design repeated within a run is not charged.

    python -m baselines.run_baseline --arm bo --family frustum --brief D0 --budget 20 --seed 0

Writes runs/<run_id>/evals.jsonl (one line per evaluation) and runs/<run_id>/summary.json.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from cavity import design, geometry
from cavity.briefs import BRIEFS
from cavity.evaluate import evaluate
from baselines.gp_bo import propose

REPO = Path(__file__).resolve().parents[1]

# Search spaces: name -> list of (param, lo, hi).  Volume is a design variable on D0.
SPACES = {
    "frustum": [("volume_mL", 100.0, 500.0), ("r_bot", 12.0, 70.0), ("r_top", 12.0, 70.0)],
    "wall4": [("volume_mL", 100.0, 500.0), ("k0", 12.0, 70.0), ("k1", 12.0, 70.0),
              ("k2", 12.0, 70.0), ("k3", 12.0, 70.0)],
}


def to_spec(family, x):
    space = SPACES[family]
    p = {name: lo + xi * (hi - lo) for (name, lo, hi), xi in zip(space, x)}
    vol = round(p.pop("volume_mL"), 3)
    if family == "frustum":
        return {"family": "frustum", "volume_mL": vol,
                "params": {"r_bot": round(p["r_bot"], 4), "r_top": round(p["r_top"], 4)}}
    if family == "wall4":
        return {"family": "wall", "volume_mL": vol,
                "params": {"knots": [round(p["k%d" % i], 4) for i in range(4)]}}
    raise ValueError(family)


def feasible(spec):
    """Cheap check, no solver: builds at the requested volume and passes the print audit."""
    try:
        prof, _ = design.build(spec, spec["volume_mL"])
    except (ValueError, KeyError):
        return False
    return not geometry.printability(prof)


def make_sampler(family):
    d = len(SPACES[family])

    def sample_feasible(n, rng, max_tries=60):
        out = []
        for _ in range(max_tries):
            C = rng.random((n, d))
            out += [c for c in C if feasible(to_spec(family, c))]
            if len(out) >= n:
                break
        if not out:
            raise RuntimeError("no feasible candidates found for family %s" % family)
        return np.array(out[:n])
    return sample_feasible


def run(arm, family, brief, budget, seed, n_init=6, tag=None):
    rng = np.random.default_rng(seed)
    run_id = tag or "%s_%s_%s_s%d_%s" % (brief, arm, family, seed, time.strftime("%Y%m%d_%H%M%S"))
    out = REPO / "runs" / run_id
    out.mkdir(parents=True, exist_ok=True)
    log = out / "evals.jsonl"
    sample = make_sampler(family)
    X, y, seen, history = [], [], set(), []
    t0 = time.time()
    while len(X) < budget:
        if arm == "random" or len(X) < n_init:
            x = sample(1, rng)[0]; meta = {"mode": "random"}
        else:
            x, meta = propose(np.array(X), np.array(y), sample, rng, n_cand=600)
            meta["mode"] = "ei"
        spec = to_spec(family, x)
        key = json.dumps(spec, sort_keys=True)
        if key in seen:
            continue                                  # repeat within run: not charged, skip
        seen.add(key)
        res = evaluate(spec, brief, log_path=log, run_tag=run_id)
        sc = res.get("score") or {}
        obj = float(sc.get("dof", 0.0)) if res.get("ok") else 0.0
        X.append(x); y.append(obj)
        history.append(dict(i=len(X), spec=spec, ok=res.get("ok"), reason=res.get("reason"),
                            dof=sc.get("dof"), n_resolvable=sc.get("n_resolvable"),
                            n_trackable=sc.get("n_trackable_windows"),
                            seconds=res.get("seconds"), cached=res.get("cached"), **meta))
        print("[%s] %2d/%d dof=%.3f n_res=%s best=%.3f  %s"
              % (run_id, len(X), budget, obj, sc.get("n_resolvable"), max(y), json.dumps(spec)), flush=True)
    ib = int(np.argmax(y))
    summary = dict(run_id=run_id, arm=arm, family=family, brief=brief, budget=budget, seed=seed,
                   best=history[ib], best_dof=y[ib], best_so_far=[float(np.max(y[:i + 1])) for i in range(len(y))],
                   history=history, wall_s=round(time.time() - t0, 1))
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=["bo", "random"], required=True)
    ap.add_argument("--family", choices=sorted(SPACES), default="frustum")
    ap.add_argument("--brief", default="D0", choices=sorted(BRIEFS))
    ap.add_argument("--budget", type=int, default=20)
    ap.add_argument("--seeds", default="0")
    a = ap.parse_args()
    for s in [int(v) for v in a.seeds.split(",")]:
        run(a.arm, a.family, a.brief, a.budget, s)


if __name__ == "__main__":
    main()
