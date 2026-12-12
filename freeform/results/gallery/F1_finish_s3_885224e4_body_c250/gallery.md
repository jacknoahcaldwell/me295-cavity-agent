# Free exploration: F1_finish_s3_885224e4_body_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x4, radius x4, lobes m2) + 2 rod | 46.5 | 51.6 | 38.9 (32.3) | 28 | tube (bent x4, radius x4, lobes m2) + 2 rod | 105 |

## 1. tube (bent x4, radius x4, lobes m2) + 2 rod

![tube (bent x4, radius x4, lobes m2) + 2 rod](01_05ba950ebc9e4174.png)

Objective 46.49 (nominal 51.64), 28 tracked lines, 144555 unknowns. Body scaled by 0.932: 130 mm long, radii 18.6-29.5 mm, centreline wander 5.4 mm, sharpest wall crease 15.6 mm; 12.9 mL of metal in 2 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.001 mL.

Tolerance copies: 41.6, 41.1, 41.2, 32.7, 32.3, 39.9, 45.5, 41.8, 37.6, 35.2.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 78.3696, "radius": [24.9666, 28.2331, 25.6392, 22.9881], "centre": [[-0.4574, 0.3311], [5.1924, -2.455], [2.3294, 3.9001], [-3.6456, 1.8313]], "terms": [{"type": "lobes", "m": 2, "amp": 0.1308, "phase_deg": 15.4786, "twist_deg": 76.043}]}, "metal": [{"type": "rod", "a": [0.007, 0.5895, 25.6223], "b": [1.0028, 0.4375, 133.2832], "ra": 4.8795, "rb": 4.694}, {"type": "rod", "a": [-0.0268, 0.4754, 233.3787], "b": [1.0142, 0.5688, 299.91], "ra": 4.7072, "rb": 4.8637}]}
```

</details>
