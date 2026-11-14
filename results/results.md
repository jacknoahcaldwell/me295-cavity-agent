# Results (brief D0, objective = localization dof at 0.3 MHz line noise)

| arm | seeds | best dof: median (min-max) | best n_resolvable: median | failed evals (total) |
|---|---|---|---|---|
| bo (frustum) | 1 | 18.62 (18.62-18.62) | 19.0 | 0 |

## Agent rounds (equal extra budget vs the optimizer continuing)

| round | decision | deficiency | validator | solver calls | agent best dof | control best dof | baseline dof | cost USD |
|---|---|---|---|---|---|---|---|---|
| r1 | structural | too_few_modes_in_band | PASS | 12 | 20.439 | 20.640 | 18.616 | 0.5017358000000001 |
