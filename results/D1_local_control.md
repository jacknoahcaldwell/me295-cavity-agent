# D1: agent rounds vs no-agent controls (global, local, structural)

Every arm starts from the same baseline best design and spends 12 more solver calls; the number shown is the best of the arm's own new solves (the brief's objective, higher is better). Several numbers in a cell are repeats.

- **global optimizer**: the round's original control, Bayesian optimization over the baseline family's full bounds, warm-started on the baseline's 20 solves.
- **box W**: fresh Bayesian optimization in a box of W x range around the start, all numbers free.
- **hill climb**: (1+1) search from the start, first step 0.05 of the range.
- **switch to F**: a structural rule with no model: drop the baseline's family and spend all 12 calls on a fresh optimizer over one fixed family F. Picking F needs hindsight, so the best of these columns is an upper bound for a rule.
- **multi-family optimizer / random family switch**: the earlier no-agent structural arms (baselines/structural_arms.py) over the menu of families the agent can build.
- **agent, score only**: the ablation in which the agent sees only the scalar score.

| baseline | start | agent | agent, score only | global optimizer | box 0.2 | hill climb | switch to coax post (bottom) | switch to coax post (top) | switch to off-axis pin (standing) | switch to off-axis pin (hanging) | multi-family optimizer | random family switch |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| frustum_s0 | 13.0 | 21.9 | 21.1 | 12.0 | 12.9, 14.0, 13.0 | 13.0, 13.5, 14.0 | 16.8, 13.4, 16.9 | 19.4, 19.0, 17.6 | 14.4, 19.7, 21.2 | 12.2, 21.0, 17.7 | 14.3 | 12.5 |
| frustum_s1 | 14.0 | 21.7 | 20.8 | 11.9 | 12.9, 14.0, 13.0 | 13.0, 14.3, 14.0 | 16.0, 16.1, 16.0 | 17.0, 19.3, 11.1 | 18.9, 16.2, 21.0 | 14.3, 13.1, 21.1 | 14.6 | 12.2 |
| frustum_s2 | 13.0 | 21.1 | 18.3 | 13.0 | 12.9, 14.0, 13.0 | 14.0, 13.0, 14.0 | 10.8, 16.0, 14.7 | 13.2, 10.8, 12.8 | 20.0, 15.9, 18.8 | 18.4, 14.7, 15.7 | 12.3 | 10.1 |

## Summary over baselines (each arm averaged over its repeats first)

| arm | baselines | beats the start | mean gain over start | median gain | agent minus arm: mean | agent ahead in |
|---|---|---|---|---|---|---|
| agent | 3 | 3 / 3 | +8.3 | +8.1 | - | - |
| agent, score only | 3 | 3 / 3 | +6.8 | +6.8 | +1.5 | 3 / 3 |
| global optimizer | 3 | 0 / 3 | -1.0 | -1.0 | +9.3 | 3 / 3 |
| box 0.2 | 3 | 2 / 3 | -0.0 | +0.3 | +8.3 | 3 / 3 |
| hill climb | 3 | 2 / 3 | +0.3 | +0.5 | +8.0 | 3 / 3 |
| switch to coax post (bottom) | 3 | 3 / 3 | +1.8 | +2.0 | +6.4 | 3 / 3 |
| switch to coax post (top) | 3 | 2 / 3 | +2.2 | +1.8 | +6.0 | 3 / 3 |
| switch to off-axis pin (standing) | 3 | 3 / 3 | +5.1 | +5.2 | +3.1 | 3 / 3 |
| switch to off-axis pin (hanging) | 3 | 3 / 3 | +3.1 | +3.3 | +5.1 | 3 / 3 |
| multi-family optimizer | 3 | 2 / 3 | +0.4 | +0.6 | +7.8 | 3 / 3 |
| random family switch | 3 | 0 / 3 | -1.8 | -1.8 | +10.0 | 3 / 3 |

Local/structural control runs included: 54. Baselines with a valid agent round: 3.

Read it as: an agent result is evidence for the agent only where it stays ahead of the cheapest rule that makes the same kind of move (local search for a parameter decision, a fixed family switch for a structural one).
