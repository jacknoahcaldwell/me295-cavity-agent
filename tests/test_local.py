"""Local-search control (trust-region BO around the incumbent): stays local, spends the budget, adapts the box."""
import json

import numpy as np

from baselines import run_baseline as rb
from cavity import template as tpl


def _setup(monkeypatch, peak):
    def fake_eval(spec, brief, log_path=None, run_tag=None):
        x = np.asarray(fake_eval.last_x)
        return dict(ok=True, eval_id=json.dumps(spec)[:12], seconds=0.0, cached=False,
                    score=dict(dof=float(50 - 100 * np.sum((x - peak) ** 2)), n_resolvable=10))
    monkeypatch.setattr(rb, "evaluate", fake_eval)
    real_inst = tpl.instantiate

    def inst(t, b, x):                       # remember which unit-cube point is being evaluated
        fake_eval.last_x = np.asarray(x, float)
        return real_inst(t, b, x)
    monkeypatch.setattr(rb.tpl, "instantiate", inst)
    return fake_eval


def test_trust_region_stays_near_incumbent_and_spends_budget(monkeypatch, tmp_path):
    t, b = tpl.for_brief(*tpl.FRUSTUM, "D0")
    d = len(tpl.free_names(t))
    rng = np.random.default_rng(0)
    warm_x = rb.make_sampler(t, b, "D0")(8, rng)
    inc = warm_x[3]
    _setup(monkeypatch, peak=np.clip(inc + 0.03, 0, 1))
    warm = [(list(x), (40.0 if i == 3 else 10.0)) for i, x in enumerate(warm_x)]
    s = rb.optimize(t, b, "D0", 12, 100, mode="bo", run_id="loc", out_dir=tmp_path / "loc", warm=warm,
                    trust=True, verbose=False)
    X = np.array(s["x_unit"])
    assert len(s["history"]) == 12 and X.shape == (12, d)
    # every proposal lies inside the largest box the rules allow around some incumbent (<= Lmax / 2 per axis)
    assert np.all(np.abs(X - inc).max(axis=1) <= rb.TRUST["Lmax"] / 2 + 1e-9)
    # the first proposal is inside the initial box
    assert np.abs(X[0] - inc).max() <= rb.TRUST["L0"] / 2 + 1e-9
    assert all(h["mode"] == "ei" and "tr_L" in h for h in s["history"])
    assert s["trust"]["Lmin"] <= s["trust"]["L"] <= s["trust"]["Lmax"]


def test_trust_region_needs_warm_data(tmp_path):
    t, b = tpl.for_brief(*tpl.FRUSTUM, "D0")
    try:
        rb.optimize(t, b, "D0", 2, 0, run_id="x", out_dir=tmp_path / "x", trust=True, verbose=False)
    except ValueError:
        return
    raise AssertionError("trust=True without warm data must raise")


def test_default_optimizer_unchanged(monkeypatch, tmp_path):
    """trust=None keeps the global BO exactly as before (no tr fields, random init when no warm data)."""
    t, b = tpl.for_brief(*tpl.FRUSTUM, "D0")
    _setup(monkeypatch, peak=np.full(len(tpl.free_names(t)), 0.5))
    s = rb.optimize(t, b, "D0", 3, 0, run_id="g", out_dir=tmp_path / "g", verbose=False)
    assert s["trust"] is None and all(h["mode"] == "random" and "tr_L" not in h for h in s["history"])
