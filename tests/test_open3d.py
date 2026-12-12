"""Open vocabulary (brief D6): primitives, body frame, volume, print check, mesher retry.  No solver."""
import numpy as np
import pytest

import cavity.evaluate as ev
from cavity import open3d as o3
from cavity import solid3d
from cavity.briefs import BRIEFS, print_rules

VOL = float(BRIEFS["D6"]["volume_mL"])
RULES = print_rules("D6")
BASE = {"family": "frustum", "params": {"r_bot": 30.0, "r_top": 24.0}}

STANDING = {"type": "rod", "a": [0, 0.5, 0], "b": [0.5, 0.5, 0], "ra": 3, "rb": 3}
HANGING = {"type": "rod", "a": [1, 0.5, 90], "b": [0.5, 0.5, 90], "ra": 3, "rb": 3}
TILTED = {"type": "rod", "a": [0.2, 1.0, 40], "b": [0.6, 0.2, 60], "ra": 3, "rb": 2.5}
FIN = {"type": "plate", "a": [0.25, 1.1, 200], "b": [0.6, 1.1, 200], "width": 21, "thick": 3}     # an axial wall fin
CUT = {"type": "cut", "end": "bottom", "t": 0.1, "tilt_deg": 20, "toward_deg": 90}
BUMP = {"type": "bump", "c": [0.5, 1.0, 120], "r": 6}


def lay(*metal, **kw):
    return o3.layout(dict(BASE, metal=list(metal)), VOL, RULES, **kw)


def flagged(layout, word):
    return any(word in i for i in layout.issues)


def test_frame_round_trip():
    f = o3.Frame(o3.layout(dict(BASE, metal=[]), VOL, RULES).prof)
    for c in ([0.3, 0.6, 40.0], [0.9, 0.2, 310.0], [0.5, 1.2, 0.0]):
        assert np.allclose(f.body(f.point(c)), c, atol=2e-3)
    assert f.point([0.0, 0.0, 0.0])[1] == pytest.approx(f.y_bot) and f.point([1.0, 0.0, 0.0])[1] == pytest.approx(f.y_top)


@pytest.mark.parametrize("prim", [STANDING, HANGING, TILTED, FIN, CUT, BUMP], ids=lambda p: p["type"])
def test_solid_and_inside_test_agree_and_fluid_volume_is_the_briefs(prim):
    L = lay(prim)
    assert abs(L.info["fluid_mL"] - VOL) <= o3.VOL_TOL_ML            # measured on the OCC solid
    assert abs(L.stats["fluid_mL"] - VOL) < 0.6                      # the inside-test on the voxel grid
    assert L.info["metal_mL"] > 0.3


def test_all_six_together_print_clean():
    L = lay(STANDING, HANGING, TILTED, FIN, CUT, BUMP)
    assert L.issues == [] and L.info["n_prims"] == 6
    assert abs(L.info["fluid_mL"] - VOL) <= o3.VOL_TOL_ML


@pytest.mark.parametrize("name, metal, word", [
    ("fat hanging pin", [dict(HANGING, ra=6, rb=6)], "down-facing"),
    ("shallow rod from the wall", [{"type": "rod", "a": [0.4, 1.0, 40], "b": [0.55, 0.3, 40], "ra": 3, "rb": 3}], "down-facing"),
    ("horizontal baffle", [{"type": "plate", "a": [0.5, 1.1, 0], "b": [0.5, 0.2, 0], "width": 30, "thick": 4, "roll_deg": 90}], "down-facing"),
    ("shallow top cut", [{"type": "cut", "end": "top", "t": 0.9, "tilt_deg": 20, "toward_deg": 90}], "down-facing"),
    ("floating bump", [{"type": "bump", "c": [0.5, 0.4, 0], "r": 5}], "not attached"),
    ("pin too close to the wall", [dict(STANDING, a=[0, 0.86, 0], b=[0.6, 0.86, 0])], "gaps narrower"),
    ("two pins too close", [STANDING, dict(STANDING, a=[0, 0.5, 28], b=[0.5, 0.5, 28])], "gaps narrower"),
    ("plate across the axis", [{"type": "plate", "a": [0.5, 1.2, 0], "b": [0.5, 1.2, 180], "width": 80, "thick": 5, "roll_deg": 90}], "not connected"),
    ("thin rod", [dict(STANDING, ra=1.0, rb=1.0)], "minimum printable"),
    ("slender rod", [dict(STANDING, b=[0.95, 0.5, 0], ra=1.6, rb=1.6)], "too slender"),
])
def test_print_check_flags(name, metal, word):
    assert flagged(lay(*metal), word), name


@pytest.mark.parametrize("name, metal", [
    ("tapered hanging pin", [dict(HANGING, ra=6, rb=2.5)]),
    ("steep top cut", [{"type": "cut", "end": "top", "t": 0.8, "tilt_deg": 50, "toward_deg": 90}]),
    ("pin 3 mm from the wall", [dict(STANDING, a=[0, 0.77, 0], b=[0.6, 0.77, 0])]),
])
def test_print_check_accepts(name, metal):
    assert lay(*metal).issues == [], name


@pytest.mark.parametrize("spec", [
    dict(BASE, metal=[{"type": "torus"}]),
    dict(BASE, metal=[dict(STANDING, ra="3")]),
    dict(BASE, metal=[dict(STANDING, a=[0, 0.5])]),
    dict(BASE, metal=[dict(STANDING, a=[0, 2.0, 0])]),
    dict(BASE, metal=[STANDING] * 9),
    dict(BASE, features3d=[{"type": "offaxis_post", "end": "bottom", "r_frac": 0.5, "angle_deg": 0, "post_r": 3, "post_len": 20}]),
    {"family": "loft", "params": {}, "metal": []},
])
def test_malformed_specs_raise(spec):
    with pytest.raises(ValueError):
        o3.layout(spec, VOL, RULES, check=False)


def test_sample_points_stay_in_the_fluid():
    L = lay(STANDING, FIN, BUMP, check=False)
    pts, dV = L.sample_points(pitch=2.0, clearance=0.5)
    bare, _ = o3.layout(dict(BASE, metal=[]), VOL, RULES).sample_points(pitch=2.0, clearance=0.5)
    assert dV == 8.0 and 0 < len(pts) < len(bare)
    assert not o3.inside(L.prims, pts, margin=0.49).any()


def test_nudge_is_small_and_repeatable():
    a, b, c = lay(TILTED, check=False), lay(TILTED, check=False, nudge=1), lay(TILTED, check=False, nudge=2)
    again = lay(TILTED, check=False, nudge=1)
    d1 = np.linalg.norm(b.prims[0]["b"] - a.prims[0]["b"])
    assert 0 < d1 < 0.3 and np.allclose(b.prims[0]["b"], again.prims[0]["b"])
    assert not np.allclose(b.prims[0]["b"], c.prims[0]["b"])
    assert abs(b.info["fluid_mL"] - VOL) <= o3.VOL_TOL_ML and b.info["nudge"] == 1


def test_mesher_failure_is_retried_with_a_nudge(monkeypatch):
    calls = []

    def fake(solid, pts, dV, **kw):
        calls.append(len(pts))
        if len(calls) < 3:
            raise RuntimeError("NgException('Meshing failed!')")
        return {"fake": True}
    monkeypatch.setattr(ev.fem, "solve_solid", fake)
    L, res = lay(STANDING, check=False), {}
    out = ev._solve_open(dict(BASE, metal=[STANDING]), VOL, BRIEFS["D6"], L, 400000, {}, res)
    assert out == {"fake": True} and res["mesh_nudge"] == 2 and res["build"]["nudge"] == 2 and len(calls) == 3


def test_mesher_retry_gives_up_and_other_errors_are_not_retried(monkeypatch):
    n = []

    def always(solid, pts, dV, **kw):
        n.append(1)
        raise RuntimeError("NgException('Meshing failed!')")
    monkeypatch.setattr(ev.fem, "solve_solid", always)
    L = lay(STANDING, check=False)
    with pytest.raises(RuntimeError):
        ev._solve_open(dict(BASE, metal=[STANDING]), VOL, BRIEFS["D6"], L, 400000, {}, {})
    assert len(n) == 1 + BRIEFS["D6"]["mesh_retries"]

    m = []

    def too_big(solid, pts, dV, **kw):
        m.append(1)
        raise ValueError("mesh too large for this machine: 1 unknowns > 0")
    monkeypatch.setattr(ev.fem, "solve_solid", too_big)
    with pytest.raises(ValueError):
        ev._solve_open(dict(BASE, metal=[STANDING]), VOL, BRIEFS["D6"], L, 400000, {}, {})
    assert len(m) == 1


def test_evaluate_rejects_an_unprintable_design_without_the_solver(tmp_path, monkeypatch):
    monkeypatch.setattr(ev.fem, "solve_solid", lambda *a, **k: pytest.fail("the solver must not run"))
    res = ev.evaluate(dict(BASE, metal=[{"type": "bump", "c": [0.5, 0.4, 0], "r": 5}]), "D6", cache_dir=tmp_path)
    assert res["ok"] is False and res["solver_called"] is False and res["tier"] == 4
    assert "not attached" in res["reason"] and res["print_check"]["floating_mL"] > 0.3


def test_evaluate_reports_where_a_solver_failure_stopped(tmp_path, monkeypatch):
    def boom(solid, pts, dV, **kw):
        raise RuntimeError("NgException('Meshing failed!')")
    monkeypatch.setattr(ev.fem, "solve_solid", boom)
    res = ev.evaluate(dict(BASE, metal=[STANDING]), "D6", cache_dir=tmp_path)
    assert res["ok"] is False and res["solver_called"] is True and res["failed_stage"] == "mesh"


def test_earlier_briefs_do_not_see_the_open_vocabulary():
    spec = dict(BASE, features3d=[{"type": "offaxis_post", "end": "top", "r_frac": 0.5, "angle_deg": 0,
                                   "post_r": 3, "post_len": 20}])
    prof, posts, info, issues = solid3d.audit(spec, float(BRIEFS["D5"]["volume_mL"]), rules=print_rules("D5"))
    assert len(posts) == 1 and issues == []
    assert not BRIEFS["D5"].get("open_vocab") and not BRIEFS["D4"].get("open_vocab")
    assert BRIEFS["D5"]["max_dofs_3d"] == 330000 and BRIEFS["D4"].get("max_dofs_3d") is None
