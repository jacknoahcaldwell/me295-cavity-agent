"""D3 comparison families: harmonic-perturbed cylinder and frustum + 3 off-axis posts (no solver calls)."""
import numpy as np

from baselines.run_baseline import feasible
from baselines.structural_arms import brief_menu
from cavity import harmonic, loft, solid3d, template as tpl

H = {"family": "harmonic", "params": {"r0": 24, "taper": 0.05, "bulge": -0.1,
                                      "m1": [0.1, 0, 0, 0.05], "m2": [0.08, -0.05, 0.03, 0], "m3": [0, 0.04, 0, 0]}}


def test_harmonic_volume_print_rule_and_occ_solid():
    h, _, info, issues = harmonic.audit(H, 150.0)
    assert issues == [] and abs(info["volume_mL"] - 150.0) < 1e-6
    for (y0, p0), (y1, p1) in zip(h.rings, h.rings[1:]):
        assert np.linalg.norm(p1 - p0, axis=1).max() <= loft.RULING_MARGIN * (y1 - y0) + 1e-6
    # the CAD solid (splines through the raw points) matches the model volume
    assert abs(h.solid().mass * 1e6 - 150.0) < 0.5


def test_harmonic_zero_coefficients_is_a_cylinder_and_bad_specs_fail():
    h, _, _, _ = harmonic.audit({"family": "harmonic", "params": {"r0": 20}}, 150.0)
    r = np.linalg.norm(h.rings[4][1], axis=1)
    assert np.allclose(r, 20.0, atol=0.05)
    assert harmonic.audit({"family": "harmonic", "params": {"r0": 20, "m2": [0.9, 0, 0, 0]}}, 150.0)[3]
    for bad in ({"r0": "x"}, {"r0": 20, "m1": [0, 0]}, {"r0": 20, "m4": [0, 0, 0, 0]}):
        try:
            harmonic.audit({"family": "harmonic", "params": bad}, 150.0)
            assert False, bad
        except ValueError:
            pass


def test_posts3_r_frac_places_posts_between_port_and_wall():
    t, b = tpl.posts3_template()
    rng = np.random.default_rng(3)
    good = [s for s in (tpl.instantiate(t, b, x) for x in rng.random((300, len(tpl.free_names(t)))))
            if feasible(s, "D2")]
    assert len(good) >= 30                                            # ~20 % feasible
    prof, posts, info, issues = solid3d.audit(good[0], 150.0)
    assert len(posts) == 3 and abs(info["volume_mL"] - 150.0) < 1e-6
    # r_center (mm) specs are unchanged
    old = {"family": "frustum", "params": {"r_bot": 30, "r_top": 20},
           "features3d": [{"type": "offaxis_post", "end": "bottom", "r_center": 14, "angle_deg": 0,
                           "post_r": 4, "post_len": 35}]}
    assert solid3d.audit(old, 150.0)[3] == []


def test_families_feasible_and_in_the_fixed_volume_menu():
    for t, b in (tpl.harmonic_template(), tpl.posts3_template()):
        assert tpl.check(t, b) == []
    m2, m0 = brief_menu("D2"), brief_menu("D0")
    assert {"loft3", "harmonic", "posts3"} <= set(m2)
    assert not ({"loft3", "harmonic", "posts3"} & set(m0))
