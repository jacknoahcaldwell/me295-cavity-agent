# me295-cavity-agent

A design-diagnostician agent for fluid-localizing RF cavities (Caltech AM/ME/CE 295 capstone).

**Question.** With an equal budget of solver calls, does an LLM agent that can change a cavity's
*structure* (its geometry family, features, symmetry) reach better fluid-localization performance
than an optimizer confined to one family, and does it stay manufacturable?

## Architecture

| Component | Kind | Where |
|---|---|---|
| Geometry, families, EOS M290 print audit | tool | `cavity/geometry.py`, `cavity/design.py`, `cavity/solid3d.py` |
| FEM eigensolver (NGSolve curved H(curl) + ARPACK), any solid | tool | `cavity/fem.py` |
| Localization score (noise-aware, trackable modes only) + diagnostics | tool | `cavity/forecast.py`, `cavity/trackability.py` |
| Cached, logged evaluator: the only thing that spends solver budget | tool | `cavity/evaluate.py` |
| Optimizer (GP Bayesian optimization) and random search | tool / baseline | `baselines/` |
| **Design diagnostician**: parameter / structural / escalate | **agent (LLM)** | `agent/` |
| Decision validator (schema + consistency, no model inside) | check | `agent/schema.py` |

The agent never computes a number. It calls `./dk` (`agent/dk.py`): `check` (free build + print
audit), `evaluate` (1 solver call), `optimize` (N solver calls of the same optimizer the baselines
use), `status`, `validate`. A budget ledger refuses calls beyond the round's budget.

## The objective

`cavity/forecast.py`: first-order cavity perturbation for heptane (eps 1.930) in mineral oil
(eps 2.139). Only modes in the 2–6 GHz band that are trackable (>= 15 MHz from any other mode;
a degenerate doublet is one line) count. The common mode (uniform shift = temperature) is removed.
`n_resolvable` = singular values of the zone-sensitivity matrix above 0.3 MHz line noise;
`dof` = sum s²/(s²+σ²) is its smooth version and the optimization objective. Zones are 6 mm
axial slabs (brief D0) or 12 mm axial x 6 sectors x 2 rings (`zones="3d"`, tier 2).

## Validation of the tools

- Revolved cavities vs HFSS, 15 geometries: median frequency error 0.46 %, worst mode 0.96 %
  (validated in the research workspace; reproduced on this machine).
- General (non-axisymmetric) solids vs the closed-form rectangular box: median 0.028 %, worst
  0.055 %, all 16 modes in band matched (`python -m checks.check_box_exact`).
- Off-axis post self-consistency: doublets split, print audit passes, fluid volume kept
  (`python -m checks.check_offaxis_post`).
- Unit tests: `python -m pytest -q tests`.

## Setup

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
git config core.hooksPath tools/githooks      # secret-scan pre-commit hook
```

The agent runs through Claude Code (headless, course subscription login; no API key in the repo).

## Run

```
python -m baselines.run_baseline --arm bo --brief D0 --budget 20 --seeds 0,1,2,3,4
python -m baselines.run_baseline --arm random --brief D0 --budget 20 --seeds 0,1,2,3,4
python -m agent.run_round --baseline D0_bo_frustum_s0 --extra 12 --tag r1
python -m analysis.plot_runs
```

`agent.run_round` copies `agent/workspace/` to a folder outside this tree, runs Claude Code headless
(pinned model `claude-opus-5-5`, effort `high`, `--permission-mode dontAsk`, built-in tools limited to
Bash + Skill, Bash allowed only for `./dk`, no MCP servers, `--max-budget-usd` cap, `stream-json`
transcript, `--json-schema` decision), validates the decision, then runs the equal-budget control
(the optimizer continuing on the baseline family, warm-started from the same evaluations).

## Reproducibility notes

- Model `claude-opus-5-5` does not accept a temperature setting; runs are pinned by model ID and
  effort level, and run-to-run variance is measured over repeated rounds.
- Solver settings are fixed in `cavity/evaluate.py` (`SOLVER`, `CODE_VERSION`); evaluations are
  cached by a hash of spec + brief + solver + code version.
- Every evaluation is logged (`runs/<run>/evals.jsonl`); every agent round keeps its prompt,
  full transcript, ledger, decision and validator verdict (`runs/<run>_agent_<tag>/`).
