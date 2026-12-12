"""The file-drop link between the agent's machine and the solver machine (agent/link.py,
agent/link_worker.py): folder transport in a temp dir, fake objective, no solver and no model."""
import hashlib
import json
import threading
import time

import pytest

import agent.dk5 as dk5
import agent.link as lk
import agent.link_worker as lw
import agent.run_d5 as run_d5
import baselines.run_baseline as rb

LAYOUT = {"family": "frustum", "params": {"r_bot": 24.0, "r_top": 22.0},
          "features3d": [{"type": "offaxis_post", "end": "bottom", "r_frac": 0.5, "angle_deg": 20.0, "post_r": 4.0, "post_len": 30.0},
                         {"type": "offaxis_post", "end": "top", "r_frac": 0.6, "angle_deg": 200.0, "post_r": 3.0, "post_len": 20.0}]}


_STOP = []


@pytest.fixture(autouse=True)
def _stop_workers():
    yield
    for ev in _STOP:
        ev.set()
    time.sleep(0.15)
    _STOP.clear()


def _worker(link, **kw):
    """A worker thread for the duration of one test."""
    ev = threading.Event()
    _STOP.append(ev)

    def loop():
        while not ev.is_set():
            lw.serve(link, poll_s=0.05, once=True, **kw)
            time.sleep(0.05)
    threading.Thread(target=loop, daemon=True).start()


def test_put_get_ls_roundtrip(tmp_path):
    link = lk.Link(tmp_path / "share")
    assert link.get("a/b.json") is None and link.ls("a") == []
    link.put("a/b.json", '{"x": 1}')
    link.put("a/c/d.txt", "hello")
    assert link.get_json("a/b.json") == {"x": 1} and sorted(link.ls("a")) == ["b.json", "c/d.txt"]
    (tmp_path / "share" / "a" / "half.json").write_text('{"x":')            # caught mid-write
    assert link.get_json("a/half.json") is None
    assert lk.Link("rclone:me295:me295_link").remote == "me295:me295_link"


def test_request_is_answered_and_only_dk_commands_run(tmp_path, monkeypatch):
    monkeypatch.setattr(lw, "LOG", tmp_path / "worker.log")
    monkeypatch.setattr(lw, "REPO", tmp_path)
    (tmp_path / "runs" / "D5_agent_s0").mkdir(parents=True)
    (tmp_path / "runs" / "D5_agent_s0" / "ledger.json").write_text("{}")
    ran = []
    link = lk.Link(tmp_path / "share")
    _worker(link, dk=lambda rid, argv: ran.append((rid, argv)) or json.dumps(dict(ok=True, echo=argv)), post=None)
    assert lk.call(link, "D5_agent_s0", "ping", poll_s=0.05)["ok"] is True
    r = lk.call(link, "D5_agent_s0", "dk", dict(argv=["status"]), poll_s=0.05)
    assert r["ok"] and json.loads(r["stdout"])["echo"] == ["status"]
    for bad in (dict(argv=["rm", "-rf"]), dict(argv="status"), dict(argv=[]), dict(argv=["status", 3])):
        assert lk.call(link, "D5_agent_s0", "dk", bad, poll_s=0.05)["ok"] is False
    with pytest.raises(ValueError):                                # round names are checked on the sending side
        lk.call(link, "../../etc", "dk", dict(argv=["status"]), poll_s=0.05)
    for name in ("../../etc", "D5_fixed3_s0", "anything", None):   # ... and again by the worker
        assert lw.handle(link, dict(round=name, op="dk", payload=dict(argv=["status"])))[0]["ok"] is False
    assert lk.call(link, "D5_agent_s7", "dk", dict(argv=["status"]), poll_s=0.05)["ok"] is False      # round never started
    assert lk.call(link, "D5_agent_s0", "shell", dict(cmd="whoami"), poll_s=0.05)["ok"] is False
    assert ran == [("D5_agent_s0", ["status"])]
    assert lk.heartbeat_age(link) < 30


def test_no_worker_means_cancel_not_a_late_solve(tmp_path, monkeypatch):
    monkeypatch.setattr(lw, "LOG", tmp_path / "worker.log")
    link = lk.Link(tmp_path / "share")
    r = lk.call(link, "D5_agent_s0", "dk", dict(argv=["try"]), poll_s=0.01, stale_s=0.05)
    assert r["ok"] is False and "not answering" in r["error"]
    ran = []
    lw.serve(link, poll_s=0.01, once=True, dk=lambda rid, argv: ran.append(argv) or "{}", post=None)   # worker comes back
    assert ran == [] and lw.pending(link)[0] == []                 # the cancelled request is never run


def test_restart_mid_command_is_explained_not_rerun(tmp_path, monkeypatch):
    monkeypatch.setattr(lw, "LOG", tmp_path / "worker.log")
    link = lk.Link(tmp_path / "share")
    link.put("req/D5_agent_s0/0001_ab.json", json.dumps(dict(id="0001_ab", round="D5_agent_s0", op="dk",
                                                             payload=dict(argv=["climb"]))))
    link.put("res/D5_agent_s0/0001_ab.started", "1")               # a previous worker died here
    ran = []
    lw.serve(link, poll_s=0.01, once=True, dk=lambda rid, argv: ran.append(argv) or "{}", post=None)
    ans = link.get_json("res/D5_agent_s0/0001_ab.json")
    assert ran == [] and ans["ok"] is False and "restarted" in ans["error"]


def test_a_whole_round_through_the_link(tmp_path, monkeypatch):
    """init -> forwarded ./dk commands -> finish, with the solver side in tmp and a fake objective."""
    def fake_eval(spec, brief, log_path=None, run_tag=None):
        y = 20.0 + 3.0 * len(spec["features3d"]) - abs(spec["params"]["r_bot"] - 30.0)
        return dict(ok=True, eval_id=hashlib.md5(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:16],
                    seconds=0.0, cached=False, score=dict(objective=y, n_resolvable=5))
    monkeypatch.setattr(rb, "evaluate", fake_eval)
    for m in (lw, run_d5):
        monkeypatch.setattr(m, "REPO", tmp_path)
    monkeypatch.setattr(lw, "LOG", tmp_path / "worker.log")
    rid = "D5_agent_s3_b10"

    def dk_inproc(r, argv):                                        # what run_dk does, without a new process
        monkeypatch.setattr(dk5, "ROUND", tmp_path / "runs" / r)
        import argparse
        a = dict(zip([x[2:].replace("-", "_") for x in argv[1::2]], argv[2::2]))
        return json.dumps(getattr(dk5, "cmd_" + argv[0])(argparse.Namespace(**a)))
    posted = []
    link = lk.Link(tmp_path / "share")
    _worker(link, dk=dk_inproc, post=posted.append)

    r = lk.call(link, rid, "init", dict(budget=10, seed=3, variant="full", prompt="P", ws_claude_md="W"), poll_s=0.05)
    assert r["ok"] and (tmp_path / "runs" / rid / "ledger.json").exists()
    assert (tmp_path / "runs" / rid / "prompt.md").read_text() == "P"

    def dk(*argv):
        return json.loads(lk.call(link, rid, "dk", dict(argv=list(argv)), poll_s=0.05)["stdout"])
    assert dk("status")["budget"]["remaining"] == 10
    t = dk("try", "--spec", json.dumps(LAYOUT), "--climb", "3")
    assert t["charged"] == 4 and t["budget"]["used"] == 4
    assert dk("climb", "--eval-id", t["round_best"]["eval_id"], "--calls", "99")["ok"] is False      # over budget
    best = dk("status")["best"]["eval_id"]

    decision = dict(decision="deliver", diagnosis="one standing and one hanging pin, twins remain in a ring",
                    proposals=[dict(ends=["bottom", "top"], targeted_deficiency="symmetry_twins",
                                    rationale="one pin on each end breaks the top/bottom mirror",
                                    outcome="climbed a little over the first solve of the layout")],
                    best_eval_id=best, final_assessment="only two pins: most sectors are still blind",
                    binding_constraint=None, proposed_relaxation=None)
    link.put("rounds/%s/transcript.jsonl" % rid, '{"type": "result"}\n')
    f = lk.call(link, rid, "finish", dict(returncode=0, wall_s=1.0, model="m", effort="e", agent_host="OTHER",
                                         result=dict(subtype="success", total_cost_usd=1.5, num_turns=7,
                                                     structured_output=decision)), poll_s=0.05)
    out = f["out"]
    assert out["validator"]["verdict"] == "PASS" and out["calls_by_agent"] == 4 and out["calls_by_harness"] == 6
    assert out["agent_host"] == "OTHER" and out["cost_usd"] == 1.5 and out["best_dof"] >= t["round_best"]["objective"]
    s = json.loads((tmp_path / "runs" / rid / "summary.json").read_text())
    assert len(s["history"]) == 10 and s["arm"] == "agent"
    assert (tmp_path / "runs" / rid / "transcript.jsonl").exists()
    time.sleep(0.3)
    assert posted == [rid]                                         # robustness pass queued after the answer
    again = lk.call(link, rid, "init", dict(budget=10, seed=3), poll_s=0.05)
    assert again["ok"] is False and "already finished" in again["error"]


def test_a_round_without_a_result_gets_no_summary(tmp_path, monkeypatch):
    for m in (lw, run_d5):
        monkeypatch.setattr(m, "REPO", tmp_path)
    run_d5.init_round("D5_agent_s4", 10, 4, "full", "P")
    out = run_d5.close_round("D5_agent_s4", dict(returncode=1, result=dict(subtype=None)))
    assert out["validator"]["verdict"] == "FAIL" and "best_dof" not in out
    assert not (tmp_path / "runs" / "D5_agent_s4" / "summary.json").exists()
    _, moved = run_d5.init_round("D5_agent_s4", 10, 4, "full", "P")                 # retry keeps the failed attempt
    assert moved is not None and (moved / "round_summary.json").exists()


def test_wait_for_worker_blocks_until_heartbeat_is_fresh(tmp_path):
    """An outage pauses the campaign: nothing returns while the heartbeat is old."""
    import threading
    link = lk.Link(str(tmp_path))
    link.put("worker.json", json.dumps(dict(t=time.time() - 3600, host="x")))
    said = []
    threading.Timer(0.3, lambda: link.put("worker.json", json.dumps(dict(t=time.time(), host="x")))).start()
    waited = lk.wait_for_worker(link, fresh_s=60, poll_s=0.05, say=said.append)
    assert waited >= 0.25
    assert said and "waiting for the solver machine" in said[0] and "back after" in said[-1]


def test_stale_limit_comes_from_the_environment(tmp_path, monkeypatch):
    """With no worker, a call gives up after ME295_LINK_STALE_S, and cancels its request."""
    monkeypatch.setenv("ME295_LINK_STALE_S", "0.05")
    link = lk.Link(str(tmp_path))
    r = lk.call(link, "D5_agent_s0", "dk", dict(argv=["status"]), poll_s=0.01)
    assert r["ok"] is False and "not answering" in r["error"]
    assert list((tmp_path / "req" / "D5_agent_s0").glob("*.cancel"))


# ------------------------------------------------------------------ rounds side by side --
def _ledger(tmp_path, monkeypatch, *rids):
    """Round folders with a ledger, so the worker treats the rounds as started."""
    monkeypatch.setattr(lw, "REPO", tmp_path)
    monkeypatch.setattr(lw, "LOG", tmp_path / "worker.log")
    for rid in rids:
        (tmp_path / "runs" / rid).mkdir(parents=True)
        (tmp_path / "runs" / rid / "ledger.json").write_text("{}")


def test_rounds_are_served_side_by_side_and_in_order_within_a_round(tmp_path, monkeypatch):
    _ledger(tmp_path, monkeypatch, "D6_agent_s0", "D6_agent_s1")
    link = lk.Link(tmp_path / "share")
    spans, order = {}, []

    def slow_dk(rid, argv):
        t0 = time.time()
        time.sleep(0.4)
        spans.setdefault(rid, []).append((t0, time.time()))
        order.append((rid, argv[0]))
        return "{}"
    _worker(link, dk=slow_dk, post=None)
    out = {}

    def agent(rid):
        out[rid] = [lk.call(link, rid, "dk", dict(argv=[c]), poll_s=0.02)["ok"] for c in ("status", "check")]
    ts = [threading.Thread(target=agent, args=(r,)) for r in ("D6_agent_s0", "D6_agent_s1")]
    [t.start() for t in ts]
    [t.join(20) for t in ts]
    assert out == {"D6_agent_s0": [True, True], "D6_agent_s1": [True, True]}
    assert any(a[0] < b[1] and b[0] < a[1] for a in spans["D6_agent_s0"] for b in spans["D6_agent_s1"])   # ran together
    for rid in spans:                                              # within a round: one after the other, in order
        assert spans[rid][0][1] <= spans[rid][1][0]
        assert [c for r, c in order if r == rid] == ["status", "check"]


def test_a_round_beyond_the_limit_waits_for_a_place(tmp_path, monkeypatch):
    _ledger(tmp_path, monkeypatch, "D6_agent_s0", "D6_agent_s1")
    link = lk.Link(tmp_path / "share")
    ran = []
    for i, rid in enumerate(("D6_agent_s0", "D6_agent_s1")):
        link.put("req/%s/000%d_aa.json" % (rid, i), json.dumps(dict(id="000%d_aa" % i, round=rid, op="dk",
                                                                    payload=dict(argv=["status"]))))
    link.put("req/D5_agent_s0/0009_pp.json", json.dumps(dict(id="0009_pp", round="D5_agent_s0", op="ping")))
    lw.serve(link, poll_s=0.01, once=True, dk=lambda rid, argv: ran.append(rid) or "{}", post=None, rounds=1)
    assert ran == ["D6_agent_s0"]                                   # one place: the second round stays pending
    assert [r for r, _ in lw.pending(link)[0]] == ["D6_agent_s1"]
    assert link.get_json("res/D5_agent_s0/0009_pp.json")["ok"] is True      # a link check is answered all the same


def test_finish_frees_the_place_after_its_follow_up(tmp_path, monkeypatch):
    _ledger(tmp_path, monkeypatch, "D6_agent_s0", "D6_agent_s1")
    link = lk.Link(tmp_path / "share")
    seen = []
    monkeypatch.setattr(lw, "handle", lambda link, req, dk, post: (
        dict(ok=True), (lambda: seen.append("post " + req["round"])) if req["op"] == "finish" else None))
    link.put("req/D6_agent_s0/0001_aa.json", json.dumps(dict(id="0001_aa", round="D6_agent_s0", op="finish")))
    link.put("req/D6_agent_s1/0002_aa.json", json.dumps(dict(id="0002_aa", round="D6_agent_s1", op="dk")))
    lw.serve(link, poll_s=0.01, once=True, rounds=1)
    assert seen == ["post D6_agent_s0"] and lw.pending(link)[0] == [("D6_agent_s1", "0002_aa")]
    lw.serve(link, poll_s=0.01, once=True, rounds=1)                 # next pass: the place is free
    assert lw.pending(link)[0] == []


# ------------------------------------------------------------------------------ RAM gate --
def test_ram_gate_counts_solves_that_have_just_started(tmp_path, monkeypatch):
    from agent import ramgate as rg
    monkeypatch.setattr(rg, "SLOTS", tmp_path / "_solving")
    monkeypatch.setattr(rg, "RESERVE_GB", 14.0)
    free, waited, s1 = rg.acquire("r0", 12.0, wait_s=5, free=lambda: 40.0)
    assert (free, waited) == (40.0, 0) and rg.reserved_gb() == 14.0
    free, waited, s2 = rg.acquire("r1", 12.0, wait_s=5, free=lambda: 40.0)       # 40 - 14 = 26: room
    assert waited == 0 and rg.reserved_gb() == 28.0
    t0 = time.time()
    threading.Timer(0.3, rg.release, args=(s1,)).start()
    free, waited, s3 = rg.acquire("r2", 12.0, wait_s=5, poll_s=0.05, free=lambda: 30.0)   # 30 - 28 = 2: waits for s1
    assert 0.25 < time.time() - t0 < 3 and not s1.exists()
    for s in (s2, s3):
        rg.release(s)
    assert rg.reserved_gb() == 0.0 and not (tmp_path / "_solving" / "gate.lock").exists()


def test_ram_gate_gives_up_waiting_and_forgets_old_solves(tmp_path, monkeypatch):
    from agent import ramgate as rg
    monkeypatch.setattr(rg, "SLOTS", tmp_path / "_solving")
    monkeypatch.setattr(rg, "RAMP_S", 0.2)
    monkeypatch.setattr(rg, "RESERVE_GB", 14.0)
    _, _, s1 = rg.acquire("r0", 12.0, wait_s=5, free=lambda: 20.0)
    t0 = time.time()
    _, waited, s2 = rg.acquire("r1", 12.0, wait_s=5, poll_s=0.05, free=lambda: 20.0)     # s1 counts for 0.2 s only
    assert 0.15 < time.time() - t0 < 2
    _, _, held = rg.acquire("post", 12.0, wait_s=5, hold=True, free=lambda: 40.0)       # a held place does not lapse
    time.sleep(0.3)
    assert rg.reserved_gb() == rg.RESERVE_GB
    t0 = time.time()
    _, waited, s3 = rg.acquire("r2", 12.0, wait_s=0.3, poll_s=0.05, free=lambda: 20.0)   # no room: starts anyway, late
    assert 0.25 < time.time() - t0 < 2
