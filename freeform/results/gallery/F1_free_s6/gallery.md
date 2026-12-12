# Free exploration: F1_free_s6

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 120 of 120 solver calls used, 120 designs solved, 8 structures tried, cost $4.99.

**Agent's summary.** Explored eight structures with all 120 calls (one solver crash was not charged). The objective is 100 x localizable_3d averaged over 16 jitter draws, and in every design the main loss was ambiguity: a distant position giving the same set of line shifts. Single solves were poor predictors. They ranged from 0.863 (grid potato) to 17.782 (round taper + 3 rods), while the six concepts that got a real climb all rose to between 20.47 and 36.924. Metal stubs were the strongest lever: designs with rods or vanes had 28 to 31 modes in the band (lowest line near 2.0 to 2.2 GHz) against 25 to 27 for metal-free bodies, no doublets, and few dark lines. Breaking the body rotation cut same-height-ring twins from 0.259 (round taper + rods) to 0.11 (lobed body + rods). Best design a0e4700c3044ca9e, a twisted lobed bent tube with 3 wall rods: objective 36.924 (nominal 40.24, jitter p10 31.245), localizable_3d 0.4024, 25 of 28 lines tracked. It was reached from a 17.581 single solve through climbs to 29.171, 31.424, 33.831 and 36.924; the last three came from rod-only climbs.

**Lessons.** What worked: (1) Wall rods rising at 45 deg or more (printable) were the strongest single feature. Each adds a rod resonance in the band and breaks symmetry, and a rod passing a probe site gives strong coupling. (2) An asymmetric body (opposite-twist m1 and m3 lobes on a bent centreline) cut same-height-ring twins from 0.259 to 0.11 and left no doublets. (3) Climbing mattered more than the first guess. The landscape is very rugged (climb neighbours scored from 4.601 to 36.924), most moves were rejected, and gains came in bursts. Rod-only climbs (free = metal) on the best design gave its last three gains, while a body-only climb found nothing better than 30.226. What did not work: a 6x8 grid potato (0.863: nearly azimuthally uniform modes, 11 m0 lines, ring twins 0.237); six small wall bumps of r 7 (5.194: too weak, 3 doublet windows left, first azimuthal harmonic 0.109); horizontal rods and r 8 bumps fail the 45 deg overhang rule; the compact lemon (20.47) loses axial resolution. Blind regions remain in every design: the two end fifths and the end cones (axial zones 0-0.08 and 0.92-1.00). Next: more rod-only climbs from a0e4700c3044ca9e; 4 or 5 rods on the lobed body, to combine the extra modes of the 6-rod forest (31 in band, dof 18.32) with the lobed asymmetry; aim a rod tip into the top and bottom fifths; and aim for the jitter robustness of the vane design (std 0.068), since the best design scores nominal 40.24 but a jitter mean of 36.924.

Decision check: PASS

Print-tolerance copies: every dimension moved by about 0.15 mm, 6 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | Twisted lobed bent tube + 3 wall rods | 36.9 | 40.2 | 36.2 (32.6) | 25 | tube (bent x4, radius x4, lobes m1, lobes m3) + 3 rod | 120 |
| 2 | Round taper + 3 steep wall rods | 27.6 | 30.5 | 20.6 (14.6) | 25 | tube (radius x3) + 3 rod | 22 |
| 3 | Bent tube + 2 tilted vanes | 27.5 | 27.5 | 25.5 (16.0) | 23 | tube (bent x3, radius x3) + 2 plate | 50 |
| 4 | Round taper + 6-rod forest | 26.7 | 30.9 | 24.0 (16.2) | 25 | tube (radius x3) + 6 rod | 79 |
| 5 | Metal-free twisted lobed bent tube | 26.3 | 25.0 | 15.7 (6.7) | 22 | tube (bent x4, radius x4, lobes m1, lobes m3) | 62 |
| 6 | Compact lemon + 3 rods | 20.5 | 21.0 | 12.8 (8.4) | 23 | tube (bent x5, radius x5) + 3 rod | 99 |

## 1. Twisted lobed bent tube + 3 wall rods

![Twisted lobed bent tube + 3 wall rods](01_a0e4700c3044ca9e.png)

**Idea.** A chaotic body (m1 and m3 lobes twisting in opposite senses, a wandering centreline, radius bulging at mid-height) removes rotational and mirror symmetry so no two heights or angles look alike. Three steep wall rods act as quarter-wave stubs: they add low resonances, concentrate field near their tips and split any remaining near-degeneracies.

**Evidence (agent).** Objective 36.924 (nominal 40.24, jitter p10 31.245, min 29.77). localizable_3d 0.4024, precise_3d 0.6611, ambiguous_3d 0.5743, median 3D error 2.785 mm. 28 modes in band, 25 tracked, 3 dark, 0 crowded, 0 doublets; n_resolvable 16, dof 15.92. Twins: same-height ring 0.11, top-bottom 0.006, left-right 0.003, other 0.456. Blind regions: height fifths 1 and 5 (localizable 0.151 and 0.105 against 0.521 in the middle fifth) and axial zones 0-0.08 and 0.92-1.00 below 3 sigma. Chosen probes both at 0 deg, at heights 0.472 and 0.632. Climb path: 17.581 single solve, then 29.171, 31.424, 33.831, 36.924.

Objective 36.92 (nominal 40.24), 25 tracked lines, 140988 unknowns. Body scaled by 0.964: 135 mm long, radii 13.1-30.7 mm, centreline wander 8.1 mm, sharpest wall crease 4.1 mm; 1.3 mL of metal in 3 solids. Print check: overhang 27.5 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 36.1, 36.1, 35.4, 39.0, 32.6, 37.8.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 85.8314, "radius": [20.2279, 24.9424, 25.3384, 18.3373], "centre": [[0.1443, -0.6349], [5.7282, 5.3229], [1.6054, 7.7415], [-3.2107, 1.873]], "terms": [{"type": "lobes", "m": 1, "amp": 0.1526, "phase_deg": 3.2723, "twist_deg": 224.5641}, {"type": "lobes", "m": 3, "amp": 0.1091, "phase_deg": 27.2188, "twist_deg": -171.6961}]}, "metal": [{"type": "rod", "a": [0.2245, 1.1328, 342.9926], "b": [0.4289, 0.4395, 354.2867], "ra": 2.5971, "rb": 2.3768}, {"type": "rod", "a": [0.4368, 1.1154, 150.2898], "b": [0.4908, 0.4889, 151.5319], "ra": 2.8572, "rb": 2.0997}, {"type": "rod", "a": [0.5118, 1.0444, 227.9929], "b": [0.9316, 0.3787, 215.5098], "ra": 2.8599, "rb": 1.8649}]}
```

</details>

## 2. Round taper + 3 steep wall rods

![Round taper + 3 steep wall rods](02_ba5e5095f43a4938.png)

**Idea.** Keep the body simple and axisymmetric and let three rising rods (anchored in the wall, tips inside) do all the symmetry breaking and add rod resonances near 2.2 to 2.6 GHz. A rod passing beside a probe site raises the coupling, so fewer lines are dark.

**Evidence (agent).** Single solve 17.782 (nominal 24.35, 22 tracked, 6 dark), climbed in 20 calls to 27.569 (nominal 30.53, p10 22.49, min 18.37). localizable_3d 0.3053. 28 modes, 25 tracked, 2 dark, 1 crowded. The chosen probes at 120 deg / 0.585 and 240 deg / 0.754 sit beside the second and third rods, and the rod lines at 2.2429 and 2.5501 GHz couple with beta 2.669 and 5.0. Main loss: same-height-ring twins 0.259 because the body is round (other 0.364).

Objective 27.57 (nominal 30.53), 25 tracked lines, 138861 unknowns. Body scaled by 0.922: 132 mm long, radii 20.2-24.6 mm, centreline wander 0.0 mm, sharpest wall crease 20.2 mm; 1.5 mL of metal in 3 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.001 mL.

Tolerance copies: 14.6, 22.3, 25.8, 19.2, 23.5, 18.6.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 87.8416, "radius": [26.6358, 24.1519, 21.9255]}, "metal": [{"type": "rod", "a": [0.1046, 1.0756, 2.7033], "b": [0.4124, 0.355, 13.8546], "ra": 3.0535, "rb": 2.1277}, {"type": "rod", "a": [0.3688, 1.1021, 120.8288], "b": [0.6889, 0.5166, 137.6255], "ra": 2.933, "rb": 2.0494}, {"type": "rod", "a": [0.63, 1.081, 256.2495], "b": [0.87, 0.5065, 239.1429], "ra": 2.9457, "rb": 2.0848}]}
```

</details>

## 3. Bent tube + 2 tilted vanes

![Bent tube + 2 tilted vanes](03_0f9e81933c18f473.png)

**Idea.** Two wide metal plates rising from the wall at more than 45 deg act as broad stubs and partial baffles in a gently bent tube. They perturb large regions and lift degeneracies while staying printable and draining.

**Evidence (agent).** Single solve 10.799 (9 dark), climbed in 10 calls to 27.537 (nominal 27.53). The most robust design of the round: jitter std 0.068, min 27.44, 23 lines tracked in every draw. 28 modes, 23 tracked, 5 dark, 0 crowded; localizable_3d 0.2753; twins: same-height ring 0.149, other 0.493.

Objective 27.54 (nominal 27.53), 23 tracked lines, 49395 unknowns. Body scaled by 0.887: 132 mm long, radii 20.3-23.6 mm, centreline wander 5.8 mm, sharpest wall crease 20.3 mm; 3.0 mL of metal in 2 solids. Print check: overhang 12.2 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.002 mL.

Tolerance copies: 16.0, 29.3, 25.7, 22.4, 26.7, 32.7.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 94.9477, "radius": [24.5225, 26.7913, 22.8997], "centre": [[-3.1551, -0.3962], [3.5128, 0.2409], [1.8699, -2.5426]]}, "metal": [{"type": "plate", "a": [-0.0185, 1.2441, 50.1322], "b": [0.3465, 0.336, 69.1446], "width": 15.7072, "thick": 3.8003, "roll_deg": 2.0241}, {"type": "plate", "a": [0.3295, 1.0548, 220.0652], "b": [0.6861, 0.3754, 178.0865], "width": 10.9473, "thick": 4.1438, "roll_deg": 170.5868}]}
```

</details>

## 4. Round taper + 6-rod forest

![Round taper + 6-rod forest](04_1ba5543ba80d1985.png)

**Idea.** More stubs, more lines: six rods of different lengths at six angles and staggered heights add more rod resonances to the band and put a high-field tip in every height band, including the top.

**Evidence (agent).** Single solve 8.441 (30 modes but 9 dark), climbed in 10 calls to 26.664 (nominal 30.94, std 4.541, min 14.67). Most modes in band of any design (31) and the most axial information (n_resolvable 18, dof 18.32); 25 tracked, 6 dark. Top height fifth localizable 0.264, against at most 0.106 in the other climbed designs; localizable_3d 0.3094. Less robust to jitter than the vanes.

Objective 26.66 (nominal 30.94), 25 tracked lines, 191121 unknowns. Body scaled by 0.918: 133 mm long, radii 21.9-23.0 mm, centreline wander 0.0 mm, sharpest wall crease 21.9 mm; 2.5 mL of metal in 6 solids. Print check: overhang 15.8 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.002 mL.

Tolerance copies: 16.2, 23.7, 23.1, 35.0, 22.6, 23.3.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 88.3379, "radius": [24.7064, 23.8161, 25.0428]}, "metal": [{"type": "rod", "a": [-0.2078, 1.128, 34.7001], "b": [0.0045, 0.2649, 39.8954], "ra": 2.9711, "rb": 2.0045}, {"type": "rod", "a": [0.0024, 1.0779, 100.4516], "b": [0.3701, 0.5063, 80.5667], "ra": 3.0149, "rb": 1.5818}, {"type": "rod", "a": [0.3468, 1.0921, 124.7896], "b": [0.6331, 0.3256, 159.95], "ra": 1.8707, "rb": 2.1045}, {"type": "rod", "a": [0.5399, 1.1334, 210.2598], "b": [0.6506, 0.4935, 244.6291], "ra": 2.7068, "rb": 1.9128}, {"type": "rod", "a": [0.4254, 1.1005, 214.6421], "b": [1.0258, 0.5927, 278.3481], "ra": 3.1532, "rb": 2.4076}, {"type": "rod", "a": [0.8126, 1.1429, 324.6228], "b": [0.931, 0.7688, 348.1657], "ra": 2.9326, "rb": 1.9812}]}
```

</details>

## 5. Metal-free twisted lobed bent tube

![Metal-free twisted lobed bent tube](05_8d2fc08cfe37338a.png)

**Idea.** Shape alone: a twisted m1 + m3 lobed, bent tube with no metal, relying on chaotic wave scattering so that every position gives a distinct set of line shifts.

**Evidence (agent).** Single solve 8.678, climbed in 10 calls to 26.307 (nominal 24.97). 27 modes in band, 22 tracked, 4 dark; n_resolvable 12, dof 11.92; the 9th axial singular value is 2.5467 against 9.6825 in the best rod design. Twins: same-height ring 0.116, top-bottom 0.075, other 0.539; localizable_3d 0.2497. Metal is not required, but the same body with three rods reached 36.924.

Objective 26.31 (nominal 24.97), 22 tracked lines, 46968 unknowns. Body scaled by 0.943: 129 mm long, radii 13.9-31.1 mm, centreline wander 7.2 mm, sharpest wall crease 6.3 mm; 0.0 mL of metal in 0 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 13.9, 27.5, 15.8, 12.3, 18.4, 6.7.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 80.6112, "radius": [18.9495, 26.7483, 25.8332, 22.56], "centre": [[1.3038, -0.8422], [-0.6636, 4.9185], [0.0948, 4.6892], [-1.8914, 6.1423]], "terms": [{"type": "lobes", "m": 1, "amp": 0.1381, "phase_deg": 6.7391, "twist_deg": 205.1336}, {"type": "lobes", "m": 3, "amp": 0.1132, "phase_deg": 47.8088, "twist_deg": -142.2387}]}, "metal": []}
```

</details>

## 6. Compact lemon + 3 rods

![Compact lemon + 3 rods](06_138c652af2cbdb6e.png)

**Idea.** Minimise wall area and dead end-cone volume with a short, spheroid-like body (narrow ends, wide middle), with three rods for symmetry breaking.

**Evidence (agent).** Single solve 10.137, climbed in 8 calls to 20.47 (nominal 20.96). 29 modes, 23 tracked, 5 dark, 1 crowded. The short body limits axial information: the 7th axial singular value is 7.255 and localizable_axial is 0.3767; other twins 0.621; localizable_3d 0.2096. Lowest of the climbed concepts.

Objective 20.47 (nominal 20.96), 23 tracked lines, 200919 unknowns. Body scaled by 0.992: 106 mm long, radii 11.0-32.6 mm, centreline wander 16.5 mm, sharpest wall crease 11.0 mm; 2.5 mL of metal in 3 solids. Print check: overhang 0.8 mm2 (wall 11.0 mm2), air trapped 0.001 mL, not draining 0.001 mL.

Tolerance copies: 13.3, failed, 13.7, 8.4, 15.6, failed.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 70.6834, "radius": [11.1004, 25.1465, 34.4631, 25.6989, 19.1649], "centre": [[5.0041, -11.6713], [-3.7736, -4.758], [8.1543, 1.9622], [2.1125, 5.0061], [1.4522, 3.6985]]}, "metal": [{"type": "rod", "a": [-0.0708, 0.9837, 1.5496], "b": [0.4133, 0.2859, 349.4417], "ra": 3.6637, "rb": 1.5}, {"type": "rod", "a": [0.3286, 1.2839, 109.8949], "b": [0.8741, 0.3188, 131.2801], "ra": 2.6646, "rb": 1.5}, {"type": "rod", "a": [0.485, 0.9804, 286.3791], "b": [1.2044, 0.482, 203.3172], "ra": 3.0059, "rb": 2.8776}]}
```

</details>
