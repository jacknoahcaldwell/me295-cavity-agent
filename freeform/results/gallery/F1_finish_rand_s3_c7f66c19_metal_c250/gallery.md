# Free exploration: F1_finish_rand_s3_c7f66c19_metal_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x4) + 2 rod, rod x5, plate x2 | 44.1 | 45.0 | 39.4 (34.6) | 31 | tube (bent x4) + 2 rod, rod x5, plate x2 | 1 |

## 1. tube (bent x4) + 2 rod, rod x5, plate x2

![tube (bent x4) + 2 rod, rod x5, plate x2](01_c7f66c19e54ba2c8.png)

Objective 44.09 (nominal 44.96), 31 tracked lines, 240144 unknowns. Body scaled by 0.704: 137 mm long, radii 23.6-23.6 mm, centreline wander 12.2 mm, sharpest wall crease 23.6 mm; 23.9 mL of metal in 9 solids. Print check: overhang 8.0 mm2 (wall 2.2 mm2), air trapped 0.001 mL, not draining 0.015 mL.

Tolerance copies: 39.3, 42.3, 44.2, 42.1, failed, 39.9, 34.6, 35.4, failed, 37.6.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 118.8454, "radius": 33.4886, "centre": [[0.7676, -0.6393], [2.2057, -7.1677], [9.6231, -15.727], [10.6105, -13.5364]]}, "metal": [{"type": "rod", "a": [0.8346, 0.5635, 344.2623], "b": [0.695, 0.6116, 358.9813], "ra": 2.5414, "rb": 2.6038}, {"type": "rod", "a": [0.0874, 0.6879, 278.6333], "b": [0.5399, 0.8066, 247.6009], "ra": 3.6267, "rb": 3.7892}, {"type": "rod", "a": [0.094, 0.5436, 234.5994], "b": [0.7084, 0.5635, 216.3101], "ra": 4.6258, "rb": 4.8694, "repeat": {"n": 5, "dt": -0.0849, "dphi": -80.4256}}, {"type": "plate", "a": [0.0821, 1.0639, 216.5899], "b": [0.3394, 1.1341, 167.1604], "width": 11.1151, "thick": 5.6818, "roll_deg": 1.9752, "repeat": {"n": 2, "dt": -0.1478, "dphi": -20.5801}}]}
```

</details>
