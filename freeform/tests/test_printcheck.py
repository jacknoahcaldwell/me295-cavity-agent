"""The free print check: D6's verdicts on D6-like designs, and the rules a free body adds."""
import numpy as np

from cavity import design as d6design, open3d
from cavity.briefs import print_rules
from freeform import design, printcheck, tube

FR = dict(kind="tube", height_mm=46.514, stations=[dict(c=[0, 0], r=30.0), dict(c=[0, 0], r=24.0)])


def _check(body, metal=()):
    lay = design.layout(dict(body=body, metal=list(metal)), 150.0)
    return printcheck.check(lay)


def test_same_numbers_as_the_d6_check_on_a_round_tube():
    metal = [{"type": "rod", "a": [0.0, 0.4, 20], "b": [0.45, 0.5, 35], "ra": 3.5, "rb": 2.5},
             {"type": "plate", "a": [0.2, 1.1, 200], "b": [0.6, 1.1, 200], "width": 24, "thick": 4, "roll_deg": 0},
             {"type": "bump", "c": [0.5, 1.0, 120], "r": 6}]
    lay6 = open3d.layout({"family": "frustum", "params": {"r_bot": 30, "r_top": 24}, "metal": metal}, 150.0, print_rules("D6"))
    lay = design.layout(design.from_d6(lay6.prof, metal), 150.0)
    iss, st = printcheck.check(lay)
    assert iss == [] and lay6.issues == []
    for k, tol in (("metal_mL", 0.1), ("overhang_worst_mm2", 4.0), ("thin_gap_worst_mL", 0.02), ("floating_mL", 0.01), ("pocket_mL", 0.01)):
        assert abs(st[k] - lay6.stats[k]) <= tol, k
    assert st["air_trap_mL"] < 0.05 and st["undrained_mL"] < 0.05 and st["wall_overhang_worst_mm2"] < 10.0


def test_d6_failures_still_fail():
    iss, _ = _check(FR, [{"type": "rod", "a": [0.5, 1.05, 0], "b": [0.5, 0.2, 0], "ra": 3, "rb": 3}])        # a horizontal rod
    assert any("down-facing metal" in i for i in iss)
    iss, _ = _check(FR, [{"type": "bump", "c": [0.5, 0.3, 0], "r": 5}])                                      # a floating ball
    assert any("not attached" in i for i in iss)


def test_plain_and_wavy_tubes_pass():
    assert _check(FR)[0] == []
    wavy = tube.from_function(70.0, 9, 16, lambda th, t: 26 * (1 + 0.12 * np.cos(3 * (th - 2 * t)) + 0.06 * np.cos(2 * np.pi * 3 * t)),
                              lambda t: (6 * np.sin(np.pi * t), 4 * (t - 0.5)))
    iss, st = _check(wavy)
    assert iss == [] and st["wall_overhang_worst_mm2"] < 10.0


def test_a_wall_that_leans_over_the_fluid_fails():
    shelf = dict(kind="tube", height_mm=60, stations=[dict(r=30.0, t=0), dict(r=30.0, t=0.45), dict(r=14.0, t=0.5), dict(r=30.0, t=0.55),
                                                      dict(r=30.0, t=1)])
    iss, st = _check(shelf)
    assert any("the wall leans over the fluid" in i for i in iss) and st["wall_overhang_worst_mm2"] > 300


def test_air_trap_and_drain():
    iss, st = _check(FR, [dict(type="cut", end="bottom", t=0.1, tilt_deg=20, toward_deg=90)])        # a slanted floor, port in the middle
    assert st["undrained_mL"] > 2.0 and any("cannot run down to the bottom port" in i for i in iss)
    assert st["air_trap_mL"] < 0.05
    iss, st = _check(FR, [dict(type="cut", end="bottom", t=0.1, tilt_deg=0)])                         # a flat floor drains
    assert st["undrained_mL"] < 0.05 and iss == []
    iss, st = _check(FR, [dict(type="cut", end="top", t=0.9, tilt_deg=50, toward_deg=0)])             # a slanted ceiling: a high corner
    assert st["air_trap_mL"] > 2.0 and any("cannot vent to the top port" in i for i in iss)
