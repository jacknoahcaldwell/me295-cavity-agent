"""The free-tube body: analytic model, volume, scaling, and (one OCC build) agreement with the solid."""
import numpy as np
import pytest

from cavity import design, fem
from freeform import tube


def _round(L=46.514, rb=30.0, rt=24.0):
    return dict(kind="tube", height_mm=L, stations=[dict(c=[0, 0], r=rb), dict(c=[0, 0], r=rt)])


def _wavy():
    return tube.from_function(70.0, 9, 16, lambda th, t: 26 * (1 + 0.12 * np.cos(3 * (th - 2 * t)) + 0.06 * np.cos(2 * np.pi * 3 * t)),
                              lambda t: (6 * np.sin(np.pi * t), 4 * (t - 0.5)))


def test_a_round_tube_is_the_d6_frustum():
    prof, _ = design.build({"family": "frustum", "params": {"r_bot": 30, "r_top": 24}}, 150.0)
    tb = tube.Tube(_round(L=float(prof[4][1] - prof[3][1])))
    assert abs(tb.volume_mL() - 150.0) < 0.02
    assert abs(tb.h_bot - 27.0) < 1e-9 and abs(tb.h_top - 21.0) < 1e-9          # 45 deg caps to the 3 mm port
    assert abs((tb.y_max - tb.y_min) - (prof[:, 1].max() - prof[:, 1].min())) < 1e-6
    s = tb.solid()
    assert abs(s.mass * 1e6 - fem.build_revolved_solid(prof).mass * 1e6) < 0.02


def test_inside_and_radius():
    tb = tube.Tube(_round())
    X = np.array([[0, 20, 0], [29.0, 0.5, 0], [31.0, 0.5, 0], [0, -26.5, 0], [5.0, -26.5, 0], [0, tb.y_min - 1, 0],
                  [2.9, tb.y_min + 1, 0], [3.1, tb.y_min + 1, 0]], float)
    assert tb.inside(X).tolist() == [True, True, False, True, False, False, True, False]
    assert not tb.inside(np.array([[29.0, 0.5, 0.0]]), margin=2.0)[0]            # too close to the wall
    r, c = tb.radius(0.0, -13.5)                                                 # half way up the bottom cap
    assert abs(float(r) - (3.0 + 0.5 * 27.0)) < 1e-9 and np.allclose(c, 0.0)


def test_free_shape_properties():
    spec = _wavy()
    tb = tube.Tube(spec)
    th = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    r, c = tb.radius(th, np.zeros(16))
    assert np.allclose(r, spec["stations"][0]["r"], atol=0.01)                   # the table passes through the stations
    assert np.allclose(c, spec["stations"][0]["c"])
    rr, _ = tb.radius(tb.th[None, :], np.linspace(0, tb.H, 50)[:, None])
    assert rr.min() >= np.min([s["r"] for s in spec["stations"]]) - 2.5          # no wild overshoot between stations
    lo, hi = tb.bbox()
    P = np.random.default_rng(0).uniform(lo, hi, (200000, 3))
    mc = tb.inside(P).mean() * np.prod(hi - lo) * 1e-3
    assert abs(mc - tb.volume_mL()) / tb.volume_mL() < 0.01                      # the integral is the body's volume
    c0, c1 = np.array(spec["stations"][0]["c"]), np.array(spec["stations"][-1]["c"])
    assert tb.inside(np.array([[c0[0], tb.y_min + 0.5, c0[1]], [c1[0], tb.y_max - 0.5, c1[1]]])).all()   # the two ports


def test_scaling_to_a_volume():
    spec, tb = tube.to_volume(_wavy(), 150.0)
    assert abs(tb.volume_mL() - 150.0) <= 0.02
    assert abs(tb.r_port - 3.0) < 1e-12                                          # the ports keep their size
    twice = tube.Tube(tube.scaled(_round(), 2.0))
    assert abs(twice.H - 2 * 46.514) < 1e-9 and abs(twice.R.max() - 60.0) < 1e-9


@pytest.mark.parametrize("bad, why", [
    (dict(kind="tube", height_mm=50, stations=[dict(r=20)]), "at least 2 stations"),
    (dict(kind="tube", height_mm=50, stations=[dict(r=[20] * 8), dict(r=[20] * 6)]), "same number of radii"),
    (dict(kind="tube", height_mm=50, stations=[dict(r=4), dict(r=20)]), "wall radii must be"),
    (dict(kind="tube", height_mm=5, stations=[dict(r=20), dict(r=20)]), "height_mm"),
    (dict(kind="tube", height_mm=50, stations=[dict(r=20, t=0.2), dict(r=20, t=1.0)]), "station heights"),
    (dict(kind="frustum", height_mm=50, stations=[dict(r=20), dict(r=20)]), "kind 'tube'"),
])
def test_bad_specs_are_refused_with_a_reason(bad, why):
    with pytest.raises(ValueError, match=why):
        tube.Tube(bad)


def test_occ_solid_follows_the_analytic_wall():
    from freeform import solve
    spec, tb = tube.to_volume(_wavy(), 150.0)
    s = tb.solid()
    assert abs(s.mass * 1e6 - 150.0) < 0.5                                       # within 0.3 % of the analytic volume
    mean, worst = tb.deviation(solve.boundary_points(solve.mesh_solid(s, curvaturesafety=0.5)))
    assert mean < 0.02 and worst < 0.15


def test_random_tubes_are_valid_and_reproducible():
    a = tube.random_tube(np.random.default_rng(3), 0.3)
    b = tube.random_tube(np.random.default_rng(3), 0.3)
    assert a[0] == b[0] and abs(a[1].volume_mL() - 150.0) <= 0.02
    for seed in range(12):
        spec, tb = tube.random_tube(np.random.default_rng(seed), [0.1, 0.2, 0.3][seed % 3])
        assert abs(tb.volume_mL() - 150.0) <= 0.05 and tb.R.min() > 5.0


def test_sharpest_crease_and_resampled_builds():
    smooth = tube.Tube(_round())
    assert abs(smooth.sharpest()[0] - 24.0) < 0.5                                # a round tube: its smallest radius
    star = tube.from_function(60.0, 4, 16, lambda th, t: 22 * (1 + 0.35 * np.cos(8 * th)))
    r, t, deg = tube.Tube(star).sharpest()
    assert r < 3.0 and 0.0 <= t <= 1.0 and 0.0 <= deg < 360.0                    # an eight-pointed star is creased
    tb = tube.to_volume(_wavy(), 150.0)[1]
    a, b = tb.solid(attempt=0), tb.solid(attempt=2)                              # another sampling: the same body
    assert abs(a.mass - b.mass) * 1e6 < 0.1
