# Free exploration: F1_finish_finish_s0_8bf6309d_all_c250_07b1a61c_body_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod | 47.3 | 50.2 | 38.2 (22.3) | 27 | tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod | 29 |

## 1. tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod

![tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod](01_d7d1f2cdc00cdbd4.png)

Objective 47.33 (nominal 50.21), 27 tracked lines, 221934 unknowns. Body scaled by 0.862: 137 mm long, radii 13.3-31.6 mm, centreline wander 3.7 mm, sharpest wall crease 1.9 mm; 5.9 mL of metal in 1 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 36.0, 37.2, 44.3, 39.8, 34.9, 22.3, 35.7, 40.9, 45.9, 45.0.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 92.0329, "radius": [30.1055, 28.9607, 23.5056, 19.2466], "centre": [[2.5155, 1.9285], [4.5722, -2.7957], [3.2471, 6.4663], [3.7682, 4.3513]], "terms": [{"type": "lobes", "m": 3, "amp": 0.1431, "phase_deg": 19.6113, "twist_deg": 240.8211}, {"type": "lobes", "m": 2, "amp": 0.083, "phase_deg": 33.3943, "twist_deg": -69.7691}]}, "metal": [{"type": "rod", "a": [-0.1571, 0.597, 183.7444], "b": [0.947, 0.2208, 333.7498], "ra": 5.3524, "rb": 3.6573}]}
```

</details>
