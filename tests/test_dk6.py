"""Brief D6, agent arm: the ./dk tool, the decision validator, the round bookkeeping and the link,
driven by a scripted stand-in for the agent.  Fake objective: no solver and no model."""
import argparse
import hashlib
import json
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np
import pytest

import agent.dk6 as dk6
import agent.link as lk
import agent.link_worker as lw
import agent.run_d6 as run_d6
import agent.run_round as rr
import baselines.openarms as oa
from agent.schema import validate_decision_d6
from cavity import predict

REPO = Path(__file__).resolve().parents[1]
BASE = {"family": "frustum", "params": {"r_bot": 30.0, "r_top": 24.0}}
PIN = {"type": "rod", "a": [0.0, 0.5, 0.0], "b": [0.5, 0.5, 0.0], "ra": 3.0, "rb": 3.0}
FIN = {"type": "plate", "a": [0.3, 1.1, 120.0], "b": [0.7, 1.1, 120.0], "width": 21.0, "thick": 3.0, "roll_deg": 0.0}
BUMP = {"type": "bump", "c": [0.5, 1.0, 240.0], "r": 6.0}
DESIGN = dict(BASE, metal=[PIN, FIN])
CROSSBAR = dict(BASE, metal=[{"type": "rod", "a": [0.5, 1.0, 0.0], "b": [0.5, 1.1, 180.0], "ra": 3.0, "rb": 3.0}])


def NS(**kw):
    return argparse.Namespace(**dict(dict(free=None, tie=None, climb="0"), **kw))


def _eid(spec):
    return hashlib.md5(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:16]


def fake_eval(spec, brief, log, run_id, timeout_s=None):
    """More primitives and a wider bottom score higher; a bump of radius 3.33 never meshes."""
    if any(m["type"] == "bump" and abs(m["r"] - 3.33) < 1e-6 for m in spec["metal"]):
        return dict(ok=False, reason="Meshing failed", eval_id=_eid(spec), before_solve=True, failed_stage="mesh")
    y = 10.0 + 3.0 * len(spec["metal"]) + 0.2 * spec["params"]["r_bot"] + 0.01 * sum(m.get("ra", 0.0) for m in spec["metal"])
    return dict(ok=True, eval_id=_eid(spec), seconds=0.0, cached=False, solver=dict(n_dofs=1000),
                score=dict(objective=y, objective_nominal=y + 3.0, n_trackable_windows=20))


@pytest.fixture
def round_dir(monkeypatch, tmp_path):
    monkeypatch.setattr(oa, "run_eval", fake_eval)
    monkeypatch.setattr(oa, "printable", lambda spec, brief=None: True)       # the search's own checks; `check` stays real
    monkeypatch.setattr(dk6, "ROUND", tmp_path)
    monkeypatch.setattr(dk6, "VARIANT", "full")
    monkeypatch.setattr(dk6, "GATE_GB", 0.0)
    (tmp_path / "ledger.json").write_text(json.dumps(dict(brief="D6", budget=20, seed=0, variant="full", n_cmd=0, used=0,
                                                          free_fails=0, history=[], free_cmds={})))
    return tmp_path


def test_canonical_design_and_what_it_refuses():
    raw = dict(BASE, metal=[dict(PIN, a=[0, 0.5, 380]), {"type": "plate", "a": [0.3, 1.1, 120], "b": [0.7, 1.1, 120], "width": 21, "thick": 3},
                            {"type": "cut", "end": "bottom", "t": 0.1, "tilt_deg": 20}])
    c = dk6.canonical(raw)
    assert c["metal"][0]["a"] == [0.0, 0.5, 20.0] and c["metal"][1]["roll_deg"] == 0.0 and c["metal"][2]["toward_deg"] == 0.0
    fam = oa.Free(c)
    assert fam.spec(fam.x0) == c                                    # the tool stores exactly what a search would rebuild
    wall = dk6.canonical({"family": "wall", "params": {"knots": [22, 30, 30, 20]}, "metal": [PIN]})
    assert oa.Free(wall).spec(oa.Free(wall).x0) == wall
    for change, word in ((lambda s: s.update(volume_mL=150), "unknown field"),
                         (lambda s: s.update(family="loft"), "the base is"),
                         (lambda s: s["metal"][0].update(ra=1.0), "outside"),
                         (lambda s: s["metal"][0].update(a=[0.0, 1.6, 0.0]), "outside"),
                         (lambda s: s["metal"][0].update(post_len=30), "unknown field"),
                         (lambda s: s["metal"].append({"type": "cone", "r": 3}), "type must be"),
                         (lambda s: s["metal"][0].pop("rb"), "missing"),
                         (lambda s: s.update(metal=[PIN] * 9), "at most 8"),
                         (lambda s: s.update(metal=[{"type": "cut", "end": "top", "t": 0.9, "tilt_deg": 50}] * 2), "one cut per end")):
        bad = json.loads(json.dumps(DESIGN)); change(bad)
        with pytest.raises(ValueError, match=word):
            dk6.canonical(bad)


def test_free_and_tied_numbers():
    c = dk6.canonical(DESIGN)
    everything = dk6.Part(c)
    assert everything.n == oa.Free(c).n and everything.spec(everything.x0) == c
    p = dk6.Part(c, free=["base", "metal[0].ra"])
    assert p.moving == ["params.r_bot", "params.r_top", "metal[0].ra"]
    s = p.spec(np.clip(p.x0 + 0.1, 0, 1))
    assert s["metal"] [1] == c["metal"][1] and s["metal"][0]["a"] == c["metal"][0]["a"]      # the rest did not move
    assert s["params"] != c["params"] and s["metal"][0]["ra"] != c["metal"][0]["ra"] and s["metal"][0]["rb"] == 3.0
    t = dk6.Part(c, free=["metal[1].width"], ties=[["metal[0].a.phi", "metal[0].b.phi"]])
    assert t.moving == ["metal[1].width", "metal[0].a.phi = metal[0].b.phi"] and list(t.wrap) == [False, True]
    x = t.x0.copy(); x[1] += 0.25                                   # a quarter turn of the whole rod
    s = t.spec(x)
    assert s["metal"][0]["a"][2] == 90.0 and s["metal"][0]["b"][2] == 90.0 and s["metal"][0]["a"][:2] == [0.0, 0.5]
    viacli = dk6._part(c, NS(free="metal[1].width", tie="metal[0].a.phi=metal[0].b.phi,metal[0].ra=metal[0].rb"))
    assert viacli.moving == ["metal[1].width", "metal[0].a.phi = metal[0].b.phi", "metal[0].ra = metal[0].rb"]
    for free, ties, word in ((["metal[5]"], None, "names no number"), (["metal[0].zz"], None, "names no number"),
                             (["rod0"], None, "bad selector"), (None, [["metal[0].a", "metal[0].b"]], "single numbers"),
                             (None, [["metal[0].ra"]], "two or more"), (None, [["metal[0].ra", "metal[0].a.phi"]], "cannot mix")):
        with pytest.raises(ValueError, match=word):
            dk6.Part(c, free, ties)


def test_a_scripted_round_through_the_tool(round_dir):
    assert dk6.cmd_status(NS())["budget"] == dict(used=0, total=20, remaining=20, uncharged_failures=dict(used=0, left=20))
    chk = dk6.cmd_check(NS(spec=json.dumps(DESIGN)))                                     # free, the real print check
    assert chk["ok"] is True and chk["structure"] == "frustum + 1 rod, 1 plate" and chk["build"]["fluid_mL"] == pytest.approx(150.0, abs=0.03)
    r = dk6.cmd_try(NS(spec=json.dumps(CROSSBAR), climb="3"))                            # a horizontal bar does not print
    assert r["ok"] is False and r["charged"] == 0 and any("down-facing" in s for s in r["print_issues"])
    assert dk6.cmd_check(NS(spec="{not json"))["ok"] is False

    r = dk6.cmd_try(NS(spec=json.dumps(DESIGN), climb="3"))                              # 1 + 3 calls
    assert r["ok"] and r["charged"] == 4 and r["budget"]["used"] == 4
    assert [c["phase"] for c in r["calls"]] == ["propose", "climb", "climb", "climb"]
    assert all(c["structure"] == "frustum + 1 rod, 1 plate" for c in r["calls"])         # the climb keeps the structure
    again = dk6.cmd_try(NS(spec=json.dumps(DESIGN)))
    assert again["ok"] is False and again["charged"] == 0 and "already evaluated" in again["error"]

    r = dk6.cmd_sample(NS(kinds="rod,rod,bump,plate", n="3"))                            # 3 calls, a new structure
    assert r["charged"] == 3 and all(c["structure"] == "frustum + 2 rod, 1 plate, 1 bump" and c["phase"] == "sample" for c in r["calls"])
    best = r["round_best"]
    assert best["structure"] == "frustum + 2 rod, 1 plate, 1 bump"                       # the fake rewards primitives
    assert dk6.cmd_sample(NS(kinds="rod,cone", n="1"))["ok"] is False

    r = dk6.cmd_climb(NS(eval_id=best["eval_id"], calls="5", free="base,metal[0].ra"))
    assert r["charged"] == 5 and r["budget"]["remaining"] == 8 and r["numbers_moving"] == ["params.r_bot", "params.r_top", "metal[0].ra"]
    led = json.loads((round_dir / "ledger.json").read_text())
    start = next(h for h in led["history"] if h["eval_id"] == best["eval_id"])["spec"]
    assert all(h["spec"]["metal"][1:] == start["metal"][1:] and h["spec"]["metal"][0]["a"] == start["metal"][0]["a"]
               for h in led["history"][-5:])                                              # only the named numbers moved
    assert r["round_best"]["objective"] >= best["objective"]

    over = dk6.cmd_climb(NS(eval_id=best["eval_id"], calls="9"))                         # 9 > 8 left
    assert over["ok"] is False and over["charged"] == 0 and "budget" in over["error"]
    assert dk6.cmd_climb(NS(eval_id="nope", calls="1"))["ok"] is False
    with pytest.raises(ValueError, match="names no number"):                             # main() turns this into an error answer
        dk6.cmd_climb(NS(eval_id=best["eval_id"], calls="1", free="metal[7]"))
    assert dk6.cmd_show(NS(eval_id=best["eval_id"]))["charged"] == 0

    st = dk6.cmd_status(NS())
    assert st["budget"]["used"] == 12 and {g["structure"]: g["calls"] for g in st["structures_tried"]} == \
        {"frustum + 1 rod, 1 plate": 4, "frustum + 2 rod, 1 plate, 1 bump": 8}
    assert len(led["history"]) == 12 and all(h["by"] == "agent" and h["charged"] for h in led["history"])
    assert len({json.dumps(h["spec"], sort_keys=True) for h in led["history"]}) == 12    # nothing charged twice

    # the decision must describe what was actually done
    first = led["history"][0]["eval_id"]
    good = dict(decision="deliver", diagnosis="one pin and one fin left a ring of twins at mid height (same_height_ring 0.31)",
                proposals=[dict(eval_id=first, structure="one standing pin and one fin on the wall at 120 deg",
                                targeted_deficiency="symmetry_twins", rationale="two different objects break both mirrors",
                                outcome="climbed to the high teens, twins remained in a ring"),
                           dict(eval_id=st["best"]["eval_id"], structure="two rods, a bump and a fin spread over the azimuth",
                                targeted_deficiency="blind_sector_or_height", rationale="more metal in the blind sectors 120-180 and 300-360",
                                outcome="best of the round after the climb, sectors now even")],
                best_eval_id=st["best"]["eval_id"], final_assessment="crowded lines above 5 GHz still cost three windows",
                binding_constraint=None, proposed_relaxation=None)
    assert dk6.cmd_validate(NS(decision=json.dumps(good)))["verdict"] == "PASS"
    assert any("best_eval_id" in e for e in dk6.cmd_validate(NS(decision=json.dumps(dict(good, best_eval_id=first))))["errors"])
    invented = dict(good, proposals=good["proposals"] + [dict(good["proposals"][0], eval_id="0123456789abcdef")])
    assert any("not a design evaluated" in e for e in dk6.cmd_validate(NS(decision=json.dumps(invented)))["errors"])
    twice = dict(good, proposals=good["proposals"] + [good["proposals"][0]])
    assert any("listed twice" in e for e in validate_decision_d6(twice, led["history"])["errors"])
    assert validate_decision_d6(dict(good, decision="escalate"), led["history"])["verdict"] == "FAIL"
    assert dk6.cmd_validate(NS(decision="{"))["verdict"] == "FAIL"

    # the agent stopped with 8 calls unspent: the harness climbs from the best design to the full budget
    s, n_agent, n_fill = run_d6.finish_round(round_dir, led, "full", dict(model="m", effort="e"))
    assert (n_agent, n_fill) == (12, 8) and len(s["history"]) == 20 and s["arm"] == "agent"
    assert [h["by"] for h in s["history"]] == ["agent"] * 12 + ["harness"] * 8
    assert all(h["structure"] == "frustum + 2 rod, 1 plate, 1 bump" and h["phase"] == "harness_fill" for h in s["history"][12:])
    assert s["best_dof"] == max(h["dof"] for h in s["history"]) and s["params"]["calls_by_harness"] == 8
    assert len(s["best_so_far"]) == 20 and s["best_n_prims"] == 4


def test_failures_before_the_solve_are_free_and_stop_the_climb(round_dir):
    bad = dict(BASE, metal=[PIN, dict(BUMP, r=3.33)])
    r = dk6.cmd_try(NS(spec=json.dumps(bad), climb="5"))
    assert r["ok"] and r["charged"] == 0 and r["n_failed"] == 1 and "not started" in r["note"]
    assert r["budget"] == dict(used=0, total=20, remaining=20, uncharged_failures=dict(used=1, left=19))
    assert r["calls"][0]["charged"] is False and r["calls"][0]["call"] is None and r["round_best"] is None
    led = json.loads((round_dir / "ledger.json").read_text())
    led["history"] += [dict(led["history"][0], i=k + 2, spec=dict(BASE, metal=[dict(PIN, ra=3.0 + 0.01 * (k + 1))])) for k in range(19)]
    (round_dir / "ledger.json").write_text(json.dumps(led))                              # 20 free failures used up
    r = dk6.cmd_try(NS(spec=json.dumps(dict(BASE, metal=[FIN, dict(BUMP, r=3.33)]))))
    assert r["charged"] == 1 and r["budget"]["used"] == 1 and r["calls"][0]["charged"] is True


def test_killed_command_has_still_paid_for_its_calls(round_dir, monkeypatch):
    calls = {"n": 0}

    def dies_on_third(spec, brief, log, run_id, timeout_s=None):
        calls["n"] += 1
        if calls["n"] == 3:
            raise KeyboardInterrupt
        return fake_eval(spec, brief, log, run_id)
    monkeypatch.setattr(oa, "run_eval", dies_on_third)
    with pytest.raises(KeyboardInterrupt):
        dk6.cmd_try(NS(spec=json.dumps(DESIGN), climb="5"))
    assert dk6.cmd_status(NS())["budget"]["used"] == 2


def _fake_fields(monkeypatch):
    monkeypatch.setattr(predict, "load", lambda eid, cache: dict(eval_id=eid))
    monkeypatch.setattr(predict, "mode_maps", lambda F: dict(eval_id=F["eval_id"], cells="c", modes=[
        dict(mode=0, f_GHz=3.0, E_by_height=[0.2] * 5, lowers_most=[dict(at=[0.5, 0.75, 30.0], MHz_per_mL=-9.0)],
             raises_most=[dict(at=[0.1, 0.25, 90.0], MHz_per_mL=4.0)])]))
    monkeypatch.setattr(predict, "rank_additions", lambda eid, cands, cache, draws=3: (17.0, [1.5 - i for i in range(len(cands))]))
    monkeypatch.setattr(predict, "predict", lambda F, prim: dict(
        isolated_lines=18, isolated_lines_pred=19, twin_pairs=2, twin_pairs_pred=1, metal_in_fluid_mL=0.4,
        modes=[dict(mode=i, f_GHz=3.0 + 0.1 * i, shift_MHz=float(i) - 3.0) for i in range(7)],
        notes=["first-order estimate", "%s: reliability note" % prim["type"]]))


def test_maps_and_predict_and_the_two_ablations(round_dir, monkeypatch):
    _fake_fields(monkeypatch)
    eid = dk6.cmd_try(NS(spec=json.dumps(DESIGN)))["proposed"]["eval_id"]
    m = dk6.cmd_maps(NS(eval_id=eid))
    assert m["ok"] and m["charged"] == 0 and "lowers_most" in m["modes"][0] and "how_to_read" in m
    one = dk6.cmd_predict(NS(eval_id=eid, add=json.dumps(BUMP)))
    c = one["candidates"][0]
    assert one["ok"] and one["charged"] == 0 and c["predicted_objective_change"] == 1.5 and c["isolated_lines"] == "18 -> 19"
    assert c["printable"] is True and len(c["modes"]) == 7 and [s["shift_MHz"] for s in c["largest_shifts"]] == [-3.0, 3.0, -2.0, 2.0]
    many = dk6.cmd_predict(NS(eval_id=eid, add=json.dumps([BUMP, dict(BUMP, r=10.0), dict(BUMP, c=[0.2, 1.0, 30.0])])))
    assert [c["i"] for c in many["candidates"]] == [0, 1, 2] and "modes" not in many["candidates"][0]
    assert many["candidates"][1]["printable"] is False and any("down-facing" in s for s in many["candidates"][1]["print_issues"])
    for add, word in ((json.dumps(dict(BUMP, r=2.0)), "outside"), ("[]", "1-16"), ("{", "not valid JSON"),
                      (json.dumps([BUMP] * 17), "1-16")):
        r = dk6.cmd_predict(NS(eval_id=eid, add=add))
        assert r["ok"] is False and word in r["error"]
    assert dk6.cmd_predict(NS(eval_id="nope", add=json.dumps(BUMP)))["ok"] is False
    assert dk6.cmd_status(NS())["budget"]["used"] == 1                                   # all of that was free

    monkeypatch.setattr(dk6, "VARIANT", "nopred")
    assert "lowers_most" not in dk6.cmd_maps(NS(eval_id=eid))["modes"][0]
    assert "not available" in dk6.cmd_predict(NS(eval_id=eid, add=json.dumps(BUMP)))["error"]
    monkeypatch.setattr(dk6, "VARIANT", "score")
    assert "not available" in dk6.cmd_maps(NS(eval_id=eid))["error"] and "not available" in dk6.cmd_predict(NS(eval_id=eid, add="{}"))["error"]
    out = dk6._summary(dict(ok=True, eval_id="x", freq_GHz=[3.0], diagnostics=dict(blob={}),
                            score=dict(objective=12.0, objective_nominal=15.0, n_resolvable=4, blob=dict(a=1))))
    assert "diagnostics" not in out and "freq_GHz" not in out and out["score"] == dict(objective=12.0, objective_nominal=15.0)


def test_compact_json_is_still_json():
    obj = dict(a=[dict(f_GHz=3.0 + 0.1 * i, status="tracked", beta=[0.1, 0.2]) for i in range(40)], b="x" * 300, c=dict(d=None, e=[]))
    text = dk6.dumps(obj)
    assert json.loads(text) == obj and len(text.splitlines()) < 60 and max(len(l) for l in text.splitlines()) < 400


def test_the_command_line_and_the_watchdog(tmp_path):
    env = dict(__import__("os").environ, DK_ROUND=str(tmp_path), PYTHONIOENCODING="utf-8")
    (tmp_path / "ledger.json").write_text(json.dumps(dict(brief="D6", budget=5, seed=0, variant="full", n_cmd=0, used=0,
                                                          free_fails=0, history=[], free_cmds={})))
    p = subprocess.run([sys.executable, str(REPO / "agent" / "dk6.py"), "climb", "--eval-id", "nope", "--calls", "2"],
                       cwd=REPO, env=env, capture_output=True, text=True)
    assert json.loads(p.stdout)["ok"] is False and "no design with eval_id" in json.loads(p.stdout)["error"]
    p = subprocess.run([sys.executable, str(REPO / "agent" / "dk6.py"), "status"], cwd=REPO, env=env, capture_output=True, text=True)
    assert json.loads(p.stdout)["budget"]["total"] == 5
    assert json.loads((tmp_path / "ledger.json").read_text())["free_cmds"] == {"status": 1}
    assert "status" in (tmp_path / "dk.log").read_text()
    code = ("import time, agent.dk6 as dk\n"
            "with dk.watchdog(0.3, 'the print check'):\n"
            "    time.sleep(30)\n"
            "print('not reached')\n")
    t0 = time.time()
    p = subprocess.run([sys.executable, "-c", code], cwd=REPO, capture_output=True, text=True)
    out = json.loads(p.stdout)
    assert out["ok"] is False and out["charged"] == 0 and "did not return" in out["error"] and time.time() - t0 < 25


def test_clean_room_check_workspace_and_prompt(tmp_path, monkeypatch):
    dirty = tmp_path / "project"; (dirty / "ws").mkdir(parents=True)
    (dirty / "CLAUDE.md").write_text("project notes")
    assert run_d6.clean_room_problem(dirty / "ws") == dirty / "CLAUDE.md"
    clean = tmp_path / "clean_ws"; clean.mkdir()
    assert run_d6.clean_room_problem(clean) is None
    monkeypatch.setattr(rr, "WS_ROOT", clean)
    monkeypatch.setattr(rr, "sweep_dk_processes", lambda tool=None: None)
    ws = run_d6.make_workspace("D6_agentnopred_s0", tmp_path / "round", "nopred")
    dk = (ws / "dk").read_text()
    assert "agent/dk6.py" in dk and "DK_VARIANT=nopred" in dk and "DK_ROUND=" in dk
    st = json.loads((ws / ".claude" / "settings.json").read_text())
    assert st["permissions"]["allow"] == ["Bash(./dk *)", "Skill(design-kit)"] and "Read" in st["permissions"]["deny"]
    md = (ws / "CLAUDE.md").read_text(encoding="utf-8")
    assert "This round: no predictor" in md and "body frame" in md.lower()
    assert (ws / ".claude" / "skills" / "design-kit" / "SKILL.md").exists()
    ws = run_d6.make_workspace("D6_agent_s0", tmp_path / "round", "full", link=str(tmp_path / "share"))
    assert "agent/dk_link.py" in (ws / "dk").read_text() and "DK_LINK_ROUND='D6_agent_s0'" in (ws / "dk").read_text()
    assert "This round" not in (ws / "CLAUDE.md").read_text(encoding="utf-8")
    p = run_d6.build_prompt(48)
    assert "48 charged solver calls" in p and "Nothing has been solved yet" in p and "first 20 such designs" in p and "./dk predict" in p
    assert "./dk predict" not in run_d6.build_prompt(48, "nopred") and "./dk maps" not in run_d6.build_prompt(48, "score")
    assert [run_d6.run_id_for(1, v) for v in ("full", "score", "nopred")] == ["D6_agent_s1", "D6_agentscore_s1", "D6_agentnopred_s1"]
    assert run_d6.run_id_for(0, "full", 8) == "D6_agent_s0_b8"
    # the skill's example design is one the tool accepts and the print check passes
    skill = (REPO / "agent" / "workspace_d6" / ".claude" / "skills" / "design-kit" / "SKILL.md").read_text(encoding="utf-8")
    example = json.loads(skill.split("```json")[1].split("```")[0])
    monkeypatch.setattr(dk6, "ROUND", tmp_path / "none")
    assert dk6.cmd_check(NS(spec=json.dumps(example)))["ok"] is True


def test_a_whole_d6_round_through_the_link(tmp_path, monkeypatch):
    """init -> forwarded ./dk commands -> finish, with the solver side in tmp and a fake objective."""
    monkeypatch.setattr(oa, "run_eval", fake_eval)
    monkeypatch.setattr(oa, "printable", lambda spec, brief=None: True)
    monkeypatch.setattr(dk6, "GATE_GB", 0.0)
    for m in (lw, run_d6):
        monkeypatch.setattr(m, "REPO", tmp_path)
    monkeypatch.setattr(lw, "LOG", tmp_path / "worker.log")
    rid = "D6_agentnopred_s3_b10"
    seen_variant = []

    def dk_inproc(r, argv):                                        # what run_dk does, without a new process
        monkeypatch.setattr(dk6, "ROUND", tmp_path / "runs" / r)
        seen_variant.append(json.loads((tmp_path / "runs" / r / "ledger.json").read_text())["variant"])
        a = dict(zip([x[2:].replace("-", "_") for x in argv[1::2]], argv[2::2]))
        return json.dumps(getattr(dk6, "cmd_" + argv[0])(NS(**a)))
    posted, stop = [], threading.Event()
    link = lk.Link(tmp_path / "share")

    def loop():
        while not stop.is_set():
            lw.serve(link, poll_s=0.02, once=True, dk=dk_inproc, post=posted.append)
            time.sleep(0.02)
    th = threading.Thread(target=loop, daemon=True); th.start()
    try:
        r = lk.call(link, rid, "init", dict(budget=10, seed=3, variant="nopred", prompt="P", ws_claude_md="W"), poll_s=0.05)
        assert r["ok"] and json.loads((tmp_path / "runs" / rid / "ledger.json").read_text())["variant"] == "nopred"
        assert (tmp_path / "runs" / rid / "prompt.md").read_text() == "P"
        r = lk.call(link, rid, "dk", dict(argv=["try", "--spec", json.dumps(DESIGN), "--climb", "2"]), poll_s=0.05)
        out = json.loads(r["stdout"])
        assert r["ok"] and out["charged"] == 3 and seen_variant == ["nopred"]
        r = lk.call(link, rid, "dk", dict(argv=["maps", "--eval-id", "x"]), poll_s=0.05)        # a D6 command: forwarded
        assert r["ok"] and "no design with eval_id" in json.loads(r["stdout"])["error"]
        assert lk.call(link, rid, "dk", dict(argv=["rm", "-rf"]), poll_s=0.05)["ok"] is False
        assert lk.call(link, "D5_agent_s0", "dk", dict(argv=["predict", "--eval-id", "x"]), poll_s=0.05)["ok"] is False
        assert lk.call(link, "D6_agentfoo_s0", "ping", poll_s=0.05)["ok"] is False
        best = out["round_best"]["eval_id"]
        decision = dict(decision="deliver", diagnosis="a pin and a fin; the climb raised the score a little",
                        proposals=[dict(eval_id=best, structure="one standing pin and one fin on the wall",
                                        targeted_deficiency="symmetry_twins", rationale="two objects break the mirrors of the body",
                                        outcome="best of the round after two climb steps")],
                        best_eval_id=best, final_assessment="only three calls were spent by the agent in this test",
                        binding_constraint=None, proposed_relaxation=None)
        meta = dict(returncode=0, wall_s=1.0, model="m", effort="e", agent_host="h",
                    result=dict(subtype="success", total_cost_usd=0.5, usage={}, num_turns=4, structured_output=decision))
        r = lk.call(link, rid, "finish", meta, poll_s=0.05)
        o = r["out"]
        assert r["ok"] and o["validator"]["verdict"] == "PASS" and (o["calls_by_agent"], o["calls_by_harness"]) == (3, 7)
        assert o["best_dof"] >= out["round_best"]["objective"] and o["variant"] == "nopred" and o["structures"]
        s = json.loads((tmp_path / "runs" / rid / "summary.json").read_text())
        assert s["arm"] == "agentnopred" and len(s["best_so_far"]) == 10 and s["run_id"] == rid
        for _ in range(100):
            if posted:
                break
            time.sleep(0.05)
        assert posted == [rid]                                                            # tolerance pass + report asked for
    finally:
        stop.set(); th.join(2)
    assert lw.brief_of(rid)["post"] == "baselines.open_post" and lw.brief_of("D5_agent_s0")["tool"] == "dk5.py"
