# Free exploration: F1_finish_finish_s0_afb9f1c8_body_c250_54d2777f_metal_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x4, radius x4, lobes m3) + 1 rod | 52.2 | 52.7 | 43.7 (34.9) | 26 | tube (bent x4, radius x4, lobes m3) + 1 rod | 31 |

## 1. tube (bent x4, radius x4, lobes m3) + 1 rod

![tube (bent x4, radius x4, lobes m3) + 1 rod](01_0af31a5efe1a595f.png)

Objective 52.24 (nominal 52.71), 26 tracked lines, 142608 unknowns. Body scaled by 0.870: 133 mm long, radii 12.7-31.6 mm, centreline wander 5.4 mm, sharpest wall crease 3.0 mm; 5.1 mL of metal in 1 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 43.0, 40.6, 45.4, 44.1, 47.4, 40.2, 34.9, 46.1, 48.0, 47.5.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 89.7745, "radius": [31.6935, 28.5488, 23.356, 17.093], "centre": [[1.5492, 1.5638], [3.5203, 1.0438], [5.6677, 5.1008], [2.0895, 7.7006]], "terms": [{"type": "lobes", "m": 3, "amp": 0.1477, "phase_deg": 9.8215, "twist_deg": 202.0094}]}, "metal": [{"type": "rod", "a": [-0.0234, 0.5403, 196.9888], "b": [0.8811, 0.2625, 349.7942], "ra": 5.107, "rb": 3.3227}]}
```

</details>
