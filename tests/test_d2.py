"""D2: lofted family, blob-localizability score, baseline-relative validator (no solver calls)."""
import numpy as np

from agent.schema import validate_decision
from baselines.run_baseline import feasible
from cavity import localize, loft, template as tpl
from cavity.briefs import BRIEFS

SPEC = {"family": "loft", "params": {"sections": [[22, 16, 3, -2, 0], [18, 24, -4, 3, 30],
                                                  [25, 15, 2, 4, 70], [16, 20, -3, -3, 100]]}}


def test_loft_volume_and_print_rules():
    lf, _, info, issues = loft.audit(SPEC, 150.0)
    assert issues == [] and abs(info["volume_mL"] - 150.0) < 1e-6
    # every ruling between consecutive rings rises at >= 45 deg (with the margin)
    for (y0, p0), (y1, p1) in zip(lf.rings, lf.rings[1:]):
        assert np.linalg.norm(p1 - p0, axis=1).max() <= loft.RULING_MARGIN * (y1 - y0) + 1e-6
    # an offset that moves the axis outside a section is rejected
    bad = {"family": "loft", "params": {"sections": [[20, 20, 15, 0, 0], [20, 20, 0, 0, 0]]}}
    assert any("offset" in i for i in loft.audit(bad, 150.0)[3])


def test_loft_grid_inside_and_probe_candidates():
    lf, _, _, _ = loft.audit(SPEC, 150.0)
    pts, dV = lf.sample_grid()
    assert 0.85 * 150e3 < len(pts) * dV < 150e3                       # clearance trims a little
    cp, axes, labels = lf.probe_candidates(16, (0, 60, 120, 180, 240, 300), 3.0, 4.0)
    walls = [i for i, l in enumerate(labels) if l["kind"] == "wall"]
    assert len(walls) > 60
    for i in walls:
        y = cp[i, 1]
        r = np.hypot(cp[i, 0], cp[i, 2])
        assert abs(lf.wall_distance(y, labels[i]["angle_deg"]) - 3.0 - r) < 1e-6


def test_loft_template_feasible_sometimes():
    t, b = tpl.loft_template(3)
    rng = np.random.default_rng(1)
    ok = sum(feasible(tpl.instantiate(t, b, rng.random(15)), "D2") for _ in range(200))
    assert ok >= 5


def _rot_symmetric_basis():
    """Synthetic body of revolution: mode energies depend on (r, y) only."""
    p = 2.0
    g = np.arange(-20, 21) * p
    X, Y, Z = np.meshgrid(g, np.arange(-30, 31) * p, g, indexing="ij")
    pts = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
    pts = pts[np.hypot(pts[:, 0], pts[:, 2]) <= 36]
    r, y = np.hypot(pts[:, 0], pts[:, 2]), pts[:, 1]
    f = np.linspace(2.2, 5.8, 12)
    E = np.array([(1.2 + np.cos(k * y / 25.0 + 0.3 * k) * np.cos(0.5 * k * r / 12.0)) for k in range(12)])
    return dict(pts_mm=pts, freq_GHz=f, E=np.sqrt(np.abs(E))[:, :, None]), len(pts) * p ** 3


def test_blob_score_is_zero_for_a_body_of_revolution():
    basis, vol = _rot_symmetric_basis()
    b = localize.blob_score(basis, vol, diagnostics=True)
    assert b["localizable_3d"] == 0.0
    tw = b["diagnostics"]["twin_share_by_symmetry"]
    assert tw["same_height_ring"] > 0.3                                 # twins are rings


def test_validator_relative_to_the_baseline():
    t3, b3 = tpl.loft_template(3)
    t4, b4 = tpl.loft_template(4)
    d = dict(decision="parameter", diagnosis="x" * 25, targeted_deficiency="symmetry_twins",
             rationale="y" * 25, expected_effect="z" * 25, template=t3, bounds=b3,
             binding_constraint=None, proposed_relaxation=None, best_eval_id=None)
    assert validate_decision(d, t3)["verdict"] == "PASS"
    assert validate_decision(dict(d, template=t4, bounds=b4), t3)["verdict"] == "FAIL"
    assert validate_decision(dict(d, decision="structural", template=t4, bounds=b4), t3)["verdict"] == "PASS"
    assert validate_decision(dict(d, template=tpl.FRUSTUM[0], bounds=tpl.FRUSTUM[1]))["verdict"] == "PASS"


def test_d2_brief():
    b = BRIEFS["D2"]
    assert b["objective"] == "blob3d" and b["volume_mL"] == 150.0 and b["probes"] == 2
