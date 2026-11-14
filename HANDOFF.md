# Overnight handoff: 2026-11-13 → 14

Local repo only (`git log` for every step). Nothing pushed, no GitHub repo, no API key set.

## 1. What exists now

- **Tool layer (`cavity/`)**, clean room: no August candidates anywhere in the repo, and a test scans the agent-visible files.
  - Geometry families: frustum, piecewise-linear wall, coaxial post; plus tier-2 off-axis pins.
  - EOS M290 print audit.
  - FEM solver that accepts any solid.
  - Noise-aware localization score with structured diagnostics.
  - Cached, logged evaluator.
- **Baselines (`baselines/`):** GP Bayesian optimization and random search over a family template plus bounds. The agent calls the same optimizer.
- **Agent (`agent/`):**
  - `./dk` tools with a budget ledger;
  - the decision schema and its deterministic validator;
  - the round harness: headless Claude Code, locked down, run outside the SweepProject tree, plus the equal-budget control.
- **Checks:**
  - Revolved vs HFSS reproduced: median 0.46%.
  - **General solid vs the closed-form box: median 0.028%, 16/16 modes.**
  - Off-axis post self-consistency (`checks/`).
- **24 unit tests; secret-scan pre-commit hook,** verified to block a fake key.

## 2. What ran, and what stopped

**The overnight pipelines were stopped at about 19:2x by Claude Code's low-memory reaper, not by a bug.**
- The machine has 7.7 GB of RAM, and a 250 mL solve uses about 2.6–3 GB.
- Claude Code stopped the main pipeline, the queued structural-arms pipeline and my watcher.
- Per its rules I did **not** restart anything.
- I stopped one orphaned solver it left behind: a `./dk evaluate` from round r2, 2.6 GB. Free RAM went back to 5.3 GB.

| Step | Status |
|---|---|
| Bayesian optimizer, frustum, seeds 0, 1, 2 | done (27.7, 27.3, 23.8 min) |
| Agent round r1 (on seed 0) + control | done |
| Agent round r2 (on seed 1) | **killed** after diagnosis, at its first paid probe. 0 of 12 solver calls used; model cost not reported |
| Random search, seeds 0–4; optimizer seeds 3–4; round r3 | not run |
| Structural arms (all-families optimizer, random switch) | not run (code + test ready: `runs_overnight2.py`) |

**To resume** (from a standalone terminal, which `CLAUDE.md` already recommends for long runs):
```
cd D:\Users\jcaldwel\projects\SweepProject\me295-cavity-agent
..\.venv-me295\Scripts\python -m agent.run_round --baseline D0_bo_frustum_s1 --extra 12 --tag r2
..\.venv-me295\Scripts\python -m agent.run_round --baseline D0_bo_frustum_s2 --extra 12 --tag r3
..\.venv-me295\Scripts\python -m baselines.run_baseline --arm random --seeds 0,1,2
..\.venv-me295\Scripts\python -m baselines.structural_arms --arm multi  --baseline D0_bo_frustum_s0 --extra 12
..\.venv-me295\Scripts\python -m baselines.structural_arms --arm switch --baseline D0_bo_frustum_s0 --extra 12
..\.venv-me295\Scripts\python -m analysis.plot_runs
```
Re-running r2 overwrites its partial folder. Alternatively, start Claude Code with
`CLAUDE_CODE_DISABLE_BG_SHELL_PRESSURE_REAP=1` if background runs should not be reaped. On 7.7 GB, run
**one solver at a time**.

## 3. Results so far (brief D0, 100–250 mL, objective = localization dof)

`results/results.md`, `results/best_so_far.png`

- **Bayesian optimizer, frustum, 20 calls, 3 seeds:** best dof 18.62 median (17.90–20.10); about 19 resolvable components.
  - It drives designs to long, narrow tapers at the 250 mL cap. Volume bias confirmed: see decision 2.
- **Round r1 (on seed 0), 12 more calls:**

  | Arm | dof | Resolvable components |
  |---|---|---|
  | Baseline (start) | 18.62 | 19 |
  | **Agent**: structural, 4-knot wall at 249 mL | **20.44** | 21 |
  | **Control**: optimizer continuing on the frustum | **20.64** | 21 |

  - **A tie, slightly in the control's favour.** Decision validator: PASS. Cost **$0.50**. 18 min of agent wall time.
  - **Three things to note about r1:**
    1. Its prompt said "100–500 mL" while the tools enforced 250 mL. The agent **caught the mismatch** and named the volume ceiling as the binding constraint. Fixed for later rounds.
    2. It ruled out coaxial posts because every free check failed. That was **my tool bug**, now fixed: the barrel bracket started at 2 mm, so no post could build. r1 is therefore contaminated on that option.
    3. It ruled out off-axis pins by **untested reasoning** ("split partners share axial sensitivity"). The tier-2 check shows the opposite: the axial score goes from 5 to 11 with one pin. That's a real agent failure mode worth reporting, and the "scalar-only vs diagnostics" ablation is the way to probe it.
- **Tier-2 physics, from checks, not the agent:** at 150 mL, one off-axis pin removes all degenerate doublet pairs. The 3D-zone score goes from 8 to 21–24 and even the axial-only score from 5 to 11–12. Non-axisymmetric design is where the big gains are.
- **Lockdown verified twice** (smoke test and r2). Only `./dk` runs: `ls`, writing files and compound `python -c` were all refused. The pinned model and `dontAsk` mode were confirmed in the transcript.
- **Agent spend tonight:** $0.12 smoke test + $0.50 r1 + r2 partial (not reported). **Two of the three approved rounds were started.**

## 3. Decisions waiting for you

1. **Volume range.** You allowed 100–500 mL. Tonight D0 is **capped at 250 mL** for compute:
   - 300 mL takes 164 s per solve; **500 mL takes 25 min** on this 2-vCPU WorkSpace.
   - Options: keep the cap; coarsen the mesh for large cavities (needs re-validation); run big-volume briefs on your local machine; or ask for a bigger VM.
2. **Volume bias in the score.**
   - `dof` counts components resolvable at unit concentration per zone, so a bigger cavity with more modes scores higher: dof 9.6 at 120 mL, 14.2 at 300 mL, 19.4 at 500 mL (same family).
   - With 20 calls, all three optimizer seeds ended at or near the 250 mL cap, so the bias is real.
   - If heptane amount is fixed in practice, normalising per mL of heptane would be fairer. That's your call before the briefs are frozen.
7. **Committing run traces.** `runs/` (evaluation logs, agent transcripts, ledgers) isn't committed yet. The transcripts contain local paths and your user-level skill names. The course wants traces in the repo, so decide what goes public before any push.
8. **Memory.** This 7.7 GB WorkSpace can run one 250 mL solve at a time. A bigger VM (the TA offered RAM changes) or your local machine would make the full benchmark practical.
3. **Held-out briefs:** drafts in `docs/briefs_draft.md`, including H6 (azimuthal) and X1 (planted infeasible). Nothing is frozen.
4. **Off-axis pins were offered to the agent** (tier 2), because the checks passed. The baselines stay on the revolved frustum family. That's the comparison the project is about, but the "optimizer across all families" arm still needs to be built so the agent isn't only beating a handicapped baseline.
5. **Git identity** is repo-local `jcaldwel` with your Caltech email. Change it if you prefer.
6. **Skills visible to the agent:** your user-level skills appear in the agent's skill list (`setting-sources project` doesn't hide them). Invoking them is denied under `dontAsk`, but listing them leaks a little context.

## 4. Honest limits

- Localization is model-only. Pins, wall loss and Q aren't modelled.
- Tier-2 accuracy is checked against the closed-form box and by self-consistency. There's no HFSS reference for an off-axis pin yet.
- Agent rounds tonight: at most 3, single repeats, on the development brief D0 only. That's a demonstration loop for LR3, not the evaluation.
