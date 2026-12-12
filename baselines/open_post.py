r"""open_post.py -- print tolerance of a finished D6 run's best design.

In brief D6 the frequency-jitter score is the objective itself (computed at every evaluation), so
the only robustness step left for after the search is the one that needs solver calls: the run's
best design is re-solved as `--copies` print-tolerance copies, every dimension moved by about
N(0, 0.15 mm).  These calls are evaluation, not search: the same for every arm, never fed back.

    python -m baselines.open_post --run D6_randgram_s0

Writes runs/<run>/robust.json (and runs/<run>/tolerance_evals.jsonl).
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

import baselines.openarms as oa
from cavity import open3d
from cavity.briefs import brief_volume, print_rules
from cavity.forecast import objective
from cavity.robust import TOL_MM

REPO = Path(__file__).resolve().parents[1]
ANGLE_ARM_MM = 30.0          # a tilt / roll angle moves by tol / this (about 0.3 deg at 0.15 mm)


def perturbed_open(spec, brief, rng, tol_mm=TOL_MM, tries=60):
    """A copy of an open design with every number moved by the equivalent of N(0, tol_mm): radii
    and sizes directly, body-frame coordinates through the body's own dimensions.  Redrawn until
    the copy passes the print check; None if none does."""
    lay = open3d.layout(spec, brief_volume(spec, brief), print_rules(brief), check=False)
    fr = open3d.Frame(lay.prof)
    fam = oa.Free(spec)
    base = fam.spec(fam.x0)
    for _ in range(tries):
        s = json.loads(json.dumps(base))
        for where, _, _ in fam.slots:
            obj = s
            for k in where[:-1]:
                obj = obj[k]
            v, last, d = float(obj[where[-1]]), where[-1], tol_mm * float(rng.standard_normal())
            if where[0] == "metal" and isinstance(last, int):          # a body-frame coordinate [t, rho, phi]
                t, rho = float(obj[0]), float(obj[1])
                R = float(fr.wall_r(fr.y_bot + t * fr.H))
                v += d / fr.H if last == 0 else d / R if last == 1 else float(np.degrees(d / max(rho * R, 1.0)))
            elif last == "t":                                          # a cut's height
                v += d / fr.H
            elif str(last).endswith("_deg"):
                v += float(np.degrees(d / ANGLE_ARM_MM))
            else:                                                      # a length in mm
                v += d
            obj[where[-1]] = round(v, 4)
        if oa.printable(s, brief):
            return s
    return None


def tolerance(summary, run_id, out, copies, tol_mm):
    best, brief = summary["best"], summary["brief"]
    rng = np.random.default_rng([int(summary.get("seed", 0)), 4242])
    rows = []
    for k in range(copies):
        spec = perturbed_open(best["spec"], brief, rng, tol_mm=tol_mm)
        if spec is None:
            rows.append(dict(k=k, ok=False, reason="no printable copy within tolerance", objective=None))
            continue
        res = oa.run_eval(spec, brief, out / "tolerance_evals.jsonl", run_id + "_tol")
        y = objective(res.get("score") or {}) if res.get("ok") else None
        rows.append(dict(k=k, ok=bool(res.get("ok")), reason=res.get("reason"), objective=y,
                         nominal=(res.get("score") or {}).get("objective_nominal"), spec=spec,
                         eval_id=res.get("eval_id"), n_dofs=(res.get("solver") or {}).get("n_dofs")))
        print("   tolerance copy %d: %s" % (k, "%.2f" % y if y is not None else "FAILED %s" % res.get("reason")), flush=True)
    ys = [r["objective"] for r in rows if r["objective"] is not None]
    return dict(tol_mm=tol_mm, copies=rows, design=summary["best_dof"], n_ok=len(ys),
                mean=round(float(np.mean(ys)), 3) if ys else None, min=round(float(np.min(ys)), 3) if ys else None,
                # a failed copy counts as 0: a design whose neighbours do not mesh is not a safe design
                mean_failed_as_zero=round(float(np.sum(ys)) / max(len(rows), 1), 3))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True, help="run id under runs/")
    ap.add_argument("--copies", type=int, default=4, help="print-tolerance copies of the best design")
    ap.add_argument("--tol-mm", type=float, default=TOL_MM)
    a = ap.parse_args()
    out = REPO / "runs" / a.run
    s = json.loads((out / "summary.json").read_text())
    t0 = time.time()
    res = dict(run_id=a.run, arm=s.get("arm"), seed=s.get("seed"), best_i=s["best"]["i"], best=s["best_dof"],
               best_nominal=s.get("best_nominal"),
               tolerance=tolerance(s, a.run, out, a.copies, a.tol_mm) if a.copies > 0 and s["best_dof"] > 0 else None,
               wall_s=round(time.time() - t0, 1))
    (out / "robust.json").write_text(json.dumps(res, indent=1))
    tl = res["tolerance"] or {}
    print(json.dumps(dict(run=a.run, best=s["best_dof"], tolerance_mean=tl.get("mean"), tolerance_min=tl.get("min"))))


if __name__ == "__main__":
    main()
