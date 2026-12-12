"""Brief D6, step 3: the no-agent arms, the charging rule, the jitter objective and the exact lattice.
Logic tests with a fake objective and a fake print check unless a test says otherwise; no solver call."""
import json

import numpy as np
import pytest

import baselines.open_post as post
import baselines.openarms as oa
from cavity import localize, open3d, predict, robust
from cavity.briefs import BRIEFS, print_rules

R6 = print_rules("D6")
MIXED = {"family": "frustum", "params": {"r_bot": 30.0, "r_top": 24.0},
         "metal": [{"type": "rod", "a": [0.0, 0.5, 20.0], "b": [0.45, 0.4, 35.0], "ra": 3.5, "rb": 2.5},
                   {"type": "plate", "a": [0.25, 1.1, 200.0], "b": [0.6, 1.1, 200.0], "width": 21.0, "thick": 3.0,
                    "roll_deg": 0.0},
                   {"type": "cut", "end": "bottom", "t": 0.08, "tilt_deg": 20.0, "toward_deg": 90.0},
                   {"type": "bump", "c": [0.5, 1.0, 120.0], "r": 6.0}]}


# ------------------------------------------------------------------------ designs as numbers
def test_free_round_trip_and_ranges():
    fam = oa.Free(MIXED)
    assert fam.n == 2 + 8 + 9 + 3 + 4 and fam.kinds == ["rod", "plate", "cut", "bump"]
    assert fam.spec(fam.x0) == MIXED
    assert np.all((fam.x0 >= 0) & (fam.x0 <= 1)) and fam.wrap.sum() == 2 + 3 + 1 + 1
    moved = fam.spec(oa.step(np.random.default_rng(0), fam.x0, 0.05, fam.wrap))
    assert [m["type"] for m in moved["metal"]] == fam.kinds and moved["metal"][2]["end"] == "bottom"
    lay = open3d.layout(moved, 150.0, R6, check=False)            # still a well-formed design
    assert len(lay.prims) == 4


def test_free_handles_a_wall_base():
    spec = {"family": "wall", "params": {"knots": [22.0, 26.0, 25.0]}, "metal": [MIXED["metal"][3]]}
    fam = oa.Free(spec)
    assert fam.n == 3 + 4 and fam.spec(fam.x0) == spec


def test_pins_are_parallel_to_the_axis():
    fam = oa.Pins()
    x = np.array([0.6, 0.2, 0.5, 0.1, 0.4, 0.5, 0.3, 0.45, 0.4, 0.4, 0.6, 0.8, 0.3, 0.5])
    spec = fam.spec(x)
    assert [m["a"][0] for m in spec["metal"]] == [0.0, 0.0, 1.0]
    lay = open3d.layout(spec, 150.0, R6, check=False)
    for pg in lay.prims:
        assert abs(pg["d"][0]) < 1e-3 and abs(pg["d"][2]) < 1e-3
    assert lay.prims[0]["d"][1] > 0.99 and lay.prims[2]["d"][1] < -0.99          # standing, hanging
    again = oa.Free(spec)
    assert again.spec(again.x0) == spec                                       # the generic climb can take over


def test_drawn_primitives_are_well_formed():
    rng = np.random.default_rng(3)
    fr = open3d.Frame(open3d.layout({"family": "frustum", "params": {"r_bot": 30.0, "r_top": 24.0}}, 150.0, R6).prof)
    kinds = set()
    for _ in range(300):
        p = oa.draw_primitive(rng)
        pg, issues = open3d.resolve(p, fr)
        assert issues == []
        kinds.add(p["type"])
        fam = oa.Free({"family": "frustum", "params": {"r_bot": 30.0, "r_top": 24.0}, "metal": [p]})
        assert fam.spec(fam.x0)["metal"][0] == p
    assert kinds == {"rod", "plate", "bump", "cut"}
    one = [oa.draw_primitive(rng, [{"type": "cut", "end": "bottom"}, {"type": "cut", "end": "top"}]) for _ in range(200)]
    assert all(p["type"] != "cut" for p in one)                               # at most one cut per end


# ------------------------------------------------------------------- arms, fake objective
def _fake(monkeypatch, fail=None):
    """Score = closeness of the body to a target plus a bonus per primitive up to 4.  fail(spec, n)
    may return a failed result for the n-th call instead."""
    n = [0]

    def fake_eval(spec, brief, log, run_id, timeout_s=None):
        n[0] += 1
        bad = fail(spec, n[0]) if fail else None
        if bad:
            return dict(bad, ok=False, before_solve=oa.before_solve(dict(bad, ok=False)))
        y = 30.0 - abs(spec["params"]["r_bot"] - 30.0) - abs(spec["params"]["r_top"] - 25.0) + 4.0 * min(len(spec["metal"]), 4)
        return dict(ok=True, eval_id="%016x" % (abs(hash(json.dumps(spec, sort_keys=True))) % 16 ** 16), seconds=0.0,
                    cached=False, solver_called=True, score=dict(objective=y, objective_nominal=y + 3.0))
    monkeypatch.setattr(oa, "run_eval", fake_eval)
    monkeypatch.setattr(oa, "printable", lambda spec, brief="D6": True)
    monkeypatch.setattr(oa, "rank", lambda eval_id, cands: [(5.0 - i, c) for i, c in enumerate(cands[:6])])
    return n


@pytest.mark.parametrize("arm", oa.ARMS)
def test_every_arm_spends_exactly_its_budget(monkeypatch, tmp_path, arm):
    _fake(monkeypatch)
    s = oa.run(arm, 1, budget=20, out_dir=tmp_path / arm, n_explore=6)
    H = s["history"]
    assert sum(h["charged"] for h in H) == 20 == len(s["best_so_far"]) and s["n_free_fails"] == 0
    assert len({json.dumps(h["spec"], sort_keys=True) for h in H}) == len(H)          # no design twice
    assert s["best_dof"] == max(h["dof"] for h in H) and s["best_nominal"] == s["best_dof"] + 3.0
    assert all(1 <= h["n_prims"] <= 8 for h in H)
    if arm == "fixed3":
        assert all(h["kinds"] == ["rod"] * 3 for h in H)
    if arm == "predgreedy":
        adds = [h for h in H if h["phase"] == "add"]
        assert adds and adds[0]["predicted_gain"] == 5.0 and adds[0]["added"]["type"] in ("bump", "plate")
        assert s["best_n_prims"] >= 4                                         # the bonus made the additions stick
        assert all(k in ("rod", "bump", "plate") for h in H for k in h["kinds"])


def test_same_seed_same_designs(monkeypatch, tmp_path):
    _fake(monkeypatch)
    a = oa.run("randgram", 2, budget=10, out_dir=tmp_path / "a", n_explore=5)
    b = oa.run("randgram", 2, budget=10, out_dir=tmp_path / "b", n_explore=5)
    assert [h["spec"] for h in a["history"]] == [h["spec"] for h in b["history"]]


def test_failures_before_the_solve_are_free_up_to_the_cap(monkeypatch, tmp_path):
    # every second call fails in the mesher: free for the first 20, charged after that
    _fake(monkeypatch, fail=lambda spec, n: dict(reason="solver: Meshing failed", failed_stage="mesh", solver_called=True)
          if n % 2 == 0 else None)
    s = oa.run("fixed3", 0, budget=30, out_dir=tmp_path, n_explore=30)
    H = s["history"]
    free = [h for h in H if not h["charged"]]
    assert len(free) == BRIEFS["D6"]["free_fails"] == s["n_free_fails"] == 20
    assert sum(h["charged"] for h in H) == 30 and s["n_failed"] == sum(1 for h in H if h["charged"] and not h["ok"]) > 0
    assert all(h["call"] is None for h in free) and [h["call"] for h in H if h["charged"]] == list(range(1, 31))


def test_a_failure_in_the_eigen_solve_is_charged(monkeypatch, tmp_path):
    _fake(monkeypatch, fail=lambda spec, n: dict(reason="solver: ARPACK", failed_stage="solve", solver_called=True)
          if n <= 3 else None)
    s = oa.run("fixed3", 0, budget=8, out_dir=tmp_path, n_explore=8)
    assert s["n_free_fails"] == 0 and s["n_failed"] == 3 and len(s["history"]) == 8


def test_before_solve_classification():
    assert oa.before_solve(dict(ok=False, failed_stage="mesh", solver_called=True))
    assert oa.before_solve(dict(ok=False, failed_stage="cap", solver_called=True))
    assert oa.before_solve(dict(ok=False, reason="audit: x", solver_called=False))
    assert not oa.before_solve(dict(ok=False, failed_stage="solve", solver_called=True))
    assert not oa.before_solve(dict(ok=True, solver_called=True))


def test_climb_moves_only_on_improvement(monkeypatch, tmp_path):
    _fake(monkeypatch)
    S = oa.Search("randgram", 0, 12, "t", tmp_path)
    fam = oa.Free(MIXED)
    y0, _, _ = S.evaluate(fam, fam.x0, phase="start")
    x, y, _, done = oa.climb(S, fam, fam.x0, y0, 11)
    assert done == 11 and S.left == 0 and y >= y0
    acc = [h for h in S.history[1:] if h["accepted"]]
    assert y == max([y0] + [h["dof"] for h in acc]) and fam.spec(x) == (acc[-1]["spec"] if acc else MIXED)


def test_random_grammar_draws_the_asked_count_and_prints(tmp_path):
    """The real print check: a design drawn by the grammar passes it as a whole."""
    S = oa.Search("randgram", 5, 4, "t", tmp_path)
    fam, x = oa.random_grammar(S, n=2)
    spec = fam.spec(x)
    assert len(spec["metal"]) == 2 and open3d.layout(spec, 150.0, R6).issues == []


def test_addition_candidates_are_bumps_and_fins_that_print():
    cands = oa.addition_candidates()
    assert {c["type"] for c in cands} == {"bump", "plate"} and len(cands) == 8 * (10 + 3)
    base = {"family": "frustum", "params": {"r_bot": 30.0, "r_top": 24.0}}
    for c in (cands[0], cands[10]):                                           # a bump and a fin
        assert open3d.layout(dict(base, metal=[c]), 150.0, R6).issues == []


def test_tolerance_copy_is_printable_and_close():
    base = dict(MIXED, metal=[MIXED["metal"][0], MIXED["metal"][3]])
    s = post.perturbed_open(base, "D6", np.random.default_rng(0))
    assert s is not None and s != base and oa.printable(s)
    a = open3d.layout(base, 150.0, R6, check=False).prims
    b = open3d.layout(s, 150.0, R6, check=False).prims
    assert np.linalg.norm(a[0]["b"] - b[0]["b"]) < 1.5 and abs(a[1]["r"] - b[1]["r"]) < 1.0
    assert np.linalg.norm(a[0]["b"] - b[0]["b"]) > 1e-4


# ----------------------------------------------------------- exact lattice, jitter objective
def test_exact_lattice_does_not_collapse_on_half_integer_heights():
    g = np.arange(-6.0, 6.1, 2.0)
    for y0 in (0.0, -3.0, 0.7):                                   # -3 mm: every height is (k + 1/2) * pitch
        X, Y, Z = np.meshgrid(g, y0 + np.arange(-10.0, 10.1, 2.0), g, indexing="ij")
        pts = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
        idx, shape = localize._lattice(pts, 2.0, exact=True)
        assert len(np.unique(idx, axis=0)) == len(pts) and tuple(shape) == (7, 11, 7)
        old, oshape = localize._lattice(pts, 2.0)
        if y0 != -3.0:
            assert np.array_equal(old, idx) and tuple(oshape) == tuple(shape)      # the same for every other grid
        else:
            assert len(np.unique(old, axis=0)) < len(pts)                          # the defect D6 switches off
    assert BRIEFS["D6"]["exact_lattice"] and not BRIEFS["D5"].get("exact_lattice")


def _write_fake_solve(cache, eid="feedc0de00000006", seed=0):
    """A synthetic solved D6 design in a cache dir: a 2 mm grid, 14 modes, 10 probe candidates."""
    rng = np.random.default_rng(seed)
    spec = {"family": "frustum", "params": {"r_bot": 30.0, "r_top": 24.0}, "metal": [MIXED["metal"][0]]}
    lay = open3d.layout(spec, 150.0, R6, check=False)
    pts, dV = lay.sample_points()
    from cavity import probes
    tips, axes, labels = probes.candidates(lay.prof)
    f = np.sort(np.concatenate([np.linspace(2.4, 5.6, 12), [3.31, 4.42]]))
    k = rng.uniform(0.03, 0.2, (len(f), 3)); ph = rng.uniform(0, 6.28, (len(f), 3))
    w = np.prod(np.sin(pts[None, :, :] * k[:, None, :] + ph[:, None, :]) ** 2, axis=2) + 0.02
    E = rng.normal(0, 3e-3, (len(f), len(tips), 3)).astype(np.float32)
    cache.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache / (eid + "_w.npz"), pts_mm=pts.astype(np.float32), w=w.astype(np.float32),
                        freq_GHz=f, ymid=float(0.5 * (lay.prof[:, 1].min() + lay.prof[:, 1].max())),
                        E_extra=E, probe_pts_mm=tips, probe_axes=axes)
    res = dict(eval_id=eid, brief="D6", ok=True, spec=spec, cached=False, solver_called=True,
               profile=[[round(float(r), 4), round(float(y), 4)] for r, y in lay.prof],
               score=dict(objective=12.345), diagnostics=dict(probes=dict(pair=[labels[3], labels[40]])))
    (cache / (eid + ".json")).write_text(json.dumps(res))
    return eid, res


def test_jitter_basis_zero_sigma_is_nominal_and_draws_repeat(tmp_path):
    eid, res = _write_fake_solve(tmp_path)
    _, basis, _ = robust.load_basis(eid, tmp_path)
    assert basis["exact_lattice"] is True and robust.stored_pair(res) == (3, 40)
    z = robust.jitter_basis(basis, BRIEFS["D6"], 150.0, (3, 40), eid, sigma=0.0, draws=3)
    assert z["min"] == z["mean"] == z["nominal"] and z["tracked_mean"] == z["tracked_nominal"]
    a = robust.jitter_basis(basis, BRIEFS["D6"], 150.0, (3, 40), eid, sigma=0.004, draws=5)
    b = robust.jitter_basis(basis, BRIEFS["D6"], 150.0, (3, 40), eid, sigma=0.004, draws=5)
    assert a == b and a["nominal"] == z["nominal"] and a["min"] <= a["mean"]
    assert robust.jitter_basis(basis, BRIEFS["D6"], 150.0, None, eid)["mean"] == 0.0     # no probe pair: no score


def test_cached_result_without_jitter_is_upgraded_on_a_cache_hit(tmp_path, monkeypatch):
    import cavity.evaluate as ev
    eid, res = _write_fake_solve(tmp_path)
    monkeypatch.setattr(ev, "eval_key", lambda spec, brief: eid)
    monkeypatch.setattr(ev.fem, "solve_solid", lambda *a, **k: pytest.fail("the solver must not run"))
    out = ev.evaluate(res["spec"], "D6", cache_dir=tmp_path)
    sc = out["score"]
    assert out["cached"] is True and sc["rescored_from_cache"] and sc["jitter"]["draws"] == 16
    assert sc["objective"] == sc["jitter"]["mean"] and sc["objective_nominal"] == sc["jitter"]["nominal"] != 12.345
    assert "blob" in sc and "blob" in out["diagnostics"]
    again = ev.evaluate(res["spec"], "D6", cache_dir=tmp_path)                  # now stored: read straight back
    assert again["score"] == sc


def test_rank_additions_scores_candidates_against_the_same_draws(tmp_path):
    eid, res = _write_fake_solve(tmp_path)
    _, basis, _ = robust.load_basis(eid, tmp_path)
    z = np.load(tmp_path / (eid + "_w.npz"))
    rng = np.random.default_rng(1)
    idx = np.arange(0, len(z["pts_mm"]), 2)
    E = rng.normal(0, 2.6e-3, (len(z["freq_GHz"]), len(idx), 3))
    np.savez_compressed(tmp_path / (eid + "_w.npz"), **{k: z[k] for k in z.files}, fld_idx=idx.astype(np.int32),
                        fld_scale=1e3, fld_E=(E * 1e3).astype(np.float16), fld_H=(E[::-1] * 1e3).astype(np.float16),
                        fld_freq_GHz=z["freq_GHz"], fld_dV_mm3=16.0)
    js = json.loads((tmp_path / (eid + ".json")).read_text())
    js["build"] = dict(fluid_mL=150.0)
    (tmp_path / (eid + ".json")).write_text(json.dumps(js))
    cands = [{"type": "bump", "c": [0.5, 1.0, 120.0], "r": 6.0}, {"type": "bump", "c": [0.5, 1.0, 120.0], "r": 6.0},
             {"type": "bump", "c": [1.4, 1.4, 0.0], "r": 3.0}, {"type": "blob"}]
    base, gains = predict.rank_additions(eid, cands, tmp_path, draws=2)
    assert isinstance(base, float) and gains[0] == gains[1] and gains[0] is not None
    assert gains[2] is None and gains[3] is None                # outside the fluid; not a primitive


def test_print_check_runs_in_a_helper_with_a_time_limit(monkeypatch):
    """A check that does not return counts as unprintable and the helper is replaced."""
    base = {"family": "frustum", "params": {"r_bot": 30.0, "r_top": 24.0}}
    good = dict(base, metal=[MIXED["metal"][3]])
    assert oa.printable(good) is True                       # through the helper process
    first = oa._checker.proc
    assert first is not None and first.poll() is None
    assert oa.printable(dict(base, metal=[{"type": "bump", "c": [0.5, 0.4, 0], "r": 5}])) is False   # floating metal
    monkeypatch.setattr(oa, "CHECK_TIMEOUT_S", 0.001)
    assert oa.printable(dict(good, params={"r_bot": 31.0, "r_top": 24.0})) is False                  # too slow: given up
    first.wait(10)                                          # the old helper was stopped
    assert oa._checker.proc is None and first.poll() is not None
    monkeypatch.setattr(oa, "CHECK_TIMEOUT_S", 120)
    assert oa.printable(good) is True and oa._checker.proc is not first                              # a new helper


def test_rod_solid_is_one_revolved_body_for_every_taper():
    """Volume of the OCC rod against the closed form: root cylinder + taper + tip (no boolean inside)."""
    a = np.array([3.0, -7.0, 5.0])
    for ra, rb, L, d in ((3.0, 3.0, 25.0, (0, 1, 0)), (4.0, 2.0, 30.0, (0.3, 0.9, 0.2)), (5.6133, 5.6133, 17.0, (0, -1, 0))):
        d = np.array(d, float) / np.linalg.norm(d)
        vol = open3d._rod_occ(open3d._rod(a, a + L * d, ra, rb)).mass * 1e9
        exact = np.pi * ra ** 2 * open3d.ROOT_MM + np.pi * L / 3 * (ra ** 2 + ra * rb + rb ** 2) + 2 / 3 * np.pi * rb ** 3
        assert abs(vol / exact - 1) < 2e-3, (ra, rb, vol, exact)
    rng = np.random.default_rng(0)                           # a tip thicker than the root: against the inside-test
    for ra, rb, L in ((2.0, 4.5, 20.0), (2.0, 6.0, 4.0)):
        pg = open3d._rod(a, a + np.array([0.0, L, 0.0]), ra, rb)
        X = rng.uniform(a - [10, 45, 10], a + [10, 35, 10], (400000, 3))
        mc = open3d.inside([pg], X).mean() * 20 * 80 * 20
        assert abs(open3d._rod_occ(pg).mass * 1e9 / mc - 1) < 0.02
