r"""finish.py -- one long hill climb from a design that a free-exploration round found, then
print-tolerance copies of the result.  No model.

    python -m freeform.finish --from F1_free_s0 --calls 250 --free metal
    python -m freeform.finish --from F1_free_s0 --eval-id 8bf6309d21db0dd1 --calls 250 --free all

The counterpart of baselines/open_finish.py for free designs: the same evaluator, objective, charging
rule and (1+1) climb as the round itself (freeform/search.py); the structure never changes.
`--free` chooses which numbers move: `all`, or selectors joined by `+` as the round's tool takes
them (`metal`, `body.terms`, `metal[0].b`, ...).  The first call re-evaluates the starting design
(from the cache), the rest climb.  A run that is killed and started again replays its solved designs
from the cache.  Run folder: freeform/runs/F1_finish_<round tail>_<eval id>_<what moves>_c<calls>,
with a ledger like a round's, so `freeform.post` and `freeform.gallery` read it.  Not part of any
comparison: it is the "turn the optimizer loose on what the agent found" step.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import search

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"


def source(run, eval_id=None):
    """The history row to start from: the round's best, or the named design."""
    led = json.loads((RUNS / run / "ledger.json").read_text())
    H = [h for h in led["history"] if h.get("dof") is not None]
    if eval_id:
        H = [h for h in H if (h.get("eval_id") or "").startswith(eval_id)]
    if not H:
        raise SystemExit("%s has no solved design%s" % (run, " with eval_id %s" % eval_id if eval_id else ""))
    return max(H, key=lambda h: h["dof"])


def tag_of(free):
    return "all" if not free else "".join(ch if ch.isalnum() else "-" for ch in "+".join(free)).strip("-")[:40]


def run_id_for(run, row, free, calls):
    tail = run[len("F1_"):] if run.startswith("F1_") else run
    return "F1_finish_%s_%s_%s_c%d" % (tail.replace("free_", ""), row["eval_id"][:8], tag_of(free), calls)


class _Saved(search.Search):
    """A Search that writes a round-style ledger after every evaluation."""

    def evaluate(self, fam, x, **meta):
        out = super().evaluate(fam, x, by="finish", cmd=0, **meta)
        self.save()
        return out

    def save(self):
        led = dict(brief="F1", budget=self.budget, seed=self.seed, variant="finish", n_cmd=1, used=self.charged,
                   free_fails=self.free_fails, history=self.history, free_cmds={}, cache=str(self.cache) if self.cache else None,
                   source=self.source)
        tmp = self.out / "ledger.json.part"
        tmp.write_text(json.dumps(led, indent=1))
        tmp.replace(self.out / "ledger.json")


def auto_free(row):
    """What a climb should move when nobody chose: the metal if the design has any (in the first
    round only climbs of the metal kept steps; climbs of every number kept none), else everything."""
    return ["metal"] if (row["spec"].get("metal") or []) else None


def run(src_run, calls, eval_id=None, free=None, seed=0, copies=10, jobs=3, say=print):
    row = source(src_run, eval_id)
    if free == ["auto"]:
        free = auto_free(row)
    rid = run_id_for(src_run, row, free, calls)
    out = RUNS / rid
    if (out / "summary.json").exists():
        say("%s is finished already" % rid)
    else:
        S = _Saved(rid, out, calls, seed, arm="finish")
        S.source = dict(run=src_run, eval_id=row["eval_id"], objective=row["dof"], free=free or "all")
        fam = search.Family(row["spec"], free=free)
        y0, res, _ = S.evaluate(fam, fam.x0, phase="start")
        if not res.get("ok"):
            raise SystemExit("the starting design did not solve: %s" % res.get("reason"))
        search.climb(S, fam, fam.x0, y0, calls - 1)
        s = S.summary(dict(S.source, start_objective=y0, moved=[n for n, f in zip(fam.names, fam.free) if f]))
        (out / "summary.json").write_text(json.dumps(s, indent=1))
    if copies > 0 and not (out / "robust.json").exists():
        from . import post
        post.tolerance_for_run(rid, copies=copies, jobs=jobs, top=1, say=say)
    from . import gallery
    gallery.gallery(rid, top=1)
    return rid


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="src", required=True, help="round folder under freeform/runs whose design to climb")
    ap.add_argument("--eval-id", default=None, help="a design of that round other than its best (a prefix is enough)")
    ap.add_argument("--free", default="all", help="what moves: all, auto (the metal if there is any, else all), or selectors "
                    "joined by + (metal, body.terms, metal[0].b, ...)")
    ap.add_argument("--calls", type=int, default=250, help="charged solver calls, the starting design included")
    ap.add_argument("--copies", type=int, default=10, help="print-tolerance copies of the result")
    ap.add_argument("--jobs", type=int, default=3, help="tolerance copies solved at the same time")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    free = None if a.free in ("", "all") else [x for x in a.free.split("+") if x.strip()]
    rid = run(a.src, a.calls, a.eval_id, free, a.seed, a.copies, a.jobs)
    s = json.loads((RUNS / rid / "summary.json").read_text())
    rb = json.loads((RUNS / rid / "robust.json").read_text()) if (RUNS / rid / "robust.json").exists() else {}
    d = (rb.get("designs") or {}).get((s.get("best") or {}).get("eval_id")) or {}
    print(json.dumps(dict(run_id=rid, start=s["params"].get("start_objective"), best=s["best_dof"], nominal=s["best_nominal"],
                          kept=sum(1 for h in s["history"] if h.get("accepted")), failed=s["n_failed"], uncharged=s["n_free_fails"],
                          copies_mean=d.get("mean"), copies_min=d.get("min"))))


if __name__ == "__main__":
    main()
