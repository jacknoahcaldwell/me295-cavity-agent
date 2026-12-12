r"""varpins_post.py -- robustness of a finished search run (see cavity/robust.py).

For one run (any run folder with a summary.json in the optimizer format):

  jitter     every solved design of the run is rescored under frequency jitter (0.2 % rms per
             mode, 32 draws, the nominal probe pair kept).  No solver call, about 10 s per design.
  tolerance  the run's best design is re-solved as `--copies` print-tolerance copies (every
             dimension moved by N(0, 0.15 mm)).  These are solver calls, but they are evaluation,
             not search: the same for every arm and never fed back into a search.

    python -m baselines.varpins_post --run D5_evo_s0

Writes runs/<run>/robust.json (and runs/<run>/tolerance_evals.jsonl).
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

import baselines.run_baseline as rb
from cavity import robust
from cavity.forecast import objective

REPO = Path(__file__).resolve().parents[1]
EVAL_TIMEOUT_S = 30 * 60


def jitter_all(summary, sigma, draws, cache_dir=None):
    kw = dict(cache_dir=cache_dir) if cache_dir else {}
    rows, seen = [], set()
    for h in summary["history"]:
        if not h.get("ok") or not h.get("eval_id") or h["eval_id"] in seen:
            continue
        seen.add(h["eval_id"])
        try:
            r = robust.jitter_score(h["eval_id"], sigma=sigma, draws=draws, **kw)
        except (FileNotFoundError, KeyError, ValueError) as e:
            print("   jitter skipped for call %d (%s): %s" % (h["i"], h["eval_id"], e), flush=True)
            continue
        rows.append(dict(i=h["i"], n_pins=h.get("n_pins"), **r))
        print("   call %2d  nominal %6.2f  jitter mean %6.2f  p10 %6.2f" % (h["i"], r["nominal"], r["mean"], r["p10"]),
              flush=True)
    return rows


def tolerance(summary, run_id, out, copies, tol_mm):
    best = summary["best"]
    brief = summary["brief"]
    rng = np.random.default_rng([int(summary.get("seed", 0)), 4242])
    rows = []
    for k in range(copies):
        spec = robust.perturbed_spec(best["spec"], brief, rng, tol_mm=tol_mm)
        if spec is None:
            rows.append(dict(k=k, ok=False, reason="no printable copy within tolerance", objective=None))
            continue
        res = rb.evaluate_isolated(spec, brief, out / "tolerance_evals.jsonl", run_id + "_tol", fn=rb.evaluate,
                                   timeout_s=EVAL_TIMEOUT_S)
        y = objective(res.get("score") or {}) if res.get("ok") else None
        rows.append(dict(k=k, ok=bool(res.get("ok")), reason=res.get("reason"), objective=y, spec=spec,
                         eval_id=res.get("eval_id"), n_dofs=(res.get("solver") or {}).get("n_dofs")))
        print("   tolerance copy %d: %s" % (k, "%.2f" % y if y is not None else "FAILED %s" % res.get("reason")), flush=True)
    ys = [r["objective"] for r in rows if r["objective"] is not None]
    return dict(tol_mm=tol_mm, copies=rows, nominal=summary["best_dof"], n_ok=len(ys),
                mean=round(float(np.mean(ys)), 3) if ys else None, min=round(float(np.min(ys)), 3) if ys else None,
                # a failed copy counts as 0: a design whose neighbours do not mesh is not a safe design
                mean_failed_as_zero=round(float(np.sum(ys)) / max(len(rows), 1), 3))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True, help="run id under runs/")
    ap.add_argument("--sigma", type=float, default=robust.FREQ_SIGMA, help="relative frequency error per mode (rms)")
    ap.add_argument("--draws", type=int, default=32)
    ap.add_argument("--copies", type=int, default=4, help="print-tolerance copies of the best design (0 = skip)")
    ap.add_argument("--tol-mm", type=float, default=robust.TOL_MM)
    a = ap.parse_args()

    out = REPO / "runs" / a.run
    s = json.loads((out / "summary.json").read_text())
    t0 = time.time()
    rows = jitter_all(s, a.sigma, a.draws)
    by_i = {r["i"]: r for r in rows}
    best_i = s["best"]["i"]
    pick = max(rows, key=lambda r: r["mean"]) if rows else None        # the design a jitter-aware search would keep
    res = dict(run_id=a.run, arm=s.get("arm", s.get("mode")), seed=s.get("seed"), sigma=a.sigma, draws=a.draws,
               best_i=best_i, best_nominal=s["best_dof"], best_jitter=by_i.get(best_i),
               robust_pick=pick, designs=rows,
               tolerance=tolerance(s, a.run, out, a.copies, a.tol_mm) if a.copies > 0 and s["best_dof"] > 0 else None,
               wall_s=round(time.time() - t0, 1))
    (out / "robust.json").write_text(json.dumps(res, indent=1))
    bj, tl = res["best_jitter"] or {}, res["tolerance"] or {}
    print(json.dumps(dict(run=a.run, nominal=s["best_dof"], jitter_mean=bj.get("mean"), jitter_p10=bj.get("p10"),
                          robust_pick_i=pick["i"] if pick else None, robust_pick_mean=pick["mean"] if pick else None,
                          tolerance_mean=tl.get("mean"), tolerance_min=tl.get("min"))))


if __name__ == "__main__":
    main()
