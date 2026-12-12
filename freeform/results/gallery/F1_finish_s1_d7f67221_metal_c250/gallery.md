# Free exploration: F1_finish_s1_d7f67221_metal_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (radius x2) + 8 rod | 50.9 | 55.5 | 40.7 (35.3) | 34 | tube (radius x2) + 8 rod | 111 |

## 1. tube (radius x2) + 8 rod

![tube (radius x2) + 8 rod](01_d8a3262a6d8a8623.png)

Objective 50.90 (nominal 55.55), 34 tracked lines, 361413 unknowns. Body scaled by 0.983: 141 mm long, radii 22.4-23.7 mm, centreline wander 0.0 mm, sharpest wall crease 22.4 mm; 24.0 mL of metal in 8 solids. Print check: overhang 16.0 mm2 (wall 3.8 mm2), air trapped 0.002 mL, not draining 0.002 mL.

Tolerance copies: 39.9, 43.8, 36.8, 46.0, 36.4, 38.0, failed, 47.5, 42.5, 35.3.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.2859, "radius": [24.095, 22.7686]}, "metal": [{"type": "rod", "a": [-0.2084, 0.5047, 336.4477], "b": [0.5255, 0.5788, 8.6257], "ra": 4.6484, "rb": 3.5038}, {"type": "rod", "a": [1.2105, 0.5954, 62.7109], "b": [0.4781, 0.6439, 36.5195], "ra": 4.5977, "rb": 3.336}, {"type": "rod", "a": [-0.2144, 0.4, 109.0413], "b": [0.6235, 0.5734, 108.6859], "ra": 4.9222, "rb": 3.7579}, {"type": "rod", "a": [1.3551, 0.4548, 147.5388], "b": [0.5488, 0.4858, 130.7007], "ra": 4.8583, "rb": 3.762}, {"type": "rod", "a": [-0.2063, 0.6577, 181.3301], "b": [0.4325, 0.6846, 184.0904], "ra": 4.5784, "rb": 3.549}, {"type": "rod", "a": [1.3987, 0.3271, 215.5623], "b": [0.2244, 0.4101, 247.6059], "ra": 4.9226, "rb": 3.7343}, {"type": "rod", "a": [-0.3723, 0.4703, 251.7069], "b": [0.582, 0.4546, 237.0273], "ra": 5.0001, "rb": 3.5562}, {"type": "rod", "a": [1.3748, 0.6268, 319.5731], "b": [0.6348, 0.5463, 307.3651], "ra": 4.1579, "rb": 3.4463}]}
```

</details>
