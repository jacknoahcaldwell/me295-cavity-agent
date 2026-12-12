# Free exploration: F1_finish_s1_d7f67221_body_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (radius x2) + 8 rod | 48.9 | 51.6 | 41.3 (32.8) | 33 | tube (radius x2) + 8 rod | 46 |

## 1. tube (radius x2) + 8 rod

![tube (radius x2) + 8 rod](01_16ddac12e2e43a28.png)

Objective 48.88 (nominal 51.59), 33 tracked lines, 365619 unknowns. Body scaled by 0.963: 143 mm long, radii 21.2-24.4 mm, centreline wander 0.0 mm, sharpest wall crease 21.2 mm; 24.9 mL of metal in 8 solids. Print check: overhang 14.0 mm2 (wall 3.2 mm2), air trapped 0.002 mL, not draining 0.002 mL.

Tolerance copies: 39.5, 48.0, 40.3, 41.6, 39.9, 42.9, 32.8, 43.3, failed, 43.3.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 94.2693, "radius": [25.3825, 22.0472]}, "metal": [{"type": "rod", "a": [-0.247, 0.4895, 337.3742], "b": [0.5512, 0.5595, 9.2052], "ra": 4.6835, "rb": 3.5953}, {"type": "rod", "a": [1.2384, 0.5951, 62.4662], "b": [0.4548, 0.6294, 39.3348], "ra": 4.641, "rb": 3.2826}, {"type": "rod", "a": [-0.1983, 0.4045, 106.0882], "b": [0.6223, 0.591, 108.6949], "ra": 4.9539, "rb": 3.8304}, {"type": "rod", "a": [1.3691, 0.4666, 141.277], "b": [0.5667, 0.5015, 128.5887], "ra": 4.7599, "rb": 3.7189}, {"type": "rod", "a": [-0.2086, 0.6508, 183.855], "b": [0.4361, 0.6653, 180.1899], "ra": 4.6657, "rb": 3.5542}, {"type": "rod", "a": [1.3592, 0.3228, 212.0462], "b": [0.1989, 0.4059, 243.0915], "ra": 5.0094, "rb": 3.7123}, {"type": "rod", "a": [-0.386, 0.4663, 254.6115], "b": [0.5924, 0.4645, 247.0727], "ra": 4.9495, "rb": 3.5009}, {"type": "rod", "a": [1.3739, 0.637, 318.7564], "b": [0.6193, 0.5604, 305.6681], "ra": 4.1523, "rb": 3.4535}]}
```

</details>
