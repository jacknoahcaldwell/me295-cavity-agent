r"""local_search.py -- no-agent LOCAL controls for an agent round (same start, same extra solver calls).

In the D4 rounds every agent decision was `parameter`: keep the family, freeze about half of the
numbers at the best design so far, narrow the rest to 0.2-0.5 of their range, and run the
optimizer there.  The existing control (global Bayesian optimization, warm-started) never searches
near the best design, so "agent beats control" could mean only "local beats global at 12 calls".
These controls search locally by a FIXED RULE, with no model in the loop:

  box   every free number, in a box of total width W x (its range) around the best design
        (shifted to stay inside the bounds), searched by the same optimizer call the agent's
        `./dk optimize` makes (fresh Bayesian optimization, 6 random points then EI).
  sub   the same, but only a RANDOM half of the numbers stay free; the rest are frozen at the
        best design.  Imitates the shape of the agent's move without its choice of which.
  hill  (1+1) hill climb from the best design: Gaussian step in the unit cube, keep if better,
        step x1.5 after a success and x0.8 after a failure.

    python -m baselines.local_search --baseline D4_bo_posts3_s0 --method box --width 0.2 --extra 12 --seed 100

Writes runs/<baseline>_local_<method...>_c<seed>/ : evals.jsonl, summary.json (optimizer format)
and local_summary.json (what analysis/local_control.py reads).
"""
from __future__ import annotations

import argparse
import copy
import json
import time
from pathlib import Path

import numpy as np

import baselines.run_baseline as rb
from cavity import template as tpl
from cavity.forecast import objective

REPO = Path(__file__).resolve().parents[1]


def incumbent(base):
    """(x_unit, spec, dof) of the baseline run's best design."""
    i = int(np.argmax([h["dof"] or 0.0 for h in base["history"]]))
    x = np.asarray(base["x_unit"][i], float)
    spec = tpl.instantiate(base["template"], base["bounds"], x)
    if json.dumps(spec, sort_keys=True) != json.dumps(base["history"][i]["spec"], sort_keys=True):
        raise ValueError("baseline x_unit does not reproduce its best spec")
    return x, spec, float(base["history"][i]["dof"])


def box_bounds(bounds, names, x_star, width):
    """Bounds of total width `width` (fraction of each range) around x_star, shifted inside [lo, hi]."""
    out = {}
    for n, xs in zip(names, x_star):
        lo, hi = bounds[n]
        a = min(max(float(xs) - width / 2.0, 0.0), 1.0 - width) if width < 1.0 else 0.0
        b = min(a + width, 1.0)
        out[n] = [round(lo + a * (hi - lo), 6), round(lo + b * (hi - lo), 6)]
    return out


def freeze(template, bounds, names, x_star, keep):
    """Template with every free name NOT in `keep` replaced by its value at x_star."""
    val = {n: round(bounds[n][0] + float(x) * (bounds[n][1] - bounds[n][0]), 4) for n, x in zip(names, x_star)}

    def sub(t):
        if isinstance(t, str) and t.startswith("$") and t[1:] not in keep:
            return val[t[1:]]
        if isinstance(t, dict):
            return {k: sub(v) for k, v in t.items()}
        if isinstance(t, list):
            return [sub(v) for v in t]
        return t
    return sub(copy.deepcopy(template))


def run_box(base, width, extra, seed, run_id, out_dir, subset=False):
    """Fresh Bayesian optimization in a box around the incumbent (the agent's `./dk optimize` call,
    with the box set by rule).  subset=True frees a random half of the numbers only."""
    names = tpl.free_names(base["template"])
    x_star, _, _ = incumbent(base)
    template, keep = base["template"], list(names)
    if subset:
        rng = np.random.default_rng(seed + 7919)                  # its own stream: not the optimizer's
        keep = sorted(rng.choice(names, size=(len(names) + 1) // 2, replace=False).tolist(), key=names.index)
        template = freeze(template, base["bounds"], names, x_star, set(keep))
    nb = box_bounds(base["bounds"], names, x_star, width)
    nb = {n: nb[n] for n in keep}
    s = rb.optimize(template, nb, base["brief"], extra, seed, mode="bo", n_init=min(6, extra),
                    run_id=run_id, out_dir=out_dir, verbose=True)
    return s, dict(width=width, free=keep, n_free=len(keep), n_total=len(names), bounds=nb)


def run_hill(base, sigma, extra, seed, run_id, out_dir):
    """(1+1) hill climb in the unit cube from the incumbent."""
    names = tpl.free_names(base["template"])
    t, bnd, brief = base["template"], base["bounds"], base["brief"]
    x, _, f = incumbent(base)
    rng = np.random.default_rng(seed)
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    log = out / "evals.jsonl"
    seen, history, xs, t0, sig = set(), [], [], time.time(), float(sigma)
    while len(history) < extra:
        cand = None
        for _ in range(400):                                        # cheap audit first: free
            c = np.clip(x + sig * rng.standard_normal(len(names)), 0.0, 1.0)
            spec = tpl.instantiate(t, bnd, c)
            key = json.dumps(spec, sort_keys=True)
            if key not in seen and rb.feasible(spec, brief):
                cand = (c, spec, key); break
        if cand is None:
            sig *= 0.5
            if sig < 1e-3:
                raise RuntimeError("no feasible neighbour of the best design")
            continue
        c, spec, key = cand
        seen.add(key)
        res = rb.evaluate_isolated(spec, brief, log, run_id, fn=rb.evaluate)
        sc = res.get("score") or {}
        y = objective(sc) if res.get("ok") else 0.0
        better = y > f
        history.append(dict(i=len(history) + 1, spec=spec, ok=res.get("ok"), reason=res.get("reason"),
                            dof=objective(sc) if res.get("ok") else None, n_resolvable=sc.get("n_resolvable"),
                            n_trackable=sc.get("n_trackable_windows"), eval_id=res.get("eval_id"),
                            seconds=res.get("seconds"), cached=res.get("cached"), mode="hill",
                            sigma=round(sig, 5), accepted=bool(better)))
        xs.append([float(v) for v in c])
        print("[%s] %2d/%d dof=%.3f sigma=%.3f %s" % (run_id, len(history), extra, y, sig,
                                                      "ACCEPT" if better else ""), flush=True)
        if better:
            x, f, sig = c, y, min(sig * 1.5, 0.25)
        else:
            sig = max(sig * 0.8, 0.005)
    ys = [h["dof"] or 0.0 for h in history]
    ib = int(np.argmax(ys))
    s = dict(run_id=run_id, mode="hill", brief=brief, budget=extra, seed=seed, template=t, bounds=bnd,
             best=history[ib], best_dof=ys[ib],
             best_so_far=[float(np.max(ys[:i + 1])) for i in range(len(ys))],
             history=history, x_unit=xs, wall_s=round(time.time() - t0, 1))
    (out / "summary.json").write_text(json.dumps(s, indent=1))
    return s, dict(sigma0=sigma, n_free=len(names), n_total=len(names))


def _menu(name):
    def get():
        import baselines.structural_arms as sa            # the menu of families the agent can build
        return sa.MENU[name]
    return get


SWITCH_FAMILIES = {"posts3": tpl.posts3_template, "harmonic": tpl.harmonic_template,
                   "loft3": lambda: tpl.loft_template(3),
                   "coax_post_bottom": _menu("coax_post_bottom"), "coax_post_top": _menu("coax_post_top"),
                   "offaxis_pin_bottom": _menu("offaxis_pin_bottom"), "offaxis_pin_top": _menu("offaxis_pin_top")}


def run_switch(base, family, extra, seed, run_id, out_dir):
    """Structural rule with no model: drop the baseline's family and spend every extra call on a
    fresh Bayesian optimization of ANOTHER fixed family (nothing is carried over from the baseline).
    The optimizer seed is 10 x seed + the baseline's seed, so each baseline gets its own draw."""
    t, b = tpl.for_brief(*SWITCH_FAMILIES[family](), base["brief"])
    oseed = 10 * seed + int(base["seed"])
    s = rb.optimize(t, b, base["brief"], extra, oseed, mode="bo", n_init=min(6, extra),
                    run_id=run_id, out_dir=out_dir, verbose=True)
    return s, dict(family=family, optimizer_seed=oseed, n_free=len(b), n_total=len(b))


def run_id_for(baseline, method, width, sigma, seed, family=None):
    tag = {"box": "box%02d" % round(100 * width), "sub": "sub%02d" % round(100 * width),
           "hill": "hill%02d" % round(100 * sigma), "switch": "sw%s" % family}[method]
    return "%s_local_%s_c%d" % (baseline, tag, seed), tag


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--baseline", required=True, help="run id under runs/ with summary.json")
    ap.add_argument("--method", choices=["box", "sub", "hill", "switch"], required=True)
    ap.add_argument("--width", type=float, default=0.2, help="box/sub: total box width as a fraction of each range")
    ap.add_argument("--sigma", type=float, default=0.05, help="hill: first step size in the unit cube")
    ap.add_argument("--family", choices=sorted(SWITCH_FAMILIES), help="switch: the family to move to")
    ap.add_argument("--extra", type=int, default=12, help="solver calls (same as the agent round)")
    ap.add_argument("--seed", type=int, default=100)
    ap.add_argument("--runs-from", default=None, help="runs/ folder holding the baseline (another worktree, "
                    "e.g. ..\\me295-dev\\runs for D1); results are always written under this repo's runs/")
    a = ap.parse_args()

    src = Path(a.runs_from) if a.runs_from else REPO / "runs"
    base = json.loads((src / a.baseline / "summary.json").read_text())
    rid, tag = run_id_for(a.baseline, a.method, a.width, a.sigma, a.seed, a.family)
    out = REPO / "runs" / rid
    if a.method == "hill":
        s, info = run_hill(base, a.sigma, a.extra, a.seed, rid, out)
    elif a.method == "switch":
        if not a.family:
            ap.error("--method switch needs --family")
        s, info = run_switch(base, a.family, a.extra, a.seed, rid, out)
    else:
        s, info = run_box(base, a.width, a.extra, a.seed, rid, out, subset=(a.method == "sub"))
    summ = dict(run_id=rid, baseline=a.baseline, method=a.method, tag=tag, seed=a.seed, extra=a.extra,
                brief=base["brief"], baseline_best_dof=base["best_dof"], best_dof=s["best_dof"],
                best=s["best"], best_so_far=s["best_so_far"],
                n_failed=sum(1 for h in s["history"] if not h["ok"]), wall_s=s["wall_s"], **info)
    (out / "local_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({k: summ[k] for k in ("run_id", "baseline_best_dof", "best_dof", "n_failed", "wall_s")}))


if __name__ == "__main__":
    main()
