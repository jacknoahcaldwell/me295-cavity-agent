"""Template, decision-validator and clean-room tests (no solver, no model)."""
import json
from pathlib import Path

import numpy as np

from agent.schema import validate_decision
from cavity import solid3d, template as tpl

REPO = Path(__file__).resolve().parents[1]


def test_template_roundtrip():
    t = {"family": "wall", "volume_mL": "$v", "params": {"knots": ["$a", 25.0, "$a"]}}
    b = {"v": [100, 500], "a": [12, 60]}
    assert tpl.free_names(t) == ["v", "a"]
    assert tpl.check(t, b) == []
    s = tpl.instantiate(t, b, [0.5, 0.0])
    assert s == {"family": "wall", "volume_mL": 300.0, "params": {"knots": [12.0, 25.0, 12.0]}}


def test_template_bad_bounds_reported():
    t = {"family": "frustum", "volume_mL": "$v", "params": {"r_bot": "$a", "r_top": 20}}
    assert tpl.check(t, {"v": [100, 500]})                 # $a missing
    assert tpl.check(t, {"v": [500, 100], "a": [1, 2]})    # lo >= hi


def _decision(**kw):
    d = dict(decision="structural", diagnosis="seven of twelve windows are degenerate doublets",
             targeted_deficiency="degenerate_or_clustered_modes",
             rationale="a coaxial post shifts the m0 family relative to the doublets",
             template={"family": "frustum", "volume_mL": "$v", "params": {"r_bot": "$a", "r_top": "$b"},
                       "features": [{"type": "coax_post", "end": "bottom", "post_r": 6, "post_len": "$p"}]},
             bounds={"v": [100, 300], "a": [15, 50], "b": [15, 50], "p": [10, 60]},
             binding_constraint=None, proposed_relaxation=None, best_eval_id="abc",
             expected_effect="n_doublet_windows should fall and dof rise")
    d.update(kw)
    return d


def test_valid_structural_decision_passes():
    assert validate_decision(_decision())["verdict"] == "PASS"


def test_structural_must_change_structure():
    d = _decision(template={"family": "frustum", "volume_mL": "$v", "params": {"r_bot": "$a", "r_top": "$b"}},
                  bounds={"v": [100, 300], "a": [15, 50], "b": [15, 50]})
    assert validate_decision(d)["verdict"] == "FAIL"


def test_escalate_needs_constraint_and_relaxation():
    d = _decision(decision="escalate", template=None, bounds=None)
    out = validate_decision(d)
    assert out["verdict"] == "FAIL" and len(out["errors"]) == 2


def test_box_analytic_count():
    # cube 100 mm, air: lowest modes are the 3-fold degenerate TE101/TE011/TM110 at c/(sqrt2 * 0.1 m)
    f = solid3d.box_analytic_GHz(100, 100, 100, 1.0, 2.2)
    assert len(f) == 3 and np.allclose(f, 299792458.0 / (np.sqrt(2) * 0.1) / 1e9)


def test_agent_workspace_is_clean_room():
    """Nothing the agent can see may name or describe the August hand-found design."""
    banned = ["hyb_t65", "hybrid_profile", "candidates_round2", "hfss_ref", "August", "r06l45", "taper plus"]
    files = [p for p in (REPO / "agent").rglob("*") if p.is_file() and p.suffix in (".md", ".py", ".json")]
    files += [p for p in (REPO / "cavity").rglob("*.py")]
    for p in files:
        text = p.read_text(encoding="utf-8")
        for b in banned:
            if p.name == "test_agent_layer.py":
                continue
            assert b not in text, "%s mentions %r" % (p, b)


def test_offaxis_post_audit_keeps_fluid_volume_and_flags_bad_posts():
    base = {"family": "frustum", "volume_mL": 150.0, "params": {"r_bot": 27.0, "r_top": 27.0}}
    good = dict(base, features3d=[{"type": "offaxis_post", "end": "top", "r_center": 14.0,
                                   "angle_deg": 30.0, "post_r": 4.0, "post_len": 35.0}])
    prof, posts, info, issues = solid3d.audit(good, 150.0)
    assert issues == [] and len(posts) == 1 and info["volume_mL"] == 150.0
    assert info["posts_metal_mL"] > 0
    bad = dict(base, features3d=[{"type": "offaxis_post", "end": "bottom", "r_center": 25.0,
                                  "angle_deg": 0.0, "post_r": 4.0, "post_len": 35.0}])
    assert any("wall" in s for s in solid3d.audit(bad, 150.0)[3])
    thin = dict(base, features3d=[{"type": "offaxis_post", "end": "bottom", "r_center": 14.0,
                                   "angle_deg": 0.0, "post_r": 1.0, "post_len": 35.0}])
    assert any("minimum" in s for s in solid3d.audit(thin, 150.0)[3])


def test_feasibility_filter_accepts_tier2_templates():
    from baselines.run_baseline import feasible
    t = {"family": "frustum", "volume_mL": "$v", "params": {"r_bot": "$a", "r_top": "$a"},
         "features3d": [{"type": "offaxis_post", "end": "bottom", "r_center": "$rc",
                         "angle_deg": 0.0, "post_r": 3.0, "post_len": 30.0}]}
    b = {"v": [140, 160], "a": [26, 28], "rc": [12, 16]}
    assert feasible(tpl.instantiate(t, b, [0.5, 0.5, 0.5]), "D0")


def test_structural_decision_with_offaxis_feature_passes():
    t = {"family": "frustum", "volume_mL": "$v", "params": {"r_bot": "$a", "r_top": "$b"},
         "features3d": [{"type": "offaxis_post", "end": "top", "r_center": "$rc",
                         "angle_deg": 0, "post_r": 4, "post_len": "$pl"}]}
    b = {"v": [100, 250], "a": [15, 50], "b": [15, 50], "rc": [8, 20], "pl": [10, 60]}
    assert validate_decision(_decision(template=t, bounds=b))["verdict"] == "PASS"
