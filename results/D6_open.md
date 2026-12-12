# D6: open primitive vocabulary, the arms side by side

Every run starts from nothing and spends 48 charged solver calls. The score is the brief's objective: percent of the fluid where a heptane blob is localizable, as the mean over 16 draws of 0.2 % frequency error per mode (the nominal score, with no error, is in brackets). A design that failed before the eigen solve started was not charged, for the first 20 of a run.

| arm | runs | best per run (seed order) | mean | nominal of the best, mean | primitives in the best | charged calls that failed | uncharged failures per run | tolerance copies of the best: mean with a failed copy as 0 (lowest solved copy) |
|---|---|---|---|---|---|---|---|---|
| agent | 5 | 29.5, 36.5, 32.0, 36.8, 32.0 | 33.4 | 38.3 | 6, 7, 6, 6, 6 | 3 of 240 (1 %) | 9.2 | 25.7 (11.1) |
| agent, score only | 3 | 38.1, 32.5, 37.0 | 35.9 | 39.9 | 8, 5, 8 | 0 of 144 (0 %) | 5.0 | 21.3 (13.4) |
| fixed three pins + hill climb | 5 | 34.9, 24.9, 39.0, 24.8, 31.1 | 30.9 | 32.8 | 3, 3, 3, 3, 3 | 0 of 240 (0 %) | 1.8 | 20.7 (9.3) |
| random grammar + hill climb | 5 | 28.5, 38.2, 33.2, 33.3, 39.9 | 34.6 | 39.6 | 8, 8, 7, 4, 5 | 16 of 240 (7 %) | 6.6 | 22.7 (12.7) |
| predictor greedy (no model) | 5 | 18.6, 39.5, 38.7, 17.8, 33.7 | 29.7 | 31.7 | 3, 5, 7, 5, 3 | 13 of 240 (5 %) | 10.2 | 18.3 (10.8) |

## The best design of every run

| run | score | nominal | primitives | tolerance copies | found at call |
|---|---|---|---|---|---|
| D6_agent_s0 | 29.5 | 35.5 | 2 bump, 1 cut, 1 plate, 2 rod | 30.9, 22.1, 17.4, 11.1 | 17 |
| D6_agent_s1 | 36.5 | 41.6 | 1 cut, 6 rod | 33.6, 34.4, 32.8, 34.1 | 38 |
| D6_agent_s2 | 32.0 | 37.7 | 1 bump, 1 cut, 1 plate, 3 rod | 30.7, 25.9, 27.8, 31.7 | 43 |
| D6_agent_s3 | 36.8 | 41.5 | 1 bump, 1 cut, 1 plate, 3 rod | 23.5, 37.2, 31.7, 30.7 | 47 |
| D6_agent_s4 | 32.0 | 35.1 | 2 bump, 1 cut, 1 plate, 2 rod | failed, 13.6, 24.6, 20.4 | 19 |
| D6_agentscore_s0 | 38.1 | 41.2 | 2 bump, 2 plate, 4 rod | 44.2, failed, failed, 15.1 | 47 |
| D6_agentscore_s1 | 32.5 | 38.0 | 1 bump, 1 cut, 1 plate, 2 rod | 19.4, 21.5, 21.1, 13.4 | 28 |
| D6_agentscore_s2 | 37.0 | 40.5 | 1 bump, 1 cut, 6 rod | 29.1, 33.5, 27.3, 31.5 | 47 |
| D6_fixed3_s0 | 34.9 | 38.5 | 3 rod | 24.5, 22.8, 29.3, 19.0 | 40 |
| D6_fixed3_s1 | 24.9 | 26.0 | 3 rod | 20.7, 9.3, 16.8, 21.2 | 47 |
| D6_fixed3_s2 | 39.0 | 37.5 | 3 rod | 30.7, 25.5, failed, 34.1 | 33 |
| D6_fixed3_s3 | 24.8 | 23.5 | 3 rod | 18.9, 24.7, 20.4, 18.6 | 20 |
| D6_fixed3_s4 | 31.1 | 38.4 | 3 rod | 23.1, 21.4, 22.0, 10.8 | 25 |
| D6_randgram_s0 | 28.5 | 30.6 | 2 bump, 6 rod | 22.8, failed, failed, failed | 21 |
| D6_randgram_s1 | 38.2 | 49.2 | 1 bump, 2 plate, 5 rod | 28.7, 35.7, 18.3, 31.0 | 30 |
| D6_randgram_s2 | 33.2 | 36.7 | 1 bump, 2 plate, 4 rod | 29.9, 21.4, 22.3, 29.8 | 22 |
| D6_randgram_s3 | 33.3 | 35.6 | 1 bump, 3 rod | 12.7, 20.4, 18.5, 24.8 | 46 |
| D6_randgram_s4 | 39.9 | 45.9 | 1 cut, 1 plate, 3 rod | 28.7, 36.9, 31.0, 41.2 | 43 |
| D6_predgreedy_s0 | 18.6 | 20.6 | 3 rod | 11.5, 15.5, 15.3, 19.2 | 45 |
| D6_predgreedy_s1 | 39.5 | 44.0 | 1 bump, 1 plate, 3 rod | 27.0, 31.5, failed, failed | 34 |
| D6_predgreedy_s2 | 38.7 | 37.4 | 4 bump, 3 rod | 23.8, 32.7, 25.2, 29.5 | 25 |
| D6_predgreedy_s3 | 17.8 | 18.7 | 1 bump, 1 plate, 3 rod | failed, 10.8, failed, 16.8 | 20 |
| D6_predgreedy_s4 | 33.7 | 37.8 | 3 rod | 31.7, 20.5, 29.2, 25.8 | 45 |

## Agent rounds

| round | best | before the harness fill | charged calls by agent / harness | uncharged failures | structures tried | free commands | decision | validator | cost | turns | hours |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D6_agent_s0 | 29.5 | 29.5 | 48 / 0 | 10 | 5 | check 11, show 1, maps 2, predict 13 | deliver | PASS | $7.17 | 48 | 3.5 |
| D6_agent_s1 | 36.5 | 36.5 | 48 / 0 | 20 | 5 | check 10, show 2, maps 3, predict 6 | deliver | PASS | $6.41 | 43 | 3.9 |
| D6_agent_s2 | 32.0 | 32.0 | 48 / 0 | 6 | 6 | check 11, show 3, maps 2, predict 6 | deliver | PASS | $6.39 | 43 | 3.6 |
| D6_agent_s3 | 36.8 | 36.8 | 48 / 0 | 4 | 4 | check 6, show 1, maps 2, predict 3 | deliver | PASS | $4.90 | 29 | 1.3 |
| D6_agent_s4 | 32.0 | 32.0 | 48 / 0 | 6 | 5 | check 13, show 14, maps 2, predict 4 | deliver | PASS | $6.08 | 50 | 1.4 |
| D6_agentscore_s0 | 38.1 | 38.1 | 48 / 0 | 8 | 6 | check 23, show 6 | deliver | PASS | $4.15 | 46 | 3.4 |
| D6_agentscore_s1 | 32.5 | 32.5 | 48 / 0 | 1 | 5 | check 15, show 3, maps 1, predict 1 | deliver | PASS | $2.89 | 33 | 2.2 |
| D6_agentscore_s2 | 37.0 | 37.0 | 48 / 0 | 6 | 3 | check 10, show 1 | deliver | PASS | $2.87 | 30 | 3.0 |

## Why calls failed

| arm | failure | charged | not charged |
|---|---|---|---|
| agent | mesh over the cap | 1 | 5 |
| agent | meshing failed | 0 | 5 |
| agent | other | 0 | 14 |
| agent | solver process crashed | 2 | 22 |
| agent, score only | mesh over the cap | 0 | 5 |
| agent, score only | other | 0 | 4 |
| agent, score only | solver process crashed | 0 | 6 |
| fixed three pins + hill climb | meshing failed | 0 | 2 |
| fixed three pins + hill climb | other | 0 | 1 |
| fixed three pins + hill climb | solver process crashed | 0 | 6 |
| random grammar + hill climb | mesh over the cap | 0 | 5 |
| random grammar + hill climb | meshing failed | 1 | 5 |
| random grammar + hill climb | other | 15 | 20 |
| random grammar + hill climb | solver process crashed | 0 | 3 |
| predictor greedy (no model) | meshing failed | 2 | 17 |
| predictor greedy (no model) | other | 5 | 22 |
| predictor greedy (no model) | solver process crashed | 6 | 11 |
| predictor greedy (no model) | timed out | 0 | 1 |

## What the random grammar drew and what scored

| primitives in the design | designs solved | mean score | best score |
|---|---|---|---|
| fixed three pins + hill climb: 3 | 80 | 7.8 | 26.6 |
| predictor greedy (no model): 3 | 60 | 7.9 | 24.6 |
| random grammar + hill climb: 1 | 6 | 0.3 | 1.0 |
| random grammar + hill climb: 2 | 17 | 3.7 | 13.6 |
| random grammar + hill climb: 3 | 12 | 6.9 | 15.5 |
| random grammar + hill climb: 4 | 10 | 10.8 | 19.4 |
| random grammar + hill climb: 5 | 9 | 10.2 | 18.9 |
| random grammar + hill climb: 6 | 9 | 10.1 | 18.8 |
| random grammar + hill climb: 7 | 10 | 13.6 | 20.9 |
| random grammar + hill climb: 8 | 7 | 14.5 | 22.3 |

![best so far](D6_open.png)
