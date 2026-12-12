"""The no-agent arm of the free brief: its random designs are valid designs of the language."""
import json

import numpy as np

from freeform import arms, randarm, search, spec as spec_mod


class _AlwaysPrints:
    """A stand-in for search.Search: every design prints, nothing was seen."""

    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.seen = set()

    def printable(self, spec):
        return True

    def fresh(self, fam, x):
        return json.dumps(fam.spec(x), sort_keys=True) not in self.seen


def test_random_bodies_and_entries_are_in_the_language():
    rng = np.random.default_rng(3)
    ok = 0
    for _ in range(60):
        spec = {"body": randarm.draw_body(rng), "metal": []}
        for _ in range(int(rng.integers(0, 5))):
            spec["metal"].append(randarm.draw_entry(rng, spec["metal"]))
        assert all(m["type"] != "cut" for m in spec["metal"])
        try:
            fam = search.Family(spec)                     # every number inside the range the climb moves it in
        except ValueError:
            continue
        spec_mod.expand(fam.spec(fam.x0))                 # and it expands to what is built
        ok += 1
    assert ok >= 50


def test_random_design_keeps_the_drawn_number_of_entries():
    S = _AlwaysPrints(1)
    for n in (1, 4, 8):
        fam, x = randarm.random_design(S, n=n)
        assert len(fam.spec(x)["metal"]) == n          # every entry fits when everything prints
        assert fam.free.all()                             # the climb moves every number
    a = randarm.random_design(_AlwaysPrints(7))[0].spec(randarm.random_design(_AlwaysPrints(7))[1])
    b_fam, b_x = randarm.random_design(_AlwaysPrints(7))
    assert a == b_fam.spec(b_x)                           # seeded: a restarted run draws the same designs


def test_run_ids_and_report(tmp_path, monkeypatch):
    assert randarm.run_id_for(2) == "F1_rand_s2" and randarm.run_id_for(2, 6) == "F1_rand_s2_b6"

    def fake(name, bests, variant):
        d = tmp_path / name; d.mkdir()
        H = [dict(i=i + 1, call=i + 1, charged=True, ok=True, dof=v, nominal=v + 1, eval_id="e%s%d" % (name, i), structure="s%d" % (i % 3))
             for i, v in enumerate(bests)]
        (d / "ledger.json").write_text(json.dumps(dict(brief="F1", budget=len(bests), seed=0, variant=variant, history=H, free_fails=1)))
        (d / "summary.json").write_text("{}")
        best = max(H, key=lambda h: h["dof"])
        (d / "robust.json").write_text(json.dumps(dict(designs={best["eval_id"]: dict(mean=best["dof"] - 3, min=best["dof"] - 6,
                                                               copies=[dict(objective=best["dof"] - 3), dict(objective=None)])})))
    fake("F1_free_s0", [10.0, 30.0, 20.0], "full")
    fake("F1_rand_s0", [5.0, 12.0, 25.0], "rand")
    fake("F1_rand_s0_b6", [50.0], "rand")                 # a short check: not part of the comparison
    monkeypatch.setattr(arms, "RUNS", tmp_path)
    R = arms.rounds()
    assert set(R) == {("free", 0), ("rand", 0)}
    assert R[("free", 0)]["best"] == 30.0 and R[("rand", 0)]["sofar"] == [5.0, 12.0, 25.0]
    assert R[("rand", 0)]["mean"] == 22.0 and R[("rand", 0)]["n_fail"] == 1
