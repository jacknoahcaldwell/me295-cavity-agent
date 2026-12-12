# Free exploration: F1_finish_s3_885224e4_all_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x4, radius x4, lobes m2) + 2 rod | 48.1 | 52.3 | 40.7 (32.8) | 28 | tube (bent x4, radius x4, lobes m2) + 2 rod | 202 |

## 1. tube (bent x4, radius x4, lobes m2) + 2 rod

![tube (bent x4, radius x4, lobes m2) + 2 rod](01_92aa49b9f996efd1.png)

Objective 48.11 (nominal 52.31), 28 tracked lines, 145029 unknowns. Body scaled by 0.939: 129 mm long, radii 19.3-29.5 mm, centreline wander 5.9 mm, sharpest wall crease 14.1 mm; 12.7 mL of metal in 2 solids. Print check: overhang 0.0 mm2 (wall 0.8 mm2), air trapped 0.0 mL, not draining 0.001 mL.

Tolerance copies: 41.4, 40.6, 43.5, 43.2, 32.8, 40.9, 44.7, 39.7, 43.4, 37.4.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 75.4842, "radius": [25.5829, 28.1974, 24.8663, 23.4608], "centre": [[-1.0577, -0.4008], [4.0008, -2.1011], [2.5313, 5.2995], [-3.5673, 0.1215]], "terms": [{"type": "lobes", "m": 2, "amp": 0.1262, "phase_deg": 8.0356, "twist_deg": 78.9351}]}, "metal": [{"type": "rod", "a": [0.0123, 0.5994, 24.8334], "b": [1.0022, 0.4464, 133.5176], "ra": 4.8403, "rb": 4.5644}, {"type": "rod", "a": [-0.0411, 0.4801, 233.6106], "b": [1.0466, 0.5528, 304.9894], "ra": 4.7286, "rb": 4.9159}]}
```

</details>
