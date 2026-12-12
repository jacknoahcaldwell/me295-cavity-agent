# Free brief: agent rounds against the no-agent arm

Same design space, evaluator, objective, charging rule and hill climb; 120 charged solver calls a run, starting from nothing. **agent**: the model proposes structures and decides what to climb. **random + climb**: 40 random printable designs (each with its own random structure), then a climb of every number of the best one (freeform/randarm.py). The objective is the percent of the fluid where a small heptane blob can be located, under frequency jitter; copies are re-solves of the run's best design with every dimension moved by about 0.15 mm. One solve carries about +-5. Localization performance is model-only.

## Per run

| arm | seed | best | nominal | best so far at call 10 / 24 / 48 / 72 / 120 | copies solved (failed) | copies mean | lowest | structures tried | failed solves (charged / not) | best design |
|---|---|---|---|---|---|---|---|---|---|---|
| agent | 0 | 42.2 | 44.1 | 19.1 / 25.0 / 36.0 / 38.1 / 42.2 | 6 (0) | 38.8 | 34.3 | 9 | 1 / 0 | tube (bent x4, radius x4, lobes m3) + 1 rod |
| agent | 1 | 47.3 | 51.3 | 44.3 / 44.4 / 46.9 / 46.9 / 47.3 | 6 (0) | 39.4 | 32.4 | 14 | 0 / 10 | tube (radius x2) + 8 rod |
| agent | 2 | 38.7 | 42.5 | 36.9 / 38.7 / 38.7 / 38.7 / - | 6 (0) | 28.1 | 25.4 | 11 | 0 / 4 | tube (bent x4, radius x4, lobes m2, lobes m3) + rod x11 |
| agent | 3 | 43.2 | 48.8 | 38.1 / 40.3 / 43.2 / 43.2 / 43.2 | 6 (0) | 38.5 | 34.1 | 11 | 0 / 5 | tube (bent x4, radius x4, lobes m2) + 2 rod |
| agent | 4 | 30.7 | 37.6 | 14.9 / 23.6 / 28.3 / 30.7 / 30.7 | 6 (0) | 22.0 | 15.3 | 17 | 0 / 2 | tube (bent x5, radius x5) + 6 rod |
| agent | 5 | 43.9 | 47.6 | 41.6 / 43.9 / 43.9 / 43.9 / - | 5 (1) | 32.9 | 30.1 | 12 | 0 / 5 | tube (radius x3) + 4 rod |
| agent | 6 | 36.9 | 40.2 | 17.8 / 27.6 / 29.2 / 31.4 / 36.9 | 6 (0) | 36.2 | 32.6 | 8 | 0 / 1 | tube (bent x4, radius x4, lobes m1, lobes m3) + 3 rod |
| random + climb | 0 | 37.1 | 44.2 | 32.4 / 36.4 / 36.4 / 36.4 / 37.1 | 5 (1) | 29.2 | 23.9 | 42 | 6 / 30 | tube (radius x3, dimple, dimple) + 2 bump, 2 plate, plate x5 |
| random + climb | 1 | 43.3 | 48.0 | 24.8 / 37.8 / 37.8 / 37.8 / 43.3 | 6 (0) | 36.2 | 32.5 | 44 | 0 / 10 | tube (bent x3, radius x3, dimple, lobes m4) + 4 rod, 1 plate, 1 bump, rod x3 |
| random + climb | 2 | 42.3 | 48.8 | 36.5 / 36.5 / 36.5 / 38.5 / 42.3 | 6 (0) | 36.9 | 29.7 | 42 | 0 / 9 | grid 6x16 + 3 rod, 2 bump, rod x2 |
| random + climb | 3 | 44.1 | 45.0 | 26.7 / 26.7 / 38.8 / 41.8 / 44.1 | 6 (0) | 41.7 | 38.2 | 45 | 0 / 16 | tube (bent x4) + 2 rod, rod x5, plate x2 |
| random + climb | 4 | 42.3 | 44.2 | 29.3 / 29.3 / 34.3 / 34.7 / 42.3 | 6 (0) | 35.5 | 26.4 | 40 | 0 / 1 | tube (bent x2, lobes m3, lobes m3) + 1 plate |
| random + climb | 5 | 39.7 | 44.4 | 30.7 / 33.1 / 39.7 / 39.7 / 39.7 | 4 (2) | 30.8 | 23.6 | 43 | 5 / 30 | tube (bent x2, radius x2, lobes m4, ribs n2) + 2 rod, 2 bump, 1 plate, rod x2 |
| random + climb | 6 | 46.6 | 50.2 | 22.3 / 34.5 / 42.5 / 43.9 / 46.6 | 6 (0) | 38.7 | 29.7 | 41 | 0 / 25 | grid 11x12 + rod x5, 3 rod, 1 bump, bump x6, 1 plate |

## Per arm (finished runs)

| arm | runs | best: mean | median | range | best so far at call 48: mean | copies mean: mean over runs | runs with copies |
|---|---|---|---|---|---|---|---|
| agent | 7 | 40.4 | 42.2 | 30.7-47.3 | 38.0 | 33.7 | 7 |
| random + climb | 7 | 42.2 | 42.3 | 37.1-46.6 | 38.0 | 35.6 | 7 |

## Paired by seed (agent minus random + climb)

- best design as searched: s0 +5.1, s1 +4.0, s2 -3.6, s3 -0.9, s4 -11.6, s5 +4.2, s6 -9.6; mean -1.8, agent ahead in 3 of 7
- copies of the best design: s0 +9.7, s1 +3.2, s2 -8.8, s3 -3.2, s4 -13.6, s5 +2.1, s6 -2.6; mean -1.9, agent ahead in 3 of 7

The seed only pairs runs for bookkeeping: the two arms share nothing but the number.

## After a finishing climb (250 calls from a run's design; same climb for both arms)

| from | arm | what moved | start | after the climb | steps kept | copies solved (failed) | copies mean | lowest | design |
|---|---|---|---|---|---|---|---|---|---|
| F1_finish_s0_8bf6309d_all_c250 | agent | body | 45.2 | 47.3 | 2 | 10 (0) | 38.2 | 22.3 | tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod |
| F1_finish_s0_afb9f1c8_all_c250 | agent | body | 47.4 | 48.9 | 2 | 10 (0) | 40.5 | 25.6 | tube (bent x4, radius x4, lobes m3) + 1 rod |
| F1_finish_s0_afb9f1c8_body_c250 | agent | body | 50.1 | 50.8 | 1 | 10 (0) | 42.0 | 22.2 | tube (bent x4, radius x4, lobes m3) + 1 rod |
| F1_finish_s0_afb9f1c8_body_c250 | agent | metal | 50.1 | 52.2 | 1 | 10 (0) | 43.7 | 34.9 | tube (bent x4, radius x4, lobes m3) + 1 rod |
| F1_finish_s1_d7f67221_metal_c250 | agent | body | 50.9 | 52.1 | 3 | 10 (0) | 41.9 | 33.0 | tube (radius x2) + 8 rod |
| F1_finish_s3_885224e4_metal_c250 | agent | body | 46.8 | 48.5 | 2 | 10 (0) | 41.1 | 35.3 | tube (bent x4, radius x4, lobes m2) + 2 rod |
| F1_free_s0 | agent | all | 37.9 | 45.2 | 5 | 10 (0) | 39.3 | 33.3 | tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod |
| F1_free_s0 | agent | body | 37.9 | 46.1 | 11 | 10 (0) | 37.2 | 27.8 | tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod |
| F1_free_s0 | agent | metal | 37.9 | 39.4 | 2 | 10 (0) | 33.2 | 29.7 | tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod |
| F1_free_s0 | agent | all | 42.2 | 47.4 | 1 | 10 (0) | 41.5 | 32.8 | tube (bent x4, radius x4, lobes m3) + 1 rod |
| F1_free_s0 | agent | body | 42.2 | 50.1 | 8 | 10 (0) | 40.6 | 31.8 | tube (bent x4, radius x4, lobes m3) + 1 rod |
| F1_free_s0 | agent | metal | 42.2 | 45.3 | 3 | 10 (0) | 36.1 | 22.4 | tube (bent x4, radius x4, lobes m3) + 1 rod |
| F1_free_s1 | agent | all | 47.3 | 53.6 | 9 | 10 (0) | 46.3 | 41.7 | tube (radius x2) + 8 rod |
| F1_free_s1 | agent | body | 47.3 | 48.9 | 2 | 9 (1) | 41.3 | 32.8 | tube (radius x2) + 8 rod |
| F1_free_s1 | agent | metal | 47.3 | 50.9 | 5 | 9 (1) | 40.7 | 35.3 | tube (radius x2) + 8 rod |
| F1_free_s2 | agent | metal | 38.7 | 39.6 | 1 | 10 (0) | 31.2 | 25.2 | tube (bent x4, radius x4, lobes m2, lobes m3) + rod x11 |
| F1_free_s3 | agent | all | 43.2 | 48.1 | 3 | 10 (0) | 40.7 | 32.8 | tube (bent x4, radius x4, lobes m2) + 2 rod |
| F1_free_s3 | agent | body | 43.2 | 46.5 | 3 | 10 (0) | 38.9 | 32.3 | tube (bent x4, radius x4, lobes m2) + 2 rod |
| F1_free_s3 | agent | metal | 43.2 | 46.8 | 3 | 10 (0) | 39.8 | 28.3 | tube (bent x4, radius x4, lobes m2) + 2 rod |
| F1_free_s4 | agent | metal | 30.7 | 39.9 | 4 | 10 (0) | 20.4 | 12.4 | tube (bent x5, radius x5) + 6 rod |
| F1_free_s5 | agent | metal | 43.9 | 43.9 | 0 | 9 (1) | 30.6 | 21.0 | tube (radius x3) + 4 rod |
| F1_free_s6 | agent | metal | 36.9 | 42.7 | 4 | 10 (0) | 36.1 | 30.5 | tube (bent x4, radius x4, lobes m1, lobes m3) + 3 rod |
| F1_rand_s0 | random + climb | metal | 37.1 | 39.8 | 2 | 7 (3) | 31.3 | 23.9 | tube (radius x3, dimple, dimple) + 2 bump, 2 plate, plate x5 |
| F1_rand_s1 | random + climb | metal | 43.3 | 43.5 | 1 | 10 (0) | 38.0 | 32.1 | tube (bent x3, radius x3, dimple, lobes m4) + 4 rod, 1 plate, 1 bump, rod x3 |
| F1_rand_s2 | random + climb | metal | 42.3 | 49.6 | 2 | 9 (1) | 38.0 | 31.5 | grid 6x16 + 3 rod, 2 bump, rod x2 |
| F1_rand_s3 | random + climb | metal | 44.1 | 44.1 | 0 | 8 (2) | 39.4 | 34.6 | tube (bent x4) + 2 rod, rod x5, plate x2 |
| F1_rand_s4 | random + climb | metal | 42.3 | 44.6 | 7 | 10 (0) | 38.8 | 34.4 | tube (bent x2, lobes m3, lobes m3) + 1 plate |
| F1_rand_s5 | random + climb | metal | 39.7 | 46.3 | 3 | 6 (4) | 33.7 | 26.3 | tube (bent x2, radius x2, lobes m4, ribs n2) + 2 rod, 2 bump, 1 plate, rod x2 |
| F1_rand_s6 | random + climb | metal | 46.6 | 48.8 | 2 | 10 (0) | 36.5 | 26.6 | grid 11x12 + rod x5, 3 rod, 1 bump, bump x6, 1 plate |
