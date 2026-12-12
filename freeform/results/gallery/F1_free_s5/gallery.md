# Free exploration: F1_free_s5

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 115 of 120 solver calls used, 115 designs solved, 12 structures tried, cost $13.35.

**Agent's summary.** Explored 12 structures in 115 of 120 calls (5 more failed in the kernel or mesher, uncharged). The objective is 100 x localizable_3d (share of blob positions located uniquely and precisely in 3D), averaged over 16 jitter draws; ambiguity (twins) was the main loss everywhere. Body-only shapes (chiral bent lobed tube 5.05, irregular grid potato 4.61) left about 90 percent of positions ambiguous. Metal posts were the decisive lever on a round tube: 1 skew post 15.84, 2 posts 25.67, 3 posts 31.09, 4 long posts 40.01 on the first solve, 5 posts 29.99 and 35.00, 6 posts 27.55. A 20-call climb took the 4-post forest to 43.88 (nominal 47.56, 29 of 33 windows tracked, localizable 0.476, ambiguous 0.403, median 3D error 2.71 mm), the round best 8a11d1ffc755094f. The same kind of post forest in a twisted three-lobed body reached 39.09 after a 15-call climb (most robust, jitter min 35.0); four asymmetric cantilever plate fins reached 34.30 (13.56 when the fins sat in matched 180-degree pairs). A staircase of long stubs gave 31.12. Adding two r=6 mm wall bumps to the best left it at 43.69. 37 further climb calls from the best (25 on all numbers, 12 on the body only), 12 on the bump positions and a smaller-bump variant (31.26) found nothing higher.

**Lessons.** 1) The score is 100 x localizable_3d averaged over 16 jitter draws; twins dominated the loss, then imprecision. 2) Inner conductors were the decisive lever: posts add TEM-like lines (25-27 modes in band without metal, 29 with one post, 34-38 with four) whose fields concentrate around them, so each post makes its neighbourhood localizable; body shape alone stayed near 5. 3) Only long posts or stubs help: short stubs resonate below the band (the 5-post set with two short stubs stayed at 33 modes, like 3 posts). 4) There is an optimum near 4 posts and about 34 modes: more metal crowds the spectrum, and lines within about 2-2.5 linewidths of a neighbour or near -20 dB are lost under jitter (a 5th long post gave nominal 45.62 but mean 35.0; 6 posts 27.55 with 14 dark lines). 5) Any near-symmetric metal layout creates same-height ring twins (fins in 180-degree pairs: ring twins 0.415, score 13.56); stagger angles and lengths. 6) The objective is extremely rugged: changes of about 1 percent in radii, or bumps of r=4.5 instead of 6 mm (31.26 vs 43.69), moved it by 5-12 points, so climbs accepted only 2/20, 2/15, 1/15, 0/25, 0/12 and 0/12 moves; structural choices mattered far more than tuning. 7) Still weak in every post design: the end zones (t<0.08 and t>0.92 below 3 sigma, bottom fifth 0.13-0.26). Next I would choose post lengths so their TEM ladders fall into gaps of the cavity spectrum (more isolation margin), try posts in a bent-axis body, put stub tips near the end caps while keeping the line count near 34, and restrict climbs to one or two numbers.

Decision check: PASS

Print-tolerance copies: every dimension moved by about 0.15 mm, 6 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | Four-post forest in a round tube | 43.9 | 47.6 | 32.9 (30.1) | 29 | tube (radius x3) + 4 rod | 19 |
| 2 | Four posts in a twisted three-lobed body | 39.1 | 42.7 | 30.7 (25.3) | 30 | tube (radius x3, lobes m3) + 4 rod | 38 |
| 3 | Asymmetric cantilever fins | 34.3 | 38.4 | 30.9 (25.5) | 27 | tube (radius x3) + 4 plate | 62 |
| 4 | Single skew post | 15.8 | 22.3 | 16.4 (10.1) | 20 | tube (radius x3) + 1 rod | 3 |
| 5 | Chiral bent tube without metal | 5.1 | 9.3 | 5.8 (2.2) | 20 | tube (bent x4, radius x4, lobes m2) | 1 |
| 6 | Irregular potato grid without metal | 4.6 | 7.5 | 5.0 (2.1) | 20 | grid 5x8 | 2 |

## 1. Four-post forest in a round tube

![Four-post forest in a round tube](01_8a11d1ffc755094f.png)

**Idea.** Four metal posts in a plain round tube: two hang from the top cap down to t~0.24, one rises from the bottom almost to the top cap (t~0.95) and one branches off it toward the axis. Each post is an extra inner conductor that pulls a ladder of TEM-like (coax and quarter-wave stub) resonances into the 2-6 GHz band. Their field is concentrated around the post and varies along it, so every region near a post has lines that shift strongly with the blob, and the posts break the rotational symmetry of the tube.

**Evidence (agent).** Objective 43.88 (nominal 47.56; jitter p10 41.09, min 31.98). 34 modes in band, 33 windows, 29 tracked, 4 dark, 0 crowded. localizable_3d 0.476, ambiguous 0.403 (twins: same-height ring 0.076, top-bottom 0.005, left-right 0.002, other 0.32), imprecise 0.345, median 3D error 2.71 mm. Weak or blind: axial zones t<0.08 and t>0.92 below 3 sigma, bottom fifth 0.257, top fifth 0.353, 240-300 deg sector 0.311. Reached from 40.01 (first solve e6024c5d9d70f5ea) by a 20-call climb with 2 accepted moves.

Objective 43.88 (nominal 47.56), 29 tracked lines, 242220 unknowns. Body scaled by 0.907: 133 mm long, radii 21.1-24.3 mm, centreline wander 0.0 mm, sharpest wall crease 21.1 mm; 16.4 mL of metal in 4 solids. Print check: overhang 6.0 mm2 (wall 2.8 mm2), air trapped 0.001 mL, not draining 0.002 mL.

Tolerance copies: 35.2, 36.0, failed, 30.1, 31.8, 31.2.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.2654, "radius": [23.2298, 26.8387, 26.5167]}, "metal": [{"type": "rod", "a": [0.2362, 0.7215, 345.5485], "b": [0.9927, 0.6783, 85.4306], "ra": 4.6157, "rb": 3.9889}, {"type": "rod", "a": [0.118, 0.6939, 171.6472], "b": [0.7661, 0.2368, 278.0764], "ra": 4.7363, "rb": 2.8614}, {"type": "rod", "a": [1.2031, 0.5203, 296.2075], "b": [0.2358, 0.2876, 329.1897], "ra": 5.1864, "rb": 2.3706}, {"type": "rod", "a": [-0.1483, 0.487, 168.2121], "b": [0.9516, 0.6089, 186.6088], "ra": 5.1206, "rb": 3.9831}]}
```

</details>

## 2. Four posts in a twisted three-lobed body

![Four posts in a twisted three-lobed body](02_71074920173461a6.png)

**Idea.** The same post-forest idea in a tube whose cross-section has three lobes twisted by 100 deg along the height, so that the wall itself also breaks the azimuthal symmetry that leaves same-height ring twins in a round tube.

**Evidence (agent).** Objective 39.09 (nominal 42.73; jitter min 35.0, std 3.16, the most robust post design). 35 modes, 30 tracked, 5 dark, 0 crowded. localizable_3d 0.427, ambiguous 0.449 (ring twins 0.091), imprecise 0.397; bottom fifth 0.18, top fifth 0.245. Transplanting the climbed round-tube posts gave 34.47 and a 15-call climb raised it to 39.09. With 3 posts the lobed body scored 30.65 against 31.09 in the round tube: the lobes added robustness, not localizability.

Objective 39.09 (nominal 42.73), 30 tracked lines, 241452 unknowns. Body scaled by 0.924: 136 mm long, radii 17.3-27.2 mm, centreline wander 0.0 mm, sharpest wall crease 6.4 mm; 15.4 mL of metal in 4 solids. Print check: overhang 8.5 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.004 mL.

Tolerance copies: 35.0, 25.3, 30.3, 28.6, 30.9, 33.9.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 88.2636, "radius": [21.0533, 26.5265, 26.3464], "terms": [{"type": "lobes", "m": 3, "amp": 0.111, "phase_deg": 64.2903, "twist_deg": 143.8888}]}, "metal": [{"type": "rod", "a": [0.3502, 0.7894, 356.7647], "b": [0.9354, 0.6533, 27.8461], "ra": 4.6092, "rb": 3.7048}, {"type": "rod", "a": [0.2528, 0.58, 216.1858], "b": [0.8284, 0.1738, 294.5285], "ra": 5.5201, "rb": 3.0077}, {"type": "rod", "a": [1.3645, 0.6355, 267.455], "b": [0.4239, 0.2059, 307.7369], "ra": 5.3245, "rb": 2.7389}, {"type": "rod", "a": [-0.2653, 0.6052, 174.3522], "b": [0.8954, 0.6441, 155.0911], "ra": 4.6882, "rb": 3.7393}]}
```

</details>

## 3. Asymmetric cantilever fins

![Asymmetric cantilever fins](03_d7181510a696cc86.png)

**Idea.** Four flat metal plates (9-12 mm wide, 3 mm thick) leave the side wall near one end and reach diagonally inward, two from the top and two from the bottom, acting as plate-shaped stubs with strong fields at their tips and edges. Angles, tip heights and widths are staggered so that no rotation maps one fin onto another.

**Evidence (agent).** Objective 34.30 (nominal 38.43; jitter min 28.33). 33 modes, 27 tracked, 5 dark, 1 crowded. localizable_3d 0.384, ambiguous 0.533 (ring twins 0.106), imprecise 0.385; bottom fifth 0.137, top fifth 0.156. The first version with fins in matched pairs 180 deg apart (near two-fold symmetry) scored 13.56 with same-height ring twins 0.415; breaking that symmetry gave 34.23; a 15-call climb added only 0.07.

Objective 34.30 (nominal 38.43), 27 tracked lines, 71229 unknowns. Body scaled by 0.888: 130 mm long, radii 21.3-23.9 mm, centreline wander 0.0 mm, sharpest wall crease 21.3 mm; 6.8 mL of metal in 4 solids. Print check: overhang 19.8 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.001 mL.

Tolerance copies: 38.8, 32.7, 32.2, 29.4, 25.5, 27.0.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 88.9984, "radius": [23.9948, 27.0441, 26.1737]}, "metal": [{"type": "plate", "a": [0.9741, 0.9974, 14.9733], "b": [0.176, 0.3011, 42.7252], "width": 10.1213, "thick": 3.0, "roll_deg": 179.9884}, {"type": "plate", "a": [0.0316, 0.9881, 98.8203], "b": [0.8639, 0.4036, 121.7197], "width": 10.8858, "thick": 3.0, "roll_deg": 30.7028}, {"type": "plate", "a": [0.9514, 0.9993, 214.467], "b": [0.417, 0.3598, 229.5709], "width": 8.7038, "thick": 3.0225, "roll_deg": 60.1749}, {"type": "plate", "a": [0.0447, 1.001, 297.5193], "b": [0.6548, 0.2892, 322.514], "width": 12.1728, "thick": 3.0, "roll_deg": 15.9975}]}
```

</details>

## 4. Single skew post

![Single skew post](04_bf6671cd369d5530.png)

**Idea.** One tilted post from the bottom cap to the top cap of a round tube: the minimal inner conductor, adding one TEM-like ladder of lines and breaking the rotational symmetry.

**Evidence (agent).** Objective 15.84 (nominal 22.33; jitter min 1.9, std 6.5). 29 modes in band against 25-27 without metal, 20 tracked, 6 dark, 2 crowded. localizable_3d 0.223 against 0.093 without metal; the end fifths became localizable (bottom 0.201, top 0.257) but same-height ring twins rose to 0.239. Post-count series on the same tube: 1 post 15.84, 2 posts 25.67, 3 posts 31.09, 4 long posts 40.01, 5 posts 29.99, 6 posts 27.55 (47 modes, 14 dark, 4 crowded).

Objective 15.84 (nominal 22.33), 20 tracked lines, 103806 unknowns. Body scaled by 0.886: 127 mm long, radii 23.0-23.9 mm, centreline wander 0.0 mm, sharpest wall crease 23.0 mm; 6.4 mL of metal in 1 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 17.0, 14.2, 19.7, 18.6, 10.1, 18.8.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 85.0, "radius": [26.0, 27.0, 26.0]}, "metal": [{"type": "rod", "a": [0.0, 0.55, 20.0], "b": [1.0, 0.45, 140.0], "ra": 5.0, "rb": 4.5}]}
```

</details>

## 5. Chiral bent tube without metal

![Chiral bent tube without metal](05_045b2ed66a8b3e0c.png)

**Idea.** Break every symmetry with the wall alone: a bent axis (four centre offsets), four radii and two lobes twisted by 150 deg along the height.

**Evidence (agent).** Objective 5.05 (nominal 9.3; jitter min 0.4). 25 modes, 20 tracked, 5 dark. localizable_3d 0.093, ambiguous 0.894 (other 0.671, same-height ring 0.164), imprecise 0.424; bottom fifth 0.006; axial zones t<0.08 and t>0.92 blind. Symmetry breaking alone does not make up for the small shifts of about 20 tracked cavity lines.

Objective 5.05 (nominal 9.3), 20 tracked lines, 49662 unknowns. Body scaled by 0.860: 133 mm long, radii 17.8-27.4 mm, centreline wander 6.0 mm, sharpest wall crease 8.7 mm; 0.0 mL of metal in 0 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 6.5, 2.2, 9.4, 5.3, 6.0, 5.2.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.0, "radius": [25.0, 29.0, 23.0, 27.0], "centre": [[0.0, 0.0], [4.0, 1.0], [6.0, 4.0], [2.0, 6.0]], "terms": [{"type": "lobes", "m": 2, "amp": 0.12, "phase_deg": 10.0, "twist_deg": 150.0}]}, "metal": []}
```

</details>

## 6. Irregular potato grid without metal

![Irregular potato grid without metal](06_637cefc14d2ecfb0.png)

**Idea.** A generic chaotic body: 5 stations of 8 irregular radii with wandering centres, aiming at level repulsion and decorrelated mode patterns without any metal.

**Evidence (agent).** Objective 4.61 (nominal 7.52). 27 modes, 26 windows, 20 tracked, 6 dark. localizable_3d 0.075, ambiguous 0.913 with top-bottom mirror twins 0.231 (both ends narrow and alike); bottom and top fifths 0.006. Lowest of all concepts.

Objective 4.61 (nominal 7.52), 20 tracked lines, 46305 unknowns. Body scaled by 0.887: 130 mm long, radii 16.7-27.6 mm, centreline wander 4.8 mm, sharpest wall crease 6.1 mm; 0.0 mL of metal in 0 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 7.2, 7.6, 2.6, 5.2, 5.4, 2.1.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.0, "stations": [{"c": [0.0, 0.0], "r": [22.0, 24.0, 26.0, 25.0, 23.0, 21.0, 20.0, 21.0]}, {"c": [3.0, 1.0], "r": [27.0, 30.0, 28.0, 25.0, 24.0, 26.0, 29.0, 28.0]}, {"c": [5.0, -2.0], "r": [30.0, 26.0, 22.0, 24.0, 29.0, 31.0, 27.0, 26.0]}, {"c": [2.0, -4.0], "r": [25.0, 28.0, 31.0, 29.0, 24.0, 22.0, 23.0, 24.0]}, {"c": [-1.0, -2.0], "r": [20.0, 21.0, 23.0, 24.0, 22.0, 20.0, 19.0, 19.0]}]}, "metal": []}
```

</details>
