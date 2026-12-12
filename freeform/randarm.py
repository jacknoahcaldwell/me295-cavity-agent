r"""randarm.py -- the no-agent arm of the free brief: random free designs, then the hill climb.

    python -m freeform.randarm --seed 0                  -> freeform/runs/F1_rand_s0

The recipe of D6's `randgram` arm (baselines/openarms.py) in the free design space, with the same
evaluator, objective, charging rule and (1+1) climb as an agent round (freeform/search.py) and the
same number of charged calls (120):

  explore   a third of the calls (40; D6: 16 of 48) on random printable designs, each with its
            own random STRUCTURE;
  climb     the rest on the best of them, moving every number of the design as written;
  fill      calls a climb could not use (no printable neighbour left) go to new random designs.

A random design is written in the language the agent writes in (freeform/spec.py):

  body    height 60-130 mm; 1-4 radius knots of 16-34 mm; straight (0.4) or a centreline of 2-4
          points wandering by about 5 mm a step; 0-3 wall terms (lobes 0.6, ribs 0.2, dimple 0.2)
          with numbers drawn across the ranges the climb may move them in.  One body in ten is
          instead a raw grid (freeform.tube.random_tube, relief 10-30 %).  The body is scaled to
          the brief's volume like every design, so only its shape matters.
  metal   1-8 entries (uniform as drawn).  Each entry is a primitive of
          D6's random arm (the same draws: `baselines.openarms.draw_primitive`), without the tilted
          end cuts (a tilted end always fails the free brief's drain / air-trap rule); a rod,
          plate or bump is repeated 2-6 times with probability 0.2 (a ladder, a comb, a spiral).
          Every entry is redrawn (12 tries) until the design so far passes the free print check;
          a design that cannot take its next entry is used with the entries it has.

Nothing here was tuned on what the agent rounds found.  Afterwards: six print-tolerance copies of
the run's best design and a gallery page, as for a round.  A killed run started again replays its
solved designs from the cache (the draws are seeded).
"""
from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

import numpy as np

from baselines.openarms import draw_primitive

from . import search, tube

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
BUDGET = 120
MAX_ENTRIES = 8
TERM_P = (("lobes", 0.6), ("ribs", 0.2), ("dimple", 0.2))
N_TERMS_P = (0.25, 0.35, 0.25, 0.15)
P_GRID, P_STRAIGHT, P_REPEAT = 0.1, 0.4, 0.2
RAM_NEED_GB = float(os.environ.get("FREEFORM_RAM_GB", "8"))      # a solve is not started with less memory free than this
RAM_WAIT_S = 45 * 60


def wait_for_memory(need_gb=RAM_NEED_GB, wait_s=RAM_WAIT_S, say=print):
    """Other queues run on the same machine and the free evaluator has no memory gate of its own:
    hold a solve back while memory is short (at most wait_s, then go on anyway)."""
    import psutil
    t0 = time.time()
    while psutil.virtual_memory().available < need_gb * 2 ** 30 and time.time() - t0 < wait_s:
        if time.time() - t0 < 1:
            say("   waiting for memory: %.1f GB free, %.0f GB wanted" % (psutil.virtual_memory().available / 2 ** 30, need_gb))
        time.sleep(20)
    return time.time() - t0


def _u(rng, lo, hi):
    return round(float(rng.uniform(lo, hi)), 4)


def draw_term(rng):
    kind = TERM_P[int(rng.choice(len(TERM_P), p=[p for _, p in TERM_P]))][0]
    if kind == "lobes":
        return {"type": "lobes", "m": int(rng.integers(1, 6)), "amp": _u(rng, 0.03, 0.3), "phase_deg": _u(rng, 0.0, 360.0),
                "twist_deg": _u(rng, -360.0, 360.0)}
    if kind == "ribs":
        return {"type": "ribs", "n": int(rng.integers(1, 7)), "amp": _u(rng, 0.02, 0.15), "phase_deg": _u(rng, 0.0, 360.0)}
    return {"type": "dimple", "t": _u(rng, 0.1, 0.9), "phi_deg": _u(rng, 0.0, 360.0), "depth": _u(rng, -0.25, 0.3),
            "size_t": _u(rng, 0.08, 0.3), "size_deg": _u(rng, 20.0, 80.0)}


def draw_body(rng):
    """A random body as written: wall terms on radius and centre knots, or (one in ten) a raw grid."""
    if rng.random() < P_GRID:
        g = tube.random_tube(rng, level=float(rng.uniform(0.1, 0.3)))[0]
        return dict(kind="tube", height_mm=round(float(g["height_mm"]), 4),
                    stations=[dict(c=[round(float(v), 4) for v in st["c"]], r=[round(float(v), 4) for v in st["r"]])
                              for st in g["stations"]])
    b = {"kind": "tube", "height_mm": _u(rng, 60.0, 130.0)}
    k = int(rng.integers(1, 5))
    b["radius"] = _u(rng, 16.0, 34.0) if k == 1 else [_u(rng, 16.0, 34.0) for _ in range(k)]
    if rng.random() >= P_STRAIGHT:
        pts = [[0.0, 0.0]]
        for _ in range(int(rng.integers(1, 4))):
            pts.append([round(float(np.clip(pts[-1][j] + rng.normal(0.0, 5.0), -15.0, 15.0)), 4) for j in range(2)])
        b["centre"] = pts
    n = int(rng.choice(len(N_TERMS_P), p=N_TERMS_P))
    if n:
        b["terms"] = [draw_term(rng) for _ in range(n)]
    return b


def draw_entry(rng, metal):
    """One metal entry: a primitive of D6's random arm (no tilted end cut), sometimes repeated."""
    for _ in range(100):
        p = draw_primitive(rng, metal)
        if p["type"] != "cut":
            break
    else:
        raise RuntimeError("only cuts were drawn")
    if rng.random() < P_REPEAT:
        p["repeat"] = {"n": int(rng.integers(2, 7)), "dt": _u(rng, -0.15, 0.15), "dphi": _u(rng, -90.0, 90.0)}
    return p


def random_design(S, n=None, per_entry=12, restarts=200):
    """(family, point) of a printable random design not seen before in this run.  The number of
    metal entries is drawn first; the body is redrawn until it prints bare, then the entries are
    added one at a time, each redrawn until the design so far passes the print check.

    A print check takes 5-20 s here (D6's took a fraction of a second), so an entry gets 12 tries
    (D6: 40), and a design that cannot take its next entry is used with the entries it has (at
    least one) instead of being started again from a new body as in D6: a design drawn with 8
    entries took 6 minutes of checks to reach 7 and would have thrown them away.  The number of
    entries is therefore uniform in 1..8 only as drawn; crowded designs end up with fewer."""
    n = int(S.rng.integers(1, MAX_ENTRIES + 1)) if n is None else int(n)
    for _ in range(restarts):
        spec = {"body": draw_body(S.rng), "metal": []}
        try:
            search.Family(spec)                                    # every number inside its range?
        except ValueError:
            continue
        if not S.printable(spec):
            continue
        for _ in range(n):
            for _ in range(per_entry):
                cand = dict(spec, metal=spec["metal"] + [draw_entry(S.rng, spec["metal"])])
                try:
                    search.Family(cand)
                except ValueError:
                    continue
                if S.printable(cand):
                    spec = cand
                    break
            else:
                break
        if spec["metal"]:
            fam = search.Family(spec)
            if S.fresh(fam, fam.x0):
                return fam, fam.x0
    raise RuntimeError("no printable design in %d restarts" % restarts)


class _Saved(search.Search):
    """A Search that writes a round-style ledger after every evaluation (read by freeform.post,
    freeform.gallery, freeform.finish and the reports)."""
    params = None

    def evaluate(self, fam, x, **meta):
        wait_for_memory()
        out = super().evaluate(fam, x, by="rand", cmd=0, **meta)
        self.save()
        return out

    def save(self):
        led = dict(brief="F1", budget=self.budget, seed=self.seed, variant="rand", n_cmd=1, used=self.charged,
                   free_fails=self.free_fails, history=self.history, free_cmds={}, cache=str(self.cache) if self.cache else None,
                   arm=self.params)
        tmp = self.out / "ledger.json.part"
        tmp.write_text(json.dumps(led, indent=1))
        tmp.replace(self.out / "ledger.json")


def run_id_for(seed, budget=BUDGET):
    return "F1_rand_s%d%s" % (seed, "" if budget == BUDGET else "_b%d" % budget)


def run(seed, budget=BUDGET, explore=None, copies=6, jobs=3, say=print):
    rid = run_id_for(seed, budget)
    out = RUNS / rid
    if (out / "summary.json").exists():
        say("%s is finished already" % rid)
    else:
        n_explore = max(1, min(budget, int(explore) if explore else budget // 3))
        S = _Saved(rid, out, budget, seed, arm="rand")
        S.params = dict(arm="rand", explore=n_explore, max_entries=MAX_ENTRIES)
        def draw():
            t0, k0 = time.time(), len(S._printable)
            fam, x = random_design(S)
            say("   drew %s  (%d print checks, %.0f s)" % (fam.structure, len(S._printable) - k0, time.time() - t0))
            return fam, x
        while S.charged < n_explore:
            fam, x = draw()
            S.evaluate(fam, x, phase="explore")
        b = S.best
        if S.left > 0 and b is not None and b["y"] > 0:
            search.climb(S, b["fam"], b["x"], b["y"], S.left)
        while S.left > 0:
            fam, x = draw()
            S.evaluate(fam, x, phase="fill")
        (out / "summary.json").write_text(json.dumps(S.summary(S.params), indent=1))
    if copies > 0 and not (out / "robust.json").exists():
        from . import post
        post.tolerance_for_run(rid, copies=copies, jobs=jobs, top=1, say=say)
    from . import gallery
    gallery.gallery(rid, top=1)
    return rid


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--budget", type=int, default=BUDGET, help="charged solver calls")
    ap.add_argument("--explore", type=int, default=None, help="random designs before the climb (default: a third of the budget)")
    ap.add_argument("--copies", type=int, default=6, help="print-tolerance copies of the best design")
    ap.add_argument("--jobs", type=int, default=3, help="tolerance copies solved at the same time")
    a = ap.parse_args()
    rid = run(a.seed, a.budget, a.explore, a.copies, a.jobs)
    s = json.loads((RUNS / rid / "summary.json").read_text())
    print(json.dumps(dict(run_id=rid, best=s["best_dof"], nominal=s["best_nominal"], structure=(s.get("best") or {}).get("structure"),
                          failed=s["n_failed"], uncharged=s["n_free_fails"], wall_s=s["wall_s"])))


if __name__ == "__main__":
    main()
