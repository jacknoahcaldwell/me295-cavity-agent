r"""run_baseline.py -- the optimizer (shared by every arm) and the no-agent baselines.

`optimize()` searches one parameterised family (a spec template + bounds, see
cavity/template.py) with a fixed number of SOLVER CALLS:
  * mode "bo": Gaussian-process Bayesian optimization (expected improvement);
  * mode "random": uniform random search (sanity floor).
Candidates are pre-filtered by the cheap build + print audit (no solver call), so an
unbuildable or unprintable design is never charged.  A design repeated within a run is not
charged.  The agent arm calls the same `optimize()` through its tools.

    python -m baselines.run_baseline --arm bo --brief D0 --budget 20 --seeds 0,1,2,3,4

Writes runs/<run_id>/evals.jsonl (one line per evaluation) and runs/<run_id>/summary.json.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from cavity import solid3d, template as tpl
from cavity.forecast import objective
from cavity.briefs import BRIEFS, brief_volume
from cavity.evaluate import evaluate
from baselines.gp_bo import propose

REPO = Path(__file__).resolve().parents[1]


def feasible(spec, brief):
    """Cheap check, no solver: builds at the requested volume and passes the print audit."""
    b = BRIEFS[brief]
    try:
        vol = brief_volume(spec, brief)
        prof, posts, info, issues = solid3d.audit(spec, vol)
    except (ValueError, KeyError, TypeError):
        return False
    if b.get("max_length_mm") and info["length_mm"] > b["max_length_mm"]:
        return False
    return not issues


def make_sampler(template, bounds, brief):
    d = len(tpl.free_names(template))

    def sample_feasible(n, rng, max_tries=80):
        out = []
        for _ in range(max_tries):
            C = rng.random((max(n, 64), d))
            out += [c for c in C if feasible(tpl.instantiate(template, bounds, c), brief)]
            if len(out) >= n:
                break
        if not out:
            raise RuntimeError("no feasible design found in this family/bounds (cheap audit)")
        return np.array(out[:n])
    return sample_feasible


def optimize(template, bounds, brief, budget, seed, mode="bo", n_init=6, run_id=None,
             out_dir=None, warm=None, verbose=True):
    """Spend `budget` solver calls on one family.  warm: optional list of (x_unit, objective)
    from earlier evaluations of the SAME template (not charged again).
    Returns a summary dict with the full history."""
    probs = tpl.check(template, bounds)
    if probs:
        raise ValueError("; ".join(probs))
    rng = np.random.default_rng(seed)
    run_id = run_id or "%s_%s_s%d_%s" % (brief, mode, seed, time.strftime("%Y%m%d_%H%M%S"))
    out = Path(out_dir) if out_dir else REPO / "runs" / run_id
    out.mkdir(parents=True, exist_ok=True)
    log = out / "evals.jsonl"
    sample = make_sampler(template, bounds, brief)
    X = [np.asarray(w[0], float) for w in (warm or [])]
    y = [float(w[1]) for w in (warm or [])]
    n_warm = len(X)
    seen, history, charged = set(), [], 0
    t0 = time.time()
    while charged < budget:
        if mode == "random" or len(X) < n_init:
            x = sample(1, rng)[0]; meta = {"mode": "random"}
        else:
            x, meta = propose(np.array(X), np.array(y), sample, rng, n_cand=600)
            meta["mode"] = "ei"
        spec = tpl.instantiate(template, bounds, x)
        key = json.dumps(spec, sort_keys=True)
        if key in seen:
            continue
        seen.add(key)
        res = evaluate(spec, brief, log_path=log, run_tag=run_id)
        charged += 1
        sc = res.get("score") or {}
        obj = objective(sc) if res.get("ok") else 0.0          # history "dof" = the brief's objective
        X.append(x); y.append(obj)
        history.append(dict(i=charged, spec=spec, ok=res.get("ok"), reason=res.get("reason"),
                            dof=objective(sc) if res.get("ok") else None, n_resolvable=sc.get("n_resolvable"),
                            n_trackable=sc.get("n_trackable_windows"), eval_id=res.get("eval_id"),
                            seconds=res.get("seconds"), cached=res.get("cached"), **meta))
        if verbose:
            print("[%s] %2d/%d dof=%.3f n_res=%s best=%.3f  %s" % (run_id, charged, budget, obj,
                  sc.get("n_resolvable"), max(y[n_warm:]), json.dumps(spec)), flush=True)
    ys = [h["dof"] or 0.0 for h in history]
    ib = int(np.argmax(ys))
    summary = dict(run_id=run_id, mode=mode, brief=brief, budget=budget, seed=seed,
                   template=template, bounds=bounds, best=history[ib], best_dof=ys[ib],
                   best_so_far=[float(np.max(ys[:i + 1])) for i in range(len(ys))],
                   history=history, x_unit=[list(map(float, x)) for x in X[n_warm:]],
                   wall_s=round(time.time() - t0, 1))
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=["bo", "random"], required=True)
    ap.add_argument("--family", choices=["frustum", "loft3"], default="frustum")
    ap.add_argument("--brief", default="D0", choices=sorted(BRIEFS))
    ap.add_argument("--budget", type=int, default=20)
    ap.add_argument("--seeds", default="0")
    a = ap.parse_args()
    template, bounds = tpl.for_brief(*{"frustum": tpl.FRUSTUM, "loft3": tpl.loft_template(3)}[a.family], a.brief)
    for s in [int(v) for v in a.seeds.split(",")]:
        optimize(template, bounds, a.brief, a.budget, s, mode=a.arm,
                 run_id="%s_%s_%s_s%d" % (a.brief, a.arm, a.family, s))


if __name__ == "__main__":
    main()
