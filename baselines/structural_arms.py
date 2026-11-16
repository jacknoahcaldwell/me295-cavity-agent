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
from baselines.run_baseline import REPO, make_sampler, optimize
from cavity import template as tpl
from cavity.evaluate import evaluate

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
N_MIN = 3


_CHILD = ("import json,sys; from pathlib import Path; from cavity.evaluate import evaluate; "
          "a=json.loads(sys.argv[1]); r=evaluate(a['spec'], a['brief'], log_path=Path(a['log']), run_tag=a['tag']); "
          "print('@@RESULT@@'+json.dumps(r, default=str))")


EVAL_TIMEOUT_S = 20 * 60     # normal solves take 1-9 min; a looping mesher is killed and scored as failed


def evaluate_isolated(spec, brief, log, run_id, fn=None):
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
    try:
        out, _ = p.communicate(timeout=EVAL_TIMEOUT_S)
        reason = "solver process crashed (exit %d)" % p.returncode
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)  # venv shim + interpreter
        p.communicate()
        out, reason = "", "solver timed out after %d min (killed)" % (EVAL_TIMEOUT_S // 60)
    for line in reversed(out.splitlines()):
        if line.startswith("@@RESULT@@"):
            return json.loads(line[len("@@RESULT@@"):])
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(dict(ok=False, reason=reason, spec=spec, brief=brief, run_tag=run_id)) + "\n")
    print("   " + reason, flush=True)
    return dict(ok=False, reason=reason)


def run_multi(base, extra, seed, run_id, out_dir, menu=None):
    MENU_ = menu or MENU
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
        obj = float(sc.get("dof", 0.0)) if res.get("ok") else 0.0
        data[fam][0].append(np.asarray(x, float)); data[fam][1].append(obj)
        best_all = max(best_all, obj)
        history.append(dict(i=charged, family=fam, spec=spec, ok=res.get("ok"), reason=res.get("reason"),
                            dof=sc.get("dof"), n_resolvable=sc.get("n_resolvable"),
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
    menu = {k: tpl.for_brief(t, b, base["brief"]) for k, (t, b) in MENU.items()}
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
