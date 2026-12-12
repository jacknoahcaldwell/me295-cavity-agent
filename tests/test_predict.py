"""First-order predictor (cavity/predict.py) on made-up fields: signs, twins, volume, outputs.  No solver."""
import json

import numpy as np
import pytest

from cavity import open3d as o3
from cavity import predict
from cavity.briefs import BRIEFS, print_rules

VOL = float(BRIEFS["D6"]["volume_mL"])
BASE = {"family": "frustum", "params": {"r_bot": 30.0, "r_top": 24.0}}
BUMP = {"type": "bump", "c": [0.5, 1.0, 0.0], "r": 8}          # on the wall at azimuth 0


@pytest.fixture(scope="module")
def body():
    L = o3.layout(dict(BASE, metal=[]), VOL, print_rules("D6"))
    pts, dV = L.sample_points(pitch=2.0, clearance=0.5)
    return L, pts, dV


def fields(body, patterns, freqs):
    """patterns: one (e, h) pair of functions of the points per mode, giving field strength along x."""
    L, pts, dV = body
    E = np.zeros((len(patterns), len(pts), 3), np.float32)
    H = np.zeros_like(E)
    for j, (e, h) in enumerate(patterns):
        E[j, :, 0] = e(pts); H[j, :, 0] = h(pts)
        E[j] /= np.sqrt(np.sum(E[j].astype(float) ** 2) * dV)
        H[j] /= np.sqrt(np.sum(H[j].astype(float) ** 2) * dV)
    return dict(eval_id="made_up", prof=L.prof, frame=o3.Frame(L.prof), pts=pts, dV=float(dV), E=E, H=H,
                f=np.asarray(freqs, float), fluid_mm3=VOL * 1e3)


near = lambda p: np.exp(-((p[:, 0] - 27.0) ** 2 + p[:, 2] ** 2) / 60.0)          # strong at the bump
far = lambda p: np.exp(-((p[:, 0] + 27.0) ** 2 + p[:, 2] ** 2) / 60.0)           # strong on the opposite wall
flat = lambda p: np.ones(len(p))


def test_metal_in_the_electric_field_lowers_and_in_the_magnetic_field_raises(body):
    F = fields(body, [(near, far), (far, near)], [3.0, 4.0])
    mask, issues = predict._mask(F, BUMP)
    assert mask.sum() > 20 and issues == []
    f = predict.shifted(F, mask, gain=1.0, restore_volume=False)
    assert f[0] < 3.0 - 1e-3 and f[1] > 4.0 + 1e-3


def test_restoring_the_fluid_volume_lowers_every_mode(body):
    F = fields(body, [(far, far), (far, far)], [3.0, 4.0])                         # no field at the bump
    mask, _ = predict._mask(F, BUMP)
    a = predict.shifted(F, mask, gain=1.0, restore_volume=False)
    b = predict.shifted(F, mask, gain=1.0, restore_volume=True)
    assert np.allclose(a, [3.0, 4.0], atol=2e-3)
    assert np.all(b < a) and np.allclose(b / a, 1.0 - mask.sum() * F["dV"] / (3.0 * VOL * 1e3))


def test_degenerate_twins_split(body):
    # two modes at the same frequency; metal sits in the electric field of one combination only
    F = fields(body, [(lambda p: near(p) + far(p), flat), (lambda p: near(p) - far(p), flat)], [3.5, 3.5])
    mask, _ = predict._mask(F, BUMP)
    f = predict.shifted(F, mask, gain=1.0, restore_volume=False)
    assert f[1] - f[0] > 1e-3
    out = predict.predict(F, BUMP, gain=1.0)
    assert out["twin_pairs"] == 1 and out["modes"][0]["gap_MHz"] == 0.0
    assert out["modes"][0]["gap_pred_MHz"] > 0.5 and len(out["modes"]) == 2


def test_gain_scales_the_shift(body):
    F = fields(body, [(near, far)], [3.0])
    mask, _ = predict._mask(F, BUMP)
    d1 = 3.0 - predict.shifted(F, mask, gain=1.0, restore_volume=False)[0]
    d2 = 3.0 - predict.shifted(F, mask, gain=2.0, restore_volume=False)[0]
    assert d2 == pytest.approx(2.0 * d1, rel=0.12)          # not exactly 2: f is the root of the shifted k^2


def test_predict_warns_about_primitives_it_cannot_judge(body):
    F = fields(body, [(near, far)], [3.0])
    tiny = predict.predict(F, {"type": "bump", "c": [0.5, 0.0, 0.0], "r": 1.2})
    assert any("noise" in n for n in tiny["notes"]) and tiny["print_issues"]
    huge = predict.predict(F, {"type": "cut", "end": "bottom", "t": 0.4, "tilt_deg": 10})
    assert any("unreliable" in n for n in huge["notes"])
    with pytest.raises(ValueError):
        predict.predict(F, {"type": "torus"})


def test_mode_maps_point_at_the_field(body):
    F = fields(body, [(near, far), (far, near)], [3.0, 4.0])
    m = predict.mode_maps(F)
    json.dumps(m)                                                                  # plain data for the agent's tool
    a, b = m["modes"]
    assert a["mode"] == 0 and abs(sum(a["E_by_sector"]) - 1.0) < 0.03 and abs(sum(a["E_by_height"]) - 1.0) < 0.03
    assert a["E_by_sector"][0] + a["E_by_sector"][-1] > 0.8                        # electric energy around azimuth 0
    lo, hi = a["lowers_most"][0], a["raises_most"][0]
    assert lo["MHz_per_mL"] < 0 < hi["MHz_per_mL"]
    assert (lo["at"][2] < 60 or lo["at"][2] > 300) and 120 < hi["at"][2] < 240     # lowers at the E spot, raises opposite
    assert 120 < b["lowers_most"][0]["at"][2] < 240


def test_load_refuses_results_without_fields(tmp_path):
    (tmp_path / "x.json").write_text(json.dumps(dict(ok=False, reason="solver: boom")))
    with pytest.raises(ValueError, match="did not solve"):
        predict.load("x", tmp_path)
    with pytest.raises(ValueError, match="no cached result"):
        predict.load("y", tmp_path)
    (tmp_path / "z.json").write_text(json.dumps(dict(ok=True, spec={}, brief="D5", profile=[[0, 0]], build={})))
    np.savez(tmp_path / "z_w.npz", pts_mm=np.zeros((1, 3)))
    with pytest.raises(ValueError, match="no cached field vectors"):
        predict.load("z", tmp_path)
