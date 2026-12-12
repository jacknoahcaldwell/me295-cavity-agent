# Free exploration: F1_finish_s1_d7f67221_all_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (radius x2) + 8 rod | 53.6 | 57.8 | 46.3 (41.7) | 34 | tube (radius x2) + 8 rod | 204 |

## 1. tube (radius x2) + 8 rod

![tube (radius x2) + 8 rod](01_0930334262da4b1a.png)

Objective 53.57 (nominal 57.78), 34 tracked lines, 364626 unknowns. Body scaled by 0.974: 141 mm long, radii 23.1-23.2 mm, centreline wander 0.0 mm, sharpest wall crease 23.1 mm; 25.0 mL of metal in 8 solids. Print check: overhang 16.8 mm2 (wall 4.2 mm2), air trapped 0.002 mL, not draining 0.001 mL.

Tolerance copies: 50.0, 47.7, 51.8, 43.8, 51.1, 43.7, 46.8, 43.4, 42.6, 41.7.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.854, "radius": [23.8319, 23.6802]}, "metal": [{"type": "rod", "a": [-0.2158, 0.4959, 333.831], "b": [0.5675, 0.5473, 0.1252], "ra": 4.7326, "rb": 3.7218}, {"type": "rod", "a": [1.241, 0.5546, 57.1934], "b": [0.4434, 0.6277, 23.0692], "ra": 4.6299, "rb": 3.3339}, {"type": "rod", "a": [-0.1385, 0.4102, 102.8224], "b": [0.5873, 0.5902, 106.5456], "ra": 5.0669, "rb": 3.8247}, {"type": "rod", "a": [1.3633, 0.4765, 128.1576], "b": [0.5482, 0.474, 126.2016], "ra": 4.6672, "rb": 3.6662}, {"type": "rod", "a": [-0.2102, 0.6457, 178.8407], "b": [0.4298, 0.6913, 175.7413], "ra": 4.6954, "rb": 3.7404}, {"type": "rod", "a": [1.3935, 0.3106, 219.7592], "b": [0.2061, 0.3657, 243.2792], "ra": 5.227, "rb": 3.71}, {"type": "rod", "a": [-0.4214, 0.4553, 253.4939], "b": [0.6044, 0.4521, 241.6974], "ra": 4.8854, "rb": 3.512}, {"type": "rod", "a": [1.3962, 0.6469, 320.3402], "b": [0.6651, 0.5837, 301.1079], "ra": 4.1622, "rb": 3.4101}]}
```

</details>
