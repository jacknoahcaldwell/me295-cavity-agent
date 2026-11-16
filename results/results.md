# Results (brief D0, objective = localization dof at 0.3 MHz line noise)

| arm | seeds | best dof: median (min-max) | best n_resolvable: median | failed evals (total) |
|---|---|---|---|---|
| bo (frustum) | 5 | 18.62 (13.15-20.10) | 19.0 | 0 |
| random (frustum) | 5 | 15.90 (12.15-16.56) | 16.0 | 0 |

## Agent rounds (equal extra budget vs the optimizer continuing)

| round | variant | decision | deficiency | validator | solver calls | agent best dof | control best dof | baseline dof | cost USD |
|---|---|---|---|---|---|---|---|---|---|
| r1 | v1/full | structural | too_few_modes_in_band | PASS | 12 | 20.439 | 20.640 | 18.616 | 0.5017358000000001 |
| v2a | v2/full | structural | degenerate_or_clustered_modes | PASS | 12 | 20.005 | 20.640 | 18.616 | 0.25955700000000004 |
| v2sa | v2/scalar | structural | too_few_modes_in_band | PASS | 12 | 21.642 | 20.640 | 18.616 | 0.256202 |
| r2 | v1/full | structural | too_few_modes_in_band | PASS | 1 | 22.931 | 20.375 | 20.099 | 0.5698704 |
| r2b | v1/full | structural | too_few_modes_in_band | PASS | 12 | 22.680 | 20.375 | 20.099 | 0.47593719999999995 |
| v2a | v2/full | structural | too_few_modes_in_band | PASS | 12 | 20.986 | 20.375 | 20.099 | 0.5025558 |
| r3 | v1/full | structural | other | PASS | 12 | 19.508 | 20.029 | 17.897 | 0.2825334 |

## Agent vs control, by agent variant (each round: same baseline, same extra calls)

| variant | rounds | agent best dof: median | control: median | agent - control: mean (min..max) | agent wins / ties / losses (tie = within 0.1) | structural decisions | validator PASS | cost USD: median |
|---|---|---|---|---|---|---|---|---|
| v1/full | 4 | 21.56 | 20.38 | +1.03 (-0.52..+2.56) | 2 / 0 / 2 | 4 | 4 | 0.49 |
| v2/full | 2 | 20.50 | 20.51 | -0.01 (-0.63..+0.61) | 1 / 0 / 1 | 2 | 2 | 0.38 |
| v2/scalar | 1 | 21.64 | 20.64 | +1.00 (+1.00..+1.00) | 1 / 0 / 0 | 1 | 1 | 0.26 |

## Paired follow-on comparison (same baseline, same extra solver calls)

| baseline | baseline dof | control (frustum BO) | agent | multi-family BO | random family switch |
|---|---|---|---|---|---|
| D0_bo_frustum_s0 | 18.62 | 20.64 | 20.44 (structural) | 17.51 (coax_post_bottom) | 14.83 (wall4) |
| D0_bo_frustum_s1 | 20.10 | 20.38 | 22.93 (structural) | 17.51 (coax_post_bottom) | 13.83 (coax_post_bottom) |
| D0_bo_frustum_s2 | 17.90 | 20.03 | 19.51 (structural) | 17.51 (coax_post_bottom) | 14.83 (wall4) |
