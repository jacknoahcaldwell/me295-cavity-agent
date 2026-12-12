# Free exploration: F1_finish_s0_8bf6309d_body_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod | 46.1 | 50.3 | 37.2 (27.8) | 26 | tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod | 152 |

## 1. tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod

![tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod](01_e2cd59f58f90070e.png)

Objective 46.12 (nominal 50.34), 26 tracked lines, 147558 unknowns. Body scaled by 0.869: 137 mm long, radii 12.1-33.6 mm, centreline wander 6.9 mm, sharpest wall crease 2.8 mm; 5.1 mL of metal in 1 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 47.6, 27.8, 44.0, 41.6, 39.6, 32.2, 36.4, 35.7, 34.7, 32.5.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.6047, "radius": [31.5727, 28.1181, 22.4332, 17.86], "centre": [[-0.7189, 0.373], [4.1597, 0.5183], [5.0556, 4.7684], [2.6234, 7.6122]], "terms": [{"type": "lobes", "m": 3, "amp": 0.1488, "phase_deg": 9.0857, "twist_deg": 211.8127}, {"type": "lobes", "m": 2, "amp": 0.0817, "phase_deg": 56.1937, "twist_deg": -60.9054}]}, "metal": [{"type": "rod", "a": [-0.0318, 0.5378, 197.8596], "b": [0.8484, 0.2671, 341.4897], "ra": 5.1178, "rb": 3.4248}]}
```

</details>
