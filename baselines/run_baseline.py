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
        prof, posts, info, issues = solid3d.audit(spec, vol, rules=b.get("print_rules"))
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


def make_local_sampler(template, bounds, brief, tr):
    """Feasible candidates inside the trust region: a box of side tr["L"] (unit cube) centred on tr["center"]."""
    d = len(tpl.free_names(template))

    def sample_local(n, rng, max_tries=80):
        out = []
        for k in range(max_tries):
            L = tr["L"] * (2 ** (k // 20))            # widen if the box holds no feasible design
            C = np.clip(tr["center"] + (rng.random((max(n, 64), d)) - 0.5) * L, 0.0, 1.0)
            out += [c for c in C if feasible(tpl.instantiate(template, bounds, c), brief)]
            if len(out) >= n:
                break
        if not out:
            raise RuntimeError("no feasible design near the incumbent (cheap audit)")
        return np.array(out[:n])
    return sample_local


TRUST = dict(L0=0.2, Lmin=0.05, Lmax=0.8, succ_tol=2, fail_tol=3)


_CHILD = ("import json,sys; from pathlib import Path; from cavity.evaluate import evaluate; "
          "a=json.loads(sys.argv[1]); r=evaluate(a['spec'], a['brief'], log_path=Path(a['log']), run_tag=a['tag']); "
          "print('@@RESULT@@'+json.dumps(r, default=str))")


EVAL_TIMEOUT_S = 20 * 60     # normal solves take 1-9 min; a looping mesher is killed and scored as failed


def evaluate_isolated(spec, brief, log, run_id, fn=None, timeout_s=None):
    """evaluate() in a child process: a native mesher crash (e.g. Netgen heap corruption, 0xC0000374,
    which killed D1's multi-family arm on s1 twice) or a mesher stuck in a loop (D2 bo s1, 11-16)
    kills only the child and is scored as a failed evaluation instead of killing or hanging the run.
    Cached designs return in about a second.  fn: the caller's `evaluate`; if a test replaced it with
    a stand-in, the stand-in is called directly."""
    from cavity import evaluate as _ev
    if fn is not None and fn is not _ev.evaluate:
        return fn(spec, brief, log_path=log, run_tag=run_id)
    import subprocess, sys
    arg = json.dumps(dict(spec=spec, brief=brief, log=str(log), tag=run_id))
    p = subprocess.Popen([sys.executable, "-c", _CHILD, arg], cwd=REPO, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True)
    limit = timeout_s or EVAL_TIMEOUT_S
    try:
        out, _ = p.communicate(timeout=limit)
        reason = "solver process crashed (exit %d)" % p.returncode
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)  # venv shim + interpreter
        p.communicate()
        out, reason = "", "solver timed out after %d min (killed)" % (limit // 60)
    for line in reversed(out.splitlines()):
        if line.startswith("@@RESULT@@"):
            return json.loads(line[len("@@RESULT@@"):])
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(dict(ok=False, reason=reason, spec=spec, brief=brief, run_tag=run_id)) + "\n")
    print("   " + reason, flush=True)
    return dict(ok=False, reason=reason)


def optimize(template, bounds, brief, budget, seed, mode="bo", n_init=6, run_id=None,
             out_dir=None, warm=None, verbose=True, trust=None):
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
    X = [np.asarray(w[0], float) for w in (warm or [])]
    y = [float(w[1]) for w in (warm or [])]
    n_warm = len(X)
    tr = None
    if trust:                                         # local search: trust-region BO around the incumbent
        if not X:
            raise ValueError("trust-region search needs warm data (the incumbent)")
        tr = dict(TRUST, **(trust if isinstance(trust, dict) else {}))
        tr.update(center=X[int(np.argmax(y))].copy(), L=tr["L0"], succ=0, fail=0, best=max(y))
        sample = make_local_sampler(template, bounds, brief, tr)
    else:
        sample = make_sampler(template, bounds, brief)
    seen, history, charged = set(), [], 0
    t0 = time.time()
    while charged < budget:
        if mode == "random" or (len(X) < n_init and not tr):
            x = sample(1, rng)[0]; meta = {"mode": "random"}
        else:
            x, meta = propose(np.array(X), np.array(y), sample, rng, n_cand=600)
            meta["mode"] = "ei"
        spec = tpl.instantiate(template, bounds, x)
        key = json.dumps(spec, sort_keys=True)
        if key in seen:
            continue
        seen.add(key)
        res = evaluate_isolated(spec, brief, log, run_id, fn=evaluate)
        charged += 1
        sc = res.get("score") or {}
        obj = objective(sc) if res.get("ok") else 0.0          # history "dof" = the brief's objective
        X.append(x); y.append(obj)
        if tr:
            meta["tr_L"] = round(tr["L"], 4)
            if obj > tr["best"] + 1e-9:
                tr.update(best=obj, center=np.asarray(x, float).copy(), succ=tr["succ"] + 1, fail=0)
            else:
                tr.update(succ=0, fail=tr["fail"] + 1)
            if tr["succ"] >= tr["succ_tol"]:
                tr.update(L=min(2 * tr["L"], tr["Lmax"]), succ=0)
            if tr["fail"] >= tr["fail_tol"]:
                tr.update(L=max(tr["L"] / 2, tr["Lmin"]), fail=0)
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
                   wall_s=round(time.time() - t0, 1),
                   trust={k: v for k, v in tr.items() if k != "center"} if tr else None)
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=["bo", "random"], required=True)
    ap.add_argument("--family", choices=["frustum", "loft3", "harmonic", "posts3"], default="frustum")
    ap.add_argument("--brief", default="D0", choices=sorted(BRIEFS))
    ap.add_argument("--budget", type=int, default=20)
    ap.add_argument("--seeds", default="0")
    a = ap.parse_args()
    template, bounds = tpl.for_brief(*{"frustum": tpl.FRUSTUM, "loft3": tpl.loft_template(3), "harmonic": tpl.harmonic_template(),
                                    "posts3": tpl.posts3_template()}[a.family], a.brief)
    for s in [int(v) for v in a.seeds.split(",")]:
        optimize(template, bounds, a.brief, a.budget, s, mode=a.arm,
                 run_id="%s_%s_%s_s%d" % (a.brief, a.arm, a.family, s))


if __name__ == "__main__":
    main()
