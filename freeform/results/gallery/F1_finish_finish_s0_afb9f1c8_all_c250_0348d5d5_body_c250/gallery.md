# Free exploration: F1_finish_finish_s0_afb9f1c8_all_c250_0348d5d5_body_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x4, radius x4, lobes m3) + 1 rod | 48.9 | 51.0 | 40.5 (25.6) | 25 | tube (bent x4, radius x4, lobes m3) + 1 rod | 156 |

## 1. tube (bent x4, radius x4, lobes m3) + 1 rod

![tube (bent x4, radius x4, lobes m3) + 1 rod](01_47bca68ee2fd173b.png)

Objective 48.94 (nominal 50.96), 25 tracked lines, 144978 unknowns. Body scaled by 0.881: 133 mm long, radii 12.8-31.4 mm, centreline wander 5.6 mm, sharpest wall crease 3.6 mm; 5.0 mL of metal in 1 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 43.2, 43.2, 25.6, 44.8, 41.6, 44.6, 42.4, 31.8, 47.3, 40.5.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 89.1915, "radius": [31.0053, 28.2403, 22.9384, 17.0662], "centre": [[-0.2207, 1.0378], [3.536, 0.5195], [5.4223, 4.374], [1.9624, 6.8781]], "terms": [{"type": "lobes", "m": 3, "amp": 0.1504, "phase_deg": 11.5793, "twist_deg": 200.0452}]}, "metal": [{"type": "rod", "a": [-0.0445, 0.5354, 196.0738], "b": [0.8737, 0.2648, 342.0648], "ra": 5.0963, "rb": 3.3213}]}
```

</details>
