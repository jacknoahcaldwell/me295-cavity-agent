"""D1: fixed reference volume, scale-relative zones, probe candidates (no solver calls)."""
import numpy as np
import pytest

from cavity import design, forecast, probes, template as tpl
from cavity.briefs import brief_volume
from baselines.run_baseline import feasible


def test_brief_volume_fixed_and_range():
    assert brief_volume({"family": "frustum"}, "D1") == 150.0
    assert brief_volume({"family": "frustum", "volume_mL": 150.0}, "D1") == 150.0
    with pytest.raises(ValueError):
        brief_volume({"family": "frustum", "volume_mL": 200.0}, "D1")
    assert brief_volume({"volume_mL": 180.0}, "D0") == 180.0
    with pytest.raises(ValueError):
        brief_volume({}, "D0")


def test_template_drops_volume_for_fixed_brief():
    t, b = tpl.for_brief(*tpl.FRUSTUM, "D1")
    assert "volume_mL" not in t and "vol" not in b and tpl.free_names(t) == ["r_bot", "r_top"]
    t0, b0 = tpl.for_brief(*tpl.FRUSTUM, "D0")
    assert t0 is tpl.FRUSTUM[0]
    assert feasible(tpl.instantiate(t, b, [0.2, 0.2]), "D1")


def test_axial_rel_zones_are_scale_free():
    y = np.linspace(-80, 80, 1601)
    pts = np.stack([np.zeros_like(y), y, np.zeros_like(y)], 1)
    z1, _ = forecast.zone_index(pts, 0.0, "axial_rel", n_rel=24)
    z2, _ = forecast.zone_index(pts * 2.0, 0.0, "axial_rel", n_rel=24)
    assert np.array_equal(z1, z2) and z1.min() == 0 and z1.max() == 23
    counts = np.bincount(z1)
    assert counts.max() - counts.min() <= 2           # equal-height slabs


def test_probe_candidates_inside_wall():
    prof, info = design.build({"family": "frustum", "params": {"r_bot": 22.0, "r_top": 15.0}}, 150.0)
    pts, axes, labels = probes.candidates(prof)
    assert len(labels) == probes.N_HEIGHTS * len(probes.AZIMUTHS_DEG) + 2
    for p, a, lab in zip(pts, axes, labels):
        assert abs(np.linalg.norm(a) - 1) < 1e-9
        if lab["kind"] == "wall":
            r = np.hypot(p[0], p[2])
            assert abs(probes.outer_radius(prof, p[1]) - r - probes.DEPTH_MM) < 1e-6
            assert 0.0 <= lab["height_frac"] <= 1.0


def test_observable_threshold():
    track = np.array([True, True, True])
    a = np.array([1.0, 1e-2, 1e-3]); b = np.ones(3)
    assert probes.observable(a, b, track, dr_db=25).tolist() == [True, True, False]
