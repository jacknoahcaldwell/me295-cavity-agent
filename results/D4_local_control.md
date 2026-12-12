# D4: agent rounds vs no-agent controls (global, local, structural)

Every arm starts from the same baseline best design and spends 12 more solver calls; the number shown is the best of the arm's own new solves (the brief's objective, higher is better). Several numbers in a cell are repeats.

- **global optimizer**: the round's original control, Bayesian optimization over the baseline family's full bounds, warm-started on the baseline's 20 solves.
- **box W**: fresh Bayesian optimization in a box of W x range around the start, all numbers free.
- **random half, 0.4**: the same with a random half of the numbers frozen at the start (one draw per family and control seed).
- **hill climb**: (1+1) search from the start, first step 0.05 of the range.

| baseline | start | agent | global optimizer | box 0.2 | box 0.4 | random half, 0.4 | hill climb |
|---|---|---|---|---|---|---|---|
| loft3_s0 | 18.8 | 21.4 | 17.4 | 23.3 | 12.4 | 26.4 | 27.5, 32.2, 26.9 |
| loft3_s1 | 14.2 | 21.4 | 13.9 | 12.3 | 18.7 | 16.4 | 31.3, 21.3, 23.2 |
| loft3_s2 | 13.2 | 14.4 | 11.3 | 21.9 | 26.5 | 18.0 | 35.2, 13.5, 17.4 |
| loft3_s3 | 19.1 | 18.6 | 19.7 | 23.5 | 16.7 | 13.3 | 18.6, 25.1, 17.1 |
| loft3_s4 | 23.4 | 29.0 | 13.5 | 25.8 | 22.8 | 20.3 | 23.6, 24.7, 21.7 |
| posts3_s0 | 44.3 | 45.6, 36.0, 41.5 | 33.5, 34.9, 27.0 | 39.0 | 34.2 | 42.2 | 48.8, 38.3, 41.1 |
| posts3_s1 | 39.4 | 42.6, 39.0, 35.8 | 28.9, 23.8, 40.1 | 32.8 | 28.1 | 33.0 | 41.7, 36.0, 39.3 |
| posts3_s2 | 42.3 | 30.9, 39.2, 36.0 | 37.5, 42.6, 32.0 | 35.5 | 38.1 | 39.9 | 37.8, 30.4, 42.1 |
| posts3_s3 | 36.5 | 40.9, 32.3, 29.7 | 32.6, 29.8, 33.6 | 28.2 | 36.8 | 42.4 | 34.5, 36.5, 36.5 |
| posts3_s4 | 36.1 | 40.6, 33.0, 42.8 | 36.4, 34.1, 38.5 | 34.6 | 42.7 | 36.8 | 33.7, 45.3, 42.3 |

## Summary over baselines (each arm averaged over its repeats first)

| arm | baselines | beats the start | mean gain over start | median gain | agent minus arm: mean | agent ahead in |
|---|---|---|---|---|---|---|
| agent | 10 | 5 / 10 | +0.6 | +0.5 | - | - |
| global optimizer | 10 | 2 / 10 | -4.3 | -3.2 | +4.9 | 8 / 10 |
| box 0.2 | 10 | 4 / 10 | -1.0 | -1.7 | +1.7 | 6 / 10 |
| box 0.4 | 10 | 4 / 10 | -1.0 | -1.5 | +1.6 | 6 / 10 |
| random half, 0.4 | 10 | 5 / 10 | +0.2 | -0.7 | +0.5 | 5 / 10 |
| hill climb | 10 | 5 / 10 | +2.7 | +0.6 | -2.1 | 2 / 10 |

Local/structural control runs included: 60. Baselines with a valid agent round: 10.

Read it as: an agent result is evidence for the agent only where it stays ahead of the cheapest rule that makes the same kind of move (local search for a parameter decision, a fixed family switch for a structural one).
