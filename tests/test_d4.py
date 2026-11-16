"""D4: linewidth/visibility trackability and reuse of D2 solves (no solver calls)."""
import json

import numpy as np

from cavity import evaluate as ev, probes, solid3d, trackability as trk
from cavity.briefs import BRIEFS


def _wins(f):
    return [([i], "m0") for i in range(len(f))]


def test_dark_neighbour_does_not_mask_a_visible_line():
    f = np.array([4.000, 4.010, 4.200])                     # 10 MHz apart: < 2 linewidths
    ba = np.array([0.3, 0.001, 0.3]); bb = np.array([0.3, 0.001, 0.3])
    vis, ok, s21, lw, iso = trk.lw_trackable(f, _wins(f), ba, bb)
    assert list(vis) == [True, False, True]
    assert list(ok) == [True, False, True]                  # the dark mode is harmless
    bb2 = bb.copy(); bb2[1] = 0.3; ba2 = ba.copy(); ba2[1] = 0.3
    vis, ok, *_ = trk.lw_trackable(f, _wins(f), ba2, bb2)
    assert list(ok) == [False, False, True]                 # now it is visible: both crowded


def test_linewidth_grows_with_coupling_and_s21_formula():
    f = np.array([5.0])
    _, _, s21, lw, _ = trk.lw_trackable(f, _wins(f), np.array([1.0]), np.array([1.0]))
    assert abs(s21[0] - 20 * np.log10(2 / 3)) < 1e-9
    assert abs(lw[0] - 5000 * 3 / trk.LW["q0"]) < 1e-9


def test_doublet_tolerance_is_one_nominal_linewidth():
    f = np.array([4.0, 4.0 + 0.9 * 4.0 / trk.LW["ql_nom"], 4.5, 4.5 + 1.1 * 4.5 / trk.LW["ql_nom"]])
    wins = trk.windows_lw(f, ["m>=1"] * 4)
    assert [w[1] for w in wins] == ["doublet", "m>=1", "m>=1"]


def test_d4_reuses_the_d2_solve(tmp_path, monkeypatch):
    spec = {"family": "frustum", "params": {"r_bot": 26, "r_top": 22}}
    prof, posts, info, issues = solid3d.audit(spec, 150.0)
    assert not issues
    ppts, paxes, _ = probes.candidates(prof)
    rng = np.random.default_rng(0)
    pts = rng.uniform(-20, 20, (400, 3)); M = 12
    f = np.sort(rng.uniform(2.2, 5.9, M))
    k2 = ev.eval_key(spec, "D2")
    (tmp_path / (k2 + ".json")).write_text(json.dumps(dict(ok=True, solver_called=True,
                                                           solver=dict(n_tets=1, n_dofs=2, eigen_residual_max=0.0))))
    np.savez_compressed(tmp_path / (k2 + "_w.npz"), pts_mm=pts.astype(np.float32),
                        w=rng.uniform(0, 1, (M, 400)).astype(np.float32), freq_GHz=f, ymid=0.0,
                        E_extra=rng.normal(0, 1e-3, (M, len(ppts), 3)).astype(np.float32),
                        probe_pts_mm=ppts, probe_axes=paxes)

    def boom(*a, **k):
        raise AssertionError("solver must not run")
    monkeypatch.setattr(ev.fem, "solve_profile", boom)
    monkeypatch.setattr(ev.fem, "solve_solid", boom)
    r = ev.evaluate(spec, "D4", cache_dir=tmp_path)
    assert r["ok"] and r["reused_from"] == k2 and r["solver_called"] is False
    assert r["diagnostics"]["probes"]["track_model"] == "linewidth"
    assert BRIEFS["D4"]["volume_mL"] == BRIEFS["D2"]["volume_mL"]
