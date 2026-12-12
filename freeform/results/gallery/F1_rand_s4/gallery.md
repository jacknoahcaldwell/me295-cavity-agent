# Free exploration: F1_rand_s4

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 120 of 120 solver calls used, 120 designs solved, 40 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 6 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x2, lobes m3, lobes m3) + 1 plate | 42.3 | 44.2 | 35.5 (26.4) | 25 | tube (bent x2, lobes m3, lobes m3) + 1 plate | 86 |

## 1. tube (bent x2, lobes m3, lobes m3) + 1 plate

![tube (bent x2, lobes m3, lobes m3) + 1 plate](01_ddea63e3f45ec5e4.png)

Objective 42.25 (nominal 44.19), 25 tracked lines, 172449 unknowns. Body scaled by 0.795: 142 mm long, radii 13.2-30.0 mm, centreline wander 24.1 mm, sharpest wall crease 1.4 mm; 1.3 mL of metal in 1 solids. Print check: overhang 2.8 mm2 (wall 0.5 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 41.5, 32.5, 39.2, 34.8, 26.4, 38.7.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 100.112, "radius": 27.2127, "centre": [[13.4485, -9.2078], [-15.012, 1.1336]], "terms": [{"type": "lobes", "m": 3, "amp": 0.2458, "phase_deg": 352.3573, "twist_deg": 219.7405}, {"type": "lobes", "m": 3, "amp": 0.1447, "phase_deg": 72.5486, "twist_deg": 23.5221}]}, "metal": [{"type": "plate", "a": [0.4479, 1.1741, 173.6507], "b": [1.1474, 0.8728, 336.1329], "width": 4.7468, "thick": 5.0235, "roll_deg": 169.7011}]}
```

</details>
