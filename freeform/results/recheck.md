# Final candidates: fresh tolerance copies and a finer mesh

Written by freeform/recheck.py.  The ranking in finalists.md picks the best of about fifty copy means, so the winner's mean is biased upward.  The fresh copies were drawn after the choice (seed 9001, about 0.15 mm on every dimension) and are the unbiased number.  se = sd / sqrt(n).  Localization performance is model-only.

## Tolerance copies

| design | from | objective | earlier copies: solved (failed) | mean | lowest | fresh copies: solved (failed) | mean | sd | se | lowest | all copies: n | mean | se |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 09303342 | F1_finish_s1_d7f67221_all_c250 | 53.6 | 10 (0) | 46.3 | 41.7 | 19 (1) | 44.2 | 4.0 | 0.9 | 37.5 | 29 | 44.9 | 0.7 |
| 0af31a5e | F1_finish_finish_s0_afb9f1c8_body_c250_54d2777f_metal_c250 | 52.2 | 10 (0) | 43.7 | 34.9 | 20 (0) | 42.3 | 4.4 | 1.0 | 31.6 | 30 | 42.8 | 0.8 |
| c7f66c19 | F1_rand_s3 | 44.1 | 14 (2) | 40.4 | 34.6 | 20 (0) | 38.3 | 3.6 | 0.8 | 29.6 | 34 | 39.2 | 0.6 |
| 34b9062e | F1_finish_finish_s3_885224e4_metal_c250_9ee119a5_body_c250 | 48.5 | 10 (0) | 41.1 | 35.3 | 20 (0) | 39.4 | 5.5 | 1.2 | 29.0 | 30 | 40.0 | 0.9 |
| 4db1c057 | F1_finish_rand_s4_ddea63e3_metal_c250 | 44.6 | 10 (0) | 38.8 | 34.4 | 20 (0) | 37.1 | 5.0 | 1.1 | 26.9 | 30 | 37.7 | 0.8 |
| 76890ee1 | F1_rand_s6 | 46.6 | 6 (0) | 38.7 | 29.7 | 19 (1) | 40.2 | 5.4 | 1.2 | 28.6 | 25 | 39.9 | 1.1 |
| 78b7d606 | F1_finish_rand_s2_ec027ae6_metal_c250 | 49.6 | 9 (1) | 38.0 | 31.5 | 18 (2) | 37.4 | 6.5 | 1.5 | 26.1 | 27 | 37.6 | 1.2 |
| ce8f6a52 | F1_finish_rand_s1_e1f68e33_metal_c250 | 43.5 | 10 (0) | 38.0 | 32.1 | 20 (0) | 36.2 | 4.7 | 1.0 | 25.5 | 30 | 36.8 | 0.8 |

## Finer mesh (the exact design, same jitter draws)

The brief solves with elements up to 5 mm.  Frequency shift: largest relative change of an in-band mode against the 5 mm solve (modes matched in order; '-' if the number of in-band modes differs).

| design | from | largest element (mm), curvature setting | unknowns | objective | change | no-jitter score | modes in band | largest frequency shift |
|---|---|---|---|---|---|---|---|---|
| 09303342 | F1_finish_s1_d7f67221_all_c250 | 5 | 364626 | 53.6 | - | 57.8 | 42 | - |
| 09303342 | F1_finish_s1_d7f67221_all_c250 | 4 | 381744 | 53.7 | +0.2 | 57.7 | 42 | 0.00 % |
| 09303342 | F1_finish_s1_d7f67221_all_c250 | 3.5 | 399546 | 53.7 | +0.2 | 57.7 | 42 | 0.01 % |
| 09303342 | F1_finish_s1_d7f67221_all_c250 | 3.5c3 | 563643 | 53.7 | +0.2 | 57.8 | 42 | 0.02 % |
| 0af31a5e | F1_finish_finish_s0_afb9f1c8_body_c250_54d2777f_metal_c250 | 5 | 142608 | 52.2 | - | 52.7 | 27 | - |
| 0af31a5e | F1_finish_finish_s0_afb9f1c8_body_c250_54d2777f_metal_c250 | 4 | 160668 | 48.3 | -4.0 | 49.1 | 27 | 0.02 % |
| 0af31a5e | F1_finish_finish_s0_afb9f1c8_body_c250_54d2777f_metal_c250 | 3.5 | 190845 | 52.2 | -0.0 | 52.7 | 27 | 0.02 % |
| 0af31a5e | F1_finish_finish_s0_afb9f1c8_body_c250_54d2777f_metal_c250 | 3.5c3 | 281031 | 48.3 | -4.0 | 49.0 | 27 | 0.03 % |
| c7f66c19 | F1_rand_s3 | 5 | 240144 | 44.1 | - | 45.0 | 41 | - |
| c7f66c19 | F1_rand_s3 | 4 | 261180 | 44.1 | +0.0 | 44.9 | 41 | 0.01 % |
| c7f66c19 | F1_rand_s3 | 3.5 | 281652 | 44.1 | +0.0 | 45.0 | 41 | 0.01 % |
| c7f66c19 | F1_rand_s3 | 3.5c3 | 458712 | 44.1 | -0.0 | 45.0 | 41 | 0.02 % |
| 34b9062e | F1_finish_finish_s3_885224e4_metal_c250_9ee119a5_body_c250 | 5 | 155406 | 48.5 | - | 48.0 | 30 | - |
| 34b9062e | F1_finish_finish_s3_885224e4_metal_c250_9ee119a5_body_c250 | 4 | 182652 | 48.9 | +0.4 | 48.1 | 30 | 0.02 % |
| 34b9062e | F1_finish_finish_s3_885224e4_metal_c250_9ee119a5_body_c250 | 3.5 | 213705 | 49.3 | +0.8 | 48.1 | 30 | 0.03 % |
| 34b9062e | F1_finish_finish_s3_885224e4_metal_c250_9ee119a5_body_c250 | 3.5c3 | 369354 | 49.5 | +1.1 | 48.0 | 30 | 0.04 % |
