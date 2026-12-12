# Free exploration: F1_finish_rand_s4_ddea63e3_metal_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x2, lobes m3, lobes m3) + 1 plate | 44.6 | 45.1 | 38.8 (34.4) | 25 | tube (bent x2, lobes m3, lobes m3) + 1 plate | 168 |

## 1. tube (bent x2, lobes m3, lobes m3) + 1 plate

![tube (bent x2, lobes m3, lobes m3) + 1 plate](01_4db1c057d38e71b6.png)

Objective 44.62 (nominal 45.08), 25 tracked lines, 172950 unknowns. Body scaled by 0.795: 142 mm long, radii 13.2-30.0 mm, centreline wander 24.1 mm, sharpest wall crease 1.4 mm; 1.3 mL of metal in 1 solids. Print check: overhang 3.2 mm2 (wall 1.5 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 41.4, 39.8, 40.8, 39.2, 38.3, 38.4, 39.2, 35.1, 41.5, 34.4.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 100.112, "radius": 27.2127, "centre": [[13.4485, -9.2078], [-15.012, 1.1336]], "terms": [{"type": "lobes", "m": 3, "amp": 0.2458, "phase_deg": 352.3573, "twist_deg": 219.7405}, {"type": "lobes", "m": 3, "amp": 0.1447, "phase_deg": 72.5486, "twist_deg": 23.5221}]}, "metal": [{"type": "plate", "a": [0.4289, 1.1521, 173.7409], "b": [1.1343, 0.8951, 335.7348], "width": 4.77, "thick": 4.8858, "roll_deg": 170.3803}]}
```

</details>
