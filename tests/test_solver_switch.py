"""The solver's factorisation switch (cavity/fem.py: inverse_type, fallback).  One small real solve
per variant; no cache."""
import numpy as np
import pytest

from cavity import fem, geometry


def test_switch_reads_environment_then_file(tmp_path, monkeypatch):
    monkeypatch.setattr(fem, "__file__", str(tmp_path / "fem.py"))
    monkeypatch.delenv("ME295_INVERSE", raising=False)
    assert fem.inverse_type() == ""                                  # nothing set: the default factorisation
    (tmp_path / "solver_inverse.txt").write_text("sparsecholesky\n")
    assert fem.inverse_type() == "sparsecholesky"
    (tmp_path / "solver_inverse.txt").write_text("default\n")
    assert fem.inverse_type() == ""
    monkeypatch.setenv("ME295_INVERSE", "sparsecholesky")            # the environment wins over the file
    assert fem.inverse_type() == "sparsecholesky"
    monkeypatch.setenv("ME295_INVERSE", "")
    assert fem.inverse_type() == ""


@pytest.fixture(scope="module")
def small():
    prof = geometry.frustum_profile(20.0, 16.0, 30.0)
    pts, dV = geometry.sample_grid(prof, pitch=4.0, clearance=0.5)
    return prof, pts, dV


def _solve(small, monkeypatch, inverse, resid_max=None):
    monkeypatch.setenv("ME295_INVERSE", inverse)
    monkeypatch.setenv("ME295_THREADS", "2")
    if resid_max is not None:
        monkeypatch.setattr(fem, "RESID_MAX", resid_max)
    prof, pts, dV = small
    # a fresh solid per solve, as in production (one process per solve): netgen meshes the same OCC
    # object slightly differently the second time it is asked
    return fem.solve_solid(fem.build_revolved_solid(prof), pts, dV, maxh_mm=8.0, fmax_oil=9.0)


def test_fast_factorisation_gives_the_same_modes_and_fallbacks_work(small, monkeypatch):
    ref = _solve(small, monkeypatch, "")
    assert ref["inverse"] == "default" and len(ref["freq_GHz"]) >= 3
    fast = _solve(small, monkeypatch, "sparsecholesky")
    assert fast["inverse"] == "sparsecholesky" and fast["eigen_residual_max"] < fem.RESID_MAX
    assert np.allclose(fast["freq_GHz"], ref["freq_GHz"], rtol=1e-9, atol=0)
    unknown = _solve(small, monkeypatch, "nosuchsolver")             # a name NGSolve does not know: default, said so
    assert unknown["inverse"].startswith("default (fallback: no nosuchsolver")
    assert np.allclose(unknown["freq_GHz"], ref["freq_GHz"], rtol=1e-12, atol=0)
    redo = _solve(small, monkeypatch, "sparsecholesky", resid_max=-1.0)   # residual check trips: solved again
    assert redo["inverse"] == "default (fallback from sparsecholesky)"
    assert np.allclose(redo["freq_GHz"], ref["freq_GHz"], rtol=1e-9, atol=0)
