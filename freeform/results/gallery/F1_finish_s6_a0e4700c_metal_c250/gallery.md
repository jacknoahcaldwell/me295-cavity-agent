# Free exploration: F1_finish_s6_a0e4700c_metal_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x4, radius x4, lobes m1, lobes m3) + 3 rod | 42.7 | 44.0 | 36.1 (30.5) | 26 | tube (bent x4, radius x4, lobes m1, lobes m3) + 3 rod | 177 |

## 1. tube (bent x4, radius x4, lobes m1, lobes m3) + 3 rod

![tube (bent x4, radius x4, lobes m1, lobes m3) + 3 rod](01_9bea6610286264af.png)

Objective 42.70 (nominal 43.96), 26 tracked lines, 136152 unknowns. Body scaled by 0.964: 135 mm long, radii 13.1-30.7 mm, centreline wander 8.1 mm, sharpest wall crease 4.1 mm; 1.2 mL of metal in 3 solids. Print check: overhang 26.2 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.001 mL.

Tolerance copies: 35.5, 36.9, 40.4, 32.9, 37.5, 42.6, 30.5, 34.7, 32.2, 38.0.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 85.8314, "radius": [20.2279, 24.9424, 25.3384, 18.3373], "centre": [[0.1443, -0.6349], [5.7282, 5.3229], [1.6054, 7.7415], [-3.2107, 1.873]], "terms": [{"type": "lobes", "m": 1, "amp": 0.1526, "phase_deg": 3.2723, "twist_deg": 224.5641}, {"type": "lobes", "m": 3, "amp": 0.1091, "phase_deg": 27.2188, "twist_deg": -171.6961}]}, "metal": [{"type": "rod", "a": [0.2373, 1.125, 347.5377], "b": [0.4525, 0.4455, 354.9595], "ra": 2.6477, "rb": 2.3685}, {"type": "rod", "a": [0.434, 1.1067, 149.918], "b": [0.4904, 0.485, 154.0452], "ra": 2.8238, "rb": 2.1008}, {"type": "rod", "a": [0.5041, 1.0749, 226.552], "b": [0.9495, 0.3733, 213.7078], "ra": 2.7177, "rb": 1.6883}]}
```

</details>
