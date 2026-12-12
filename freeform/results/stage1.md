# freeform stage 1: can a free-tube body be built, meshed and solved?

Geometry and frequencies only (no scoring). Bodies hold 150 mL. `curvature` is netgen's curvaturesafety (default 2); max element size 5 mm unless stated; order-2 elements on curved tetrahedra.

## Consistency: the D6 frustum as a round tube

Same mesh settings as D6. Revolved body: 30 modes, 53283 unknowns. Round tube (lofted): 30 modes, 54621 unknowns, wall within 0.0000 mm of the analytic shape. Frequencies differ by 0.0020 % (median) and 0.0060 % (worst) over 30 modes.

## Accuracy against the mesher's curvature setting

Reference: the same body at max element size 3 mm, default curvature.

| body | curvature | unknowns | modes | median error | worst error | wall deviation (max) | build + mesh | solve | peak RAM |
|---|---|---|---|---|---|---|---|---|---|
| d6_frustum | reference 3 mm | 256905 | 30 | 0.000 % | 0.000 % | - | 1.2 s | 99.0 s | 5.85 GB |
| d6_frustum | default (2) | 53283 | 30 | 0.035 % | 0.081 % | - | 0.5 s | 8.1 s | 0.49 GB |
| d6_frustum | 1 | 44052 | 30 | 0.036 % | 0.078 % | - | 0.4 s | 7.6 s | 0.45 GB |
| d6_frustum | 0.5 | 43848 | 30 | 0.037 % | 0.082 % | - | 0.5 s | 8.1 s | 0.46 GB |
| d6_frustum | 0.25 | 43848 | 30 | 0.037 % | 0.082 % | - | 0.8 s | 8.4 s | 0.45 GB |
| round | reference 3 mm | 252588 | 30 | 0.000 % | 0.000 % | 0.000 mm | 1.6 s | 96.8 s | 5.66 GB |
| round | default (2) | 54621 | 30 | 0.034 % | 0.077 % | 0.000 mm | 0.9 s | 9.2 s | 0.53 GB |
| round | 1 | 44871 | 30 | 0.035 % | 0.077 % | 0.000 mm | 1.0 s | 8.5 s | 0.47 GB |
| round | 0.5 | 45519 | 30 | 0.034 % | 0.075 % | 0.000 mm | 1.0 s | 7.8 s | 0.48 GB |
| round | 0.25 | 45519 | 30 | 0.034 % | 0.075 % | 0.000 mm | 1.2 s | 7.3 s | 0.47 GB |
| wavy | reference 3 mm | 216186 | 31 | 0.000 % | 0.000 % | 0.029 mm | 24.5 s | 41.7 s | 2.76 GB |
| wavy | default (2) | 93831 | 31 | 0.027 % | 0.053 % | 0.031 mm | 18.0 s | 9.4 s | 0.89 GB |
| wavy | 1 | 45318 | 31 | 0.054 % | 0.110 % | 0.050 mm | 16.7 s | 5.5 s | 0.66 GB |
| wavy | 0.5 | 37350 | 31 | 0.074 % | 0.157 % | 0.036 mm | 16.9 s | 5.2 s | 0.66 GB |
| wavy | 0.25 | 37350 | 31 | 0.074 % | 0.157 % | 0.036 mm | 15.3 s | 3.8 s | 0.66 GB |

## Random tubes

36 random tubes (wall relief and centreline wander of 10 / 20 / 30 % of the mean radius), curvature 0.5: **28 built, meshed and solved**, 8 failed.

| level | tubes | solved | unknowns median (max) | total time median (max) | wall deviation median (max) | volume error max | peak RAM max |
|---|---|---|---|---|---|---|---|
| 0.1 | 12 | 9 | 42666 (93510) | 59 s (136 s) | 0.030 mm (0.064 mm) | 0.03 % | 0.8 GB |
| 0.2 | 12 | 11 | 45903 (285957) | 76 s (170 s) | 0.084 mm (0.429 mm) | 0.03 % | 2.43 GB |
| 0.3 | 12 | 8 | 49515 (323007) | 55 s (192 s) | 0.099 mm (0.198 mm) | 0.04 % | 2.25 GB |

Failures:

- seed 0, level 0.1: at mesh, NgException('OCC-Triangulation could not be built for face 1')
- seed 2, level 0.3: at mesh, NgException('OCC-Triangulation could not be built for face 1')
- seed 8, level 0.3: at solve, ValueError('mesh too large: 2705448 unknowns > 1200000')
- seed 10, level 0.2: at mesh, NgException('OCC-Triangulation could not be built for face 1')
- seed 17, level 0.3: at timeout, no answer in 900 s (killed)
- seed 24, level 0.1: at mesh, NgException('OCC-Triangulation could not be built for face 1')
- seed 26, level 0.3: at mesh, NgException('OCC-Triangulation could not be built for face 1')
- seed 27, level 0.1: at mesh, NgException('Meshing failed!')

## Random tubes with the guards

The same 36 tubes with up to five samplings of the sections after a mesher failure (a crashed or hung mesher process is started again from the next sampling) and a smallest element of 1.5 mm. **35 solved, 0 refused by the crease rule, 1 failed.**

| level | tubes | solved | refused | failed | needed another sampling | unknowns median (max) | total time median (max) | peak RAM max |
|---|---|---|---|---|---|---|---|---|
| 0.1 | 12 | 12 | 0 | 0 | 3 | 40365 (87804) | 71 s (181 s) | 0.87 GB |
| 0.2 | 12 | 12 | 0 | 0 | 1 | 45493 (104355) | 98 s (221 s) | 1.1 GB |
| 0.3 | 12 | 11 | 0 | 1 | 3 | 48756 (95265) | 87 s (335 s) | 1.18 GB |

Failures:

- seed 8, level 0.3: at timeout, no answer in 420 s (killed)

## Random tubes with the guards and the crease rule

The same 36 tubes with up to five samplings of the sections after a mesher failure (a crashed or hung mesher process is started again from the next sampling) and a smallest element of 1.5 mm; a wall crease sharper than 4 mm is refused before any geometry is built. **18 solved, 17 refused by the crease rule, 1 failed.**

| level | tubes | solved | refused | failed | needed another sampling | unknowns median (max) | total time median (max) | peak RAM max |
|---|---|---|---|---|---|---|---|---|
| 0.1 | 12 | 9 | 2 | 1 | 0 | 42666 (87804) | 66 s (166 s) | 0.77 GB |
| 0.2 | 12 | 7 | 5 | 0 | 1 | 45084 (103236) | 100 s (208 s) | 1.1 GB |
| 0.3 | 12 | 2 | 10 | 0 | 0 | 72010 (95265) | 136 s (198 s) | 0.79 GB |

Refused:

- seed 0, level 0.1: wall crease of 3.4 mm radius at t = 0.96, 80 deg (limit 4 mm)
- seed 2, level 0.3: wall crease of 3.2 mm radius at t = 0.30, 90 deg (limit 4 mm)
- seed 4, level 0.2: wall crease of 3.7 mm radius at t = 0.56, 338 deg (limit 4 mm)
- seed 8, level 0.3: wall crease of 2.0 mm radius at t = 0.80, 300 deg (limit 4 mm)
- seed 11, level 0.3: wall crease of 3.0 mm radius at t = 0.08, 48 deg (limit 4 mm)
- seed 14, level 0.3: wall crease of 2.0 mm radius at t = 0.15, 112 deg (limit 4 mm)
- seed 16, level 0.2: wall crease of 1.9 mm radius at t = 0.95, 56 deg (limit 4 mm)
- seed 17, level 0.3: wall crease of 3.0 mm radius at t = 0.42, 268 deg (limit 4 mm)
- seed 20, level 0.3: wall crease of 1.9 mm radius at t = 0.90, 148 deg (limit 4 mm)
- seed 22, level 0.2: wall crease of 3.7 mm radius at t = 0.96, 250 deg (limit 4 mm)
- seed 26, level 0.3: wall crease of 2.6 mm radius at t = 0.16, 268 deg (limit 4 mm)
- seed 27, level 0.1: wall crease of 3.1 mm radius at t = 0.88, 152 deg (limit 4 mm)
- seed 29, level 0.3: wall crease of 3.3 mm radius at t = 0.69, 100 deg (limit 4 mm)
- seed 31, level 0.2: wall crease of 2.4 mm radius at t = 0.04, 320 deg (limit 4 mm)
- seed 32, level 0.3: wall crease of 3.2 mm radius at t = 0.59, 238 deg (limit 4 mm)
- seed 34, level 0.2: wall crease of 1.3 mm radius at t = 0.11, 16 deg (limit 4 mm)
- seed 35, level 0.3: wall crease of 1.4 mm radius at t = 0.35, 170 deg (limit 4 mm)

Failures:

- seed 24, level 0.1: at crash, process ended with exit code 3221226356

## Accuracy with the smallest-element guard

| body | curvature | smallest element | unknowns | median error | worst error |
|---|---|---|---|---|---|
| wavy | 1 | 1.5 mm | 45318 | 0.054 % | 0.110 % |
| wavy | 0.5 | 1.5 mm | 37350 | 0.074 % | 0.157 % |
| wild | 1 | 1.5 mm | 74016 | 0.044 % | 0.101 % |
| wild | 0.5 | 1.5 mm | 47826 | 0.079 % | 0.206 % |

## The wild test shape

- curvature default: built, meshed and solved: 254751 unknowns, 30 modes, 87 s, wall within 0.244 mm
- curvature 0.5: built, meshed and solved: 50949 unknowns, 30 modes, 69 s, wall within 0.157 mm

