"""Stage 3: the design language, the search driver, the agent's tool, the decision check, the link
tables.  Fake objective, no solver."""
import json
import re
from argparse import Namespace as NS

import numpy as np
import pytest

from freeform import decision, dk, link, run_agent, search, spec

A = {"body": {"kind": "tube", "height_mm": 80, "radius": [24, 28, 26, 22], "centre": [[0, 0], [5, 0], [8, 3], [4, 6]],
              "terms": [{"type": "lobes", "m": 3, "amp": 0.10, "phase_deg": 20, "twist_deg": 120}, {"type": "ribs", "n": 3, "amp": 0.04, "phase_deg": 0}]},
     "metal": [{"type": "rod", "a": [0.0, 0.45, 30], "b": [0.4, 0.5, 40], "ra": 3, "rb": 2.5},
               {"type": "bump", "c": [0.3, 1.0, 100], "r": 5, "repeat": {"n": 4, "dt": 0.12, "dphi": 60}}]}
B = {"body": {"kind": "tube", "height_mm": 70, "radius": [20, 30]}, "metal": []}


def test_terms_expand_to_a_grid_and_repeats_are_written_out():
    ex = spec.expand(A)
    st = ex["body"]["stations"]
    assert len(st) == 12 and len(st[0]["r"]) == 16 and st[0]["c"] == [0.0, 0.0] and st[-1]["c"] == [4.0, 6.0]
    r = np.array([s["r"] for s in st])
    assert abs(r[0].mean() - 24.0) < 0.5 and abs(r[-1].mean() - 22.0) < 0.5 and r.std(1).min() > 0.5        # lobed everywhere
    assert [m["type"] for m in ex["metal"]] == ["rod", "bump", "bump", "bump", "bump"]
    assert [m["c"] for m in ex["metal"][1:]] == [[0.3, 1.0, 100.0], [0.42, 1.0, 160.0], [0.54, 1.0, 220.0], [0.66, 1.0, 280.0]]
    assert spec.expand(ex) == ex                                                # a grid expands to itself
    plain = spec.expand(B)["body"]["stations"]
    assert plain[0]["r"] == [20.0] * 16 and plain[-1]["r"] == [30.0] * 16
    dent = spec.expand({"body": {"kind": "tube", "height_mm": 80, "radius": 26, "terms": [
        {"type": "dimple", "t": 0.5, "phi_deg": 90, "depth": 0.25, "size_t": 0.15, "size_deg": 40}]}})["body"]["stations"]
    r = np.array([s["r"] for s in dent])
    i, j = np.unravel_index(np.argmin(r), r.shape)
    assert r.min() < 21.0 and j == 4 and abs(i - 5.5) <= 1                      # the dent is at 90 deg, mid height


@pytest.mark.parametrize("bad, why", [
    ({"body": {"kind": "tube", "height_mm": 80}}, "stations' or 'radius"),
    ({"body": {"kind": "tube", "height_mm": 80, "radius": 26, "terms": [{"type": "spikes"}]}}, "unknown wall term"),
    ({"body": {"kind": "tube", "height_mm": 80, "radius": 26}, "metal": [{"type": "cut", "end": "top", "t": 0.9, "tilt_deg": 50, "repeat": {"n": 2}}]},
     "only rods, plates and bumps"),
    ({"body": {"kind": "tube", "height_mm": 80, "radius": 26}, "metal": [{"type": "bump", "c": [0.1, 1, 0], "r": 4, "repeat": {"n": 12, "dphi": 30}}] * 3},
     "the limit is 24"),
    ({"body": {"kind": "tube", "height_mm": 80, "radius": 26}, "volume_mL": 200}, "unknown keys"),
])
def test_bad_designs_are_refused_with_a_reason(bad, why):
    with pytest.raises(ValueError, match=why):
        spec.expand(bad)


def test_structure_names_the_idea_not_the_numbers():
    assert spec.structure(A) == "tube (bent x4, radius x4, lobes m3, ribs n3) + 1 rod, bump x4"
    assert spec.structure(B) == "tube (radius x2)"
    a2 = json.loads(json.dumps(A)); a2["body"]["terms"][0]["amp"] = 0.2; a2["metal"][0]["ra"] = 4
    assert spec.structure(a2) == spec.structure(A)


def test_family_is_the_design_as_written():
    fam = search.Family(A)
    assert fam.n == 32 and fam.names[0] == "body.height_mm" and "body.terms[0].twist_deg" in fam.names
    assert "metal[1].repeat.dphi" in fam.names and "body.terms[0].m" not in fam.names          # counts are not moved
    assert fam.spec(fam.x0) == search.canonical(A) and search.canonical(search.canonical(A)) == search.canonical(A)
    x = fam.x0.copy(); x[fam.names.index("body.terms[0].amp")] = 1.0
    assert fam.spec(x)["body"]["terms"][0]["amp"] == 0.35
    f2 = search.Family(A, free=["body.terms", "metal[0].ra"])
    assert [n for n, f in zip(f2.names, f2.free) if f] == ["body.terms[0].amp", "body.terms[0].phase_deg", "body.terms[0].twist_deg",
                                                            "body.terms[1].amp", "body.terms[1].phase_deg", "metal[0].ra"]
    rng = np.random.default_rng(0)
    c = search.step(rng, f2.x0, 0.1, f2.wrap, f2.free)
    assert np.array_equal(c[~f2.free], f2.x0[~f2.free]) and not np.array_equal(c[f2.free], f2.x0[f2.free])
    with pytest.raises(ValueError, match="nothing matches"):
        search.Family(A, free=["metal[7]"])
    with pytest.raises(ValueError, match=r"body.radius\[1\] = 60 is outside its range"):
        search.Family({"body": {"kind": "tube", "height_mm": 80, "radius": [24, 60]}})
    grid = search.Family(spec.expand(B))
    assert grid.n == 1 + 12 * (2 + 16)


def _fake(monkeypatch, fail_first=0):
    n = [0]

    def fake_eval(s, log=None, run_id=None, timeout_s=None, cache=None):
        n[0] += 1
        if n[0] <= fail_first:
            return dict(ok=False, reason="solver: NgException('Meshing failed!')", solver_called=True, failed_stage="mesh", before_solve=True)
        t = (s["body"].get("terms") or [{}])[0]
        y = 20.0 + 40.0 * float(t.get("amp", 0.0)) + 2.0 * len(s.get("metal", []))
        eid = "%016x" % (abs(hash(json.dumps(s, sort_keys=True))) % 16 ** 16)
        return dict(ok=True, eval_id=eid, seconds=0.0, cached=False, solver_called=True, before_solve=False,
                    score=dict(objective=round(y, 3), objective_nominal=round(y + 2, 3), n_trackable_windows=22), solver=dict(n_dofs=1000))
    monkeypatch.setattr(search, "run_eval", fake_eval)
    monkeypatch.setattr(search, "printable", lambda s: (True, [], {}, {}))
    return n


def test_search_charges_and_climbs_like_the_d6_arms(tmp_path, monkeypatch):
    _fake(monkeypatch, fail_first=2)
    S = search.Search("t", tmp_path, budget=8, seed=1)
    fam = search.Family(A, free=["body.terms[0].amp"])
    y, res, paid = S.evaluate(fam, fam.x0, phase="propose")
    assert (y, paid, S.charged, S.free_fails) == (0.0, False, 0, 1)             # failed before the solve: not charged
    y, res, paid = S.evaluate(fam, fam.x0, phase="propose")
    assert paid is False and S.free_fails == 2
    y, res, paid = S.evaluate(fam, fam.x0, phase="propose")
    assert paid and y == 28.0 and S.charged == 1
    x, y2, sig, done = search.climb(S, fam, fam.x0, y, 20)
    assert done == 7 and S.left == 0 and y2 >= y                                # stops at the budget
    H = S.history
    assert all(h["structure"] == fam.structure for h in H) and [h["phase"] for h in H[:3]] == ["propose"] * 3
    amps = [h["spec"]["body"]["terms"][0]["amp"] for h in H[3:]]
    assert len(set(amps)) == len(amps)                                          # no design twice
    others = {json.dumps({k: v for k, v in h["spec"]["body"]["terms"][0].items() if k != "amp"}) for h in H}
    assert len(others) == 1                                                     # only the free number moved
    s = S.summary()
    assert s["best_dof"] == max(h["dof"] or 0 for h in H) and s["n_free_fails"] == 2 and len(s["best_so_far"]) == 8


def _round(tmp_path, monkeypatch, budget=6):
    monkeypatch.setattr(run_agent, "RUNS", tmp_path)
    rdir, _ = run_agent.init_round("F1_free_s5_b%d" % budget, budget, 5, "full", "P", "W")
    monkeypatch.setattr(dk, "ROUND", rdir)
    monkeypatch.setattr(dk, "_cached", lambda eid, led: dict(ok=True, eval_id=eid, score=dict(objective=1.0), diagnostics={}))
    return rdir


def test_a_round_through_the_tool(tmp_path, monkeypatch):
    _fake(monkeypatch)
    rdir = _round(tmp_path, monkeypatch)
    assert dk.cmd_status(None)["budget"] == dict(total=6, used=0, remaining=6, uncharged_failures=dict(used=0, left=30))
    r = dk.cmd_check(NS(spec=json.dumps(A), free="body.terms"))
    assert r["ok"] and r["charged"] == 0 and r["numbers"]["count"] == 32 and len(r["numbers"]["moved_by_a_climb"]) == 5
    r = dk.cmd_try(NS(spec=json.dumps(A), climb=2, free="body.terms[0].amp"))
    assert r["ok"] and r["charged"] == 3 and r["proposed"]["objective"] == 28.0 and r["budget"]["remaining"] == 3
    r2 = dk.cmd_try(NS(spec=json.dumps(B), climb=0, free=None))
    assert r2["charged"] == 1 and r2["proposed"]["objective"] == 20.0
    best = dk.cmd_status(None)["best"]
    r3 = dk.cmd_climb(NS(eval_id=best["eval_id"], calls=2, free="body.terms[0].amp"))
    assert r3["charged"] == 2 and r3["round_best"]["objective"] >= best["objective"]
    with pytest.raises(ValueError, match="0 are left"):
        dk.cmd_climb(NS(eval_id=best["eval_id"], calls=2, free=None))
    with pytest.raises(ValueError, match="no solved design"):
        dk.cmd_show(NS(eval_id="nope"))
    assert dk.cmd_show(NS(eval_id=best["eval_id"]))["design_as_written"]["body"]["kind"] == "tube"
    st = dk.cmd_status(None)
    assert [s["structure"] for s in st["structures_tried"]] == [spec.structure(A), spec.structure(B)]
    led = json.loads((rdir / "ledger.json").read_text())
    assert led["used"] == 6 and led["n_cmd"] == 3 and all(h["by"] == "agent" for h in led["history"])
    # the decision
    ids = [s["best_eval_id"] for s in st["structures_tried"]]
    good = dict(decision="deliver", summary="Two structures were tried: a lobed bent tube with metal and a plain flared tube.",
                concepts=[dict(eval_id=e, name="concept %d" % i, idea="what the shape is meant to do to the modes",
                               evidence="objective and tracked lines from the tool") for i, e in enumerate(ids)],
                best_eval_id=st["best"]["eval_id"], lessons="The lobed body scored higher; the flared tube has too few tracked lines.")
    assert decision.validate(good, led["history"]) == dict(verdict="PASS", errors=[])
    assert dk.cmd_validate(NS(decision=json.dumps(good)))["verdict"] == "PASS"
    twice = dict(good, concepts=[good["concepts"][0], dict(good["concepts"][0])])
    assert any("listed twice" in e for e in decision.validate(twice, led["history"])["errors"])
    same = [h["eval_id"] for h in led["history"] if h["structure"] == spec.structure(A) and h["dof"] is not None][:2]
    retuned = dict(good, concepts=[dict(good["concepts"][0], eval_id=e) for e in same])
    assert any("same structure" in e for e in decision.validate(retuned, led["history"])["errors"])
    assert any("round's best" in e for e in decision.validate(dict(good, best_eval_id=ids[1]), led["history"])["errors"])
    H2 = json.loads(json.dumps(led["history"]))                                 # four concepts on one body: refused
    base = next(h for h in H2 if h["dof"] is not None)
    fake = [dict(base, eval_id="e%d" % k, structure=base["structure"].split(" + ")[0] + " + %d rod" % (k + 1)) for k in range(4)]
    four = dict(good, concepts=[dict(good["concepts"][0], eval_id="e%d" % k) for k in range(4)], best_eval_id=max(H2 + fake, key=lambda h: h["dof"] or 0)["eval_id"])
    assert any("only 1 different bodies" in e for e in decision.validate(four, H2 + fake)["errors"])
    # closing the round
    out = run_agent.close_round(rdir.name, dict(returncode=0, wall_s=1.0, model="m", result=dict(subtype="success", structured_output=good,
                                                                                               total_cost_usd=1.5, num_turns=3)))
    assert out["validator"]["verdict"] == "PASS" and out["calls_by_agent"] == 6 and out["best_eval_id"] == st["best"]["eval_id"]
    assert (rdir / "summary.json").exists() and json.loads((rdir / "summary.json").read_text())["best_dof"] == out["best_dof"]
    with pytest.raises(RuntimeError, match="already finished"):
        run_agent.init_round(rdir.name, 6, 5)


def test_a_failed_proposal_is_not_climbed_and_an_unprintable_one_costs_nothing(tmp_path, monkeypatch):
    _fake(monkeypatch, fail_first=1)
    _round(tmp_path, monkeypatch)
    r = dk.cmd_try(NS(spec=json.dumps(A), climb=3, free=None))
    assert r["ok"] is False and r["charged"] == 0 and "was not started" in r["note"] and r["budget"]["uncharged_failures"]["used"] == 1
    monkeypatch.setattr(search, "printable", lambda s: (False, ["the wall leans over the fluid"], {}, {}))
    r = dk.cmd_try(NS(spec=json.dumps(A), climb=3, free=None))
    assert r["ok"] is False and r["charged"] == 0 and r["print_issues"] and r["budget"]["used"] == 0


def test_workspace_prompt_and_link_tables():
    p = run_agent.build_prompt(120)
    assert "120 charged solver calls" in p and "first 30" in p
    assert run_agent.run_id_for(0) == "F1_free_s0" and run_agent.run_id_for(3, 40) == "F1_free_s3_b40"
    assert link.ROUND_RE.fullmatch("F1_free_s0") and link.ROUND_RE.fullmatch("F1_free_s3_b40") and not link.ROUND_RE.fullmatch("D6_agent_s0")
    from pathlib import Path
    root = Path(run_agent.__file__).resolve().parent
    for f in link.PACKAGE:
        assert (root / f).exists(), f
    banned = re.compile("hyb_t65|hybrid_profile|candidates_round2|hfss_ref|August|r06l45|taper plus", re.I)
    for f in list((root / "workspace").rglob("*.md")) + list(root.glob("*.py")):
        assert not banned.search(f.read_text(encoding="utf-8")), f.name      # the clean room holds here too
    skill = (root / "workspace" / ".claude" / "skills" / "design-kit" / "SKILL.md").read_text(encoding="utf-8")
    for block in skill.split("```json")[1:3]:                                  # the skill's two examples are valid designs
        d = json.loads(block.split("```")[0])
        assert search.canonical(d) and spec.expand(d)["body"]["stations"]
    assert all(c in ("status", "check", "try", "climb", "show", "validate") for c in link.COMMANDS)


def test_the_free_worker_waits_for_another_worker_to_stop(tmp_path):
    import time
    import agent.link as lk
    L = lk.Link(tmp_path / "share")
    assert link.wait_until_alone(L) < 1.0                                       # nobody there: starts at once
    L.put("worker.json", json.dumps(dict(t=time.time(), host="other")))
    said, naps = [], []

    def nap(s):                                                                 # the other worker stops after the second look
        naps.append(s)
        if len(naps) == 2:
            L.put("worker.json", json.dumps(dict(t=time.time() - 1000.0, host="other")))
    link.wait_until_alone(L, say=said.append, sleep=nap)
    assert len(naps) == 2 and len(said) == 1 and "another link worker is alive" in said[0]


def test_tolerance_copies_move_every_dimension_a_little(tmp_path, monkeypatch):
    from freeform import design, post
    rng = np.random.default_rng(0)
    c = post.perturbed(A, rng)
    assert c is not None and "stations" in c["body"] and len(c["metal"]) == 5            # a scaled grid, repeats written out
    lay = design.layout(spec.expand(A), 150.0)
    r0 = np.array([s["r"] for s in lay.body["stations"]]); r1 = np.array([s["r"] for s in c["body"]["stations"]])
    d = r1 - r0
    assert 0.08 < d.std() < 0.25 and np.abs(d).max() < 0.8 and abs(d.mean()) < 0.05      # about N(0, 0.15 mm) per radius
    m0, m1 = spec.expand(A)["metal"], c["metal"]
    assert all(a["type"] == b["type"] for a, b in zip(m0, m1)) and m0[0]["ra"] != m1[0]["ra"] and abs(m0[0]["ra"] - m1[0]["ra"]) < 0.8
    assert abs(m1[1]["c"][0] - m0[1]["c"][0]) < 0.02 and abs(m1[1]["c"][2] - m0[1]["c"][2]) < 3.0
    assert search.printable(c)[0]
    # the pass over a round, with a fake solver
    _fake(monkeypatch)
    monkeypatch.setattr(run_agent, "RUNS", tmp_path); monkeypatch.setattr(post, "RUNS", tmp_path)
    from freeform import gallery
    monkeypatch.setattr(gallery, "RUNS", tmp_path)
    rdir, _ = run_agent.init_round("F1_free_s7_b3", 3, 7)
    monkeypatch.setattr(dk, "ROUND", rdir)
    monkeypatch.setattr(dk, "_cached", lambda eid, led: dict(ok=True, eval_id=eid))
    dk.cmd_try(NS(spec=json.dumps(A), climb=0, free=None)); dk.cmd_try(NS(spec=json.dumps(B), climb=0, free=None))
    monkeypatch.setattr(post, "perturbed", lambda written, rng, tol_mm=0.15, tries=40: json.loads(json.dumps(written)))
    out = post.tolerance_for_run("F1_free_s7_b3", copies=3, jobs=1, say=lambda s: None)
    assert len(out["designs"]) == 2 and all(d["n_ok"] == 3 and d["mean"] == d["objective"] for d in out["designs"].values())
    assert json.loads((rdir / "robust.json").read_text())["copies"] == 3


def test_finishing_climb_and_finalists(tmp_path, monkeypatch):
    from freeform import finalists, finish, gallery, post, run_finish
    _fake(monkeypatch)
    for m in (run_agent, post, gallery, finish, finalists, run_finish):
        monkeypatch.setattr(m, "RUNS", tmp_path)
    monkeypatch.setattr(finalists, "HERE", tmp_path)
    rdir, _ = run_agent.init_round("F1_free_s8_b2", 2, 8)
    monkeypatch.setattr(dk, "ROUND", rdir)
    monkeypatch.setattr(dk, "_cached", lambda eid, led: dict(ok=True, eval_id=eid))
    dk.cmd_try(NS(spec=json.dumps(A), climb=0, free=None)); dk.cmd_try(NS(spec=json.dumps(B), climb=0, free=None))
    row = finish.source("F1_free_s8_b2")
    assert row["dof"] == 28.0 and finish.source("F1_free_s8_b2", row["eval_id"][:6])["eval_id"] == row["eval_id"]
    assert finish.run_id_for("F1_free_s8_b2", row, ["metal"], 250) == "F1_finish_s8_b2_%s_metal_c250" % row["eval_id"][:8]
    assert finish.tag_of(None) == "all" and finish.tag_of(["body.terms", "metal[0].b"]) == "body-terms-metal-0--b"
    monkeypatch.setattr(post, "perturbed", lambda written, rng, tol_mm=0.15, tries=40: json.loads(json.dumps(written)))
    monkeypatch.setattr(gallery, "gallery", lambda run, top=None: None)          # no pictures in a unit test
    rid = finish.run("F1_free_s8_b2", 9, free=["body.terms[0].amp"], copies=3, jobs=1, say=lambda s: None)
    led = json.loads((tmp_path / rid / "ledger.json").read_text())
    H = led["history"]
    assert len(H) == 9 and H[0]["phase"] == "start" and H[0]["dof"] == 28.0 and all(h["phase"] == "climb" for h in H[1:])
    assert led["source"]["eval_id"] == row["eval_id"] and led["source"]["free"] == ["body.terms[0].amp"]
    s = json.loads((tmp_path / rid / "summary.json").read_text())
    assert s["best_dof"] >= 28.0 and s["params"]["moved"] == ["body.terms[0].amp"]
    rb = json.loads((tmp_path / rid / "robust.json").read_text())
    assert list(rb["designs"]) == [s["best"]["eval_id"]] and rb["designs"][s["best"]["eval_id"]]["n_ok"] == 3
    assert finish.run("F1_free_s8_b2", 9, free=["body.terms[0].amp"], copies=3, jobs=1, say=lambda s: None) == rid     # finished: nothing redone
    (tmp_path / "F1_free_s8_b2" / "robust.json").write_text("{}")
    P = run_finish.plan(["F1_free_s8_b2::metal", "F1_free_s8_b2:%s:all" % row["eval_id"][:6], "F1_free_s9::auto"], 250)
    assert P[2]["name"] is None and P[2]["round"] == "F1_free_s9"; P = P[:2]
    assert finish.auto_free(row) == ["metal"] and finish.auto_free(dict(spec=B)) is None
    assert [p["name"].split("_")[-2] for p in P] == ["metal", "all"] and P[0]["args"][:3] == ["-m", "freeform.finish", "--from"]
    finalists.main()
    md = (tmp_path / "results" / "finalists.md").read_text()
    assert rid in md and "climb of %s from 28.0" % row["eval_id"][:8] in md
