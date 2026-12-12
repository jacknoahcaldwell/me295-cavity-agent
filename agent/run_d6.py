r"""run_d6.py -- one agent round on brief D6 (open primitive vocabulary).

The agent arm of the D6 comparison (no-agent arms: baselines/openarms.py).  Same terms as every
other arm: 48 charged solver calls starting from nothing, the same charging rule (a design that
fails before the eigen solve is free, for the first 20 of a round), the same print check, score
and hill climb.  The agent proposes DESIGNS in the open vocabulary through ./dk (agent/dk6.py).
If it stops with calls unspent, the harness spends the rest on a hill climb from the round's best
design, so the budget used is always the same (recorded as calls_by_harness).

Variants (which of the agent's inputs does the work):
    full     every tool
    score    scores only: no diagnostics, no mode maps, no predictor
    nopred   diagnostics and maps of where the modes live, but no predictor

The agent runs headless in a workspace OUTSIDE the project tree (Claude Code loads CLAUDE.md from
parent folders, and the project's own notes must not reach the agent: clean room).  Tools limited
to Bash + Skill, Bash allowed only for ./dk.

    python -m agent.run_d6 --seed 0                       agent and solver on this machine
    python -m agent.run_d6 --seed 0 --link TARGET         agent here, solver on the machine that runs
                                                          `python -m agent.link_worker --link TARGET`
    python -m agent.run_d6 --seed 0 --prompt-only         build the workspace and print the prompt

Round folder runs/D6_agent[score|nopred]_s<seed>/ : ledger.json, prompt.md, transcript.jsonl,
dk.log, evals.jsonl, round_summary.json, and summary.json in the optimizer format (read by
baselines/open_post.py and analysis/open_report.py) once the round has ended with a result.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import agent.dk6 as dk6                                              # noqa: E402
import agent.link as lk                                              # noqa: E402
import agent.run_round as rr                                         # noqa: E402
import baselines.openarms as oa                                      # noqa: E402
from agent.schema import DECISION_SCHEMA_D6, validate_decision_d6    # noqa: E402
from cavity.briefs import BRIEFS                                     # noqa: E402

BRIEF = "D6"
TOOL = "agent/dk6.py"
AGENT_TIMEOUT_S = 10 * 3600      # 48 calls at 1-4 min each, print checks, plus the model's own time
ARM = {"full": "agent", "score": "agentscore", "nopred": "agentnopred"}

VARIANT_NOTE = {
    "full": "",
    "score": """
## This round: scores only

In this round the tools report only `score.objective` and `score.objective_nominal` for each
design. Mode frequencies, the diagnostics, `./dk maps` and `./dk predict` are withheld. Decide
from the scores, the designs and the print check.
""",
    "nopred": """
## This round: no predictor

In this round `./dk predict` is withheld, and `./dk maps` reports where each mode's energy is but
not how metal would move it. Decide from the diagnostics of solved designs.
""",
}


def clean_room_problem(ws_root):
    """A folder at or above the agent workspace root that holds a CLAUDE.md (Claude Code would load
    it into the agent's context), or None."""
    p = Path(ws_root).resolve()
    for d in [p] + list(p.parents):
        for f in (d / "CLAUDE.md", d / "CLAUDE.local.md", d / ".claude" / "CLAUDE.md"):
            if f.exists() and d != Path.home():
                return f
    return None


def workspace_md(variant="full"):
    return (REPO / "agent" / "workspace_d6" / "CLAUDE.md").read_text(encoding="utf-8") + VARIANT_NOTE[variant]


def make_workspace(tag, round_dir, variant="full", link=None):
    """The agent's folder: its instructions, its skill, and ./dk.  link=None: ./dk runs the solver tool
    here; link=TARGET: ./dk forwards every command to the solver machine."""
    ws = rr.WS_ROOT / tag
    if ws.exists():
        if not link:             # a leftover tool can hold the folder open.  Through a link the tool here is only a
            rr.sweep_dk_processes(TOOL)   # forwarder, and other rounds may be running theirs: leave them alone
        shutil.rmtree(ws, ignore_errors=True)
        if ws.exists():
            ws = rr.WS_ROOT / ("%s_%d" % (tag, int(time.time())))
    shutil.copytree(REPO / "agent" / "workspace_d6", ws)
    (ws / "CLAUDE.md").write_text(workspace_md(variant), encoding="utf-8")
    if link:
        rc = os.environ.get("ME295_RCLONE")
        env = "DK_LINK='%s' DK_LINK_ROUND='%s' %s" % (rr._fwd(link) if not str(link).startswith("rclone:") else link, tag,
                                                      "ME295_RCLONE='%s' " % rr._fwd(rc) if rc else "")
        tool = REPO / "agent" / "dk_link.py"
    else:
        env = "DK_VARIANT=%s DK_ROUND='%s' " % (variant, rr._fwd(round_dir))
        tool = REPO / "agent" / "dk6.py"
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


def build_prompt(budget, variant="full"):
    b = BRIEFS[BRIEF]
    free = "`./dk check`, `./dk show`, `./dk maps`, `./dk predict`, `./dk status` and `./dk validate` are free."
    if variant == "score":
        free = "`./dk check`, `./dk show`, `./dk status` and `./dk validate` are free."
    if variant == "nopred":
        free = "`./dk check`, `./dk show`, `./dk maps`, `./dk status` and `./dk validate` are free."
    return "\n".join([
        "# Task: design the metal inside a fluid cavity on brief %s" % BRIEF,
        "",
        "Brief: " + b["description"],
        "",
        "## Where you start",
        "Nothing has been solved yet. There is no baseline design: the whole solver budget is yours, and",
        "the first solved design is one you choose (a design of your own with `./dk try`, or random",
        "placements of primitives you name with `./dk sample`).",
        "",
        "## Your budget",
        "%d charged solver calls in total. `./dk try --climb N` costs 1 + N, `./dk sample --n K` costs K," % budget,
        "`./dk climb --calls N` costs N. " + free,
        "A design that fails before its field solve starts (the mesher fails or crashes, or the mesh is too",
        "large) is not charged, for the first %d such designs of the round; after that, and for any" % b.get("free_fails", 0),
        "failure during the field solve, a failed design costs its call. Run `./dk status` first.",
        "Timing: one solver call takes about 2-6 minutes (designs with many primitives take the longest, and",
        "other rounds may share the solver machine), so a command with N calls takes N times that. Keep a",
        "single command to about 20 calls so that it ends inside the 3 h limit; a longer climb is two commands.",
        "Run every command in the foreground with a Bash timeout of up to 10800000 ms (3 h); do not run",
        "anything in the background, and do not finish your turn while a command is still running.",
        "",
        "## What is yours to decide, and what is not",
        "Yours: the base, which primitives the cavity carries and where, which numbers a hill climb may",
        "move, and how to divide the budget between trying structures and tuning the best one. Not yours:",
        "tuning numbers call by call. After a design is solved, the hill climb moves its numbers; judge a",
        "structure by its climbed score.",
        {"full": "Use the diagnostics and mode maps of solved designs, and the predictor, to choose what to try next.",
         "nopred": "Use the diagnostics and mode maps of solved designs to choose what to try next.",
         "score": "In this round the tools return scores only (no diagnostics, maps or predictor)."}[variant],
        "",
        "## Deliverable",
        "Spend the whole budget, then return the decision object: `decision` (deliver, or escalate if the",
        "brief looks infeasible), `diagnosis`, every structure you proposed (`proposals`: the `eval_id` of",
        "a design that has it, the structure in words, the deficiency it targeted, why, and what came of",
        "it), `best_eval_id` (from `./dk status`) and `final_assessment` (what still limits the best",
        "design). It must pass `./dk validate`.",
    ])


def run_id_for(seed, variant="full", budget=oa.BUDGET):
    return "%s_%s_s%d%s" % (BRIEF, ARM[variant], seed, "" if budget == oa.BUDGET else "_b%d" % budget)


# --------------------------------------------------- the solver side of a round (local or via the link)
def init_round(rid, budget, seed, variant, prompt, ws_claude_md=None):
    """Create the round folder and its budget ledger.  Raises RuntimeError if the round is finished;
    an unfinished earlier attempt is kept under runs/_superseded/."""
    if variant not in ARM:
        raise ValueError("unknown variant %r" % (variant,))
    rdir = REPO / "runs" / rid
    if (rdir / "summary.json").exists():
        raise RuntimeError("%s is already finished (runs/%s/summary.json). Move the folder away to repeat it." % (rid, rid))
    moved = None
    if rdir.exists():
        moved = REPO / "runs" / "_superseded" / ("%s_%s" % (rid, time.strftime("%Y%m%d_%H%M%S")))
        moved.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(rdir), str(moved))
    rdir.mkdir(parents=True, exist_ok=True)
    (rdir / "prompt.md").write_text(prompt, encoding="utf-8")
    if ws_claude_md:
        (rdir / "workspace_CLAUDE.md").write_text(ws_claude_md, encoding="utf-8")
    led = dict(brief=BRIEF, budget=int(budget), seed=int(seed), variant=variant, n_cmd=0, used=0, free_fails=0,
               history=[], free_cmds={})
    (rdir / "ledger.json").write_text(json.dumps(led, indent=1))
    return rdir, moved


def finish_round(rdir, led, variant, extra):
    """Spend any calls the agent left on a hill climb from the round's best design (every number
    free), then build the optimizer-format summary.  Returns (summary or None, charged calls by the
    agent, charged calls by the harness)."""
    n_agent = sum(1 for h in led["history"] if h["charged"])
    n_evals = len(led["history"])
    if n_evals == 0:
        return None, 0, 0
    dk6.ROUND = Path(rdir)
    S = dk6.LedgerSearch(led, by="harness")
    if S.left > 0:
        b = S.best
        oa.climb(S, b["fam"], b["x"], b["y"], S.left, phase="harness_fill")
        oa.finish(S, oa.random_pins)
    led["n_cmd"] += 1
    dk6._save(led)
    S.arm = ARM[variant]
    s = S.summary(dict(variant=variant, calls_by_agent=n_agent, calls_by_harness=S.charged - n_agent,
                       evaluations_by_agent=n_evals, free_cmds=led.get("free_cmds", {}), **extra))
    s["arm"] = s["mode"] = ARM[variant]
    return s, n_agent, S.charged - n_agent


def close_round(rid, meta):
    """After the agent has ended: check its decision against the ledger, spend what it left, write
    summary.json (only if the agent ended with a result) and round_summary.json.  meta: returncode,
    wall_s, model, effort, and the agent's result event (subtype, total_cost_usd, usage, num_turns,
    structured_output)."""
    rdir = REPO / "runs" / rid
    led = json.loads((rdir / "ledger.json").read_text())
    result = meta.get("result") or {}
    variant = led.get("variant", "full")
    decision = result.get("structured_output")
    check = validate_decision_d6(decision, led["history"]) if decision else dict(verdict="FAIL", errors=["no structured output"])
    subtype = result.get("subtype")
    out = dict(run_id=rid, seed=led["seed"], budget=led["budget"], returncode=meta.get("returncode"),
               wall_s=meta.get("wall_s"), model=meta.get("model"), effort=meta.get("effort"), variant=variant,
               agent_host=meta.get("agent_host"), cost_usd=result.get("total_cost_usd"), usage=result.get("usage"),
               num_turns=result.get("num_turns"), result_subtype=subtype, decision=decision, validator=check,
               calls_by_agent=sum(1 for h in led["history"] if h["charged"]),
               uncharged_failures=sum(1 for h in led["history"] if not h["charged"]),
               free_cmds=led.get("free_cmds", {}))
    if subtype == "success":                                      # a round without a result is not a result
        s, n_agent, n_fill = finish_round(rdir, led, variant, dict(model=meta.get("model"), effort=meta.get("effort")))
        out.update(calls_by_harness=n_fill)
        if s is not None:
            agent_best = max((h["dof"] or 0.0 for h in s["history"] if h.get("by") == "agent"), default=0.0)
            dk6.ROUND = Path(rdir)
            out.update(best_dof=s["best_dof"], best_nominal=s.get("best_nominal"), best_n_prims=s["best_n_prims"],
                       best_kinds=s["best_kinds"], best_eval_id=s["best"].get("eval_id"),
                       best_dof_before_harness_fill=agent_best,
                       structures=dk6.cmd_status(None)["structures_tried"])
            (rdir / "summary.json").write_text(json.dumps(s, indent=1))
    (rdir / "round_summary.json").write_text(json.dumps(out, indent=1))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=0, help="repeat number (also seeds the hill climb and the sampler)")
    ap.add_argument("--budget", type=int, default=oa.BUDGET)
    ap.add_argument("--variant", choices=sorted(ARM), default="full",
                    help="score = the agent sees only scores; nopred = diagnostics but no predictor")
    ap.add_argument("--max-usd", type=float, default=25.0)
    ap.add_argument("--link", default=None, help="solve on another machine through this link target "
                    "(a shared folder, or rclone:<remote>:<path>); see agent/link.py")
    ap.add_argument("--prompt-only", action="store_true", help="build the workspace, write the prompt and stop")
    a = ap.parse_args()

    bad = clean_room_problem(rr.WS_ROOT)
    if bad:
        sys.exit("The agent workspace root %s is not a clean room: %s would be loaded into the agent's context.\n"
                 "Set ME295_AGENT_WS to a folder outside every project tree, e.g.  $env:ME295_AGENT_WS = 'C:\\me295_agent_ws'"
                 % (rr.WS_ROOT, bad))
    if (Path.home() / ".claude" / "CLAUDE.md").exists():
        print("WARNING: %s exists; check that it says nothing about this project's designs."
              % (Path.home() / ".claude" / "CLAUDE.md"), flush=True)

    rid = run_id_for(a.seed, a.variant, a.budget) + ("_promptonly" if a.prompt_only else "")
    prompt = build_prompt(a.budget, a.variant)
    local = REPO / "runs" / rid                                   # with --link: this machine's copy (transcript, summary)
    link = lk.Link(a.link) if a.link else None

    if a.prompt_only:
        ws = make_workspace(rid, local, a.variant, a.link)
        print(prompt)
        print("\nworkspace: %s" % ws)
        return

    ws_md = workspace_md(a.variant)
    if link:
        r = lk.call(link, rid, "init", dict(budget=a.budget, seed=a.seed, variant=a.variant, prompt=prompt,
                                           ws_claude_md=ws_md),
                    on_wait=lambda s: print("waiting for the solver machine (%d s)..." % s, flush=True)
                    if 60 <= s and s % 60 < 5 else None)
        if not r.get("ok"):
            sys.exit("the solver machine refused the round: %s" % r.get("error"))
        local.mkdir(parents=True, exist_ok=True)
        (local / "prompt.md").write_text(prompt, encoding="utf-8")
    else:
        try:
            _, moved = init_round(rid, a.budget, a.seed, a.variant, prompt, ws_md)
        except RuntimeError as e:
            sys.exit(str(e))
        if moved:
            print("earlier unfinished attempt moved to %s" % moved, flush=True)

    ws = make_workspace(rid, local, a.variant, a.link)
    rc, result, wall = rr.run_agent(ws, prompt, a.max_usd, local / "transcript.jsonl", schema=DECISION_SCHEMA_D6,
                                    tool="agent/dk_link.py" if link else TOOL, timeout_s=AGENT_TIMEOUT_S)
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
                                              "calls_by_harness", "uncharged_failures", "best_dof", "best_n_prims",
                                              "validator", "error")}, indent=1))
    print("decision:", json.dumps(out.get("decision"), indent=1) if out.get("decision") else None)


if __name__ == "__main__":
    main()
