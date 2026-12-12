"""Brief D5 (variable number of pins): print rules, the no-agent arms and the jitter score.
Logic tests with a fake objective; no solver call."""
import json

import numpy as np
import pytest

import baselines.run_baseline as rb
import baselines.varpins as vp
from cavity import robust, solid3d, template as tpl
from cavity.briefs import BRIEFS, print_rules

R5 = print_rules("D5")


def _pin(end="bottom", angle=0.0, r=3.0, L=20.0, rf=0.5):
    return {"type": "offaxis_post", "end": end, "r_frac": rf, "angle_deg": angle, "post_r": r, "post_len": L}


def _spec(pins):
    return {"family": "frustum", "params": {"r_bot": 22.0, "r_top": 20.0}, "features3d": pins}   # barrel ~100 mm


# ------------------------------------------------------------------------------ print rules
def test_default_audit_is_unchanged_and_d5_allows_six_pins():
    four = _spec([_pin(angle=a) for a in (0, 90, 180, 270)])
    with pytest.raises(ValueError, match="at most 3"):
        solid3d.audit(four, 150.0)
    assert solid3d.audit(four, 150.0, rules=R5)[3] == []
    seven = _spec([_pin(angle=a, r=2.0) for a in range(0, 350, 50)])
    with pytest.raises(ValueError, match="at most 6"):
        solid3d.audit(seven, 150.0, rules=R5)
    assert print_rules("D4") is None and BRIEFS["D5"]["max_dofs_3d"] > 260000


def test_slenderness_rule_only_under_d5():
    thin = _spec([_pin(r=1.5, L=40.0)])                       # length / diameter = 13.3
    assert solid3d.audit(thin, 150.0)[3] == []
    assert any("slender" in s for s in solid3d.audit(thin, 150.0, rules=R5)[3])
    assert solid3d.audit(_spec([_pin(r=2.0, L=40.0)]), 150.0, rules=R5)[3] == []


def test_facing_pins_keep_5mm_under_d5():
    half = 30.0
    for _ in range(6):                     # the body grows to keep the fluid volume, so the barrel depends on the pins
        facing = _spec([_pin("bottom", r=4.0, L=half), _pin("top", r=4.0, L=half)])
        posts = solid3d.audit(facing, 150.0)[1]
        gap = (posts[0]["y_top"] - posts[0]["y_bot"]) - 2 * half
        half += (gap - 3.5) / 2.0          # aim at tips 3.5 mm apart
    assert 2.0 < gap < 5.0
    assert solid3d.audit(facing, 150.0)[3] == []
    assert any("overlap" in s for s in solid3d.audit(facing, 150.0, rules=R5)[3])


# ------------------------------------------------------------------------- arms, fake objective
def _fake(monkeypatch):
    """Score = closeness of the body to a target plus a bonus per pin up to 4; diagnostics say that
    sector 2 and the top fifth are the worst places."""
    def fake_eval(spec, brief, log_path=None, run_tag=None):
        n = len(spec["features3d"])
        y = 30.0 - abs(spec["params"]["r_bot"] - 30.0) - abs(spec["params"]["r_top"] - 25.0) + 4.0 * min(n, 4) \
            + 0.01 * sum(f["post_len"] for f in spec["features3d"])
        return dict(ok=True, eval_id=json.dumps(spec)[-14:], seconds=0.0, cached=False,
                    score=dict(objective=y, n_resolvable=5),
                    diagnostics=dict(blob=dict(localizable_3d_by_60deg_sector=[.5, .4, .1, .6, .7, .3],
                                               localizable_3d_by_height_fifth=[.2, .5, .6, .4, .05])))
    monkeypatch.setattr(rb, "evaluate", fake_eval)


def test_to_spec_matches_the_three_pin_template():
    t, b = tpl.posts3_template()
    x = np.random.default_rng(1).random(14)
    assert json.dumps(vp.to_spec(vp.ENDS3, x)) == json.dumps(tpl.instantiate(t, b, x))


@pytest.mark.parametrize("arm", vp.ARMS)
def test_every_arm_spends_exactly_its_budget_on_printable_designs(monkeypatch, tmp_path, arm):
    _fake(monkeypatch)
    s = vp.run(arm, 3, budget=20, run_id="t_" + arm, out_dir=tmp_path / arm, explore=6)
    h = s["history"]
    assert len(h) == 20 and (tmp_path / arm / "summary.json").exists()
    assert len({json.dumps(x["spec"], sort_keys=True) for x in h}) == 20            # no design charged twice
    assert all(rb.feasible(x["spec"], "D5") and 1 <= x["n_pins"] <= 6 for x in h)   # real print audit
    assert s["best_dof"] == max(x["dof"] for x in h) and s["best_so_far"][-1] == s["best_dof"]
    if arm == "fixed3":
        assert all(x["ends"] == list(vp.ENDS3) for x in h)
    if arm == "randstruct":
        best_explored = max(h[:6], key=lambda x: x["dof"])
        assert all(x["ends"] == best_explored["ends"] for x in h[6:])                # the climb keeps the structure
        assert len({x["n_pins"] for x in h[:6]}) > 1
    if arm == "evo":
        assert any(x.get("phase") == "structure" for x in h) and any(x.get("phase") == "numbers" for x in h)
    if arm == "greedy":
        assert all(x["n_pins"] == 1 for x in h[:4]) and h[4]["phase"] == "add" and h[4]["n_pins"] == 2


def test_climb_moves_only_on_improvement(monkeypatch, tmp_path):
    _fake(monkeypatch)
    S = vp.Search("fixed3", 0, 15, "t_climb", tmp_path)
    e, x = vp.random_design(S, ends=vp.ENDS3)
    y, _ = S.evaluate(e, x, phase="explore")
    vp.climb(S, e, x, y, 14)
    f = y
    for h in S.history[1:]:
        assert h["accepted"] == (h["dof"] > f)
        f = max(f, h["dof"])


def test_same_seed_same_designs(monkeypatch, tmp_path):
    _fake(monkeypatch)
    a = vp.run("evo", 7, budget=12, run_id="t_a", out_dir=tmp_path / "a")
    b = vp.run("evo", 7, budget=12, run_id="t_b", out_dir=tmp_path / "b")
    assert [h["spec"] for h in a["history"]] == [h["spec"] for h in b["history"]]


def test_greedy_rule_puts_the_pin_where_localization_is_worst(monkeypatch, tmp_path):
    _fake(monkeypatch)
    S = vp.Search("greedy", 0, 10, "t_rule", tmp_path)
    e, x = vp.random_design(S, n=1)
    _, res = S.evaluate(e, x, phase="init")
    e2, x2, why = vp.add_by_rule(S, e, x, res)
    new = vp.to_spec(e2, x2)["features3d"][-1]
    assert why["sector"] == 2 and why["height_fifth"] == 4
    assert 120.0 <= new["angle_deg"] < 180.0 and new["end"] == "top"
    e3, x3, why3 = vp.add_by_rule(S, e, x, res, skip=1)            # that addition failed: next-worst place
    assert (why3["sector"], why3["height_fifth"]) != (2, 4)


def test_structure_moves_stay_printable_and_within_one_to_six_pins(monkeypatch, tmp_path):
    _fake(monkeypatch)
    S = vp.Search("evo", 5, 10, "t_moves", tmp_path)
    e, x = vp.random_design(S, n=3)
    seen = set()
    for _ in range(60):
        mv = vp.structure_move(S, e, x)
        assert mv is not None and 1 <= len(mv[0]) <= 6 and rb.feasible(vp.to_spec(mv[0], mv[1]), "D5")
        seen.add(mv[2])
        if 2 <= len(mv[0]) <= 5:
            e, x = mv[0], mv[1]
    assert seen == {"add", "remove", "flip", "move"}


# -------------------------------------------------------------------------- robustness scoring
def test_perturbed_copy_is_printable_and_close():
    rng = np.random.default_rng(0)
    spec = _spec([_pin("bottom", 10.0), _pin("top", 200.0, r=2.5, L=30.0), _pin("bottom", 120.0, rf=1.0)])
    posts = solid3d.audit(spec, 150.0, rules=R5)[1]
    for _ in range(5):
        c = robust.perturbed_spec(spec, "D5", rng, tol_mm=0.15)
        assert c is not None and rb.feasible(c, "D5") and "r_frac" not in c["features3d"][0]
        for p, q in zip(posts, solid3d.audit(c, 150.0, rules=R5)[1]):
            assert np.hypot(p["cx"] - q["cx"], p["cz"] - q["cz"]) < 1.2 and abs(p["r"] - q["r"]) < 0.8
        assert c != spec


def _write_fake_solve(cache, eid="0a1b2c3d4e5f6071"):
    """A tiny synthetic solved design in the cache format: 14 modes on a 3D lattice, 10 probe tips."""
    rng = np.random.default_rng(4)
    g = np.arange(-20.0, 20.1, 2.0)
    X, Y, Z = np.meshgrid(g, np.arange(-30.0, 30.1, 2.0), g, indexing="ij")
    pts = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
    pts = pts[np.hypot(pts[:, 0], pts[:, 2]) < 20.0]
    f = np.sort(np.concatenate([np.linspace(2.4, 5.6, 12), [3.31, 4.42]]))
    k = rng.uniform(0.03, 0.2, (len(f), 3)); ph = rng.uniform(0, 6.28, (len(f), 3))
    w = np.prod(np.sin(pts[None, :, :] * k[:, None, :] + ph[:, None, :]) ** 2, axis=2) + 0.02
    ang = np.radians(np.arange(0, 360, 36.0))
    axes = np.c_[-np.cos(ang), np.zeros(10), -np.sin(ang)]
    tips = np.c_[17 * np.cos(ang), np.linspace(-20, 20, 10), 17 * np.sin(ang)]
    E = rng.normal(0, 3e-3, (len(f), 10, 3)).astype(np.float32)
    cache.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache / (eid + "_w.npz"), pts_mm=pts.astype(np.float32), w=w.astype(np.float32),
                        freq_GHz=f, ymid=0.0, E_extra=E, probe_pts_mm=tips, probe_axes=axes)
    (cache / (eid + ".json")).write_text(json.dumps(dict(
        eval_id=eid, brief="D5", ok=True, spec=_spec([_pin()]), score=dict(objective=None))))
    return eid


def test_jitter_score_zero_sigma_is_the_nominal_score_and_is_repeatable(tmp_path):
    eid = _write_fake_solve(tmp_path)
    z = robust.jitter_score(eid, sigma=0.0, draws=3, cache_dir=tmp_path)
    assert z["min"] == z["max"] == z["mean"] == z["nominal"] and z["tracked_mean"] == z["tracked_nominal"]
    a = robust.jitter_score(eid, sigma=0.004, draws=6, cache_dir=tmp_path)
    b = robust.jitter_score(eid, sigma=0.004, draws=6, cache_dir=tmp_path)
    assert a == b and a["nominal"] == z["nominal"] and a["min"] <= a["mean"] <= a["max"]
