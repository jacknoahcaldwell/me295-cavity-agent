# Free exploration: F1_finish_s4_b8a0c83d_metal_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x5, radius x5) + 6 rod | 39.9 | 44.8 | 20.4 (12.4) | 27 | tube (bent x5, radius x5) + 6 rod | 241 |

## 1. tube (bent x5, radius x5) + 6 rod

![tube (bent x5, radius x5) + 6 rod](01_fdb80a567477ba75.png)

Objective 39.92 (nominal 44.83), 27 tracked lines, 171531 unknowns. Body scaled by 0.831: 126 mm long, radii 13.9-26.1 mm, centreline wander 2.4 mm, sharpest wall crease 13.9 mm; 2.0 mL of metal in 6 solids. Print check: overhang 21.5 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 23.3, 26.9, 15.0, 25.6, 24.4, 12.4, 19.1, 13.2, 22.4, 21.8.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 110.2321, "radius": [16.7547, 29.1901, 31.8519, 28.9812, 17.1127], "centre": [[0.0, 0.0], [2.0, 1.0], [3.0, -1.0], [1.0, 2.0], [0.0, 0.0]]}, "metal": [{"type": "rod", "a": [0.1673, 1.1045, 298.22], "b": [0.3073, 0.5006, 306.429], "ra": 3.0513, "rb": 2.0001}, {"type": "rod", "a": [0.2926, 1.1021, 62.5932], "b": [0.3443, 0.6283, 69.2183], "ra": 3.133, "rb": 1.9984}, {"type": "rod", "a": [0.4231, 1.0858, 180.3226], "b": [0.6666, 0.4665, 166.3678], "ra": 3.1414, "rb": 2.009}, {"type": "rod", "a": [0.5266, 1.0901, 241.9627], "b": [0.6463, 0.7009, 246.2017], "ra": 2.9804, "rb": 2.0473}, {"type": "rod", "a": [0.616, 1.1239, 24.6892], "b": [0.782, 0.5501, 27.5759], "ra": 2.9645, "rb": 2.0272}, {"type": "rod", "a": [0.7221, 1.0744, 129.2778], "b": [0.9104, 0.5968, 123.2089], "ra": 3.0361, "rb": 1.9042}]}
```

</details>
