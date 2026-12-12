r"""run_round.py -- one agent round at equal solver budget, plus its no-agent control.

Protocol (brief D0):
  1. A baseline run has spent B solver calls on the frustum family (runs/<baseline>/summary.json).
  2. AGENT: the design diagnostician sees that history and the best design's diagnostics,
     decides parameter / structural / escalate, and spends N more solver calls through
     ./dk (the same evaluator and optimizer).
  3. CONTROL: the same optimizer continues on the frustum family, warm-started from the same
     B evaluations, for the same N calls.  Agent vs control is the equal-budget comparison.

The agent runs headless in a workspace OUTSIDE the SweepProject tree (Claude Code loads
CLAUDE.md from parent folders, and SweepProject/CLAUDE.md describes the earlier hand-found
reference design, which the agent must never see: clean room).  Locked down: built-in tools limited to Bash + Skill, Bash allowed only for ./dk,
--permission-mode dontAsk, project settings only, no MCP servers.

    python -m agent.run_round --baseline D0_bo_frustum_s0 --extra 12 --tag r1
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from agent.schema import DECISION_SCHEMA, validate_decision        # noqa: E402
from baselines.run_baseline import optimize                         # noqa: E402
from cavity import template as tpl                                  # noqa: E402
from cavity.briefs import BRIEFS                                    # noqa: E402
from cavity.evaluate import evaluate                                # noqa: E402

WS_ROOT = Path(os.environ.get("ME295_AGENT_WS", r"D:\Users\jcaldwel\me295_agent_ws"))
MODEL = "claude-opus-5-5"
EFFORT = os.environ.get("ME295_EFFORT", "high")    # D1 campaign: "max" (cost is not the limit)
PY = Path(sys.executable)

# Prompt v2 = v1 + process lessons from rounds r1-r3 (generic: no design answers).
LESSONS_V2 = """
## Lessons from earlier rounds (process, not answers)

- Do not rule out a family or feature by reasoning alone. If you suspect an option will not
  help, test it: `./dk check` a few points, then spend 1-2 solver calls on a probe before
  you exclude it. Put the evidence (eval_ids, scores) in your rationale.
- When `./dk check` fails, read the reason and try other numbers (different radii, lengths,
  positions) before concluding the option cannot be built.
- Plan the budget as explore-then-exploit: small probes across the candidate options first,
  then give most of the remaining calls to `./dk optimize` on the most promising one.
- Compare like with like: a design's score depends on its volume as well as its shape;
  note the volume_mL of anything you compare.
"""

SCALAR_NOTE = """
## This round: scalar feedback only

In this round the tools report only `score.dof` and `score.n_resolvable` for each design;
mode frequencies and the diagnostics are withheld. Decide from the scores and the specs.
"""


def _fwd(p):
    return str(p).replace("\\", "/")


def make_workspace(tag, round_dir, variant="full", prompt_ver="v1"):
    ws = WS_ROOT / tag
    if ws.exists():
        sweep_dk_processes()                      # a leftover solver can hold the folder open
        shutil.rmtree(ws, ignore_errors=True)
        if ws.exists():
            ws = WS_ROOT / ("%s_%d" % (tag, int(time.time())))
    shutil.copytree(REPO / "agent" / "workspace", ws)
    extra = (LESSONS_V2 if prompt_ver == "v2" else "") + (SCALAR_NOTE if variant == "scalar" else "")
    if extra:
        md = ws / "CLAUDE.md"
        md.write_text(md.read_text(encoding="utf-8") + extra, encoding="utf-8")
    env = "DK_SCALAR=1 " if variant == "scalar" else ""
    (ws / "dk").write_text("#!/bin/sh\n%sDK_ROUND='%s' exec '%s' '%s' \"$@\"\n"
                           % (env, _fwd(round_dir), _fwd(PY), _fwd(REPO / "agent" / "dk.py")), newline="\n")
    os.chmod(ws / "dk", 0o755)
    settings = {
        "$schema": "https://json.schemastore.org/claude-code-settings.json",
        "model": MODEL,
        "permissions": {
            "allow": ["Bash(./dk *)", "Skill(design-kit)"],
            "deny": ["Bash(curl *)", "Bash(wget *)", "Bash(cat *)", "Bash(ls *)", "Bash(find *)",
                     "Bash(python *)", "Bash(git *)", "Read", "Edit", "Write", "WebFetch", "WebSearch"],
            "disableBypassPermissionsMode": "disable",
        },
    }
    (ws / ".claude" / "settings.json").write_text(json.dumps(settings, indent=2))
    return ws


def compact_history(summary):
    rows = []
    for h in summary["history"]:
        rows.append(dict(i=h["i"], spec=h["spec"], ok=h["ok"],
                         dof=None if h["dof"] is None else round(h["dof"], 3),
                         n_resolvable=h["n_resolvable"], reason=h.get("reason")))
    return rows


def build_prompt(brief, base, best, extra, variant="full"):
    b = BRIEFS[brief]
    shown = ("spec", "build", "freq_GHz", "score", "diagnostics")
    if variant == "scalar":
        best = dict(best, score={k: (best.get("score") or {}).get(k) for k in ("objective", "dof", "n_resolvable")
                                 if k in (best.get("score") or {})})
        shown = ("spec", "build", "score")
    return "\n".join([
        "# Task: one diagnostician round on brief %s" % brief,
        "",
        "Brief: " + b["description"],
        "",
        "## What has been done (the no-agent baseline)",
        "Bayesian optimization over the plain frustum family, %d solver calls." % base["budget"],
        "Template: " + json.dumps(base["template"]),
        "Bounds: " + json.dumps(base["bounds"]),
        "",
        "Every evaluation (dof = objective, higher is better):",
        "```json",
        json.dumps(compact_history(base), indent=0),
        "```",
        "",
        "## Best design so far: full tool output (eval_id %s)" % best["eval_id"],
        "```json",
        json.dumps({k: best.get(k) for k in shown}, indent=1),
        "```",
        "",
        "## Your budget",
        "%d more solver calls (./dk evaluate costs 1, ./dk optimize --budget N costs N; ./dk check "
        "and ./dk validate are free). The ledger is already set up: run ./dk status first." % extra,
        "Timing: one solver call takes about 1-2 minutes, so `./dk optimize --budget N` takes about",
        "N x 1.5 minutes. Run it in the foreground with a Bash timeout of up to 10800000 ms (3 h);",
        "do not run it in the background, and do not finish your turn while it is still running.",
        "Designs with off-axis posts are full 3D solves: about 2-9 minutes each on this machine,",
        "slowest for thin or long pins at large volume. A design whose mesh would not fit in memory",
        "fails fast with a 'mesh too large' reason (it still costs its solver call).",
        "",
        "## Deliverable",
        "Diagnose, decide (parameter / structural / escalate), act with the tools, then return",
        "the decision object. It must pass ./dk validate. best_eval_id is the eval_id of the best",
        "design found in THIS round (null if you escalate without evaluating).",
    ])


def run_agent(ws, prompt, max_usd, log_path, schema=None, tool="agent/dk.py", timeout_s=None):
    """schema / tool / timeout_s: for briefs with their own decision object and tool (D5:
    agent/run_d5.py); the defaults are the D0-D4 round."""
    schema = schema or DECISION_SCHEMA
    timeout_s = timeout_s or AGENT_TIMEOUT_S
    cmd = [shutil.which("claude") or "claude", "-p",
           "--model", MODEL, "--effort", EFFORT,
           "--permission-mode", "dontAsk",
           "--tools", "Bash,Skill",
           "--allowedTools", "Bash(./dk *)", "Skill(design-kit)",
           "--setting-sources", "project",
           "--strict-mcp-config",
           "--max-budget-usd", str(max_usd),
           "--output-format", "stream-json", "--verbose",
           "--json-schema", json.dumps(schema)]
    env = dict(os.environ)
    env.pop("ANTHROPIC_API_KEY", None)                   # subscription login (course setup)
    env["ENABLE_CLAUDEAI_MCP_SERVERS"] = "false"
    # ./dk optimize takes ~1-2 min per solver call; the default Bash cap (10 min) cut off r2's
    # optimizer (it was backgrounded, then killed when the agent ended its turn)
    env["BASH_DEFAULT_TIMEOUT_MS"] = str(3 * 3600 * 1000)
    env["BASH_MAX_TIMEOUT_MS"] = str(3 * 3600 * 1000)
    t0 = time.time()

    def read_result():
        res = None
        for line in Path(log_path).read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            if ev.get("type") == "result":
                res = ev
        return res

    # Popen + poll instead of run(): in the 11-14 v2a/s2 round the agent returned its result
    # while a backgrounded ./dk optimize was still solving, claude -p kept waiting on it for
    # 3 h, and a plain timeout killed only claude, leaving the solver to eat all the RAM.
    # Now: once the result is out (plus a short grace), or at the time limit, the whole
    # process tree is killed, then any leftover dk solver is swept.
    with open(log_path, "w", encoding="utf-8") as fh:
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, text=True, encoding="utf-8", cwd=ws, env=env,
                             stdout=fh, stderr=subprocess.STDOUT)
        p.stdin.write(prompt); p.stdin.close()
        result_seen = None
        while p.poll() is None:
            time.sleep(10)
            if result_seen is None and read_result() is not None:
                result_seen = time.time()
            if (result_seen and time.time() - result_seen > 60) or time.time() - t0 > timeout_s:
                kill_tree(p.pid)
                break
        rc = p.wait()
    sweep_dk_processes(tool)
    return rc, read_result(), round(time.time() - t0, 1)


AGENT_TIMEOUT_S = 3 * 3600


def kill_tree(pid):
    subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], capture_output=True)


def sweep_dk_processes(tool="agent/dk.py"):
    """Kill orphaned ./dk solvers (rounds run one at a time, so any dk.py process is ours).
    Only processes whose command line names `tool` are touched, with their children."""
    ps = ("Get-CimInstance Win32_Process -Filter \"name='python.exe'\" | "
          "Where-Object { $_.CommandLine -like '*%s*' } | "
          "ForEach-Object { taskkill /T /F /PID $_.ProcessId | Out-Null; $_.ProcessId }" % tool)
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    if out.stdout.strip():
        print("swept leftover dk processes:", out.stdout.split())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline", required=True, help="run id under runs/ with summary.json")
    ap.add_argument("--extra", type=int, default=12, help="solver calls for the agent and the control")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--max-usd", type=float, default=8.0)
    ap.add_argument("--seed", type=int, default=100)
    ap.add_argument("--skip-control", action="store_true")
    ap.add_argument("--prompt-only", action="store_true", help="write the prompt and stop")
    ap.add_argument("--variant", choices=["full", "scalar"], default="full",
                    help="scalar = ablation: the agent sees only dof / n_resolvable")
    ap.add_argument("--prompt", choices=["v1", "v2"], default="v1", help="v2 adds process lessons")
    a = ap.parse_args()

    base = json.loads((REPO / "runs" / a.baseline / "summary.json").read_text())
    brief = base["brief"]
    best = evaluate(base["best"]["spec"], brief)                 # cached: no solver call
    rid = "%s_agent_%s" % (a.baseline, a.tag)
    rdir = REPO / "runs" / rid
    rdir.mkdir(parents=True, exist_ok=True)
    (rdir / "ledger.json").write_text(json.dumps(dict(brief=brief, budget=a.extra, used=0, evals=[],
                                                      base_template=base["template"]), indent=1))
    prompt = build_prompt(brief, base, best, a.extra, a.variant)
    (rdir / "prompt.md").write_text(prompt, encoding="utf-8")
    if a.prompt_only:
        print(prompt); return

    ws = make_workspace(rid, rdir, a.variant, a.prompt)
    (rdir / "workspace_CLAUDE.md").write_text((ws / "CLAUDE.md").read_text(encoding="utf-8"), encoding="utf-8")
    rc, result, wall = run_agent(ws, prompt, a.max_usd, rdir / "transcript.jsonl")
    decision = (result or {}).get("structured_output")
    check = validate_decision(decision, base["template"]) if decision else dict(verdict="FAIL", errors=["no structured output"])
    led = json.loads((rdir / "ledger.json").read_text())
    ok = [e for e in led["evals"] if e.get("ok")]
    agent_best = max(ok, key=lambda e: e["dof"] or 0) if ok else None
    out = dict(run_id=rid, baseline=a.baseline, extra=a.extra, returncode=rc, wall_s=wall,
               model=MODEL, effort=EFFORT, variant=a.variant, prompt_version=a.prompt,
               cost_usd=(result or {}).get("total_cost_usd"), usage=(result or {}).get("usage"),
               num_turns=(result or {}).get("num_turns"), result_subtype=(result or {}).get("subtype"),
               decision=decision, validator=check, solver_calls_used=led["used"],
               agent_best=agent_best, baseline_best_dof=base["best_dof"])

    if not a.skip_control:
        t, bnd = base["template"], base["bounds"]
        warm = list(zip(base["x_unit"], [h["dof"] or 0.0 for h in base["history"]]))
        ctl = optimize(t, bnd, brief, a.extra, a.seed, mode="bo", run_id=rid + "_control",
                       out_dir=REPO / "runs" / (rid + "_control"), warm=warm)
        out["control_best_dof"] = ctl["best_dof"]
        out["control_best"] = ctl["best"]
    (rdir / "round_summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out.get(k) for k in ("run_id", "returncode", "cost_usd", "solver_calls_used",
                                              "baseline_best_dof", "control_best_dof", "validator")}, indent=1))
    if agent_best:
        print("agent best dof:", agent_best["dof"], "n_res:", agent_best["n_resolvable"])
    print("decision:", json.dumps(decision, indent=1) if decision else None)


if __name__ == "__main__":
    main()
