# D4: local search vs agent vs global optimizer (12 extra solver calls each)

Each number is the best of that arm's own 12 new designs. `start` = the baseline's best (all arms start there).
Local = trust-region BO around the incumbent (baselines/run_local.py); global = BO over the whole family (the agent round's control).

| start run | start | local | agent (per round) | global optimizer (per round) |
|---|---|---|---|---|
| D4_bo_loft3_s0 | 18.75 | - | 21.40 | 17.43 |
| D4_bo_loft3_s1 | 14.15 | - | 21.42 | 13.89 |
| D4_bo_loft3_s2 | 13.20 | - | 14.38 | 11.29 |
| D4_bo_loft3_s3 | 19.05 | - | 18.62 | 19.69 |
| D4_bo_loft3_s4 | 23.44 | - | 29.04 | 13.46 |
| D4_bo_posts3_s0 | 44.26 | - | 45.63 / 36.02 / 41.51 | 33.49 / 34.86 / 27.01 |
| D4_bo_posts3_s1 | 39.42 | - | 42.65 / 39.02 / 35.79 | 28.95 / 23.80 / 40.14 |
| D4_bo_posts3_s2 | 42.34 | - | 30.86 / 39.25 / 35.95 | 37.54 / 42.60 / 32.02 |
| D4_bo_posts3_s3 | 36.53 | - | 40.90 / 32.30 / 29.67 | 32.58 / 29.80 / 33.63 |
| D4_bo_posts3_s4 | 36.10 | - | 40.59 / 33.00 / 42.79 | 36.43 / 34.09 / 38.46 |
