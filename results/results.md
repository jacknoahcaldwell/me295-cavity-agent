# Results (brief D0, objective = localization dof at 0.3 MHz line noise)

| arm | seeds | best dof: median (min-max) | best n_resolvable: median | failed evals (total) |
|---|---|---|---|---|
| bo (frustum) | 3 | 18.62 (17.90-20.10) | 19.0 | 0 |

## Agent rounds (equal extra budget vs the optimizer continuing)

| round | decision | deficiency | validator | solver calls | agent best dof | control best dof | baseline dof | cost USD |
|---|---|---|---|---|---|---|---|---|
| r1 | structural | too_few_modes_in_band | PASS | 12 | 20.439 | 20.640 | 18.616 | 0.5017358000000001 |

## Paired follow-on comparison (same baseline, same extra solver calls)

| baseline | baseline dof | control (frustum BO) | agent | multi-family BO | random family switch |
|---|---|---|---|---|---|
| D0_bo_frustum_s0 | 18.62 | 20.64 | 20.44 (structural) | - | - |
