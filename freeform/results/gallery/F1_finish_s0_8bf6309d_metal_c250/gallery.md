# Free exploration: F1_finish_s0_8bf6309d_metal_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod | 39.4 | 42.8 | 33.2 (29.7) | 24 | tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod | 159 |

## 1. tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod

![tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod](01_7e25cf0bcbc3a670.png)

Objective 39.38 (nominal 42.8), 24 tracked lines, 194628 unknowns. Body scaled by 0.873: 136 mm long, radii 12.2-32.9 mm, centreline wander 6.6 mm, sharpest wall crease 2.3 mm; 5.1 mL of metal in 1 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 29.7, 35.9, 34.6, 32.0, 36.4, 31.0, 33.6, 32.0, 33.6, 33.3.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.0, "radius": [31.0, 28.0, 23.0, 18.0], "centre": [[0.0, 0.0], [4.0, 1.0], [6.0, 5.0], [2.0, 7.0]], "terms": [{"type": "lobes", "m": 3, "amp": 0.15, "phase_deg": 10.0, "twist_deg": 200.0}, {"type": "lobes", "m": 2, "amp": 0.08, "phase_deg": 50.0, "twist_deg": -60.0}]}, "metal": [{"type": "rod", "a": [-0.0359, 0.5464, 198.2848], "b": [0.8559, 0.2575, 341.7227], "ra": 5.1147, "rb": 3.3764}]}
```

</details>
