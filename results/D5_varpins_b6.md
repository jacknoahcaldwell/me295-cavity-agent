# D5: number and arrangement of pins free (1-6 pins), same budget for every arm

Each run spends its whole budget of solver calls starting from nothing; the number is the brief's objective (percent of the fluid where a small heptane blob can be located), higher is better. A failed solve is charged and scores 0.

## Best design per run (nominal score)

| arm | runs | best of each run (by seed) | mean | median | pins in the best design | failed solves |
|---|---|---|---|---|---|---|
| fixed three pins | 1 | 21.9 | 21.9 | 21.9 | 3 | 3 of 6 (50 %) |
| random structure | 1 | 45.0 | 45.0 | 45.0 | 4 | 1 of 6 (17 %) |
| evolutionary search | 1 | 32.1 | 32.1 | 32.1 | 6 | 3 of 6 (50 %) |
| greedy rule | 1 | 1.0 | 1.0 | 1.0 | 1 | 2 of 6 (33 %) |

Paired by seed against fixed three pins (same seed, same budget):

- random structure: +23.2; mean +23.2, ahead in 1 of 1
- evolutionary search: +10.3; mean +10.3, ahead in 1 of 1
- greedy rule: -20.9; mean -20.9, ahead in 0 of 1

## Robustness of each run's best design

- **jitter**: the same design rescored with every mode frequency moved by an independent 0.2 % rms error (32 draws, probe pair kept). No solver call. Mean and 10th percentile over the draws.
- **robust pick**: the design of the same run with the highest jitter mean, i.e. what the run would have delivered had it been selecting on the jitter mean instead of the nominal score.
- **tolerance**: the best design re-solved as print-tolerance copies (every dimension moved by N(0, 0.15 mm)); mean over the copies that solved, and the worst copy.

| arm | runs | nominal | jitter mean | jitter p10 | robust pick: jitter mean | tolerance mean | tolerance worst | copies failed |
|---|---|---|---|---|---|---|---|---|
| fixed three pins | 1 | 21.9 | 16.8 | 12.6 | 18.0 | 13.8 | 13.8 | 0 of 1 |
| random structure | 1 | 45.0 | 35.3 | 26.9 | 35.3 | 28.7 | 28.7 | 0 of 1 |
| evolutionary search | 1 | 32.1 | 20.8 | 13.8 | 25.0 | 26.4 | 26.4 | 0 of 1 |
| greedy rule | 1 | 1.0 | 0.8 | 0.6 | 0.8 | 0.7 | 0.7 | 0 of 1 |

Per run:

| run | pins | nominal | jitter mean | jitter p10 | robust pick (call, pins, nominal, jitter mean) | tolerance copies |
|---|---|---|---|---|---|---|
| fixed three pins s0 | 3 | 21.9 | 16.8 | 12.6 | call 3, 3 pins, 20.2, 18.0 | 13.8 |
| random structure s0 | 4 | 45.0 | 35.3 | 26.9 | call 1, 4 pins, 45.0, 35.3 | 28.7 |
| evolutionary search s0 | 6 | 32.1 | 20.8 | 13.8 | call 5, 6 pins, 28.2, 25.0 | 26.4 |
| greedy rule s0 | 1 | 1.0 | 0.8 | 0.6 | call 1, 1 pins, 1.0, 0.8 | 0.7 |

## All charged solver calls, by number of pins (every arm together)

| pins | calls | solved | median score of solved | best | median jitter mean | failures |
|---|---|---|---|---|---|---|
| 1 | 5 | 4 (80 %) | 0.2 | 1.0 | 0.2 | meshing failed 1 |
| 2 | 2 | 1 (50 %) | 0.9 | 0.9 | 0.4 | meshing failed 1 |
| 3 | 7 | 4 (57 %) | 20.7 | 21.9 | 16.7 | mesh too large 1, meshing failed 2 |
| 4 | 4 | 3 (75 %) | 24.2 | 45.0 | 17.4 | meshing failed 1 |
| 6 | 6 | 3 (50 %) | 32.1 | 40.9 | 25.0 | mesh too large 2, meshing failed 1 |

The pin counts are not sampled evenly (each arm decides where its calls go), so this table describes what the searches visited; it is not a controlled comparison of pin counts.

Read it as: five seeds per arm is a small sample. A difference between arms smaller than the spread between seeds of one arm is not a result.
