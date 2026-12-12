"""Free designs: body frame, primitives, sample points, probes, the checked solid."""
import numpy as np
import pytest

from cavity import design as d6design, open3d, probes
from freeform import design, tube

FR = dict(kind="tube", height_mm=46.514, stations=[dict(c=[0, 0], r=30.0), dict(c=[0, 0], r=24.0)])
METAL = [{"type": "rod", "a": [0.0, 0.4, 20], "b": [0.45, 0.5, 35], "ra": 3.5, "rb": 2.5},
         {"type": "plate", "a": [0.2, 1.1, 200], "b": [0.6, 1.1, 200], "width": 24, "thick": 4, "roll_deg": 0},
         {"type": "bump", "c": [0.5, 1.0, 120], "r": 6}]


def _bent():
    return tube.from_function(70.0, 9, 16, lambda th, t: 26 * (1 + 0.12 * np.cos(3 * (th - 2 * t))), lambda t: (8 * np.sin(np.pi * t), 5 * (t - 0.5)))


def test_frame_of_a_round_tube_is_the_d6_frame_and_inverts():
    prof, _ = d6design.build({"family": "frustum", "params": {"r_bot": 30, "r_top": 24}}, 150.0)
    f6 = open3d.Frame(prof)
    fr = design.Frame(tube.Tube(dict(FR, height_mm=float(f6.H))))
    for c in ([0.0, 0.4, 20], [0.5, 1.0, 120], [1.05, 0.5, 300], [-0.1, 0.2, 77]):
        a, b = f6.point(c), fr.point(c)
        assert np.allclose(a - [0, f6.y_bot, 0], b, atol=1e-9)                 # the same point, D6's barrel being centred on y = 0
    bent = design.Frame(tube.Tube(_bent()))
    for c in ([0.3, 0.7, 40.0], [0.8, 1.0, 210.0], [0.5, 0.0, 0.0]):
        t, rho, phi = bent.body(bent.point(c))
        assert abs(t - c[0]) < 2e-3 and abs(rho - c[1]) < 2e-3 and (c[1] == 0 or abs(phi - c[2]) < 0.2)
    assert np.allclose(bent.point([0.5, 0.0, 0.0])[[0, 2]], bent.tb.radius(0.0, 0.5 * bent.H)[1], atol=1e-9)   # rho 0 = the centreline


def test_layout_scales_the_body_to_the_fluid_volume():
    lay = design.layout(dict(body=_bent(), metal=METAL), 150.0)
    assert abs(lay.info["fluid_mL"] - 150.0) <= design.VOL_TOL_ML and lay.info["metal_mL"] > 3.0
    assert lay.info["kinds"] == ["rod", "plate", "bump"] and len(lay.expected) == 3 and all(e > 100 for e in lay.alone)
    assert abs(lay.tb.volume_mL() - lay.info["fluid_mL"] - lay.info["metal_mL"]) < 2e-3     # the info is rounded to 1 uL
    same = design.layout(dict(body=lay.body, metal=METAL), 150.0)              # already at volume: not scaled again
    assert same.info["scale"] == 1.0


def test_sample_points_and_probes_follow_the_body():
    lay = design.layout(dict(body=_bent(), metal=METAL), 150.0)
    pts, dV = lay.sample_points()
    assert dV == 8.0 and 15000 < len(pts) < 19500                              # about 150 mL at 8 mm3 per point
    assert lay.tb.inside(pts).all() and not lay.inside_metal(pts).any()
    assert np.allclose(np.mod(pts[:, 0], 2.0), 0.0) and np.allclose(np.mod(pts[:, 1] - lay.ymid, 2.0) % 2.0, 0.0, atol=1e-6)
    P, A, labels = lay.probe_candidates()
    assert len(P) == probes.N_HEIGHTS * len(probes.AZIMUTHS_DEG) + 2 and labels[-1] == dict(kind="end", end="top")
    assert lay.tb.inside(P).all()                                              # every tip is in the body
    assert np.allclose(P[-2][[0, 2]], lay.tb.C[0]) and np.allclose(P[-1][[0, 2]], lay.tb.C[-1])   # end probes at the ports


def test_a_cut_follows_the_centreline_and_keeps_the_port_channel():
    spec = dict(body=_bent(), metal=[dict(type="cut", end="bottom", t=0.1, tilt_deg=0.0)])
    lay = design.layout(spec, 150.0)
    pg = lay.prims[0]
    port = lay.tb.C[0]
    below = np.array([[port[0], -5.0, port[1]], [port[0] + 10.0, -5.0, port[1]], [port[0] + 10.0, 0.3 * lay.tb.H, port[1]]])
    assert lay.inside_metal(below).tolist() == [False, True, False]            # the channel is open, the fill is metal
    assert abs(pg["p"][1] - 0.1 * lay.tb.H) < 1e-9


def test_bad_designs_are_refused():
    with pytest.raises(ValueError, match="body"):
        design.layout(dict(metal=[]))
    with pytest.raises(ValueError, match="at most"):
        design.layout(dict(body=FR, metal=[METAL[2]] * 17))
    with pytest.raises(ValueError, match="unknown metal primitive"):
        design.layout(dict(body=FR, metal=[dict(type="torus")]))
    lay = design.layout(dict(body=FR, metal=[{"type": "rod", "a": [0.0, 0.4, 20], "b": [0.9, 0.4, 20], "ra": 1.6, "rb": 1.6}]))
    assert any("too slender" in i for i in lay.issues)


def test_the_solid_is_checked_against_the_design(monkeypatch):
    lay = design.layout(dict(body=FR, metal=METAL), 150.0)
    s = lay.solid()
    assert abs(s.mass * 1e6 - lay.info["fluid_mL"]) < 0.25
    real = design._piece

    def lost_bump(pg, base, frame):                                            # the kernel "drops" the bump
        if pg["kind"] == "bump":
            from netgen.occ import Pnt, Sphere
            return Sphere(Pnt(1.0, 1.0, 1.0), 0.001)
        return real(pg, base, frame)
    monkeypatch.setattr(design, "_piece", lost_bump)
    with pytest.raises(design.GeometryError, match="removed .* mL of metal"):     # the volume check sees it
        lay.solid()
    monkeypatch.setattr(design, "METAL_TOL", (5.0, 0.0))                           # ... and if it did not, the mesh check does
    from freeform import solve
    bad = lay.verify(solve.mesh_solid(lay.solid()))
    assert len(bad) == 1 and bad[0].startswith("metal[2] (bump) is not in the solved body")
    monkeypatch.setattr(design, "_piece", real)
    assert lay.verify(solve.mesh_solid(lay.solid())) == []
