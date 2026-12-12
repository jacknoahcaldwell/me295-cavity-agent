"""D6 finishing stage (baselines/open_finish.py, runs_d6_finish.py, analysis/finalists.py): fake objective,
no solver."""
import json

import pytest

import baselines.open_finish as of
import baselines.openarms as oa
import runs_d6_finish as q
from tests.test_openarms import _fake


def _source(tmp_path, monkeypatch):
    _fake(monkeypatch)
    s = oa.run("randgram", 1, budget=12, out_dir=tmp_path / "D6_randgram_s1", n_explore=6)
    return s


def test_long_climb_starts_from_the_runs_best_and_keeps_its_structure(tmp_path, monkeypatch):
    src = _source(tmp_path, monkeypatch)
    s = of.run("D6_randgram_s1", 15, runs=tmp_path, out_dir=tmp_path / "fin")
    H = s["history"]
    assert s["run_id"] == "D6_finish_randgram_s1_c15" and s["arm"] == "finish"
    assert sum(h["charged"] for h in H) == 15 and H[0]["phase"] == "start"
    assert H[0]["spec"] == src["best"]["spec"] and H[0]["dof"] == src["best_dof"] == s["params"]["start_objective"]
    assert {tuple(h["kinds"]) for h in H} == {tuple(src["best"]["kinds"])}          # numbers move, structure does not
    assert all(h["phase"] == "climb" for h in H[1:]) and s["best_dof"] >= src["best_dof"]
    assert s["params"]["source_run"] == "D6_randgram_s1" and s["params"]["source_eval_id"] == src["best"]["eval_id"]
    assert json.loads((tmp_path / "fin" / "summary.json").read_text())["best_dof"] == s["best_dof"]


def test_a_named_design_and_left_out_primitives(tmp_path, monkeypatch):
    src = _source(tmp_path, monkeypatch)
    other = min((h for h in src["history"] if h["dof"] is not None and len(h["spec"]["metal"]) >= 2), key=lambda h: h["dof"])
    s = of.run("D6_randgram_s1", 4, eval_id=other["eval_id"], without=(0,), runs=tmp_path, out_dir=tmp_path / "fin2")
    assert s["history"][0]["spec"]["metal"] == other["spec"]["metal"][1:]
    assert s["run_id"] == "D6_finish_randgram_s1_e%s_w0_c4" % other["eval_id"][:6]
    with pytest.raises(SystemExit):
        of.run("D6_randgram_s1", 4, without=(9,), runs=tmp_path, out_dir=tmp_path / "fin3")
    with pytest.raises(SystemExit):
        of.source_design("D6_randgram_s1", "nope", runs=tmp_path)


def test_an_open_agent_round_can_be_a_source(tmp_path, monkeypatch):
    src = _source(tmp_path, monkeypatch)
    d = tmp_path / "D6_agent_s7"
    d.mkdir()
    (d / "ledger.json").write_text(json.dumps(dict(seed=7, history=src["history"])))
    row, seed = of.source_design("D6_agent_s7", runs=tmp_path)
    assert seed == 7 and row["dof"] == src["best_dof"]


def test_queue_plan_and_item_syntax(tmp_path, monkeypatch):
    assert q.parse_item("D6_agent_s2::4+6") == ("D6_agent_s2", None, (4, 6))
    assert q.parse_item("D6_agent_s1:be9647") == ("D6_agent_s1", "be9647", ())
    monkeypatch.setattr(q, "RUNS", tmp_path)
    P = q.plan(["D6_randgram_s4", "D6_agent_s2::4"], 120, 10)
    assert [s["name"] for s in P] == ["D6_finish_randgram_s4_c120", "D6_finish_agent_s2_w4_c120",
                                      "D6_finish_randgram_s4_c120_robust", "D6_finish_agent_s2_w4_c120_robust"]
    assert P[1]["args"][-2:] == ["--without", "4"] and P[2]["needs"] == P[0]["done"] and "--copies" in P[3]["args"]
    assert q.plan(["D6_randgram_s4"], 60, 0)[-1]["name"] == "D6_finish_randgram_s4_c60"


def test_finalists_report(tmp_path, monkeypatch):
    import analysis.finalists as fl
    src = _source(tmp_path / "runs", monkeypatch)
    (tmp_path / "runs" / "D6_randgram_s1" / "robust.json").write_text(json.dumps(dict(tolerance=dict(copies=[
        dict(ok=True, objective=20.0), dict(ok=True, objective=24.0), dict(ok=False, objective=None)]))))
    of.run("D6_randgram_s1", 6, runs=tmp_path / "runs", out_dir=tmp_path / "runs" / "D6_finish_randgram_s1_c6")
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "D6_dropped.json").write_text(json.dumps([dict(
        eval_id=src["best"]["eval_id"], prims=[dict(expected=200.0, removed=0.0)])]))
    monkeypatch.setattr(fl, "REPO", tmp_path); monkeypatch.setattr(fl, "RUNS", tmp_path / "runs")
    fl.main()
    md = (tmp_path / "results" / "D6_finalists.md").read_text()
    assert "| 1 | D6_randgram_s1 |" in md and "| 2 (1) | 22.0 | 20.0 |" in md and "dropped primitive" in md
    assert "| D6_finish_randgram_s1_c6 | D6_randgram_s1 |" in md
