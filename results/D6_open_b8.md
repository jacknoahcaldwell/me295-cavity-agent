# D6: open primitive vocabulary, the arms side by side (trial runs `_b8`)

Every run starts from nothing and spends 8 charged solver calls. The score is the brief's objective: percent of the fluid where a heptane blob is localizable, as the mean over 16 draws of 0.2 % frequency error per mode (the nominal score, with no error, is in brackets). A design that failed before the eigen solve started was not charged, for the first 20 of a run.

| arm | runs | best per run (seed order) | mean | nominal of the best, mean | primitives in the best | charged calls that failed | uncharged failures per run | tolerance copies of the best: mean with a failed copy as 0 (lowest solved copy) |
|---|---|---|---|---|---|---|---|---|
| agent | 1 | 27.5 | 27.5 | 30.0 | 8 | 0 of 8 (0 %) | 1.0 | 12.3 (12.8) |
| fixed three pins + hill climb | 1 | 12.9 | 12.9 | 15.2 | 3 | 0 of 8 (0 %) | 0.0 | 13.7 (13.7) |
| random grammar + hill climb | 1 | 25.0 | 25.0 | 34.2 | 4 | 0 of 8 (0 %) | 0.0 | 29.7 (29.7) |
| predictor greedy (no model) | 1 | 20.8 | 20.8 | 21.3 | 4 | 0 of 8 (0 %) | 0.0 | 20.2 (20.2) |

## The best design of every run

| run | score | nominal | primitives | tolerance copies | found at call |
|---|---|---|---|---|---|
| D6_agent_s0_b8 | 27.5 | 30.0 | 2 bump, 1 cut, 5 rod | 12.8, failed, 20.5, 16.1 | 4 |
| D6_fixed3_s0_b8 | 12.9 | 15.2 | 3 rod | 13.7 | 6 |
| D6_randgram_s0_b8 | 25.0 | 34.2 | 1 plate, 3 rod | 29.7 | 7 |
| D6_predgreedy_s0_b8 | 20.8 | 21.3 | 1 plate, 3 rod | 20.2 | 5 |

## Agent rounds

| round | best | before the harness fill | charged calls by agent / harness | uncharged failures | structures tried | free commands | decision | validator | cost | turns | hours |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D6_agent_s0_b8 | 27.5 | 27.5 | 8 / 0 | 1 | 3 | check 6, maps 2, predict 1 | deliver | PASS | $4.14 | 21 | 2.0 |

## Why calls failed

| arm | failure | charged | not charged |
|---|---|---|---|
| agent | other | 0 | 1 |

## What the random grammar drew and what scored

| primitives in the design | designs solved | mean score | best score |
|---|---|---|---|
| fixed three pins + hill climb: 3 | 3 | 7.5 | 9.9 |
| predictor greedy (no model): 3 | 3 | 9.3 | 11.3 |
| random grammar + hill climb: 2 | 1 | 5.5 | 5.5 |
| random grammar + hill climb: 4 | 2 | 11.2 | 11.8 |

![best so far](D6_open_b8.png)
