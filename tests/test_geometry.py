import numpy as np
import pytest

from cavity import design, geometry as g


def test_volume_matches_closed_form_cylinder_with_cones():
    # straight barrel r=20, L=50, 45 deg cones down to the 3 mm port, 6 mm port stubs
    prof = g.frustum_profile(20.0, 20.0, 50.0)
    r, rp, L, s = 20.0, g.R_PORT, 50.0, g.STUB_LEN
    h = r - rp                                   # 45 deg cone height
    cone = np.pi * h / 3 * (r ** 2 + r * rp + rp ** 2)
    expected = np.pi * r ** 2 * L + 2 * cone + 2 * np.pi * rp ** 2 * s
    assert g.volume_mm3(prof) == pytest.approx(expected, rel=1e-12)


def test_wall_family_with_two_knots_equals_frustum():
    a = design._wall_profile([24.0, 17.0], 60.0)
    b = g.frustum_profile(24.0, 17.0, 60.0)
    assert np.allclose(a, b)


def test_build_hits_target_volume():
    prof, info = design.build({"family": "frustum", "params": {"r_bot": 30, "r_top": 22}}, 200.0)
    assert info["volume_mL"] == pytest.approx(200.0, abs=1e-3)
    assert g.volume_mm3(prof) / 1e3 == pytest.approx(200.0, abs=1e-3)


def test_printable_frustum_passes_audit():
    prof, _ = design.build({"family": "frustum", "params": {"r_bot": 27, "r_top": 17}}, 120.86)
    assert g.printability(prof) == []


def test_audit_flags_shallow_internal_ceiling():
    # wall that steps inward going up at a shallow angle = an internal ceiling
    prof = design._wall_profile([30.0, 30.0, 12.0, 12.0], 9.0)
    issues = g.printability(prof)
    assert any("ceiling" in s for s in issues)


def test_audit_flags_missing_port():
    prof = g.frustum_profile(20.0, 20.0, 50.0, r_port=1.0)
    assert any("port" in s for s in g.printability(prof))


def test_bottom_and_top_post_build_and_print():
    for end in ("bottom", "top"):
        spec = {"family": "frustum", "params": {"r_bot": 26, "r_top": 26},
                "features": [{"type": "coax_post", "end": end, "post_r": 6.0, "post_len": 40.0}]}
        prof, info = design.build(spec, 150.0)
        assert info["volume_mL"] == pytest.approx(150.0, abs=1e-3)
        assert g.printability(prof) == [], end


def test_flat_tipped_hanging_post_would_be_flagged():
    # a top post WITHOUT the coned tip is a hanging flat annulus: the audit must catch it
    base = design._wall_profile([26.0, 26.0], 80.0)
    m = base[::-1] * [1.0, -1.0]
    m = design._add_bottom_post(m, 6.0, 40.0, coned_tip=False)
    prof = m[::-1] * [1.0, -1.0]
    assert any("ceiling" in s for s in g.printability(prof))


def test_sample_grid_is_mirror_symmetric():
    prof = g.frustum_profile(20.0, 20.0, 50.0)
    pts, dV = g.sample_grid(prof, pitch=2.0, clearance=0.5)
    ymid = 0.5 * (prof[:, 1].min() + prof[:, 1].max())
    up = np.sort(np.round(pts[pts[:, 1] > ymid + 1e-9, 1] - ymid, 6))
    dn = np.sort(np.round(ymid - pts[pts[:, 1] < ymid - 1e-9, 1], 6))
    assert np.array_equal(up, dn)
