# Free exploration: F1_finish_s0_afb9f1c8_all_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x4, radius x4, lobes m3) + 1 rod | 47.4 | 50.7 | 41.5 (32.8) | 25 | tube (bent x4, radius x4, lobes m3) + 1 rod | 37 |

## 1. tube (bent x4, radius x4, lobes m3) + 1 rod

![tube (bent x4, radius x4, lobes m3) + 1 rod](01_0348d5d5e11f7dc4.png)

Objective 47.36 (nominal 50.66), 25 tracked lines, 144189 unknowns. Body scaled by 0.882: 134 mm long, radii 13.1-31.6 mm, centreline wander 6.3 mm, sharpest wall crease 2.7 mm; 5.0 mL of metal in 1 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 40.9, 47.4, 40.9, 40.9, 39.6, 32.8, 41.5, 43.4, 42.1, 45.3.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 89.0238, "radius": [31.1957, 28.0036, 22.7441, 17.421], "centre": [[0.0511, 0.0927], [3.7151, 0.9522], [5.4933, 4.9954], [2.1012, 6.6483]], "terms": [{"type": "lobes", "m": 3, "amp": 0.1481, "phase_deg": 9.6965, "twist_deg": 199.6624}]}, "metal": [{"type": "rod", "a": [-0.0445, 0.5354, 196.0738], "b": [0.8737, 0.2648, 342.0648], "ra": 5.0963, "rb": 3.3213}]}
```

</details>
