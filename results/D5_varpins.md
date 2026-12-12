# D5: number and arrangement of pins free (1-6 pins), same budget for every arm

Each run spends its whole budget of solver calls starting from nothing; the number is the brief's objective (percent of the fluid where a small heptane blob can be located), higher is better. A failed solve is charged and scores 0.

## Best design per run (nominal score)

| arm | runs | best of each run (by seed) | mean | median | pins in the best design | failed solves |
|---|---|---|---|---|---|---|
| agent structure + hill climb | 5 | 35.6, 44.9, 47.9, 35.3, 43.0 | 41.3 | 43.0 | 5, 4, 5, 4, 5 | 91 of 240 (38 %) |
| fixed three pins | 5 | 44.2, 50.5, 36.1, 37.8, 38.1 | 41.3 | 38.1 | 3, 3, 3, 3, 3 | 48 of 240 (20 %) |
| random structure | 5 | 47.1, 32.7, 32.4, 42.4, 32.0 | 37.3 | 32.7 | 4, 4, 4, 5, 4 | 82 of 240 (34 %) |
| evolutionary search | 5 | 39.0, 27.7, 46.8, 43.9, 38.7 | 39.2 | 39.0 | 5, 6, 5, 5, 4 | 92 of 240 (38 %) |
| greedy rule | 5 | 24.8, 25.9, 35.7, 32.9, 31.4 | 30.1 | 31.4 | 6, 5, 4, 6, 5 | 55 of 240 (23 %) |

Paired by seed against fixed three pins (same seed, same budget):

- agent structure + hill climb: -8.6, -5.6, +11.8, -2.6, +4.8; mean -0.0, ahead in 2 of 5
- random structure: +3.0, -17.8, -3.7, +4.6, -6.1; mean -4.0, ahead in 2 of 5
- evolutionary search: -5.1, -22.8, +10.7, +6.1, +0.5; mean -2.1, ahead in 3 of 5
- greedy rule: -19.4, -24.5, -0.4, -5.0, -6.7; mean -11.2, ahead in 0 of 5

## Agent rounds

The agent proposes pin structures; every charged call goes through the same evaluator and hill climb as the other arms. Calls the agent left unspent are spent by the harness on a hill climb from the round's best design.

| round | calls by agent | by harness | best before / after the harness calls | structures tried (pins: best score) | decision check |
|---|---|---|---|---|---|
| agent structure + hill climb s0 | 48 | 0 | 35.6 / 35.6 | 3: 16.6, 5: 35.6, 6: 23.2, 4: 7.8 | PASS |
| agent structure + hill climb s1 | 48 | 0 | 44.9 / 44.9 | 3: 6.8, 4: 44.9, 6: 8.8, 5: 28.0 | PASS |
| agent structure + hill climb s2 | 48 | 0 | 47.9 / 47.9 | 3: 13.2, 4: 12.2, 5: 47.9, 6: -, 6: -, 5: 18.7 | PASS |
| agent structure + hill climb s3 | 48 | 0 | 35.3 / 35.3 | 3: 13.8, 4: 35.3, 5: 17.4, 6: - | PASS |
| agent structure + hill climb s4 | 48 | 0 | 43.0 / 43.0 | 3: 5.9, 4: 11.0, 5: 43.0, 6: -, 5: 28.5 | PASS |

## Robustness of each run's best design

- **jitter**: the same design rescored with every mode frequency moved by an independent 0.2 % rms error (32 draws, probe pair kept). No solver call. Mean and 10th percentile over the draws.
- **robust pick**: the design of the same run with the highest jitter mean, i.e. what the run would have delivered had it been selecting on the jitter mean instead of the nominal score.
- **tolerance**: the best design re-solved as print-tolerance copies (every dimension moved by N(0, 0.15 mm)); mean over the copies that solved, and the worst copy.

| arm | runs | nominal | jitter mean | jitter p10 | robust pick: jitter mean | tolerance mean | tolerance worst | copies failed |
|---|---|---|---|---|---|---|---|---|
| agent structure + hill climb | 5 | 41.3 | 36.0 | 28.8 | 36.7 | 33.0 | 26.4 | 9 of 20 |
| fixed three pins | 5 | 41.3 | 33.2 | 25.2 | 34.7 | 27.9 | 25.9 | 5 of 20 |
| random structure | 5 | 37.3 | 26.9 | 18.6 | 30.4 | 25.0 | 21.2 | 7 of 20 |
| evolutionary search | 5 | 39.2 | 33.1 | 27.2 | 33.5 | 30.2 | 28.2 | 10 of 20 |
| greedy rule | 5 | 30.1 | 25.1 | 18.5 | 25.3 | 23.4 | 19.1 | 4 of 20 |

Per run:

| run | pins | nominal | jitter mean | jitter p10 | robust pick (call, pins, nominal, jitter mean) | tolerance copies |
|---|---|---|---|---|---|---|
| agent structure + hill climb s0 | 5 | 35.6 | 24.6 | 17.0 | call 28, 5 pins, 29.1, 28.3 | failed, failed, 36.1, 26.3 |
| agent structure + hill climb s1 | 4 | 44.9 | 42.5 | 34.4 | call 47, 4 pins, 44.9, 42.5 | 36.6, 46.9, 35.7, 20.2 |
| agent structure + hill climb s2 | 5 | 47.9 | 42.8 | 34.9 | call 48, 5 pins, 47.9, 42.8 | 34.3, failed, 38.2, failed |
| agent structure + hill climb s3 | 4 | 35.3 | 30.8 | 23.9 | call 31, 4 pins, 35.3, 30.8 | 25.0, failed, 38.6, 25.1 |
| agent structure + hill climb s4 | 5 | 43.0 | 39.2 | 33.7 | call 26, 5 pins, 43.0, 39.2 | failed, failed, failed, failed |
| fixed three pins s0 | 3 | 44.2 | 33.1 | 25.1 | call 23, 3 pins, 44.2, 33.1 | 32.7, 33.1, 32.1, failed |
| fixed three pins s1 | 3 | 50.5 | 41.9 | 32.8 | call 47, 3 pins, 50.5, 41.9 | 23.4, 26.5, 25.1, 20.4 |
| fixed three pins s2 | 3 | 36.1 | 28.9 | 20.1 | call 19, 3 pins, 31.6, 32.7 | 26.4, failed, failed, failed |
| fixed three pins s3 | 3 | 37.8 | 32.8 | 26.7 | call 40, 3 pins, 37.8, 32.8 | 27.6, failed, 21.8, 24.8 |
| fixed three pins s4 | 3 | 38.1 | 29.4 | 21.1 | call 42, 3 pins, 36.7, 33.1 | 32.0, 28.6, 28.9, 38.6 |
| random structure s0 | 4 | 47.1 | 37.7 | 28.5 | call 48, 4 pins, 41.8, 37.9 | 35.7, 35.8, 39.5, 32.2 |
| random structure s1 | 4 | 32.7 | 18.4 | 11.3 | call 26, 4 pins, 31.4, 29.5 | 22.0, 22.1, 20.5, 17.2 |
| random structure s2 | 4 | 32.4 | 19.0 | 9.4 | call 25, 4 pins, 28.0, 23.3 | failed, failed, 16.4, failed |
| random structure s3 | 5 | 42.4 | 31.4 | 21.6 | call 17, 5 pins, 40.2, 33.3 | failed, 24.4, failed, 33.7 |
| random structure s4 | 4 | 32.0 | 28.1 | 22.1 | call 42, 4 pins, 32.0, 28.1 | failed, failed, 15.6, 31.4 |
| evolutionary search s0 | 5 | 39.0 | 33.4 | 29.8 | call 48, 5 pins, 39.0, 33.4 | failed, failed, failed, 35.2 |
| evolutionary search s1 | 6 | 27.7 | 23.5 | 18.2 | call 17, 6 pins, 27.7, 23.5 | 16.5, failed, failed, 17.8 |
| evolutionary search s2 | 5 | 46.8 | 41.5 | 35.9 | call 36, 5 pins, 46.8, 41.5 | failed, failed, 33.8, failed |
| evolutionary search s3 | 5 | 43.9 | 36.3 | 29.4 | call 21, 5 pins, 43.3, 38.4 | 40.8, 39.5, 34.3, 26.7 |
| evolutionary search s4 | 4 | 38.7 | 30.7 | 22.9 | call 19, 4 pins, 38.7, 30.7 | failed, failed, 30.7, 28.6 |
| greedy rule s0 | 6 | 24.8 | 23.7 | 15.0 | call 43, 6 pins, 24.8, 23.7 | 11.8, 17.3, failed, 6.5 |
| greedy rule s1 | 5 | 25.9 | 21.7 | 15.9 | call 38, 5 pins, 25.9, 21.7 | 27.9, 19.6, 21.1, 25.4 |
| greedy rule s2 | 4 | 35.7 | 29.7 | 22.4 | call 22, 4 pins, 35.7, 29.7 | 22.5, 24.7, 36.3, failed |
| greedy rule s3 | 6 | 32.9 | 24.1 | 17.8 | call 46, 6 pins, 29.8, 24.9 | 28.9, 29.9, failed, 21.7 |
| greedy rule s4 | 5 | 31.4 | 26.4 | 21.4 | call 47, 5 pins, 31.4, 26.4 | 25.6, 25.1, 30.7, failed |

## All charged solver calls, by number of pins (every arm together)

| pins | calls | solved | median score of solved | best | median jitter mean | failures |
|---|---|---|---|---|---|---|
| 1 | 39 | 35 (90 %) | 0.7 | 2.0 | 0.6 | meshing failed 4 |
| 2 | 56 | 42 (75 %) | 8.1 | 26.7 | 6.2 | mesher crash 1, meshing failed 13 |
| 3 | 307 | 246 (80 %) | 23.0 | 50.5 | 18.5 | mesh too large 2, mesher crash 4, meshing failed 55 |
| 4 | 352 | 260 (74 %) | 22.8 | 47.1 | 18.4 | mesh too large 7, mesher crash 4, meshing failed 81 |
| 5 | 307 | 184 (60 %) | 27.6 | 47.9 | 22.7 | mesh too large 14, mesher crash 8, meshing failed 101 |
| 6 | 139 | 65 (47 %) | 24.4 | 40.9 | 20.1 | mesh too large 17, mesher crash 4, meshing failed 53 |

The pin counts are not sampled evenly (each arm decides where its calls go), so this table describes what the searches visited; it is not a controlled comparison of pin counts.

Read it as: five seeds per arm is a small sample. A difference between arms smaller than the spread between seeds of one arm is not a result.
