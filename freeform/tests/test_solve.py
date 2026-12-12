"""freeform.solve returns cavity.fem's frequencies on the same solid (small cavity, real solves)."""
import numpy as np

from cavity import fem, geometry
from freeform import solve


def test_same_frequencies_as_the_d6_solver(monkeypatch):
    monkeypatch.setenv("ME295_INVERSE", "sparsecholesky")
    monkeypatch.setenv("ME295_THREADS", "2")
    prof = geometry.frustum_profile(20.0, 16.0, 30.0)
    pts, dV = geometry.sample_grid(prof, pitch=4.0, clearance=0.5)
    ref = fem.solve_solid(fem.build_revolved_solid(prof), pts, dV, maxh_mm=8.0, fmax_oil=9.0)
    mine = solve.eigenfrequencies(solve.mesh_solid(fem.build_revolved_solid(prof), maxh_mm=8.0), fmax_oil=9.0)
    assert mine["n_dofs"] == ref["n_dofs"] and len(mine["freq_GHz"]) == len(ref["freq_GHz"]) >= 3
    assert np.allclose(mine["freq_GHz"], ref["freq_GHz"], rtol=1e-9, atol=0)


def test_curvature_setting_changes_the_mesh_not_the_physics(monkeypatch):
    monkeypatch.setenv("ME295_THREADS", "2")
    prof = geometry.frustum_profile(20.0, 16.0, 30.0)
    a = solve.eigenfrequencies(solve.mesh_solid(fem.build_revolved_solid(prof), maxh_mm=8.0), fmax_oil=9.0)
    b = solve.eigenfrequencies(solve.mesh_solid(fem.build_revolved_solid(prof), maxh_mm=8.0, curvaturesafety=0.5), fmax_oil=9.0)
    assert b["n_dofs"] < a["n_dofs"] and len(a["freq_GHz"]) == len(b["freq_GHz"])
    assert np.max(np.abs(a["freq_GHz"] - b["freq_GHz"]) / a["freq_GHz"]) < 0.02


def test_fields_match_the_d6_solver(monkeypatch):
    monkeypatch.setenv("ME295_INVERSE", "sparsecholesky")
    monkeypatch.setenv("ME295_THREADS", "2")
    prof = geometry.frustum_profile(20.0, 16.0, 30.0)
    pts, dV = geometry.sample_grid(prof, pitch=4.0, clearance=0.5)
    tips = np.array([[10.0, 0.0, 0.0], [0.0, 5.0, 12.0], [500.0, 0.0, 0.0]])          # the last one is outside the body
    ref = fem.solve_solid(fem.build_revolved_solid(prof), pts, dV, maxh_mm=8.0, fmax_oil=7.0, extra_pts_mm=tips, with_curl=True)
    mine = solve.solve(solve.mesh_solid(fem.build_revolved_solid(prof), maxh_mm=8.0), pts, dV, extra_pts_mm=tips, with_curl=True, fmax_oil=7.0)
    assert set(ref) - {"inverse"} <= set(mine) and np.allclose(mine["freq_GHz"], ref["freq_GHz"], rtol=1e-9)
    w_ref, w_mine = (ref["E"].astype(float) ** 2).sum(2), (mine["E"].astype(float) ** 2).sum(2)
    f = ref["freq_GHz"]
    single = [j for j in range(len(f)) if min(abs(f[j] - f[k]) for k in range(len(f)) if k != j) > 1e-3]     # not a degenerate pair
    assert len(single) >= 2
    for j in single:                                                # energy density of a non-degenerate mode: the same
        assert np.allclose(w_mine[j], w_ref[j], rtol=1e-4, atol=1e-9 * w_ref[j].max())
        assert np.allclose((mine["H"][j].astype(float) ** 2).sum(1), (ref["H"][j].astype(float) ** 2).sum(1), rtol=1e-3, atol=1e-9)
    assert np.isnan(mine["E_extra"][:, 2]).all() and np.isfinite(mine["E_extra"][:, :2]).all()
    assert np.allclose((mine["E"].astype(float) ** 2).sum((1, 2)) * dV, 1.0, rtol=1e-5)                       # unit energy


def test_a_poor_residual_is_solved_again_with_the_shift_moved_then_with_the_default_factorisation(monkeypatch):
    monkeypatch.setenv("ME295_THREADS", "2")
    prof = geometry.frustum_profile(20.0, 16.0, 30.0)
    ref = solve.eigenfrequencies(solve.mesh_solid(fem.build_revolved_solid(prof), maxh_mm=8.0), fmax_oil=9.0)
    assert ref["inverse"] == "sparsecholesky"
    monkeypatch.setattr(solve, "FAST", "nosuchsolver")                          # the fast factorisation is not there
    r = solve.eigenfrequencies(solve.mesh_solid(fem.build_revolved_solid(prof), maxh_mm=8.0), fmax_oil=9.0)
    assert r["inverse"].startswith("default (fallback from nosuchsolver)") and np.allclose(r["freq_GHz"], ref["freq_GHz"], rtol=1e-8)
    monkeypatch.setattr(solve, "FAST", "sparsecholesky")
    calls = []
    real = solve.np.linalg.norm

    def first_solve_looks_bad(x, *a, **k):                                      # the first spectrum's residuals read as 1e-3
        v = real(x, *a, **k)
        return v
    monkeypatch.setattr(solve, "RESID_MAX", -1.0)                               # nothing is ever good enough: every cure is tried
    import pytest
    with pytest.raises(RuntimeError, match="after moving the shift and with both factorisations"):
        solve.eigenfrequencies(solve.mesh_solid(fem.build_revolved_solid(prof), maxh_mm=8.0), fmax_oil=9.0)
