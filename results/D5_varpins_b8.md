# D5: number and arrangement of pins free (1-6 pins), same budget for every arm

Each run spends its whole budget of solver calls starting from nothing; the number is the brief's objective (percent of the fluid where a small heptane blob can be located), higher is better. A failed solve is charged and scores 0.

## Best design per run (nominal score)

| arm | runs | best of each run (by seed) | mean | median | pins in the best design | failed solves |
|---|---|---|---|---|---|---|
| agent structure + hill climb | 1 | 19.4 | 19.4 | 19.4 | 3 | 2 of 8 (25 %) |

## Agent rounds

The agent proposes pin structures; every charged call goes through the same evaluator and hill climb as the other arms. Calls the agent left unspent are spent by the harness on a hill climb from the round's best design.

| round | calls by agent | by harness | best before / after the harness calls | structures tried (pins: best score) | decision check |
|---|---|---|---|---|---|
| agent structure + hill climb s9 | 8 | 0 | 19.4 / 19.4 | 3: 19.4, 4: - | PASS |

## Robustness of each run's best design

- **jitter**: the same design rescored with every mode frequency moved by an independent 0.2 % rms error (32 draws, probe pair kept). No solver call. Mean and 10th percentile over the draws.
- **robust pick**: the design of the same run with the highest jitter mean, i.e. what the run would have delivered had it been selecting on the jitter mean instead of the nominal score.
- **tolerance**: the best design re-solved as print-tolerance copies (every dimension moved by N(0, 0.15 mm)); mean over the copies that solved, and the worst copy.

| arm | runs | nominal | jitter mean | jitter p10 | robust pick: jitter mean | tolerance mean | tolerance worst | copies failed |
|---|---|---|---|---|---|---|---|---|
| agent structure + hill climb | 1 | 19.4 | 16.7 | 12.1 | 16.7 | 17.6 | 15.5 | 1 of 4 |

Per run:

| run | pins | nominal | jitter mean | jitter p10 | robust pick (call, pins, nominal, jitter mean) | tolerance copies |
|---|---|---|---|---|---|---|
| agent structure + hill climb s9 | 3 | 19.4 | 16.7 | 12.1 | call 6, 3 pins, 19.4, 16.7 | failed, 21.9, 15.5, 15.5 |

## All charged solver calls, by number of pins (every arm together)

| pins | calls | solved | median score of solved | best | median jitter mean | failures |
|---|---|---|---|---|---|---|
| 3 | 6 | 6 (100 %) | 13.9 | 19.4 | 8.7 | none |
| 4 | 2 | 0 (0 %) | - | - | - | meshing failed 2 |

The pin counts are not sampled evenly (each arm decides where its calls go), so this table describes what the searches visited; it is not a controlled comparison of pin counts.

Read it as: five seeds per arm is a small sample. A difference between arms smaller than the spread between seeds of one arm is not a result.
