r"""structural_arms.py -- no-agent arms that CAN change structure (the agent's real competitors).

Same protocol as an agent round: start from a baseline run (B frustum evaluations), then
spend E more solver calls.

  multi   Bayesian optimization across ALL menu families: one GP per family, and each call goes
          to the family whose GP offers the highest expected improvement (budget allocation
          across design sub-spaces, after Pelamatti et al. 2021).  Families with fewer than
          N_MIN points are sampled at random first.
  switch  random family switch: pick one non-frustum family from the menu uniformly at
          random, then Bayesian optimization inside it for all E calls.

The menu is exactly what the agent can build (agent/workspace docs): frustum, wall, coaxial
post (bottom / top), one off-axis pin (standing / hanging).

    python -m baselines.structural_arms --arm multi  --baseline D0_bo_frustum_s0 --extra 12
    python -m baselines.structural_arms --arm switch --baseline D0_bo_frustum_s0 --extra 12
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from baselines.gp_bo import GP, expected_improvement
from baselines.run_baseline import REPO, evaluate_isolated, make_sampler, optimize
from cavity import template as tpl
from cavity.evaluate import evaluate
from cavity.forecast import objective

V = [100.0, 250.0]
R = [12.0, 70.0]
MENU = {
    "frustum": ({"family": "frustum", "volume_mL": "$vol", "params": {"r_bot": "$r_bot", "r_top": "$r_top"}},
                {"vol": V, "r_bot": R, "r_top": R}),
    "wall4": ({"family": "wall", "volume_mL": "$vol", "params": {"knots": ["$k0", "$k1", "$k2", "$k3"]}},
              {"vol": V, "k0": R, "k1": R, "k2": R, "k3": R}),
    "coax_post_bottom": ({"family": "frustum", "volume_mL": "$vol", "params": {"r_bot": "$r_bot", "r_top": "$r_top"},
                          "features": [{"type": "coax_post", "end": "bottom", "post_r": "$pr", "post_len": "$pl"}]},
                         {"vol": V, "r_bot": R, "r_top": R, "pr": [4.0, 15.0], "pl": [10.0, 120.0]}),
    "coax_post_top": ({"family": "frustum", "volume_mL": "$vol", "params": {"r_bot": "$r_bot", "r_top": "$r_top"},
                       "features": [{"type": "coax_post", "end": "top", "post_r": "$pr", "post_len": "$pl"}]},
                      {"vol": V, "r_bot": R, "r_top": R, "pr": [4.0, 15.0], "pl": [10.0, 120.0]}),
    "offaxis_pin_bottom": ({"family": "frustum", "volume_mL": "$vol", "params": {"r_bot": "$r_bot", "r_top": "$r_top"},
                            "features3d": [{"type": "offaxis_post", "end": "bottom", "r_center": "$rc",
                                            "angle_deg": 0.0, "post_r": "$pr", "post_len": "$pl"}]},
                           {"vol": V, "r_bot": R, "r_top": R, "rc": [5.0, 40.0], "pr": [1.5, 8.0], "pl": [5.0, 120.0]}),
    "offaxis_pin_top": ({"family": "frustum", "volume_mL": "$vol", "params": {"r_bot": "$r_bot", "r_top": "$r_top"},
                         "features3d": [{"type": "offaxis_post", "end": "top", "r_center": "$rc",
                                         "angle_deg": 0.0, "post_r": "$pr", "post_len": "$pl"}]},
                        {"vol": V, "r_bot": R, "r_top": R, "rc": [5.0, 40.0], "pr": [1.5, 8.0], "pl": [5.0, 120.0]}),
}
MENU["loft3"] = tpl.loft_template(3)        # tier 3: fully non-symmetric (D2)
MENU["harmonic"] = tpl.harmonic_template()  # tier 3b: harmonic-perturbed cylinder (D3 comparison)
MENU["posts3"] = tpl.posts3_template()      # symmetric body + 3 off-axis posts (D3 comparison)
FIXED_VOLUME_ONLY = ("loft3", "harmonic", "posts3")     # no volume knob
N_MIN = 3


def brief_menu(brief):
    """The menu adapted to the brief: no volume knob for fixed-volume briefs, and lofts (which have
    no volume knob) only where the volume is fixed."""
    from cavity.briefs import BRIEFS
    fixed = "volume_range_mL" not in BRIEFS[brief]
    return {k: tpl.for_brief(t, b, brief) for k, (t, b) in MENU.items() if fixed or k not in FIXED_VOLUME_ONLY}


def run_multi(base, extra, seed, run_id, out_dir, menu=None):
    MENU_ = menu or brief_menu(base["brief"])
    rng = np.random.default_rng(seed)
    brief = base["brief"]
    data = {f: ([], []) for f in MENU_}                         # family -> (X unit, y)
    data["frustum"] = ([np.asarray(x, float) for x in base["x_unit"]],
                       [h["dof"] or 0.0 for h in base["history"]])
    samplers = {f: make_sampler(t, b, brief) for f, (t, b) in MENU_.items()}
    log = out_dir / "evals.jsonl"
    history, seen, charged = [], set(), 0
    best_all = max(data["frustum"][1])
    while charged < extra:
        cold = [f for f in MENU_ if len(data[f][1]) < N_MIN]
        if cold:
            fam = cold[int(rng.integers(len(cold)))]
            x = samplers[fam](1, rng)[0]; meta = dict(mode="random", ei=None)
        else:
            best_ei, fam, x = -1.0, None, None
            for f in MENU_:
                C = samplers[f](300, rng)
                gp = GP().fit(np.array(data[f][0]), np.array(data[f][1]))
                mu, sd = gp.predict(C)
                ei = expected_improvement(mu, sd, best_all)
                j = int(np.argmax(ei))
                if ei[j] > best_ei:
                    best_ei, fam, x = float(ei[j]), f, C[j]
            meta = dict(mode="ei", ei=best_ei)
        spec = tpl.instantiate(MENU_[fam][0], MENU_[fam][1], x)
        key = json.dumps(spec, sort_keys=True)
        if key in seen:
            continue
        seen.add(key)
        res = evaluate_isolated(spec, brief, log, run_id, fn=evaluate)
        charged += 1
        sc = res.get("score") or {}
        obj = objective(sc) if res.get("ok") else 0.0
        data[fam][0].append(np.asarray(x, float)); data[fam][1].append(obj)
        best_all = max(best_all, obj)
        history.append(dict(i=charged, family=fam, spec=spec, ok=res.get("ok"), reason=res.get("reason"),
                            dof=objective(sc) if res.get("ok") else None, n_resolvable=sc.get("n_resolvable"),
                            eval_id=res.get("eval_id"), seconds=res.get("seconds"), **meta))
        print("[%s] %2d/%d %-18s dof=%.3f best=%.3f" % (run_id, charged, extra, fam, obj, best_all), flush=True)
    return history


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=["multi", "switch"], required=True)
    ap.add_argument("--baseline", required=True)
    ap.add_argument("--extra", type=int, default=12)
    ap.add_argument("--seed", type=int, default=200)
    a = ap.parse_args()
    base = json.loads((REPO / "runs" / a.baseline / "summary.json").read_text())
    run_id = "%s_%s" % (a.baseline, a.arm)
    out_dir = REPO / "runs" / run_id
    out_dir.mkdir(parents=True, exist_ok=True)
    menu = brief_menu(base["brief"])
    t0 = time.time()
    # one independent seed per baseline (seed 0 keeps a.seed, so its results are unchanged).
    # Before 2026-11-15 every baseline used a.seed, so the s1/s2 arms repeated s0's proposals.
    seed = a.seed + int(base["seed"])
    if a.arm == "multi":
        history = run_multi(base, a.extra, seed, run_id, out_dir, menu)
        family = "multi"
    else:
        rng = np.random.default_rng(a.seed + int(base["seed"]))
        others = [f for f in menu if f != "frustum"]
        family = others[int(rng.integers(len(others)))]
        t, b = menu[family]
        s = optimize(t, b, base["brief"], a.extra, seed, mode="bo", run_id=run_id, out_dir=out_dir)
        history = [dict(h, family=family) for h in s["history"]]
    ys = [h["dof"] or 0.0 for h in history]
    ib = int(np.argmax(ys))
    summary = dict(run_id=run_id, arm=a.arm, baseline=a.baseline, extra=a.extra, family=family,
                   baseline_best_dof=base["best_dof"], best=history[ib], best_dof=ys[ib],
                   families_used={f: sum(1 for h in history if h["family"] == f) for f in MENU},
                   history=history, wall_s=round(time.time() - t0, 1))
    (out_dir / "arm_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: summary[k] for k in ("run_id", "family", "baseline_best_dof", "best_dof", "families_used")}))


if __name__ == "__main__":
    main()
