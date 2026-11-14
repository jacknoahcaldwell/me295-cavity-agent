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

## 2. Results

RESULTS_PLACEHOLDER

## 3. Decisions waiting for you

1. **Volume range.** You allowed 100–500 mL. Tonight D0 is **capped at 250 mL** for compute:
   - 300 mL takes 164 s per solve; **500 mL takes 25 min** on this 2-vCPU WorkSpace.
   - Options: keep the cap; coarsen the mesh for large cavities (needs re-validation); run big-volume briefs on your local machine; or ask for a bigger VM.
2. **Volume bias in the score.**
   - `dof` counts components resolvable at unit concentration per zone, so a bigger cavity with more modes scores higher: dof 9.6 at 120 mL, 14.2 at 300 mL, 19.4 at 500 mL (same family).
   - Tonight, within 100–250 mL, the optimizer settled near 175–190 mL in long, narrow shapes, so the bias isn't dominating there.
   - If heptane amount is fixed in practice, normalising per mL of heptane would be fairer. That's your call before the briefs are frozen.
3. **Held-out briefs:** drafts in `docs/briefs_draft.md`, including H6 (azimuthal) and X1 (planted infeasible). Nothing is frozen.
4. **Off-axis pins were offered to the agent** (tier 2), because the checks passed. The baselines stay on the revolved frustum family. That's the comparison the project is about, but the "optimizer across all families" arm still needs to be built so the agent isn't only beating a handicapped baseline.
5. **Git identity** is repo-local `jcaldwel` with your Caltech email. Change it if you prefer.
6. **Skills visible to the agent:** your user-level skills appear in the agent's skill list (`setting-sources project` doesn't hide them). Invoking them is denied under `dontAsk`, but listing them leaks a little context.

## 4. Honest limits

- Localization is model-only. Pins, wall loss and Q aren't modelled.
- Tier-2 accuracy is checked against the closed-form box and by self-consistency. There's no HFSS reference for an off-axis pin yet.
- Agent rounds tonight: at most 3, single repeats, on the development brief D0 only. That's a demonstration loop for LR3, not the evaluation.
