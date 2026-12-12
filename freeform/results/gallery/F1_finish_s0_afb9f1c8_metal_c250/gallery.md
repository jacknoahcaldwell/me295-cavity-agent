# Free exploration: F1_finish_s0_afb9f1c8_metal_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x4, radius x4, lobes m3) + 1 rod | 45.3 | 47.9 | 36.1 (22.4) | 25 | tube (bent x4, radius x4, lobes m3) + 1 rod | 162 |

## 1. tube (bent x4, radius x4, lobes m3) + 1 rod

![tube (bent x4, radius x4, lobes m3) + 1 rod](01_7ba98977811f2568.png)

Objective 45.30 (nominal 47.85), 25 tracked lines, 136731 unknowns. Body scaled by 0.877: 134 mm long, radii 13.4-31.3 mm, centreline wander 6.6 mm, sharpest wall crease 2.8 mm; 5.2 mL of metal in 1 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 43.8, 38.9, 33.2, 22.4, 41.9, 33.1, 40.4, 38.9, 30.6, 37.9.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.0, "radius": [31.0, 28.0, 23.0, 18.0], "centre": [[0.0, 0.0], [4.0, 1.0], [6.0, 5.0], [2.0, 7.0]], "terms": [{"type": "lobes", "m": 3, "amp": 0.15, "phase_deg": 10.0, "twist_deg": 200.0}]}, "metal": [{"type": "rod", "a": [-0.0117, 0.5387, 196.8663], "b": [0.8862, 0.2619, 352.7488], "ra": 5.1322, "rb": 3.3897}]}
```

</details>
