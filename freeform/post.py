r"""post.py -- print tolerance of the designs a free-exploration round delivered.

    python -m freeform.post --run F1_free_s0 [--copies 6] [--jobs 3] [--top N]

A design's objective is one solve of one exact shape.  What a printed part would do is better
judged from copies of it with every dimension moved by about N(0, 0.15 mm), the size brief D6 uses
(baselines/open_post.py): each wall radius and centre of the scaled body, the body's height, and
every number of the metal (sizes directly, body-frame positions through the body's dimensions,
angles by tol / 30 mm).  A copy that does not pass the print check is drawn again.  Each copy is
then solved like any design (freeform/search.py:run_eval).  These calls are evaluation, not
search: they are never fed back to the agent.

Targets: the concepts of the round's decision plus the round's best design; with --top N (or for a
round without a decision) the best design of each of the N best structures.
Writes freeform/runs/<run>/robust.json; `python -m freeform.gallery --run <run>` shows it.
"""
from __future__ import annotations

import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from cavity.robust import TOL_MM

from . import design, evaluate as fe, search, spec as spec_mod

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
ANGLE_ARM_MM = 30.0
POS = {"rod": ("a", "b"), "plate": ("a", "b"), "bump": ("c",)}
LENGTHS = {"rod": ("ra", "rb"), "plate": ("width", "thick"), "bump": ("r",), "cut": ()}
ANGLES = {"plate": ("roll_deg",), "cut": ("tilt_deg", "toward_deg")}


def perturbed(written, rng, tol_mm=TOL_MM, tries=40):
    """A copy of a design (as written) with every dimension moved by about N(0, tol_mm), as a grid
    body at the scaled size with the repeats written out.  None if no copy passes the print check."""
    lay = design.layout(spec_mod.expand(written), fe.BRIEF["volume_mL"], rules=fe.BRIEF["print_rules"])
    fr, H = lay.frame, lay.tb.H
    for _ in range(tries):
        g = lambda: tol_mm * float(rng.standard_normal())            # noqa: E731
        body = json.loads(json.dumps(lay.body))
        body["height_mm"] = round(float(body["height_mm"]) + g(), 4)
        for st in body["stations"]:
            st["c"] = [round(float(v) + g(), 4) for v in st.get("c", [0.0, 0.0])]
            st["r"] = round(float(st["r"]) + g(), 4) if np.isscalar(st["r"]) else [round(float(v) + g(), 4) for v in st["r"]]
        metal = json.loads(json.dumps(lay.spec.get("metal", [])))
        for ft in metal:
            kind = ft["type"]
            for key in POS.get(kind, ()):
                t, rho, phi = (float(v) for v in ft[key])
                R, _ = fr._wall(phi, t * H)
                ft[key] = [round(t + g() / H, 4), round(max(rho + g() / R, 0.0), 4),
                           round((phi + float(np.degrees(g() / max(rho * R, 1.0)))) % 360.0, 4)]
            for key in LENGTHS.get(kind, ()):
                ft[key] = round(float(ft[key]) + g(), 4)
            for key in ANGLES.get(kind, ()):
                if key in ft:
                    ft[key] = round(float(ft[key]) + float(np.degrees(g() / ANGLE_ARM_MM)), 4)
            if kind == "cut":
                ft["t"] = round(min(max(float(ft["t"]) + g() / H, 0.0), 1.0), 4)
                ft["tilt_deg"] = round(min(max(float(ft["tilt_deg"]), 0.0), 75.0), 4)
        copy = dict(body=body, metal=metal)
        if search.printable(copy)[0]:
            return copy
    return None


def _copies(row, k_copies, seed, tol_mm, log, run_id, cache, pool):
    rng = np.random.default_rng([int(seed), 4242, int(row["eval_id"][:8], 16)])
    specs = [perturbed(row["spec"], rng, tol_mm) for _ in range(k_copies)]

    def solve(s):
        if s is None:
            return dict(ok=False, reason="no printable copy within tolerance")
        return search.run_eval(s, log, run_id + "_tol", cache=cache)
    rows = []
    for k, (s, res) in enumerate(zip(specs, pool.map(solve, specs))):
        sc = res.get("score") or {}
        rows.append(dict(k=k, ok=bool(res.get("ok")), reason=res.get("reason"), objective=sc.get("objective") if res.get("ok") else None,
                         nominal=sc.get("objective_nominal"), tracked=sc.get("n_trackable_windows"), eval_id=res.get("eval_id"),
                         n_dofs=(res.get("solver") or {}).get("n_dofs")))
    ys = [r["objective"] for r in rows if r["objective"] is not None]
    return dict(objective=row["dof"], structure=row.get("structure"), copies=rows, n_ok=len(ys),
                mean=round(float(np.mean(ys)), 3) if ys else None, sd=round(float(np.std(ys, ddof=1)), 3) if len(ys) > 1 else None,
                min=round(float(np.min(ys)), 3) if ys else None,
                mean_failed_as_zero=round(float(np.sum(ys)) / max(len(rows), 1), 3))


def tolerance_for_run(run, copies=6, jobs=3, top=None, tol_mm=TOL_MM, say=print):
    from . import gallery
    rdir = RUNS / run
    cons, _, led = gallery.concepts_of(rdir, top)
    targets = {h["eval_id"]: h for _, _, _, h in cons}
    solved = [h for h in led["history"] if h.get("dof") is not None]
    if solved:
        b = max(solved, key=lambda h: h["dof"])
        targets.setdefault(b["eval_id"], b)
    out = dict(run_id=run, tol_mm=tol_mm, copies=copies, designs={})
    if jobs > 1:
        os.environ["ME295_THREADS"] = str(max(2, (os.cpu_count() or 8) // (2 * jobs)))
    with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
        for eid, row in targets.items():
            r = _copies(row, copies, led.get("seed", 0), tol_mm, rdir / "tolerance_evals.jsonl", run, led.get("cache"), pool)
            out["designs"][eid] = r
            say("   %s (%.1f): copies %s" % (eid, row["dof"], [round(c["objective"], 1) if c["objective"] is not None else "failed" for c in r["copies"]]))
            (rdir / "robust.json.part").write_text(json.dumps(out, indent=1))
            (rdir / "robust.json.part").replace(rdir / "robust.json")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True)
    ap.add_argument("--copies", type=int, default=6)
    ap.add_argument("--jobs", type=int, default=3, help="copies solved at the same time")
    ap.add_argument("--top", type=int, default=None, help="the best design of the N best structures, not the agent's concepts")
    a = ap.parse_args()
    out = tolerance_for_run(a.run, a.copies, a.jobs, a.top)
    print(json.dumps({e: dict(objective=d["objective"], mean=d["mean"], min=d["min"], n_ok=d["n_ok"]) for e, d in out["designs"].items()}, indent=1))


if __name__ == "__main__":
    main()
