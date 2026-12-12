# Free exploration: F1_rand_s0

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 120 of 120 solver calls used, 114 designs solved, 42 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 6 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (radius x3, dimple, dimple) + 2 bump, 2 plate, plate x5 | 37.1 | 44.2 | 29.2 (23.9) | 29 | tube (radius x3, dimple, dimple) + 2 bump, 2 plate, plate x5 | 117 |

## 1. tube (radius x3, dimple, dimple) + 2 bump, 2 plate, plate x5

![tube (radius x3, dimple, dimple) + 2 bump, 2 plate, plate x5](01_4737873cabba275a.png)

Objective 37.08 (nominal 44.21), 29 tracked lines, 69210 unknowns. Body scaled by 0.965: 115 mm long, radii 17.6-31.6 mm, centreline wander 0.0 mm, sharpest wall crease 10.4 mm; 6.8 mL of metal in 9 solids. Print check: overhang 25.0 mm2 (wall 0.8 mm2), air trapped 0.002 mL, not draining 0.003 mL.

Tolerance copies: failed, 30.5, 33.3, 31.5, 26.7, 23.9.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 66.8215, "radius": [24.7154, 30.9479, 21.0565], "terms": [{"type": "dimple", "t": 0.8346, "phi_deg": 343.0112, "depth": 0.241, "size_t": 0.1727, "size_deg": 78.5236}, {"type": "dimple", "t": 0.4779, "phi_deg": 34.7194, "depth": -0.0799, "size_t": 0.1728, "size_deg": 51.7904}]}, "metal": [{"type": "bump", "c": [0.295, 0.9673, 226.7418], "r": 4.0573}, {"type": "plate", "a": [0.411, 1.1069, 30.8482], "b": [0.8602, 1.0951, 26.6653], "width": 21.9916, "thick": 5.0592, "roll_deg": 179.8221}, {"type": "plate", "a": [0.1323, 1.0668, 213.1428], "b": [0.7457, 1.0612, 324.1282], "width": 4.9595, "thick": 3.4097, "roll_deg": 51.5794, "repeat": {"n": 5, "dt": 0.1217, "dphi": -51.8018}}, {"type": "plate", "a": [0.2526, 1.1082, 38.628], "b": [0.4514, 1.1037, 34.9369], "width": 26.0548, "thick": 4.0677, "roll_deg": 1.6206}, {"type": "bump", "c": [0.1642, 0.973, 101.6906], "r": 6.1096}]}
```

</details>
