"""Brief D5, agent arm: the ./dk tool, the decision validator and the round bookkeeping, driven by a
scripted stand-in for the agent.  Fake objective: no solver and no model."""
import argparse
import hashlib
import json

import numpy as np
import pytest

import agent.dk5 as dk5
import agent.run_d5 as run_d5
import agent.run_round as rr
import baselines.run_baseline as rb
import baselines.varpins as vp
from agent.schema import validate_decision_d5

NS = argparse.Namespace
LAYOUT = {"family": "frustum", "params": {"r_bot": 24.0, "r_top": 22.0},
          "features3d": [{"type": "offaxis_post", "end": "bottom", "r_frac": 0.5, "angle_deg": 20.0, "post_r": 4.0, "post_len": 30.0},
                         {"type": "offaxis_post", "end": "top", "r_frac": 0.6, "angle_deg": 200.0, "post_r": 3.0, "post_len": 20.0}]}


@pytest.fixture
def round_dir(monkeypatch, tmp_path):
    def fake_eval(spec, brief, log_path=None, run_tag=None):
        n = len(spec["features3d"])
        y = 20.0 + 3.0 * n - abs(spec["params"]["r_bot"] - 30.0) + 0.02 * sum(f["post_len"] for f in spec["features3d"])
        return dict(ok=True, eval_id=hashlib.md5(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:16],
                    seconds=0.0, cached=False, score=dict(objective=y, n_resolvable=5))
    monkeypatch.setattr(rb, "evaluate", fake_eval)
    monkeypatch.setattr(dk5, "ROUND", tmp_path)
    (tmp_path / "ledger.json").write_text(json.dumps(dict(brief="D5", budget=20, seed=0, n_cmd=0, used=0, history=[], xs=[])))
    return tmp_path


def test_from_spec_is_the_inverse_of_to_spec_and_rejects_what_d5_does_not_allow():
    ends, x = vp.from_spec(LAYOUT)
    assert ends == ("bottom", "top") and vp.to_spec(ends, x) == LAYOUT
    wrap = json.loads(json.dumps(LAYOUT)); wrap["features3d"][0]["angle_deg"] = 380.0
    assert vp.to_spec(*vp.from_spec(wrap))["features3d"][0]["angle_deg"] == 20.0
    for change, word in ((lambda s: s["features3d"][0].update(post_r=9.0), "outside"),
                         (lambda s: s["features3d"][0].update(r_center=12.0), "r_frac"),
                         (lambda s: s.update(volume_mL=200), "not allowed"),
                         (lambda s: s.update(features3d=[s["features3d"][0]] * 7), "1 to 6"),
                         (lambda s: s.update(family="loft"), "frustum"),
                         (lambda s: s["features3d"][1].update(end="side"), "end must be")):
        bad = json.loads(json.dumps(LAYOUT)); change(bad)
        with pytest.raises(ValueError, match=word):
            vp.from_spec(bad)


def test_a_scripted_round_through_the_tool(round_dir):
    assert dk5.cmd_status(NS())["budget"] == dict(used=0, total=20, remaining=20)
    assert dk5.cmd_check(NS(spec=json.dumps(LAYOUT)))["ok"] is True                      # free
    slender = json.loads(json.dumps(LAYOUT)); slender["features3d"][0].update(post_r=1.5, post_len=45.0)
    r = dk5.cmd_try(NS(spec=json.dumps(slender), climb="3"))
    assert r["ok"] is False and r["charged"] == 0 and any("slender" in s for s in r["print_issues"])

    r = dk5.cmd_try(NS(spec=json.dumps(LAYOUT), climb="3"))                              # 1 + 3 calls
    assert r["ok"] and r["charged"] == 4 and r["budget"]["used"] == 4
    assert [c["phase"] for c in r["calls"]] == ["propose", "climb", "climb", "climb"]
    assert all(c["n_pins"] == 2 for c in r["calls"])                                     # the climb keeps the structure
    again = dk5.cmd_try(NS(spec=json.dumps(LAYOUT), climb="0"))
    assert again["ok"] is False and again["charged"] == 0 and "already solved" in again["error"]

    r = dk5.cmd_sample(NS(ends="bottom,bottom,top,top", n="3"))                          # 3 calls, a new structure
    assert r["charged"] == 3 and all(c["n_pins"] == 4 and c["phase"] == "sample" for c in r["calls"])
    best = r["round_best"]
    assert best["n_pins"] == 4                                                           # the fake rewards pins
    r = dk5.cmd_climb(NS(eval_id=best["eval_id"], calls="5"))
    assert r["charged"] == 5 and r["budget"] == dict(used=12, total=20, remaining=8)
    assert r["round_best"]["objective"] >= best["objective"]

    over = dk5.cmd_climb(NS(eval_id=best["eval_id"], calls="9"))                         # 9 > 8 left
    assert over["ok"] is False and over["charged"] == 0 and "budget" in over["error"]
    assert dk5.cmd_climb(NS(eval_id="nope", calls="1"))["ok"] is False
    assert dk5.cmd_show(NS(eval_id=best["eval_id"]))["charged"] == 0

    st = dk5.cmd_status(NS())
    assert st["budget"]["used"] == 12 and {tuple(g["ends"]) for g in st["structures_tried"]} == \
        {("bottom", "top"), ("bottom", "bottom", "top", "top")}
    led = json.loads((round_dir / "ledger.json").read_text())
    assert len(led["history"]) == 12 and all(h["by"] == "agent" for h in led["history"])
    assert len({json.dumps(h["spec"], sort_keys=True) for h in led["history"]}) == 12    # nothing charged twice

    # the decision must describe what was actually done
    good = dict(decision="deliver", diagnosis="two pins left a ring of twins at mid height (same_height_ring 0.31)",
                proposals=[dict(ends=["bottom", "top"], targeted_deficiency="symmetry_twins",
                                rationale="one standing and one hanging pin break both mirrors",
                                outcome="climbed to the mid twenties, twins remained in a ring"),
                           dict(ends=["top", "bottom", "top", "bottom"], targeted_deficiency="blind_sector_or_height",
                                rationale="two more pins in the blind sectors 120-180 and 300-360",
                                outcome="best of the round after the climb, sectors now even")],
                best_eval_id=st["best"]["eval_id"], final_assessment="crowded lines above 5 GHz still cost three windows",
                binding_constraint=None, proposed_relaxation=None)
    assert dk5.cmd_validate(NS(decision=json.dumps(good)))["verdict"] == "PASS"
    wrong_best = dict(good, best_eval_id=led["history"][0]["eval_id"])
    assert any("best_eval_id" in e for e in dk5.cmd_validate(NS(decision=json.dumps(wrong_best)))["errors"])
    invented = dict(good, proposals=good["proposals"] + [dict(good["proposals"][0], ends=["top"] * 6)])
    assert any("no design with this structure" in e for e in dk5.cmd_validate(NS(decision=json.dumps(invented)))["errors"])
    assert validate_decision_d5(dict(good, decision="escalate"), led["history"])["verdict"] == "FAIL"

    # the agent stopped with 8 calls unspent: the harness climbs from the best design to the full budget
    s, n_agent, n_fill = run_d5.finish_round(round_dir, led, "full", dict(model="m", effort="e"))
    assert (n_agent, n_fill) == (12, 8) and len(s["history"]) == 20 and s["arm"] == "agent"
    assert [h["by"] for h in s["history"]] == ["agent"] * 12 + ["harness"] * 8
    assert all(h["n_pins"] == 4 and h["phase"] == "harness_fill" for h in s["history"][12:])
    assert s["best_dof"] == max(h["dof"] for h in s["history"]) and s["params"]["calls_by_harness"] == 8


def test_killed_command_has_still_paid_for_its_calls(round_dir, monkeypatch):
    calls = {"n": 0}
    real = rb.evaluate

    def dies_on_third(spec, brief, log_path=None, run_tag=None):
        calls["n"] += 1
        if calls["n"] == 3:
            raise KeyboardInterrupt
        return real(spec, brief, log_path=log_path, run_tag=run_tag)
    monkeypatch.setattr(rb, "evaluate", dies_on_third)
    with pytest.raises(KeyboardInterrupt):
        dk5.cmd_try(NS(spec=json.dumps(LAYOUT), climb="5"))
    assert dk5.cmd_status(NS())["budget"]["used"] == 2


def test_scalar_variant_hides_diagnostics(monkeypatch):
    monkeypatch.setattr(dk5, "SCALAR", True)
    out = dk5._summary(dict(ok=True, eval_id="x", freq_GHz=[3.0], diagnostics=dict(blob={}),
                            score=dict(objective=12.0, dof=3.0, n_resolvable=4, blob=dict(a=1))))
    assert "diagnostics" not in out and "freq_GHz" not in out and out["score"] == dict(objective=12.0, dof=3.0, n_resolvable=4)


def test_clean_room_check_and_workspace(tmp_path, monkeypatch):
    dirty = tmp_path / "project"; (dirty / "ws").mkdir(parents=True)
    (dirty / "CLAUDE.md").write_text("project notes")
    assert run_d5.clean_room_problem(dirty / "ws") == dirty / "CLAUDE.md"
    clean = tmp_path / "clean_ws"; clean.mkdir()
    assert run_d5.clean_room_problem(clean) is None
    monkeypatch.setattr(rr, "WS_ROOT", clean)
    monkeypatch.setattr(rr, "sweep_dk_processes", lambda tool=None: None)
    ws = run_d5.make_workspace("D5_agent_s0", tmp_path / "round", "scalar")
    dk = (ws / "dk").read_text()
    assert "agent/dk5.py" in dk and "DK_SCALAR=1" in dk and "DK_ROUND=" in dk
    st = json.loads((ws / ".claude" / "settings.json").read_text())
    assert st["permissions"]["allow"] == ["Bash(./dk *)", "Skill(design-kit)"] and "Read" in st["permissions"]["deny"]
    assert "scalar feedback only" in (ws / "CLAUDE.md").read_text(encoding="utf-8")
    assert (ws / ".claude" / "skills" / "design-kit" / "SKILL.md").exists()
    p = run_d5.build_prompt(48)
    assert "48 solver calls" in p and "Nothing has been solved yet" in p and "1 to 6 off-axis pins" in p
