# Free exploration: F1_finish_s0_8bf6309d_all_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod | 45.2 | 45.7 | 39.3 (33.3) | 25 | tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod | 102 |

## 1. tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod

![tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod](01_07b1a61cf7e825bd.png)

Objective 45.21 (nominal 45.68), 25 tracked lines, 157656 unknowns. Body scaled by 0.860: 137 mm long, radii 13.3-31.4 mm, centreline wander 4.2 mm, sharpest wall crease 1.8 mm; 5.9 mL of metal in 1 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.001 mL.

Tolerance copies: 33.3, 43.6, 43.1, 33.8, 36.4, 40.5, 42.1, 40.9, 40.6, 38.5.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 91.72, "radius": [29.9204, 29.2976, 23.8337, 19.3481], "centre": [[2.1003, 2.1823], [4.2737, -3.1536], [3.4953, 6.3075], [4.2096, 4.4025]], "terms": [{"type": "lobes", "m": 3, "amp": 0.1441, "phase_deg": 20.891, "twist_deg": 241.6536}, {"type": "lobes", "m": 2, "amp": 0.0829, "phase_deg": 34.6971, "twist_deg": -68.1362}]}, "metal": [{"type": "rod", "a": [-0.1571, 0.597, 183.7444], "b": [0.947, 0.2208, 333.7498], "ra": 5.3524, "rb": 3.6573}]}
```

</details>
