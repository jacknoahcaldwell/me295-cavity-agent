r"""link_worker.py -- the solver side of the file-drop link (agent/link.py).  Runs on the machine
that has the RAM for the 3D solves; the agent runs elsewhere (agent/run_d5.py or agent/run_d6.py
with --link TARGET).

    python -m agent.link_worker --link TARGET            (leave it running in its own window)
    python -m agent.link_worker --link TARGET --ping     (write one heartbeat and exit: link check)

It polls the shared folder for requests and answers each one.  It will only ever do four things,
whatever a request file says:
    ping     answer with the host name (link check)
    init     create a D5 or D6 agent round folder and its budget ledger
    dk       run the round's tool (agent/dk5.py or agent/dk6.py) with one of its subcommands
    finish   close the round (decision check, unspent calls, summaries), then run the robustness
             pass and refresh the report
Round names must look like D5_agent_s<n> or D6_agent_s<n> (with the variant names of each brief);
arguments are passed as a list, never through a shell.

Rounds are served side by side, each in its own thread (at most `--rounds` at a time; a further
round waits for a place).  Within a round the commands run one after the other, in order.  Solves
of different rounds share the machine's RAM through agent/ramgate.py.

It keeps going: a request that fails gets an error answer and the loop continues; a storage error
is retried after a pause.  If the worker is restarted while a command was running, that command is
answered with an explanation instead of being run a second time (its solved calls stay charged).
Log: runs/link_worker.log
"""
from __future__ import annotations

import argparse
import json
import os
import re
import socket
import subprocess
import sys
import threading
import time
import traceback
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import agent.link as lk                                       # noqa: E402
from agent import ramgate                                     # noqa: E402

PY = sys.executable
ROUND_RE = re.compile(r"(D5_agent(scalar)?|D6_agent(score|nopred)?)_s\d+(_b\d+)?")
DK_COMMANDS = ("status", "check", "try", "sample", "climb", "show", "validate")
# per brief: the tool, its subcommands, the launcher module, and the steps after a finished round
BRIEFS = {"D5": dict(tool="dk5.py", commands=DK_COMMANDS, runner="agent.run_d5",
                     post="baselines.varpins_post", report="analysis.varpins_report"),
          "D6": dict(tool="dk6.py", commands=DK_COMMANDS + ("maps", "predict"), runner="agent.run_d6",
                     post="baselines.open_post", report="analysis.open_report")}


def brief_of(rid):
    return BRIEFS[rid[:2]]


def runner_of(rid):
    import importlib
    return importlib.import_module(brief_of(rid)["runner"])
LOG = REPO / "runs" / "link_worker.log"
_LOG_LOCK = threading.Lock()
_REPORT_LOCK = threading.Lock()                # one report at a time (rounds can finish together)
IDLE_ROUND_S = 4 * 3600.0                      # a round silent for this long no longer holds its place
POST_NEED_GB = float(os.environ.get("ME295_MIN_FREE_GB", "12"))


def log(msg):
    line = "%s  %s" % (time.strftime("%m-%d %H:%M:%S"), msg)
    with _LOG_LOCK:
        print(line, flush=True)
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")


def run_dk(rid, argv, env=None):
    """One command of the round's tool, in its own process.  Returns its stdout (one JSON object)."""
    led = json.loads((REPO / "runs" / rid / "ledger.json").read_text())
    e = dict(env or os.environ, DK_ROUND=str(REPO / "runs" / rid), PYTHONIOENCODING="utf-8")
    e.pop("DK_SCALAR", None)
    e.pop("DK_VARIANT", None)
    if rid.startswith("D6"):
        e["DK_VARIANT"] = str(led.get("variant", "full"))
    elif led.get("variant") == "scalar":
        e["DK_SCALAR"] = "1"
    p = subprocess.run([PY, str(REPO / "agent" / brief_of(rid)["tool"])] + argv, cwd=REPO, env=e, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0 or not p.stdout.strip():
        return json.dumps(dict(ok=False, charged=0, error="the solver tool failed (exit %d): %s; run ./dk status to see "
                               "what was charged" % (p.returncode, p.stderr.strip()[-300:])), indent=1)
    return p.stdout


def run_post(rid, env=None):
    """Robustness pass and report for a finished round (the same steps the no-agent queue runs)."""
    e = dict(env or os.environ, PYTHONIOENCODING="utf-8")
    sfx = re.search(r"(_b\d+)$", rid)
    (REPO / "runs" / "logs").mkdir(parents=True, exist_ok=True)
    b = brief_of(rid)

    def step(args):
        with open(REPO / "runs" / "logs" / (rid + "_robust.log"), "a", encoding="utf-8") as fh:
            rc = subprocess.run([PY, "-u"] + args, cwd=REPO, env=e, stdout=fh, stderr=subprocess.STDOUT).returncode
        log("   %s: %s -> rc=%d" % (rid, " ".join(args[:3]), rc))
    # the tolerance re-solves: wait for RAM like any solve, and stay counted while they run
    free, waited, slot = ramgate.acquire(rid + "_post", POST_NEED_GB, 3600.0, hold=True)
    if waited > 60:
        log("   %s: robustness pass waited %.0f min for RAM" % (rid, waited / 60))
    try:
        step(["-m", b["post"], "--run", rid])
    finally:
        ramgate.release(slot)
    with _REPORT_LOCK:
        step(["-m", b["report"]] + (["--suffix", sfx.group(1)] if sfx else []))


def handle(link, req, dk=run_dk, post=run_post):
    """Answer one request.  Returns (response dict, follow-up callable or None)."""
    rid, op, pay = req.get("round"), req.get("op"), req.get("payload") or {}
    if not isinstance(rid, str) or not ROUND_RE.fullmatch(rid):
        return dict(ok=False, error="bad round name %r" % (rid,)), None
    if op == "ping":
        return dict(ok=True, host=socket.gethostname(), t=time.time()), None
    runner = runner_of(rid)                                      # heavy import: only when there is work
    if op == "init":
        try:
            _, moved = runner.init_round(rid, int(pay["budget"]), int(pay["seed"]), pay.get("variant", "full"),
                                         str(pay.get("prompt", "")), pay.get("ws_claude_md"))
        except (RuntimeError, KeyError, ValueError) as e:
            return dict(ok=False, error=str(e)), None
        return dict(ok=True, moved=str(moved) if moved else None), None
    if not (REPO / "runs" / rid / "ledger.json").exists():
        return dict(ok=False, error="round %s has not been started on the solver machine" % rid), None
    if op == "dk":
        argv = pay.get("argv")
        if not (isinstance(argv, list) and argv and all(isinstance(x, str) for x in argv)
                and argv[0] in brief_of(rid)["commands"]):
            return dict(ok=False, error="not a ./dk command"), None
        return dict(ok=True, stdout=dk(rid, argv)), None
    if op == "finish":
        t = link.get("rounds/%s/transcript.jsonl" % rid)
        if t:
            (REPO / "runs" / rid / "transcript.jsonl").write_text(t, encoding="utf-8")
        out = runner.close_round(rid, pay)
        done = (REPO / "runs" / rid / "summary.json").exists()
        return dict(ok=True, out=out), ((lambda: post(rid)) if done and post else None)
    return dict(ok=False, error="unknown request %r" % (op,)), None


def pending(link):
    """Requests with no answer yet, oldest first: [(round, id)]."""
    reqs = link.ls("req")
    res = set(link.ls("res"))
    cancelled = {r[:-len(".cancel")] for r in reqs if r.endswith(".cancel")}
    out = []
    for r in reqs:
        if r.endswith(".json") and r not in res and r[:-len(".json")] not in cancelled and r.count("/") == 1:
            out.append(tuple(r[:-len(".json")].split("/")))
    return sorted(out, key=lambda x: x[1]), res


def answer(link, rid, name, restarted, dk, post, taken):
    """One request, to its answer and its follow-up.  Runs in the round's own thread."""
    rel = "%s/%s" % (rid, name)
    follow = None
    try:
        req = link.get_json("req/%s.json" % rel)
        if req is None:
            taken.discard(rel)                                  # not fully there yet: next pass
            return None
        if restarted:
            ans = dict(ok=False, error="the solver machine restarted while this command was running. Calls "
                       "it had already solved are charged. Run ./dk status, then continue.")
        else:
            link.put("res/%s.started" % rel, str(time.time()))
            argv = (req.get("payload") or {}).get("argv")
            log("%s %s %s" % (rid, req.get("op"), " ".join(str(x) for x in argv)[:120] if isinstance(argv, list) else ""))
            t0 = time.time()
            ans, follow = handle(link, req, dk, post)
            log("   %s answered in %.1f min, ok=%s" % (rid, (time.time() - t0) / 60, ans.get("ok")))
    except Exception as e:                                      # a bad request must not stop the worker
        log("   %s ERROR %r\n%s" % (rid, e, traceback.format_exc()))
        req, ans = {}, dict(ok=False, error="solver-side error: %r" % (e,))
    for attempt in range(20):                                   # the answer must get out
        try:
            link.put("res/%s.json" % rel, json.dumps(ans))
            break
        except OSError as e:
            log("   %s answer not written (%s); retry %d" % (rid, e, attempt + 1))
            time.sleep(30)
    if follow:
        try:
            follow()
        except Exception as e:
            log("   %s follow-up failed: %r" % (rid, e))
    return req.get("op")


def serve(link, poll_s=5.0, once=False, dk=run_dk, post=run_post, rounds=3):
    stop = threading.Event()

    def beat():
        while not stop.is_set():
            try:
                link.put("worker.json", json.dumps(dict(t=time.time(), host=socket.gethostname())))
            except OSError as e:
                log("heartbeat not written: %s" % e)
            stop.wait(lk.HEARTBEAT_S)
    threading.Thread(target=beat, daemon=True).start()
    log("######## link worker up on %s, link %s, up to %d rounds at a time" % (socket.gethostname(), link.target, rounds))
    threads = {}                 # round -> the thread answering its current command
    active = {}                  # round -> time of its last command: the rounds that hold a place
    taken = set()                # requests this process has taken (never taken twice)

    def work(rid, name, restarted):
        op = answer(link, rid, name, restarted, dk, post, taken)
        if op == "finish" or not (REPO / "runs" / rid / "ledger.json").exists():
            active.pop(rid, None)                               # over (or never started): its place is free
        elif rid in active:
            active[rid] = time.time()

    try:
        while True:
            try:
                todo, res = pending(link)
            except OSError as e:
                log("cannot list the link folder (%s); retrying in 30 s" % e)
                time.sleep(30)
                continue
            now = time.time()
            for rid in [r for r, t in active.items() if now - t > IDLE_ROUND_S and not (r in threads and threads[r].is_alive())]:
                del active[rid]                                 # a round that went silent (its agent died)
            for rid, name in todo:
                rel = "%s/%s" % (rid, name)
                if rel in taken or (rid in threads and threads[rid].is_alive()):
                    continue                                    # one command of a round at a time, in order
                if rid not in active:
                    if len(active) >= rounds:                   # no place yet: stays pending (a ping is answered)
                        try:
                            req = link.get_json("req/%s.json" % rel)
                            if req and req.get("op") == "ping":
                                taken.add(rel)
                                link.put("res/%s.json" % rel, json.dumps(handle(link, req, dk, post)[0]))
                        except OSError:
                            pass
                        continue
                    active[rid] = now
                taken.add(rel)
                threads[rid] = threading.Thread(target=work, args=(rid, name, (rel + ".started") in res), daemon=True)
                threads[rid].start()
            if once:
                for t in list(threads.values()):
                    t.join()
                return
            time.sleep(poll_s)
    finally:
        stop.set()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--link", required=True, help="a shared folder, or rclone:<remote>:<path>")
    ap.add_argument("--threads", type=int, default=0, help="solver threads per solve (default: all cores divided by --rounds)")
    ap.add_argument("--poll", type=float, default=5.0, help="seconds between looks at the folder")
    ap.add_argument("--rounds", type=int, default=3, help="agent rounds served at the same time")
    ap.add_argument("--ping", action="store_true", help="write one heartbeat, list the folder, and exit")
    a = ap.parse_args()
    link = lk.Link(a.link)
    if a.ping:
        link.put("worker.json", json.dumps(dict(t=time.time(), host=socket.gethostname())))
        print("heartbeat written; folder holds:", link.ls("") or "(nothing else)")
        return
    n = str(a.threads or max(2, (os.cpu_count() or 2) // max(1, a.rounds)))
    os.environ.update(ME295_THREADS=n, OMP_NUM_THREADS=n, OPENBLAS_NUM_THREADS=n, MKL_NUM_THREADS=n)
    serve(link, poll_s=a.poll, rounds=max(1, a.rounds))


if __name__ == "__main__":
    main()
