# freeform stage 2: the free-body pipeline on D6 designs

Each design is the best of a D6 run, rewritten as a round two-station tube with the same metal. `D6` columns are the cached D6 result. Objective = jitter-mean score on the SAME 16 draws as the D6 result; nominal = score without jitter. Frequencies are compared mode by mode.

## D6 mesh (5 mm, netgen's default curvature, no smallest element: D6's settings)

| design | metal | unknowns D6 / free | frequency difference median / worst | tracked lines D6 / free | same probe pair | nominal D6 / free | objective D6 / free | time |
|---|---|---|---|---|---|---|---|---|
| D6_fixed3_s2 | 3 rod | 114897 / 111822 | 0.0011 % / 0.0044 % | 25 / 25 | yes | 37.53 / 37.12 | 38.96 / 38.58 | 0 s |
| D6_fixed3_s0 | 3 rod | 166716 / 164085 | 0.0019 % / 0.0071 % | 25 / 25 | yes | 38.50 / 38.28 | 34.94 / 34.78 | 0 s |
| D6_predgreedy_s1 | 3 rod, 1 plate, 1 bump | 227733 / 165768 | 0.0259 % / 0.1442 % | 27 / 26 | yes | 43.95 / 40.42 | 39.50 / 35.17 | 0 s |
| D6_predgreedy_s2 | 3 rod, 4 bump | 154005 / 136257 | 0.0040 % / 0.0388 % | 25 / 25 | yes | 37.38 / 37.02 | 38.70 / 38.65 | 0 s |
| D6_randgram_s1 | 5 rod, 2 plate, 1 bump | 300609 / 290055 | 0.0009 % / 0.0039 % | 28 / 28 | yes | 49.25 / 49.16 | 38.22 / 38.06 | 0 s |
| D6_randgram_s2 | 4 rod, 2 plate, 1 bump | 275526 / 280842 | 0.0035 % / 0.0333 % | 25 / 26 | yes | 36.74 / 37.28 | 33.23 / 33.91 | 0 s |
| D6_randgram_s4 | 3 rod, 1 plate, 1 cut | 158304 / 157692 | 0.0370 % / 0.1134 % | 25 / 25 | yes | 45.94 / 45.95 | 39.85 / 40.21 | 0 s |
| D6_agent_s2 | 3 rod, 1 plate, 1 cut, 1 bump | 198276 / 199419 | 0.0365 % / 0.2129 % | 25 / 24 | no | 37.71 / 31.80 | 32.02 / 26.45 | 0 s |
| D6_agent_s1 | 6 rod, 1 cut | 282993 / 282234 | 0.0006 % / 0.0026 % | 27 / 27 | yes | 41.58 / 41.30 | 36.47 / 36.13 | 0 s |
| D6_agent_s3 | 3 rod, 1 plate, 1 cut, 1 bump | 228936 / 228945 | 0.0008 % / 0.0043 % | 25 / 25 | yes | 41.50 / 41.23 | 36.84 / 36.59 | 0 s |

Free minus D6 over 10 designs: nominal -1.05 mean (1.16 mean absolute), objective -1.02 mean (1.23 mean absolute).

## free mesh (the free brief's settings: as D6 plus a smallest element of 1.5 mm)

| design | metal | unknowns D6 / free | frequency difference median / worst | tracked lines D6 / free | same probe pair | nominal D6 / free | objective D6 / free | time |
|---|---|---|---|---|---|---|---|---|
| D6_fixed3_s2 | 3 rod | 114897 / 111924 | 0.0018 % / 0.0058 % | 25 / 25 | yes | 37.53 / 37.17 | 38.96 / 38.60 | 29 s |
| D6_fixed3_s0 | 3 rod | 166716 / 163017 | 0.0020 % / 0.0073 % | 25 / 25 | yes | 38.50 / 38.41 | 34.94 / 34.80 | 54 s |
| D6_predgreedy_s1 | 3 rod, 1 plate, 1 bump | 227733 / 163293 | 0.0245 % / 0.1362 % | 27 / 26 | yes | 43.95 / 40.37 | 39.50 / 35.45 | 60 s |
| D6_predgreedy_s2 | 3 rod, 4 bump | 154005 / 141429 | 0.0054 % / 0.0401 % | 25 / 25 | yes | 37.38 / 37.02 | 38.70 / 38.61 | 35 s |
| D6_randgram_s2 | 4 rod, 2 plate, 1 bump | 275526 / 176832 | 0.0055 % / 0.0581 % | 25 / 26 | yes | 36.74 / 37.37 | 33.23 / 33.89 | 59 s |
| D6_randgram_s4 | 3 rod, 1 plate, 1 cut | 158304 / 205029 | 0.0366 % / 0.1141 % | 25 / 25 | yes | 45.94 / 46.00 | 39.85 / 40.26 | 77 s |
| D6_randgram_s1 | 5 rod, 2 plate, 1 bump | 300609 / 283611 | 0.0018 % / 0.0156 % | 28 / 28 | yes | 49.25 / 49.20 | 38.22 / 38.04 | 111 s |
| D6_agent_s3 | 3 rod, 1 plate, 1 cut, 1 bump | 228936 / 174594 | 0.0016 % / 0.0045 % | 25 / 25 | yes | 41.50 / 41.27 | 36.84 / 36.51 | 52 s |
| D6_agent_s1 | 6 rod, 1 cut | 282993 / 271338 | 0.0008 % / 0.0028 % | 27 / 27 | yes | 41.58 / 41.34 | 36.47 / 36.11 | 96 s |
| D6_agent_s2 | 3 rod, 1 plate, 1 cut, 1 bump | 198276 / 193533 | 0.0338 % / 0.2250 % | 25 / 24 | no | 37.71 / 31.70 | 32.02 / 26.43 | 76 s |

Free minus D6 over 10 designs: nominal -1.02 mean (1.16 mean absolute), objective -1.00 mean (1.21 mean absolute).

## What the free brief's own print rules say about these D6 designs

| design | air trapped | not draining | wall overhang | verdict |
|---|---|---|---|---|
| D6_fixed3_s2 | 0.00 mL | 0.00 mL | 2 mm2 | passes |
| D6_fixed3_s0 | 0.00 mL | 0.00 mL | 3 mm2 | passes |
| D6_predgreedy_s1 | 0.00 mL | 0.00 mL | 2 mm2 | passes |
| D6_predgreedy_s2 | 0.00 mL | 0.00 mL | 2 mm2 | passes |
| D6_randgram_s1 | 0.00 mL | 0.00 mL | 2 mm2 | passes |
| D6_randgram_s2 | 0.00 mL | 0.00 mL | 0 mm2 | passes |
| D6_randgram_s4 | 4.83 mL | 0.00 mL | 3 mm2 | 4.83 mL of fluid cannot vent to the top port (a bubble there can only  |
| D6_agent_s2 | 0.00 mL | 3.19 mL | 2 mm2 | 3.19 mL of fluid cannot run down to the bottom port |
| D6_agent_s1 | 0.00 mL | 4.67 mL | 0 mm2 | 4.67 mL of fluid cannot run down to the bottom port |
| D6_agent_s3 | 0.00 mL | 2.85 mL | 1 mm2 | 2.85 mL of fluid cannot run down to the bottom port |

## Mesh convergence of the score

The same design solved on finer and coarser meshes (same sample points, same jitter draws). `visible lines` = windows minus dark ones.

**D6_fixed3_s2** (D6 cached: objective 38.96, nominal 37.53, 25 tracked)

| mesh | unknowns | frequency difference to the finest, median / worst | tracked | dark | crowded | probe pair as D6 | nominal | objective | time |
|---|---|---|---|---|---|---|---|---|---|
| 5 mm, curvature 2 (D6) | 111822 | 0.0193 % / 0.0408 % | 25 | 3 | 2 | yes | 37.12 | 38.58 | 0 s |
| 5 mm, curvature 2, smallest element 1.5 mm (free brief) | 111924 | 0.0204 % / 0.0433 % | 25 | 3 | 2 | yes | 37.17 | 38.60 | 26 s |
| 5 mm, curvature 1 | 51060 | 0.0440 % / 0.0987 % | 24 | 6 | 0 | no | 37.44 | 30.84 | 0 s |
| 5 mm, curvature 0.5 | 43938 | 0.0574 % / 0.1460 % | 24 | 4 | 2 | yes | 34.61 | 35.54 | 0 s |
| 4 mm, curvature 2 | 155235 | 0.0072 % / 0.0125 % | 25 | 3 | 2 | yes | 37.08 | 38.99 | 0 s |
| 3.2 mm, curvature 2 | 227172 | 0.0023 % / 0.0034 % | 25 | 3 | 2 | yes | 37.08 | 38.89 | 0 s |
| 2.6 mm, curvature 2 | 317136 | 0.0000 % / 0.0000 % | 25 | 3 | 2 | yes | 37.12 | 38.94 | 0 s |

**D6_randgram_s1** (D6 cached: objective 38.22, nominal 49.25, 28 tracked)

| mesh | unknowns | frequency difference to the finest, median / worst | tracked | dark | crowded | probe pair as D6 | nominal | objective | time |
|---|---|---|---|---|---|---|---|---|---|
| 5 mm, curvature 2 (D6) | 290055 | 0.0102 % / 0.0372 % | 28 | 5 | 0 | yes | 49.16 | 38.06 | 0 s |
| 5 mm, curvature 2, smallest element 1.5 mm (free brief) | 283611 | 0.0109 % / 0.0382 % | 28 | 5 | 0 | yes | 49.20 | 38.04 | 127 s |
| 5 mm, curvature 1 | 94950 | - | 27 | 5 | 0 | no | 36.04 | 30.48 | 0 s |
| 5 mm, curvature 0.5 | FAILED: process ended with exit code 3221226356 | | | | | | | | |
| 4 mm, curvature 2 | 316896 | 0.0068 % / 0.0198 % | 28 | 5 | 0 | yes | 49.02 | 37.14 | 0 s |
| 3.2 mm, curvature 2 | 362313 | 0.0030 % / 0.0113 % | 28 | 5 | 0 | yes | 49.02 | 37.58 | 0 s |
| 2.6 mm, curvature 2 | 507594 | 0.0000 % / 0.0000 % | 28 | 5 | 0 | yes | 49.02 | 37.55 | 0 s |

**D6_agent_s1** (D6 cached: objective 36.47, nominal 41.58, 27 tracked)

| mesh | unknowns | frequency difference to the finest, median / worst | tracked | dark | crowded | probe pair as D6 | nominal | objective | time |
|---|---|---|---|---|---|---|---|---|---|
| 5 mm, curvature 2 (D6) | 282234 | 0.0093 % / 0.0179 % | 27 | 4 | 1 | yes | 41.30 | 36.13 | 0 s |
| 5 mm, curvature 2, smallest element 1.5 mm (free brief) | 271338 | 0.0105 % / 0.0205 % | 27 | 4 | 1 | yes | 41.34 | 36.11 | 100 s |
| 5 mm, curvature 1 | 88548 | 0.0478 % / 0.0881 % | 27 | 4 | 1 | yes | 41.30 | 36.64 | 0 s |
| 5 mm, curvature 0.5 | FAILED: process ended with exit code 3221226356 | | | | | | | | |
| 4 mm, curvature 2 | 313059 | 0.0039 % / 0.0079 % | 27 | 4 | 1 | yes | 41.34 | 36.11 | 0 s |
| 3.2 mm, curvature 2 | 354003 | 0.0021 % / 0.0039 % | 27 | 4 | 1 | yes | 41.34 | 36.12 | 0 s |
| 2.6 mm, curvature 2 | 441264 | 0.0000 % / 0.0000 % | 27 | 4 | 1 | yes | 41.34 | 36.12 | 0 s |

**D6_predgreedy_s1** (D6 cached: objective 39.50, nominal 43.95, 27 tracked)

| mesh | unknowns | frequency difference to the finest, median / worst | tracked | dark | crowded | probe pair as D6 | nominal | objective | time |
|---|---|---|---|---|---|---|---|---|---|
| 5 mm, curvature 2 (D6) | 165768 | 0.0143 % / 0.0382 % | 26 | 5 | 0 | yes | 40.42 | 35.17 | 0 s |
| 5 mm, curvature 2, smallest element 1.5 mm (free brief) | 163293 | 0.0117 % / 0.0397 % | 26 | 5 | 0 | yes | 40.37 | 35.45 | 76 s |
| 5 mm, curvature 1 | 57444 | 0.0671 % / 0.1374 % | 26 | 5 | 0 | yes | 39.69 | 34.89 | 0 s |
| 5 mm, curvature 0.5 | 46449 | - | 25 | 5 | 0 | yes | 35.12 | 35.99 | 0 s |
| 4 mm, curvature 2 | 198246 | 0.0061 % / 0.0134 % | 26 | 5 | 0 | yes | 40.37 | 36.06 | 0 s |
| 3.2 mm, curvature 2 | 268572 | 0.0023 % / 0.0067 % | 26 | 5 | 0 | yes | 40.42 | 36.11 | 0 s |
| 2.6 mm, curvature 2 | 374343 | 0.0000 % / 0.0000 % | 26 | 5 | 0 | yes | 40.28 | 36.08 | 0 s |

