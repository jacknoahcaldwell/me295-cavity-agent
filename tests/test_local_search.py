"""Logic tests of the local no-agent controls with a fake objective (no solver)."""
import json

import numpy as np

import baselines.local_search as ls
import baselines.run_baseline as rb
from cavity import template as tpl


def _base(monkeypatch, n=8):
    """A fake finished posts3 baseline on D4, scored by closeness to a hidden optimum."""
    t, b = tpl.for_brief(*tpl.posts3_template(), "D4")
    names = tpl.free_names(t)
    target = np.linspace(0.3, 0.7, len(names))

    def fake_eval(spec, brief, log_path=None, run_tag=None):
        flat = [spec["params"]["r_bot"], spec["params"]["r_top"]] + \
               [f[k] for f in spec["features3d"] for k in ("r_frac", "angle_deg", "post_r", "post_len")]
        x = np.array([(v - b[nm][0]) / (b[nm][1] - b[nm][0]) for v, nm in zip(flat, names)])
        return dict(ok=True, eval_id=json.dumps(spec)[:12], seconds=0.0, cached=False,
                    score=dict(objective=50.0 - 40.0 * float(np.abs(x - target).mean()), n_resolvable=10))
    monkeypatch.setattr(rb, "evaluate", fake_eval)
    monkeypatch.setattr(rb, "feasible", lambda spec, brief: True)
    rng = np.random.default_rng(3)
    xs = rng.random((n, len(names)))
    hist = []
    for i, x in enumerate(xs):
        spec = tpl.instantiate(t, b, x)
        hist.append(dict(i=i + 1, spec=spec, ok=True, dof=fake_eval(spec, "D4")["score"]["objective"]))
    best = max(hist, key=lambda h: h["dof"])
    return dict(brief="D4", seed=0, template=t, bounds=b, history=hist, x_unit=[list(x) for x in xs],
                best=best, best_dof=best["dof"], budget=n), names


def test_box_bounds_contain_incumbent_and_stay_inside():
    b = {"a": [10.0, 20.0], "b": [0.0, 360.0], "c": [1.0, 2.0]}
    nb = ls.box_bounds(b, ["a", "b", "c"], [0.5, 0.02, 1.0], 0.2)
    assert nb["a"] == [14.0, 16.0]                       # centred
    assert nb["b"] == [0.0, 72.0]                        # shifted off the lower bound, width kept
    assert nb["c"] == [1.8, 2.0]                         # shifted off the upper bound
    for n, x in zip("abc", [0.5, 0.02, 1.0]):
        v = b[n][0] + x * (b[n][1] - b[n][0])
        assert nb[n][0] <= v <= nb[n][1] and b[n][0] <= nb[n][0] < nb[n][1] <= b[n][1]


def test_incumbent_matches_best_spec(monkeypatch):
    base, _ = _base(monkeypatch)
    x, spec, dof = ls.incumbent(base)
    assert spec == base["best"]["spec"] and dof == base["best_dof"]


def test_box_run_stays_in_box_and_spends_budget(monkeypatch, tmp_path):
    base, names = _base(monkeypatch)
    s, info = ls.run_box(base, 0.2, 12, 100, "t_box", tmp_path / "box")
    assert len(s["history"]) == 12 and info["n_free"] == len(names)
    x_star, _, _ = ls.incumbent(base)
    for h in s["history"]:
        flat = [h["spec"]["params"]["r_bot"], h["spec"]["params"]["r_top"]] + \
               [f[k] for f in h["spec"]["features3d"] for k in ("r_frac", "angle_deg", "post_r", "post_len")]
        for v, n in zip(flat, names):
            assert info["bounds"][n][0] - 1e-3 <= v <= info["bounds"][n][1] + 1e-3


def test_sub_run_freezes_half_at_the_incumbent(monkeypatch, tmp_path):
    base, names = _base(monkeypatch)
    s, info = ls.run_box(base, 0.4, 12, 100, "t_sub", tmp_path / "sub", subset=True)
    assert info["n_free"] == (len(names) + 1) // 2
    frozen = [n for n in names if n not in info["free"]]
    _, best_spec, _ = ls.incumbent(base)

    def flat(spec):
        return dict(zip(names, [spec["params"]["r_bot"], spec["params"]["r_top"]] +
                        [f[k] for f in spec["features3d"] for k in ("r_frac", "angle_deg", "post_r", "post_len")]))
    for h in s["history"]:
        for n in frozen:
            assert flat(h["spec"])[n] == flat(best_spec)[n]
    # the same seed frees the same half (reproducible), another seed a different one
    _, info2 = ls.run_box(base, 0.4, 2, 100, "t_sub2", tmp_path / "sub2", subset=True)
    _, info3 = ls.run_box(base, 0.4, 2, 101, "t_sub3", tmp_path / "sub3", subset=True)
    assert info2["free"] == info["free"] and info3["free"] != info["free"]


def test_hill_only_moves_on_improvement(monkeypatch, tmp_path):
    base, names = _base(monkeypatch)
    s, info = ls.run_hill(base, 0.05, 12, 100, "t_hill", tmp_path / "hill")
    assert len(s["history"]) == 12
    f = base["best_dof"]
    for h in s["history"]:
        assert h["accepted"] == (h["dof"] > f)
        f = max(f, h["dof"])
    assert s["best_dof"] == max(h["dof"] for h in s["history"])
    assert (tmp_path / "hill" / "summary.json").exists()
