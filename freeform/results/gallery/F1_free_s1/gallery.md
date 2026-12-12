# Free exploration: F1_free_s1

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 120 of 120 solver calls used, 120 designs solved, 14 structures tried, cost $14.43.

**Agent's summary.** 14 structures (12 solved), 120 charged calls. Bare shaped bodies fail (twisted lobes 1.956, ambiguous_3d 0.9535). Re-entrant metal anchored in the end cones is the main lever: 2 fins 13.393, 4 rods 21.531, 6 rods 29.808, 8 interdigital rods 44.399; 11 thin rods 26.55 (17 dark). Tall proportions (height 92, radius 23.6) raised the 8-rod nominal to 51.17; climbing gave the best, 47.298 (d7f672210d436874, nominal 51.32, localizable_3d 0.5132, 33 tracked). Bent forest 45.849, vane comb 43.092, forest plus bumps 43.06, ribbed forest 39.562.

**Lessons.** Worked: close-spaced interdigital rods anchored in both cones, staggered tips, tall proportions, a bent centreline. Failed: shape-only symmetry breaking, ribs or bumps for precision (precise_3d 0.5141-0.6287 for all regular-proportion rod designs, 0.6692 only when tall), thin or weakly coupled rods, regular vane rings, and going as tall as 106/21.8 (crowded spectrum). The objective is rugged and jitter-limited: neighbours of the 46.945 design scored 30.447-44.966; nominal reached 53.07 while the objective was 42.303. Next: longer single-rod climbs on the tall bent forest, 7-9 rods with tips in the cones, vanes mixed with rods.

Decision check: PASS

Print-tolerance copies: every dimension moved by about 0.15 mm, 6 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | Tall interdigital rod forest | 47.3 | 51.3 | 39.4 (32.4) | 33 | tube (radius x2) + 8 rod | 114 |
| 2 | Rod forest in a bent tube | 45.8 | 49.5 | 38.6 (28.7) | 34 | tube (bent x3, radius x2) + 8 rod | 99 |
| 3 | Interdigital vane comb | 43.1 | 44.7 | 32.3 (27.0) | 29 | tube (radius x2) + 6 plate | 55 |
| 4 | Rod forest plus helical wall bumps | 43.1 | 47.5 | 41.3 (37.8) | 30 | tube (radius x2) + 8 rod, bump x6 | 29 |
| 5 | Rod forest in a ribbed wall | 39.6 | 42.0 | 38.9 (34.6) | 28 | tube (radius x2, ribs n7) + 8 rod | 31 |
| 6 | Bare twisted-lobe chaotic body | 2.0 | 4.2 | 4.3 (2.0) | 18 | tube (bent x4, radius x4, lobes m2) | 1 |

## 1. Tall interdigital rod forest

![Tall interdigital rod forest](01_d7f672210d436874.png)

**Idea.** Eight thick rods anchored alternately in the bottom and top cones, close-spaced, tips staggered in height: quarter-wave TEM lines whose coupled modes reach the probes; tall body adds in-band harmonics and shrinks the blind cones.

**Evidence (agent).** 47.298 (nominal 51.32, jitter min 40.17); 44 modes, 33 tracked, 8 dark; precise_3d 0.6157, ambiguous_3d 0.2752; twins same_height_ring 0.036, mirror_top_bottom 0.016. Same rods at 75/26: 44.399; at 106/21.8: 33.902 (13 dark, 8 crowded).

Objective 47.30 (nominal 51.32), 33 tracked lines, 363384 unknowns. Body scaled by 0.984: 141 mm long, radii 22.4-23.7 mm, centreline wander 0.0 mm, sharpest wall crease 22.4 mm; 24.6 mL of metal in 8 solids. Print check: overhang 13.5 mm2 (wall 3.8 mm2), air trapped 0.002 mL, not draining 0.001 mL.

Tolerance copies: 41.3, 32.4, 35.0, 42.4, 43.4, 41.8.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.2859, "radius": [24.095, 22.7686]}, "metal": [{"type": "rod", "a": [-0.247, 0.4895, 337.3742], "b": [0.5512, 0.5595, 9.2052], "ra": 4.6835, "rb": 3.5953}, {"type": "rod", "a": [1.2384, 0.5951, 62.4662], "b": [0.4548, 0.6294, 39.3348], "ra": 4.641, "rb": 3.2826}, {"type": "rod", "a": [-0.1983, 0.4045, 106.0882], "b": [0.6223, 0.591, 108.6949], "ra": 4.9539, "rb": 3.8304}, {"type": "rod", "a": [1.3691, 0.4666, 141.277], "b": [0.5667, 0.5015, 128.5887], "ra": 4.7599, "rb": 3.7189}, {"type": "rod", "a": [-0.2086, 0.6508, 183.855], "b": [0.4361, 0.6653, 180.1899], "ra": 4.6657, "rb": 3.5542}, {"type": "rod", "a": [1.3592, 0.3228, 212.0462], "b": [0.1989, 0.4059, 243.0915], "ra": 5.0094, "rb": 3.7123}, {"type": "rod", "a": [-0.386, 0.4663, 254.6115], "b": [0.5924, 0.4645, 247.0727], "ra": 4.9495, "rb": 3.5009}, {"type": "rod", "a": [1.3739, 0.637, 318.7564], "b": [0.6193, 0.5604, 305.6681], "ra": 4.1523, "rb": 3.4535}]}
```

</details>

## 2. Rod forest in a bent tube

![Rod forest in a bent tube](02_ebb5c35bef082fd3.png)

**Idea.** Same forest in a tube with a wandering centreline so the wall has no axis or mirror plane, to remove mirror and same-height twins.

**Evidence (agent).** 45.849 (nominal 49.53, jitter std 2.343); 34 tracked; ambiguous_3d 0.2726; twins mirror_top_bottom 0.005, same_height_ring 0.041. Regular-proportion version 39.927.

Objective 45.85 (nominal 49.53), 34 tracked lines, 386478 unknowns. Body scaled by 1.003: 143 mm long, radii 21.7-23.6 mm, centreline wander 5.6 mm, sharpest wall crease 21.7 mm; 22.1 mL of metal in 8 solids. Print check: overhang 17.2 mm2 (wall 3.5 mm2), air trapped 0.003 mL, not draining 0.001 mL.

Tolerance copies: 37.0, 44.6, 28.7, 38.6, 41.3, 41.1.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.998, "radius": [21.6374, 23.5811], "centre": [[0.1167, 2.3094], [3.3971, -2.7162], [4.7001, 5.4241]]}, "metal": [{"type": "rod", "a": [-0.3008, 0.6335, 10.1936], "b": [0.5334, 0.5708, 12.2439], "ra": 3.5331, "rb": 3.3764}, {"type": "rod", "a": [1.2656, 0.641, 63.7209], "b": [0.5115, 0.5721, 46.0794], "ra": 3.8013, "rb": 3.3086}, {"type": "rod", "a": [-0.3888, 0.3587, 86.3025], "b": [0.6892, 0.5636, 78.0683], "ra": 4.5498, "rb": 3.1859}, {"type": "rod", "a": [1.4853, 0.3985, 131.2786], "b": [0.5152, 0.5399, 164.6409], "ra": 4.3672, "rb": 3.5571}, {"type": "rod", "a": [-0.3418, 0.6831, 156.6224], "b": [0.3354, 0.6534, 147.1737], "ra": 3.7053, "rb": 3.6491}, {"type": "rod", "a": [1.1979, 0.3555, 246.4778], "b": [0.3936, 0.624, 223.346], "ra": 4.9121, "rb": 3.6028}, {"type": "rod", "a": [-0.3163, 0.4973, 253.1327], "b": [0.5538, 0.5256, 284.1599], "ra": 4.6325, "rb": 3.5351}, {"type": "rod", "a": [1.1983, 0.6803, 337.5782], "b": [0.6149, 0.5651, 275.9049], "ra": 4.4638, "rb": 3.8419}]}
```

</details>

## 3. Interdigital vane comb

![Interdigital vane comb](03_a8c431926c91c796.png)

**Idea.** Six vertical plates alternately anchored in the bottom and top cones at irregular azimuths: parallel-plate TEM-like modes, coarse mesh, fast solves.

**Evidence (agent).** 43.092 (nominal 44.73); 29 tracked, 6 dark; precise_3d 0.6095, ambiguous_3d 0.418; solves 30-40 s vs 114-329 s for rods. 8 vanes on one ring 23.645.

Objective 43.09 (nominal 44.73), 29 tracked lines, 70932 unknowns. Body scaled by 0.922: 122 mm long, radii 24.7-25.5 mm, centreline wander 0.0 mm, sharpest wall crease 24.7 mm; 13.2 mL of metal in 6 solids. Print check: overhang 20.5 mm2 (wall 0.8 mm2), air trapped 0.001 mL, not draining 0.013 mL.

Tolerance copies: 27.4, 31.4, 32.1, 37.0, 27.0, 38.9.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 71.2743, "radius": [27.6535, 26.775]}, "metal": [{"type": "plate", "a": [-0.321, 0.6467, 22.2068], "b": [0.745, 0.6163, 336.1732], "width": 12.6426, "thick": 4.0235, "roll_deg": 91.3611}, {"type": "plate", "a": [1.3171, 0.683, 77.7822], "b": [0.4303, 0.5351, 71.1495], "width": 8.9955, "thick": 3.2634, "roll_deg": 94.5261}, {"type": "plate", "a": [-0.2087, 0.5575, 107.8608], "b": [0.4984, 0.5104, 109.9636], "width": 10.872, "thick": 4.7496, "roll_deg": 89.8642}, {"type": "plate", "a": [1.3202, 0.6659, 197.0389], "b": [0.6094, 0.6233, 177.4977], "width": 8.7127, "thick": 3.0, "roll_deg": 97.453}, {"type": "plate", "a": [-0.2472, 0.5366, 213.1137], "b": [0.7586, 0.5902, 196.9022], "width": 13.4144, "thick": 4.3265, "roll_deg": 93.6091}, {"type": "plate", "a": [1.2471, 0.5259, 307.1044], "b": [0.0048, 0.6091, 277.8853], "width": 9.5593, "thick": 3.0, "roll_deg": 79.3334}]}
```

</details>

## 4. Rod forest plus helical wall bumps

![Rod forest plus helical wall bumps](04_ca4e72fa4c7afb81.png)

**Idea.** Forest plus six metal wall bumps on a golden-angle helix as near-wall scatterers breaking wall symmetry.

**Evidence (agent).** 43.06 (nominal 47.5); 30 tracked (28 without); ambiguous_3d 0.3525 (0.378 without); precise_3d 0.5883, no gain. Bumps alone 1.643.

Objective 43.06 (nominal 47.5), 30 tracked lines, 376287 unknowns. Body scaled by 0.954: 128 mm long, radii 24.9-25.0 mm, centreline wander 0.0 mm, sharpest wall crease 24.9 mm; 23.3 mL of metal in 14 solids. Print check: overhang 21.2 mm2 (wall 3.8 mm2), air trapped 0.002 mL, not draining 0.002 mL.

Tolerance copies: 37.8, failed, failed, failed, 44.7, failed.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 75.4, "radius": [26.1, 26.2]}, "metal": [{"type": "rod", "a": [-0.3027, 0.551, 2.19], "b": [0.6134, 0.5568, 356.13], "ra": 4.51, "rb": 3.48}, {"type": "rod", "a": [1.2924, 0.61, 46.12], "b": [0.3968, 0.621, 46.36], "ra": 4.53, "rb": 3.48}, {"type": "rod", "a": [-0.2993, 0.3367, 90.26], "b": [0.7298, 0.5526, 105.75], "ra": 4.5, "rb": 3.52}, {"type": "rod", "a": [1.3033, 0.4847, 130.81], "b": [0.5457, 0.5029, 132.66], "ra": 4.52, "rb": 3.48}, {"type": "rod", "a": [-0.2959, 0.6455, 182.1], "b": [0.429, 0.6451, 177.45], "ra": 4.51, "rb": 3.51}, {"type": "rod", "a": [1.2843, 0.3495, 226.96], "b": [0.2673, 0.5511, 246.54], "ra": 4.5, "rb": 3.49}, {"type": "rod", "a": [-0.301, 0.5073, 271.57], "b": [0.537, 0.4642, 267.5], "ra": 4.49, "rb": 3.52}, {"type": "rod", "a": [1.2933, 0.656, 312.18], "b": [0.647, 0.6414, 314.14], "ra": 4.54, "rb": 3.5}, {"type": "bump", "c": [0.12, 1.0, 25.0], "r": 6.0, "repeat": {"n": 6, "dt": 0.14, "dphi": 137.0}}]}
```

</details>

## 5. Rod forest in a ribbed wall

![Rod forest in a ribbed wall](05_48ebc82cf5fddb21.png)

**Idea.** Forest inside a seven-rib corrugated wall, testing whether near-wall precision limits localization.

**Evidence (agent).** 39.562 (nominal 41.97); 28 tracked, 5 crowded; precise_3d 0.5672, ambiguous_3d 0.4179; no precision gain.

Objective 39.56 (nominal 41.97), 28 tracked lines, 488994 unknowns. Body scaled by 0.947: 127 mm long, radii 23.1-26.4 mm, centreline wander 0.0 mm, sharpest wall crease 23.1 mm; 20.6 mL of metal in 8 solids. Print check: overhang 16.8 mm2 (wall 3.5 mm2), air trapped 0.002 mL, not draining 0.002 mL.

Tolerance copies: failed, failed, 34.6, 37.5, 38.9, 44.4.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 75.4, "radius": [26.1, 26.2], "terms": [{"type": "ribs", "n": 7, "amp": 0.07, "phase_deg": 10.0}]}, "metal": [{"type": "rod", "a": [-0.3027, 0.551, 2.19], "b": [0.6134, 0.5568, 356.13], "ra": 4.51, "rb": 3.48}, {"type": "rod", "a": [1.2924, 0.61, 46.12], "b": [0.3968, 0.621, 46.36], "ra": 4.53, "rb": 3.48}, {"type": "rod", "a": [-0.2993, 0.3367, 90.26], "b": [0.7298, 0.5526, 105.75], "ra": 4.5, "rb": 3.52}, {"type": "rod", "a": [1.3033, 0.4847, 130.81], "b": [0.5457, 0.5029, 132.66], "ra": 4.52, "rb": 3.48}, {"type": "rod", "a": [-0.2959, 0.6455, 182.1], "b": [0.429, 0.6451, 177.45], "ra": 4.51, "rb": 3.51}, {"type": "rod", "a": [1.2843, 0.3495, 226.96], "b": [0.2673, 0.5511, 246.54], "ra": 4.5, "rb": 3.49}, {"type": "rod", "a": [-0.301, 0.5073, 271.57], "b": [0.537, 0.4642, 267.5], "ra": 4.49, "rb": 3.52}, {"type": "rod", "a": [1.2933, 0.656, 312.18], "b": [0.647, 0.6414, 314.14], "ra": 4.54, "rb": 3.5}]}
```

</details>

## 6. Bare twisted-lobe chaotic body

![Bare twisted-lobe chaotic body](06_e965cac47d86fcbc.png)

**Idea.** No metal: bent tube with two twisted lobes, breaking symmetry by shape alone.

**Evidence (agent).** 1.956 (nominal 4.19); 18 tracked of 26 modes; localizable_3d 0.0419, ambiguous_3d 0.9535 (other twins 0.822).

Objective 1.96 (nominal 4.19), 18 tracked lines, 45696 unknowns. Body scaled by 0.934: 135 mm long, radii 15.9-27.7 mm, centreline wander 5.7 mm, sharpest wall crease 7.8 mm; 0.0 mL of metal in 0 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 4.1, 4.9, 2.0, 5.6, 6.5, 2.5.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.0, "radius": [22.0, 26.0, 24.0, 20.0], "centre": [[0.0, 0.0], [4.0, 2.0], [2.0, 6.0], [-3.0, 4.0]], "terms": [{"type": "lobes", "m": 2, "amp": 0.15, "phase_deg": 0.0, "twist_deg": 150.0}]}, "metal": []}
```

</details>
