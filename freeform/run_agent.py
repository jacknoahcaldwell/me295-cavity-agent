r"""run_agent.py -- one free-exploration round: an agent on its own, a wide design space, no opponent.

    python -m freeform.run_agent --seed 0 --budget 120                 the model and the solver on this machine
    python -m freeform.run_agent --seed 0 --budget 120 --link TARGET   the solver on another machine (freeform/link.py)
    python -m freeform.run_agent --prompt-only                         build the workspace, print the prompt, stop

The agent gets a workspace OUTSIDE every project tree (ME295_AGENT_WS): its instructions
(freeform/workspace/), a skill, and ./dk (freeform/dk.py, or the link forwarder).  It may run only
./dk.  It spends the solver budget on designs of its own; the round ends with a gallery of concepts
(freeform/decision.py), checked against the ledger.  Nothing is compared with anything: this is
exploration, not part of the 48-call comparison of the arms.
Round folder: freeform/runs/<round id>/ (ledger, evaluations, transcript, summaries).
The launching and logging of the model is the project's own (agent/run_round.py:run_agent).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))

from freeform import decision as decision_mod                    # noqa: E402

BRIEF = "F1"
BUDGET = 120
RUNS = HERE / "runs"
TOOL = "freeform/dk.py"
AGENT_TIMEOUT_S = 16 * 3600


def run_id_for(seed, budget=BUDGET):
    return "%s_free_s%d%s" % (BRIEF, seed, "" if budget == BUDGET else "_b%d" % budget)


def workspace_md():
    return (HERE / "workspace" / "CLAUDE.md").read_text(encoding="utf-8")


def build_prompt(budget):
    from freeform import evaluate as fe
    b = fe.BRIEF
    return "\n".join([
        "# Task: explore free-body designs of a fluid cavity",
        "",
        "Find out what kinds of cavity shape let a small heptane blob be located inside mineral oil from the shifts of",
        "the resonant lines. You have a wide design language (a free tube body, metal primitives, repeats) and a solver.",
        "There is no opponent and no target score. Deliver a gallery of up to six structurally different concepts,",
        "each with the design that represents it best, and the best design you found.",
        "",
        "## Where you start",
        "Nothing has been solved yet. Every design is yours to invent. Your instructions describe the physics of the",
        "score, the design language and the print rules; the skill `design-kit` has the JSON forms and the commands.",
        "",
        "## Your budget",
        "%d charged solver calls in total. `./dk try --climb N` costs 1 + N, `./dk climb --calls N` costs N." % budget,
        "`./dk check`, `./dk show`, `./dk status` and `./dk validate` are free.",
        "A design that fails before its field solve starts (the geometry kernel or the mesher fails, or the mesh is too",
        "large) is not charged, for the first %d such designs of the round; after that, and for any failure during" % b["free_fails"],
        "the field solve, a failed design costs its call. Run `./dk status` first.",
        "Timing: one solver call takes about 1-2 minutes, so a command with N calls takes N times that. Keep a single",
        "command to about 25 calls. Run every command in the foreground with a Bash timeout of up to 10800000 ms (3 h);",
        "do not run anything in the background, and do not finish your turn while a command is still running.",
        "",
        "## What is yours to decide, and what is not",
        "Yours: the body, the metal, which numbers a hill climb may move, and how to divide the budget between trying",
        "ideas and tuning the promising ones. Not yours: tuning numbers call by call (the hill climb does that), and",
        "any number the tool did not return.",
        "",
        "## When you are done",
        "Run `./dk validate --decision '<JSON>'` until it passes, then return that JSON as your final answer:",
        "`decision` (\"deliver\"), `summary`, `concepts` (1 to 6, each with `eval_id`, `name`, `idea`, `evidence`; every",
        "concept a different structure, and at least half of them with different BODIES), `best_eval_id` (the round's",
        "best, from `./dk status`) and `lessons`.",
    ])


def make_workspace(tag, round_dir, link=None):
    import agent.run_round as rr
    ws = rr.WS_ROOT / tag
    if ws.exists():
        shutil.rmtree(ws, ignore_errors=True)
        if ws.exists():
            ws = rr.WS_ROOT / ("%s_%d" % (tag, int(time.time())))
    shutil.copytree(HERE / "workspace", ws)
    if link:
        env = "DK_LINK='%s' DK_LINK_ROUND='%s' " % (rr._fwd(link) if not str(link).startswith("rclone:") else link, tag)
        tool = REPO / "agent" / "dk_link.py"
    else:
        env = "DK_ROUND='%s' " % rr._fwd(round_dir)
        tool = HERE / "dk.py"
    (ws / "dk").write_text("#!/bin/sh\n%sexec '%s' '%s' \"$@\"\n" % (env, rr._fwd(rr.PY), rr._fwd(tool)), newline="\n")
    os.chmod(ws / "dk", 0o755)
    settings = {
        "$schema": "https://json.schemastore.org/claude-code-settings.json",
        "model": rr.MODEL,
        "permissions": {
            "allow": ["Bash(./dk *)", "Skill(design-kit)"],
            "deny": ["Bash(curl *)", "Bash(wget *)", "Bash(cat *)", "Bash(ls *)", "Bash(find *)",
                     "Bash(python *)", "Bash(git *)", "Read", "Edit", "Write", "WebFetch", "WebSearch"],
            "disableBypassPermissionsMode": "disable",
        },
    }
    (ws / ".claude").mkdir(exist_ok=True)
    (ws / ".claude" / "settings.json").write_text(json.dumps(settings, indent=2))
    return ws


def init_round(rid, budget, seed, variant="full", prompt="", ws_claude_md=None):
    """Create the round folder and its ledger (the signature the link worker calls).  Raises
    RuntimeError if the round is finished; an unfinished earlier attempt is kept under
    runs/_superseded/."""
    rdir = RUNS / rid
    if (rdir / "summary.json").exists():
        raise RuntimeError("%s is already finished (freeform/runs/%s/summary.json). Move the folder away to repeat it." % (rid, rid))
    moved = None
    if rdir.exists():
        moved = RUNS / "_superseded" / ("%s_%s" % (rid, time.strftime("%Y%m%d_%H%M%S")))
        moved.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(rdir), str(moved))
    rdir.mkdir(parents=True, exist_ok=True)
    (rdir / "prompt.md").write_text(prompt, encoding="utf-8")
    if ws_claude_md:
        (rdir / "workspace_CLAUDE.md").write_text(ws_claude_md, encoding="utf-8")
    led = dict(brief=BRIEF, budget=int(budget), seed=int(seed), variant="full", n_cmd=0, used=0, free_fails=0, history=[], free_cmds={})
    (rdir / "ledger.json").write_text(json.dumps(led, indent=1))
    return rdir, moved


def close_round(rid, meta):
    """After the agent has ended: check its decision against the ledger and write round_summary.json
    and (if the agent ended with a result) summary.json.  Calls the agent left are NOT spent: there is
    no equal-budget comparison here."""
    rdir = RUNS / rid
    led = json.loads((rdir / "ledger.json").read_text())
    result = meta.get("result") or {}
    decision = result.get("structured_output")
    check = decision_mod.validate(decision, led["history"]) if decision else dict(verdict="FAIL", errors=["no structured output"])
    H = led["history"]
    solved = [h for h in H if h.get("dof") is not None]
    best = max(solved, key=lambda h: h["dof"]) if solved else None
    st = {}
    for h in H:
        s = st.setdefault(h.get("structure"), dict(structure=h.get("structure"), calls=0, solved=0, best_objective=None, best_eval_id=None))
        s["calls"] += int(h["charged"])
        if h.get("dof") is not None:
            s["solved"] += 1
            if s["best_objective"] is None or h["dof"] > s["best_objective"]:
                s["best_objective"], s["best_eval_id"] = h["dof"], h["eval_id"]
    out = dict(run_id=rid, seed=led["seed"], budget=led["budget"], returncode=meta.get("returncode"), wall_s=meta.get("wall_s"),
               model=meta.get("model"), effort=meta.get("effort"), agent_host=meta.get("agent_host"),
               cost_usd=result.get("total_cost_usd"), usage=result.get("usage"), num_turns=result.get("num_turns"),
               result_subtype=result.get("subtype"), decision=decision, validator=check,
               calls_by_agent=sum(1 for h in H if h["charged"]), uncharged_failures=sum(1 for h in H if not h["charged"]),
               charged_failures=sum(1 for h in H if h["charged"] and not h["ok"]), free_cmds=led.get("free_cmds", {}),
               best_dof=best["dof"] if best else None, best_nominal=best.get("nominal") if best else None,
               best_eval_id=best["eval_id"] if best else None, best_structure=best.get("structure") if best else None,
               structures=sorted(st.values(), key=lambda s: -(s["best_objective"] or -1.0)))
    if result.get("subtype") == "success" and best is not None:
        paid = [h["dof"] or 0.0 for h in H if h["charged"]]
        s = dict(run_id=rid, arm="free", brief=BRIEF, budget=led["budget"], seed=led["seed"], best=best, best_dof=best["dof"],
                 best_nominal=best.get("nominal"), best_so_far=[max(paid[:i + 1]) for i in range(len(paid))],
                 n_failed=out["charged_failures"], n_free_fails=out["uncharged_failures"], history=H, params=dict(model=meta.get("model")))
        (rdir / "summary.json").write_text(json.dumps(s, indent=1))
    (rdir / "round_summary.json").write_text(json.dumps(out, indent=1))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--budget", type=int, default=BUDGET)
    ap.add_argument("--max-usd", type=float, default=40.0)
    ap.add_argument("--effort", default="max", help="model reasoning effort (the D6 rounds used max)")
    ap.add_argument("--link", default=None, help="solve on another machine through this link target (a shared folder)")
    ap.add_argument("--prompt-only", action="store_true", help="build the workspace, write the prompt and stop")
    a = ap.parse_args()

    os.environ["ME295_EFFORT"] = a.effort                       # read by agent.run_round when it is imported
    import agent.link as lk
    import agent.run_round as rr
    from agent.run_d6 import clean_room_problem
    bad = clean_room_problem(rr.WS_ROOT)
    if bad:
        sys.exit("The agent workspace root %s is not a clean room: %s would be loaded into the agent's context.\n"
                 "Set ME295_AGENT_WS to a folder outside every project tree." % (rr.WS_ROOT, bad))
    rid = run_id_for(a.seed, a.budget) + ("_promptonly" if a.prompt_only else "")
    prompt = build_prompt(a.budget)
    local = RUNS / rid
    link = lk.Link(a.link) if a.link else None
    if a.prompt_only:
        ws = make_workspace(rid, local, a.link)
        print(prompt)
        print("\nworkspace: %s" % ws)
        return
    ws_md = workspace_md()
    if link:
        r = lk.call(link, rid, "init", dict(budget=a.budget, seed=a.seed, variant="full", prompt=prompt, ws_claude_md=ws_md),
                    on_wait=lambda s: print("waiting for the solver machine (%d s)..." % s, flush=True) if 60 <= s and s % 60 < 5 else None)
        if not r.get("ok"):
            sys.exit("the solver machine refused the round: %s" % r.get("error"))
        local.mkdir(parents=True, exist_ok=True)
        (local / "prompt.md").write_text(prompt, encoding="utf-8")
    else:
        try:
            _, moved = init_round(rid, a.budget, a.seed, "full", prompt, ws_md)
        except RuntimeError as e:
            sys.exit(str(e))
        if moved:
            print("earlier unfinished attempt moved to %s" % moved, flush=True)
    ws = make_workspace(rid, local, a.link)
    rc, result, wall = rr.run_agent(ws, prompt, a.max_usd, local / "transcript.jsonl", schema=decision_mod.DECISION_SCHEMA,
                                    # through a link the tool here is only a forwarder, and other rounds may be
                                    # running theirs: nothing of that name is swept when this round ends
                                    tool="no-sweep-in-link-mode" if link else TOOL, timeout_s=AGENT_TIMEOUT_S)
    keep = ("subtype", "total_cost_usd", "usage", "num_turns", "structured_output")
    meta = dict(returncode=rc, wall_s=wall, model=rr.MODEL, effort=rr.EFFORT, agent_host=os.environ.get("COMPUTERNAME"),
                result={k: (result or {}).get(k) for k in keep})
    if link:
        try:
            link.put_file("rounds/%s/transcript.jsonl" % rid, local / "transcript.jsonl")
        except OSError as e:
            print("transcript not handed over (%s); it is in %s" % (e, local), flush=True)
        r = lk.call(link, rid, "finish", meta)
        out = r.get("out") or dict(run_id=rid, error=r.get("error"))
        (local / "round_summary.json").write_text(json.dumps(out, indent=1))
    else:
        out = close_round(rid, meta)
    print(json.dumps({k: out.get(k) for k in ("run_id", "returncode", "result_subtype", "cost_usd", "calls_by_agent",
                                              "uncharged_failures", "best_dof", "best_structure", "validator", "error")}, indent=1))
    print("decision:", json.dumps(out.get("decision"), indent=1) if out.get("decision") else None)


if __name__ == "__main__":
    main()
