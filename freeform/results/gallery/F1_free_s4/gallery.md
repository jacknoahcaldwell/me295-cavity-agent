# Free exploration: F1_free_s4

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 120 of 120 solver calls used, 120 designs solved, 17 structures tried, cost $12.00.

**Agent's summary.** Explored 17 structures in 120 calls. Objective = jitter mean of the percentage of 0.2155 mL blob positions localizable in 3D (nominal = 100 x localizable_3d); ambiguity is the main loss. Bare bodies, first solves: horn 3.614, twisted tube 6.086, grid potato 6.517, hourglass 7.629. Symmetric metal failed: radial fin 0.032 (ring twins 0.318), helical bumps 0.724 (top-bottom twins 0.336), end-cone posts 2.709 (ring twins 0.361). Inclined wall rods won: 4 rods 10.314, 6 rods 14.868, 6 rods in a tapered spindle 23.65, with 29-34 modes in band vs 25-27 bare. Climbs: spindle + rods 23.65 -> 28.309 -> 30.659 (best; 27 of 33 lines tracked, median 3D error 2.757 mm); straight tube + rods 14.868 -> 29.457 in 12 calls; hourglass + rods 11.697 -> 23.848 in 12; bare hourglass 7.629 -> 24.218 in 10. Variants that did not help: 8 rods 17.233, thick rods 15.919, stronger taper 7.92, lobed spindle 10.373, two-chamber spindle 16.087.

**Lessons.** 1) Tracked-line count predicts the score best: 25-27 tracked lines gave nominal 28-40, most 21-22 line designs 13-20. Wall rods steeper than 45 deg add about one mode each and break ring and mirror twins; beyond 6 rods the extra lines were mostly dark (8 rods: 34 modes, 12 dark). 2) Symmetric features (radial fin, helical bumps on a symmetric tube, posts only at the ends) create twins and collapse the score. 3) The 45-deg end cones are blind near their tips (zones 0.00-0.08 and 0.92-1.00 below 3 sigma). Tapering helped as a first solve (14.868 -> 23.65), but climbed straight tube 29.457 vs spindle 30.659 means the taper effect is within noise. 4) The objective is rugged: tiny simultaneous moves (radius 17 -> 17.098 in the move from 23.65 to 28.309) swing neighbours from about 8 to 30, jitter std ran 1.235-8.173, and nominal can far exceed the jitter mean (38.64 vs 23.773). First solves do not rank concepts; climbs mostly select lucky neighbours. 5) Bare bodies are not hopeless: a body-only climb took the hourglass from 7.629 to 24.218. Next: climb the straight-tube rods and snaking body further, add rods to the snaking body, climb only rod tips for smaller steps, and keep tracked lines well above -20 dB and 2 linewidths apart so they survive jitter. Stagger parallel commands: they can collide on the link.

Decision check: PASS

Print-tolerance copies: every dimension moved by about 0.15 mm, 6 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | Tapered spindle + 6 inclined wall rods | 30.7 | 37.6 | 22.0 (15.3) | 27 | tube (bent x5, radius x5) + 6 rod | 60 |
| 2 | Straight tube + 6 inclined wall rods | 29.5 | 32.1 | 26.1 (18.6) | 25 | tube (bent x3, radius x3) + 6 rod | 72 |
| 3 | Bare snaking lobed hourglass (no metal) | 24.2 | 27.8 | 24.6 (18.3) | 21 | tube (bent x7, radius x7, lobes m3) | 119 |
| 4 | Two-chamber hourglass + 4 wall rods | 23.8 | 25.5 | 14.9 (11.5) | 22 | tube (bent x7, radius x7, lobes m3) + 4 rod | 82 |
| 5 | Graded helical rod array (one rod x6) | 12.8 | 19.0 | 15.1 (10.3) | 22 | tube (bent x3, radius x3) + rod x6 | 9 |
| 6 | Twisted 2-lobe tube + 6 wall rods | 12.3 | 15.6 | 14.7 (12.0) | 23 | tube (bent x4, radius x4, lobes m2) + 6 rod | 12 |

## 1. Tapered spindle + 6 inclined wall rods

![Tapered spindle + 6 inclined wall rods](01_b8a0c83de640b129.png)

**Idea.** Radius swells from about 17 at the ends to about 32 mid-height, shrinking the 45-deg end cones that are blind near the ports; six wall rods at different heights and angles rise inward to tips at rho 0.46-0.71, each adding a quarter-wave line and a hot spot and breaking ring and mirror symmetry.

**Evidence (agent).** Objective 30.659 (nominal 37.59, jitter std 5.85, min 18.01). 33 modes, 27 tracked, 6 dark. localizable_3d 0.3759, precise 0.7139, ambiguous 0.5966, median 3D error 2.757 mm. Height fifths 0.161/0.463/0.334/0.481/0.29. Twins: other 0.425, ring 0.139, top-bottom 0.026. First solve 23.65; 67 climb calls kept 2 moves.

Objective 30.66 (nominal 37.59), 27 tracked lines, 176019 unknowns. Body scaled by 0.831: 126 mm long, radii 13.9-26.1 mm, centreline wander 2.4 mm, sharpest wall crease 13.9 mm; 2.0 mL of metal in 6 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.001 mL.

Tolerance copies: 16.1, 25.1, 26.7, 26.7, 15.3, 21.8.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 110.2321, "radius": [16.7547, 29.1901, 31.8519, 28.9812, 17.1127], "centre": [[0.0, 0.0], [2.0, 1.0], [3.0, -1.0], [1.0, 2.0], [0.0, 0.0]]}, "metal": [{"type": "rod", "a": [0.154, 1.116, 300.1425], "b": [0.3224, 0.4775, 301.8902], "ra": 2.9917, "rb": 2.0172}, {"type": "rod", "a": [0.2562, 1.0894, 62.0321], "b": [0.3888, 0.6365, 67.8127], "ra": 3.0696, "rb": 2.0144}, {"type": "rod", "a": [0.4018, 1.0908, 183.0955], "b": [0.6404, 0.4561, 169.7265], "ra": 3.0988, "rb": 1.9841}, {"type": "rod", "a": [0.5411, 1.0837, 239.5402], "b": [0.672, 0.7114, 247.4349], "ra": 3.0306, "rb": 2.0376}, {"type": "rod", "a": [0.5962, 1.1151, 22.0178], "b": [0.7803, 0.5577, 29.6131], "ra": 2.9793, "rb": 2.0106}, {"type": "rod", "a": [0.735, 1.0976, 132.5008], "b": [0.92, 0.5947, 120.1256], "ra": 2.9924, "rb": 1.965}]}
```

</details>

## 2. Straight tube + 6 inclined wall rods

![Straight tube + 6 inclined wall rods](02_1e15bc6d8c1a87c0.png)

**Idea.** The same rods in a nearly uniform, slightly bent round tube (radii 25.8-29.6): rods alone provide the extra lines and the symmetry breaking.

**Evidence (agent).** Objective 29.457 (nominal 32.08), most jitter-robust top design (std 3.423, min 23.16). 32 modes, 25 tracked, 7 dark. localizable_3d 0.3208, ambiguous 0.6402, median 3D error 2.86 mm. Height fifths 0.059/0.442/0.485/0.271/0.049: ends with large cones stay weak. First solve 14.868; 12-call climb kept 2 moves.

Objective 29.46 (nominal 32.08), 25 tracked lines, 197220 unknowns. Body scaled by 0.781: 136 mm long, radii 20.1-23.1 mm, centreline wander 1.7 mm, sharpest wall crease 20.1 mm; 3.0 mL of metal in 6 solids. Print check: overhang 25.5 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.002 mL.

Tolerance copies: 18.6, 25.7, 28.0, 21.6, 25.5, 37.3.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 111.462, "radius": [25.766, 28.3678, 29.5655], "centre": [[0.0, 0.0], [2.0, 1.0], [0.0, 2.0]]}, "metal": [{"type": "rod", "a": [0.0003, 1.0621, 338.9552], "b": [0.3749, 0.493, 300.5241], "ra": 3.2818, "rb": 2.756}, {"type": "rod", "a": [0.2575, 1.025, 25.3865], "b": [0.4525, 0.7077, 83.7868], "ra": 3.159, "rb": 2.0814}, {"type": "rod", "a": [0.3412, 1.1527, 136.6673], "b": [0.529, 0.4303, 168.6508], "ra": 2.7391, "rb": 1.5}, {"type": "rod", "a": [0.3401, 1.1107, 228.8765], "b": [0.8045, 0.8108, 276.3671], "ra": 3.1849, "rb": 1.5}, {"type": "rod", "a": [0.7503, 1.1363, 13.9641], "b": [0.9382, 0.7038, 42.3022], "ra": 3.1102, "rb": 2.8111}, {"type": "rod", "a": [0.8514, 1.0429, 100.9478], "b": [0.9165, 0.5177, 87.6785], "ra": 3.1096, "rb": 1.9355}]}
```

</details>

## 3. Bare snaking lobed hourglass (no metal)

![Bare snaking lobed hourglass (no metal)](03_6cb6c40ee21453a7.png)

**Idea.** Shape-only symmetry breaking: a 7-station waisted tube with twisted 3-lobe section. The body-only climb relaxed the waist and bent the axis strongly (wander 10.06 mm, lobes amp 0.17, twist 117 deg), so top and bottom modes differ.

**Evidence (agent).** Objective 24.218 (nominal 27.84, jitter std 5.066). 25 modes, 21 tracked, only 4 dark. localizable_3d 0.2784, ambiguous 0.7048, median 3D error 3.171 mm. Height fifths 0.211/0.404/0.277/0.182/0.143 (best bottom fifth); top-bottom twins 0.005. First solve 7.629 with 9 dark lines; 10-call climb kept 4 moves and was still improving.

Objective 24.22 (nominal 27.84), 21 tracked lines, 79341 unknowns. Body scaled by 0.688: 156 mm long, radii 13.0-26.7 mm, centreline wander 10.1 mm, sharpest wall crease 3.9 mm; 0.0 mL of metal in 0 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 30.2, 18.3, 23.3, 22.8, 28.9, 24.1.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 151.1474, "radius": [30.2012, 32.9238, 33.393, 25.3634, 22.0644, 28.5741, 27.3145], "centre": [[-0.5265, -5.1022], [6.7825, -5.3741], [-5.9822, 10.3908], [-4.0869, 0.4858], [-1.2701, -2.7932], [-3.8912, 1.0649], [-4.25, -16.6688]], "terms": [{"type": "lobes", "m": 3, "amp": 0.1695, "phase_deg": 17.0343, "twist_deg": 116.5744}]}, "metal": []}
```

</details>

## 4. Two-chamber hourglass + 4 wall rods

![Two-chamber hourglass + 4 wall rods](04_fbea4c34f1248265.png)

**Idea.** Unequal chambers joined by a neck (radius 16.2 vs 36.4 below and about 26 above) concentrate each mode in one chamber for larger shifts; two rods per chamber break the remaining symmetry and add lines.

**Evidence (agent).** Objective 23.848 (nominal 25.51, jitter std 3.299). 29 modes, 22 tracked, 7 dark. localizable_3d 0.2551, ambiguous 0.7187, median 3D error 3.339 mm; top singular value 155.8 MHz. Height fifths 0.07/0.433/0.367/0.053/0.077: both probes low (0.13, 0.187), upper chamber poorly seen. First solve 11.697.

Objective 23.85 (nominal 25.51), 22 tracked lines, 158949 unknowns. Body scaled by 0.722: 154 mm long, radii 11.9-28.8 mm, centreline wander 4.0 mm, sharpest wall crease 7.5 mm; 1.6 mL of metal in 4 solids. Print check: overhang 20.2 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.001 mL.

Tolerance copies: 17.2, 17.9, 11.5, 15.1, 15.1, 12.9.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 139.5169, "radius": [32.5413, 36.375, 29.9527, 16.1703, 24.8765, 26.8891, 25.8427], "centre": [[0.0, 0.0], [4.0, 2.0], [2.0, 5.0], [0.0, 3.0], [-3.0, 0.0], [-5.0, -3.0], [-2.0, -4.0]], "terms": [{"type": "lobes", "m": 3, "amp": 0.1134, "phase_deg": 19.9647, "twist_deg": 79.7651}]}, "metal": [{"type": "rod", "a": [0.1144, 1.1357, 79.3633], "b": [0.357, 0.3901, 41.6145], "ra": 2.7612, "rb": 2.0319}, {"type": "rod", "a": [0.0729, 1.0643, 221.2736], "b": [0.5032, 0.6358, 204.6719], "ra": 2.8976, "rb": 1.8998}, {"type": "rod", "a": [0.7051, 1.1315, 301.8082], "b": [0.6352, 0.5823, 300.6458], "ra": 3.368, "rb": 1.6511}, {"type": "rod", "a": [0.8513, 1.1753, 162.2923], "b": [0.9982, 0.5648, 138.8735], "ra": 2.6929, "rb": 2.177}]}
```

</details>

## 5. Graded helical rod array (one rod x6)

![Graded helical rod array (one rod x6)](05_4dacdcdda59f651f.png)

**Idea.** One wall rod repeated 6 times on a helix (dt 0.14, dphi 115 deg, drho -0.05) so successive rods reach further in and resonate lower: a 21-number way to spread rod lines in height and frequency.

**Evidence (agent).** Objective 12.795 (nominal 19.02), single solve: 31 modes, 22 tracked, 9 dark, localizable_3d 0.1902, ambiguous 0.7793, ring twins 0.169. In the spindle it scored 11.962 with the smallest jitter spread seen (std 1.235). Irregular 6-rod layouts did better as first solves (14.868, 23.65).

Objective 12.79 (nominal 19.02), 22 tracked lines, 162390 unknowns. Body scaled by 0.805: 127 mm long, radii 21.7-24.0 mm, centreline wander 1.7 mm, sharpest wall crease 21.7 mm; 1.6 mL of metal in 6 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.001 mL.

Tolerance copies: 17.2, 18.6, 17.3, 10.3, 12.6, 14.8.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 95.0, "radius": [27.0, 30.0, 28.0], "centre": [[0.0, 0.0], [2.0, 1.0], [0.0, 2.0]]}, "metal": [{"type": "rod", "a": [0.08, 1.3, 0.0], "b": [0.28, 0.75, 0.0], "ra": 3.0, "rb": 2.0, "repeat": {"n": 6, "dt": 0.14, "dphi": 115.0, "drho": -0.05}}]}
```

</details>

## 6. Twisted 2-lobe tube + 6 wall rods

![Twisted 2-lobe tube + 6 wall rods](06_a30bad71ceb5af93.png)

**Idea.** Body chirality (m=2 lobes, amp 0.2, twist 200 deg, bent axis) plus the six wall rods, to test whether two kinds of symmetry breaking add up.

**Evidence (agent).** Objective 12.299 (nominal 15.57), single solve: 30 modes, 23 tracked, 7 dark, localizable_3d 0.1557, ambiguous 0.8182; height fifths 0.007/0.215/0.197/0.109/0.105. Same rods in the straight tube: 14.868; bare twisted tube: 6.086 (ambiguous 0.9321). Rods help, lobes on top did not.

Objective 12.30 (nominal 15.57), 23 tracked lines, 176358 unknowns. Body scaled by 0.842: 134 mm long, radii 13.5-30.9 mm, centreline wander 4.0 mm, sharpest wall crease 4.9 mm; 1.9 mL of metal in 6 solids. Print check: overhang 13.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.001 mL.

Tolerance copies: 17.3, 15.2, 12.6, 16.1, 14.9, 12.0.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 100.0, "radius": [20.0, 27.0, 31.0, 23.0], "centre": [[0.0, 0.0], [3.0, 2.0], [0.0, 5.0], [-4.0, 2.0]], "terms": [{"type": "lobes", "m": 2, "amp": 0.2, "phase_deg": 0.0, "twist_deg": 200.0}]}, "metal": [{"type": "rod", "a": [0.04, 1.1, 300.0], "b": [0.27, 0.5, 300.0], "ra": 3.0, "rb": 2.0}, {"type": "rod", "a": [0.2, 1.1, 60.0], "b": [0.37, 0.65, 70.0], "ra": 3.0, "rb": 2.0}, {"type": "rod", "a": [0.36, 1.1, 180.0], "b": [0.6, 0.45, 170.0], "ra": 3.0, "rb": 2.0}, {"type": "rod", "a": [0.52, 1.1, 240.0], "b": [0.67, 0.7, 250.0], "ra": 3.0, "rb": 2.0}, {"type": "rod", "a": [0.62, 1.1, 20.0], "b": [0.82, 0.55, 30.0], "ra": 3.0, "rb": 2.0}, {"type": "rod", "a": [0.78, 1.1, 130.0], "b": [0.96, 0.6, 120.0], "ra": 3.0, "rb": 2.0}]}
```

</details>
