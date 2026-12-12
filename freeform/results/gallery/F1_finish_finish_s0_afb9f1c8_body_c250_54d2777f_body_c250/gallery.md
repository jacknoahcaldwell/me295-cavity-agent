# Free exploration: F1_finish_finish_s0_afb9f1c8_body_c250_54d2777f_body_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x4, radius x4, lobes m3) + 1 rod | 50.8 | 52.0 | 42.0 (22.2) | 25 | tube (bent x4, radius x4, lobes m3) + 1 rod | 30 |

## 1. tube (bent x4, radius x4, lobes m3) + 1 rod

![tube (bent x4, radius x4, lobes m3) + 1 rod](01_fa8b8950970810d3.png)

Objective 50.77 (nominal 51.97), 25 tracked lines, 141252 unknowns. Body scaled by 0.868: 133 mm long, radii 12.8-31.7 mm, centreline wander 5.3 mm, sharpest wall crease 3.6 mm; 5.1 mL of metal in 1 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 35.7, 48.1, 33.4, 51.0, 49.2, 22.2, 39.6, 47.4, 50.8, 42.5.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 89.6368, "radius": [31.7634, 28.5718, 23.5392, 17.3433], "centre": [[1.7033, 1.6039], [3.5555, 1.1465], [5.5205, 5.4774], [1.5581, 7.666]], "terms": [{"type": "lobes", "m": 3, "amp": 0.1501, "phase_deg": 8.4526, "twist_deg": 203.7383}]}, "metal": [{"type": "rod", "a": [-0.0333, 0.5371, 195.5796], "b": [0.8799, 0.2654, 348.0769], "ra": 5.1242, "rb": 3.3473}]}
```

</details>
