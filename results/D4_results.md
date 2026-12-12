# Results (brief D4, objective = localization dof at 0.3 MHz line noise)

| arm | seeds | best dof: median (min-max) | best n_resolvable: median | failed evals (total) |
|---|---|---|---|---|
| bo (harmonic) | 13 | 27.16 (13.20-44.26) | 14.0 | 34 |
| random (loft) | 3 | 18.75 (17.42-23.00) | 12.0 | 16 |

## Agent rounds (equal extra budget vs the optimizer continuing)

| round | variant | decision | deficiency | validator | solver calls | agent best dof | control best dof | baseline dof | cost USD |
|---|---|---|---|---|---|---|---|---|---|
| v2a | v2/full | parameter | other | PASS | 12 | 21.400 | 17.430 | 18.750 | 3.6859478000000006 |
| v2a | v2/full | parameter | probe_blind_windows | PASS | 12 | 21.420 | 13.890 | 14.150 | 2.5548106 |
| v2a | v2/full | parameter | symmetry_twins | PASS | 12 | 14.380 | 11.290 | 13.200 | 2.8867406000000004 |
| v2a | v2/full | parameter | symmetry_twins | PASS | 12 | 18.620 | 19.690 | 19.050 | 2.9672907999999993 |
| v2a | v2/full | parameter | other | PASS | 12 | 29.040 | 13.460 | 23.440 | 3.0879158 |
| v2a | v2/full | parameter | symmetry_twins | PASS | 12 | 45.630 | 33.490 | 44.260 | 2.3889180000000003 |
| v2a_r2 | v2/full | parameter | other | PASS | 12 | 36.020 | 34.860 | 44.260 | 3.0417330000000002 |
| v2a_r3 | v2/full | parameter | symmetry_twins | PASS | 12 | 41.510 | 27.010 | 44.260 | 2.4059612 |
| v2a | v2/full | parameter | symmetry_twins | PASS | 12 | 42.650 | 28.950 | 39.420 | 2.5766046 |
| v2a_r2 | v2/full | escalate | probe_blind_windows | PASS | 8 | 39.020 | 23.800 | 39.420 | 4.645736 |
| v2a_r3 | v2/full | parameter | probe_blind_windows | PASS | 12 | 35.790 | 40.140 | 39.420 | 2.6182162 |
| v2a | v2/full | parameter | other | PASS | 12 | 30.860 | 37.540 | 42.340 | 3.2628112000000002 |
| v2a_r2 | v2/full | parameter | symmetry_twins | PASS | 12 | 39.250 | 42.600 | 42.340 | 2.6111266000000004 |
| v2a_r3 | v2/full | parameter | symmetry_twins | PASS | 12 | 35.950 | 32.020 | 42.340 | 3.2672154 |
| v2a | v2/full | parameter | symmetry_twins | PASS | 12 | 40.900 | 32.580 | 36.530 | 2.6146632 |
| v2a_r2 | v2/full | parameter | symmetry_twins | PASS | 12 | 32.300 | 29.800 | 36.530 | 2.7616168 |
| v2a_r3 | v2/full | parameter | symmetry_twins | PASS | 12 | 29.670 | 33.630 | 36.530 | 2.56134 |
| v2a | v2/full | parameter | other | PASS | 12 | 40.590 | 36.430 | 36.100 | 3.5560078 |
| v2a_r2 | v2/full | parameter | untrackable_windows | PASS | 12 | 33.000 | 34.090 | 36.100 | 2.8443777999999997 |
| v2a_r3 | v2/full | parameter | symmetry_twins | PASS | 12 | 42.790 | 38.460 | 36.100 | 2.3955100000000003 |

## Agent vs control, by agent variant (each round: same baseline, same extra calls)

| variant | rounds | agent best dof: median | control: median | agent - control: mean (min..max) | agent wins / ties / losses (tie = within 0.1) | structural decisions | validator PASS | cost USD: median |
|---|---|---|---|---|---|---|---|---|
| v2/full | 20 | 35.87 | 32.30 | +4.48 (-6.68..+15.58) | 14 / 0 / 6 | 0 | 20 | 2.80 |

## Paired follow-on comparison (same baseline, same extra solver calls)

| baseline | baseline dof | control (frustum BO) | agent | multi-family BO | random family switch |
|---|---|---|---|---|---|
| D4_bo_loft3_s0 | 18.75 | 17.43 | 21.40 (parameter) | - | - |
| D4_bo_loft3_s1 | 14.15 | 13.89 | 21.42 (parameter) | - | - |
| D4_bo_loft3_s2 | 13.20 | 11.29 | 14.38 (parameter) | - | - |
| D4_bo_loft3_s3 | 19.05 | 19.69 | 18.62 (parameter) | - | - |
| D4_bo_loft3_s4 | 23.44 | 13.46 | 29.04 (parameter) | - | - |
| D4_bo_posts3_s0 | 44.26 | 33.49 | 45.63 (parameter) | - | - |
| D4_bo_posts3_s1 | 39.42 | 28.95 | 42.65 (parameter) | - | - |
| D4_bo_posts3_s2 | 42.34 | 37.54 | 30.86 (parameter) | - | - |
| D4_bo_posts3_s3 | 36.53 | 32.58 | 40.90 (parameter) | - | - |
| D4_bo_posts3_s4 | 36.10 | 36.43 | 40.59 (parameter) | - | - |
