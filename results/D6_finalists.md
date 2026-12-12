# D6: finalists

## 1. Best design of every 48-call run, ranked by its print-tolerance copies

The objective is the jitter-mean score of the design as searched; the copies are re-solves with every dimension moved by about 0.15 mm. Ranked by the mean of the solved copies.

| rank | run | objective | nominal | primitives | copies solved (failed) | copies mean | lowest | copies | note |
|---|---|---|---|---|---|---|---|---|---|
| 1 | D6_randgram_s4 | 39.9 | 45.9 | 3 rod, 1 plate, 1 cut | 4 (0) | 34.4 | 28.7 | 28.7, 36.9, 31.0, 41.2 |  |
| 2 | D6_agent_s1 | 36.5 | 41.6 | 6 rod, 1 cut | 4 (0) | 33.7 | 32.8 | 33.6, 34.4, 32.8, 34.1 |  |
| 3 | D6_agent_s3 | 36.8 | 41.5 | 3 rod, 1 plate, 1 cut, 1 bump | 4 (0) | 30.8 | 23.5 | 23.5, 37.2, 31.7, 30.7 |  |
| 4 | D6_agentscore_s2 | 37.0 | 40.5 | 6 rod, 1 cut, 1 bump | 4 (0) | 30.4 | 27.3 | 29.1, 33.5, 27.3, 31.5 |  |
| 5 | D6_fixed3_s2 | 39.0 | 37.5 | 3 rod | 3 (1) | 30.1 | 25.5 | 30.7, 25.5, 34.1 |  |
| 6 | D6_agentscore_s0 | 38.1 | 41.2 | 4 rod, 2 plate, 2 bump | 2 (2) | 29.7 | 15.1 | 44.2, 15.1 |  |
| 7 | D6_predgreedy_s1 | 39.5 | 44.0 | 3 rod, 1 plate, 1 bump | 2 (2) | 29.2 | 27.0 | 27.0, 31.5 |  |
| 8 | D6_agent_s2 | 32.0 | 37.7 | 3 rod, 1 plate, 1 cut, 1 bump | 4 (0) | 29.0 | 25.9 | 30.7, 25.9, 27.8, 31.7 |  |
| 9 | D6_randgram_s1 | 38.2 | 49.2 | 5 rod, 2 plate, 1 bump | 4 (0) | 28.4 | 18.3 | 28.7, 35.7, 18.3, 31.0 |  |
| 10 | D6_predgreedy_s2 | 38.7 | 37.4 | 3 rod, 4 bump | 4 (0) | 27.8 | 23.8 | 23.8, 32.7, 25.2, 29.5 |  |
| 11 | D6_predgreedy_s4 | 33.7 | 37.8 | 3 rod | 4 (0) | 26.8 | 20.5 | 31.7, 20.5, 29.2, 25.8 |  |
| 12 | D6_randgram_s2 | 33.2 | 36.7 | 4 rod, 2 plate, 1 bump | 4 (0) | 25.9 | 21.4 | 29.9, 21.4, 22.3, 29.8 |  |
| 13 | D6_fixed3_s0 | 34.9 | 38.5 | 3 rod | 4 (0) | 23.9 | 19.0 | 24.5, 22.8, 29.3, 19.0 |  |
| 14 | D6_randgram_s0 | 28.5 | 30.6 | 6 rod, 2 bump | 1 (3) | 22.8 | 22.8 | 22.8 |  |
| 15 | D6_fixed3_s3 | 24.8 | 23.5 | 3 rod | 4 (0) | 20.7 | 18.6 | 18.9, 24.7, 20.4, 18.6 |  |
| 16 | D6_agent_s0 | 29.5 | 35.5 | 2 rod, 1 plate, 1 cut, 2 bump | 4 (0) | 20.4 | 11.1 | 30.9, 22.1, 17.4, 11.1 |  |
| 17 | D6_agent_s4 | 32.0 | 35.1 | 2 rod, 1 plate, 1 cut, 2 bump | 3 (1) | 19.5 | 13.6 | 13.6, 24.6, 20.4 | dropped primitive: solved without it |
| 18 | D6_fixed3_s4 | 31.1 | 38.4 | 3 rod | 4 (0) | 19.3 | 10.8 | 23.1, 21.4, 22.0, 10.8 |  |
| 19 | D6_randgram_s3 | 33.3 | 35.6 | 3 rod, 1 bump | 4 (0) | 19.1 | 12.7 | 12.7, 20.4, 18.5, 24.8 |  |
| 20 | D6_agentscore_s1 | 32.5 | 38.0 | 2 rod, 1 plate, 1 cut, 1 bump | 4 (0) | 18.9 | 13.4 | 19.4, 21.5, 21.1, 13.4 |  |
| 21 | D6_fixed3_s1 | 24.9 | 26.0 | 3 rod | 4 (0) | 17.0 | 9.3 | 20.7, 9.3, 16.8, 21.2 |  |
| 22 | D6_predgreedy_s0 | 18.6 | 20.6 | 3 rod | 4 (0) | 15.4 | 11.5 | 11.5, 15.5, 15.3, 19.2 |  |
| 23 | D6_predgreedy_s3 | 17.8 | 18.7 | 3 rod, 1 plate, 1 bump | 2 (2) | 13.8 | 10.8 | 10.8, 16.8 |  |

## 2. Finishing climbs

One long hill climb from a design above; same evaluator and objective. Outside the 48-call comparison.

| run | from | start | after the climb | nominal | calls | steps kept | charged failures | copies solved (failed) | copies mean | sd | lowest | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D6_finish_randgram_s4_c250 | D6_randgram_s4 | 39.9 | 46.2 | 49.9 | 250 | 5 | 0 | 10 (0) | 42.0 | 5.5 | 30.9 |  |
| D6_finish_randgram_s4_c120 | D6_randgram_s4 | 39.9 | 45.1 | 51.3 | 120 | 2 | 0 | 9 (1) | 37.5 | 4.8 | 28.7 |  |
| D6_finish_agent_s1_c120 | D6_agent_s1 | 36.5 | 46.8 | 49.3 | 120 | 3 | 0 | 10 (0) | 37.3 | 6.8 | 28.5 |  |
| D6_finish_agent_s1_c250 | D6_agent_s1 | 36.5 | 47.1 | 50.1 | 250 | 4 | 0 | 10 (0) | 36.2 | 9.8 | 12.6 |  |
| D6_finish_fixed3_s2_c120 | D6_fixed3_s2 | 39.0 | 39.9 | 41.5 | 120 | 1 | 19 | 8 (2) | 34.8 | 5.3 | 26.9 |  |
| D6_finish_agent_s3_c250 | D6_agent_s3 | 36.8 | 44.8 | 46.4 | 250 | 4 | 0 | 10 (0) | 34.6 | 6.5 | 23.4 |  |
| D6_finish_agent_s2_c120 | D6_agent_s2 | 32.0 | 37.9 | 41.0 | 120 | 4 | 0 | 8 (2) | 34.3 | 2.8 | 30.4 |  |
| D6_finish_fixed3_s2_c250 | D6_fixed3_s2 | 39.0 | 41.4 | 44.5 | 250 | 2 | 51 | 10 (0) | 27.7 | 6.6 | 15.2 |  |
| D6_finish_predgreedy_s2_c250 | D6_predgreedy_s2 | 38.7 | 44.2 | 44.1 | 250 | 3 | 66 | 7 (3) | 24.8 | 9.7 | 12.7 |  |
