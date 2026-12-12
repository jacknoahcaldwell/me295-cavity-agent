r"""open_finish.py -- brief D6, finishing stage: one long hill climb from a design that a 48-call
run (any arm, agent or not) already found.

    python -m baselines.open_finish --from D6_randgram_s4 --calls 120
    python -m baselines.open_finish --from D6_agent_s1 --eval-id be96473771188785 --calls 120
    python -m baselines.open_finish --from D6_agent_s2 --without 4 --calls 120      (start without primitive 4)

This is NOT part of the 48-call comparison of the arms: it is the step after it, "turn the
optimizer loose on the structures worth it", and its runs have their own names
(runs/D6_finish_<source>_c<calls>).  Same evaluator, same objective (jitter mean), same (1+1) hill
climb and the same charging rule as baselines/openarms.py; the structure never changes.

The first call re-evaluates the starting design (from the cache, so it costs seconds), the rest
climb.  A run that is killed and started again replays its solved designs from the cache.
`--without` drops primitives by index before starting: for a design whose solved cavity lacked a
primitive (analysis/dropped_prims.py), that is the design as it was actually solved.
Afterwards: python -m baselines.open_post --run <run id> --copies 10   (print-tolerance copies).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import baselines.openarms as oa

REPO = Path(__file__).resolve().parents[1]
ARM = "finish"


def source_design(run, eval_id=None, runs=None):
    """(history row of the design to start from, the run's seed).  Default: the run's best."""
    d = Path(runs or REPO / "runs") / run
    for name in ("summary.json", "ledger.json"):                  # a finished run, or an agent round still open
        p = d / name
        if p.exists():
            j = json.loads(p.read_text())
            H = [h for h in j["history"] if h.get("dof") is not None]
            if eval_id:
                H = [h for h in H if h.get("eval_id") == eval_id]
            if not H:
                raise SystemExit("%s has no solved design%s" % (run, " with eval_id %s" % eval_id if eval_id else ""))
            return max(H, key=lambda h: h["dof"]), int(j.get("seed", 0))
    raise SystemExit("no summary.json or ledger.json in %s" % d)


def run_id_for(run, calls, eval_id=None, without=()):
    tail = run[len(oa.BRIEF) + 1:] if run.startswith(oa.BRIEF + "_") else run
    return "%s_%s_%s%s%s_c%d" % (oa.BRIEF, ARM, tail, "_e" + eval_id[:6] if eval_id else "",
                                 "_w" + "".join(str(i) for i in without) if without else "", calls)


def run(src_run, calls, eval_id=None, without=(), seed=0, run_id=None, out_dir=None, runs=None):
    row, _ = source_design(src_run, eval_id, runs)
    spec = json.loads(json.dumps(row["spec"]))
    if without:
        bad = [i for i in without if not 0 <= i < len(spec.get("metal", []))]
        if bad:
            raise SystemExit("--without: the design has no primitive %s" % bad)
        spec["metal"] = [m for i, m in enumerate(spec["metal"]) if i not in set(without)]
    run_id = run_id or run_id_for(src_run, calls, eval_id, without)
    S = oa.Search(ARM, seed, calls, run_id, out_dir or REPO / "runs" / run_id)
    fam = oa.Free(spec)
    y0, res, _ = S.evaluate(fam, fam.x0, phase="start")
    if not res.get("ok"):
        raise SystemExit("the starting design did not solve: %s" % res.get("reason"))
    _, y, sig, done = oa.climb(S, fam, fam.x0, y0, calls - 1)
    s = S.summary(dict(source_run=src_run, source_eval_id=row.get("eval_id"), source_objective=row["dof"],
                       without=list(without), start_objective=y0, calls=calls, climb_calls=done, final_sigma=sig))
    (S.out / "summary.json").write_text(json.dumps(s, indent=1))
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="src", required=True, help="run id under runs/ whose design to climb")
    ap.add_argument("--eval-id", default=None, help="a design of that run other than its best")
    ap.add_argument("--without", default="", help="primitive indices to leave out, e.g. 4 or 4,6")
    ap.add_argument("--calls", type=int, default=120, help="charged solver calls, the starting design included")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--run-id", default=None)
    a = ap.parse_args()
    wo = tuple(int(x) for x in a.without.split(",") if x.strip())
    s = run(a.src, a.calls, a.eval_id, wo, a.seed, a.run_id)
    print(json.dumps(dict(run_id=s["run_id"], start=s["params"]["start_objective"], best_dof=s["best_dof"],
                          best_nominal=s["best_nominal"], kept=sum(1 for h in s["history"] if h.get("accepted")),
                          n_failed=s["n_failed"], n_free_fails=s["n_free_fails"], wall_s=s["wall_s"])))


if __name__ == "__main__":
    main()
