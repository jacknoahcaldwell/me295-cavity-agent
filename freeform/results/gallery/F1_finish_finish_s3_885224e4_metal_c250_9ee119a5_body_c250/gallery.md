# Free exploration: F1_finish_finish_s3_885224e4_metal_c250_9ee119a5_body_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x4, radius x4, lobes m2) + 2 rod | 48.5 | 48.0 | 41.1 (35.3) | 27 | tube (bent x4, radius x4, lobes m2) + 2 rod | 178 |

## 1. tube (bent x4, radius x4, lobes m2) + 2 rod

![tube (bent x4, radius x4, lobes m2) + 2 rod](01_34b9062e6d55fe33.png)

Objective 48.47 (nominal 47.95), 27 tracked lines, 155406 unknowns. Body scaled by 0.928: 129 mm long, radii 18.6-29.2 mm, centreline wander 5.5 mm, sharpest wall crease 14.0 mm; 12.4 mL of metal in 2 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.001 mL.

Tolerance copies: 47.4, 36.8, 46.2, 37.8, 37.1, 42.9, 39.9, 44.5, 42.7, 35.3.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 77.4955, "radius": [25.3177, 28.0638, 26.2262, 23.0139], "centre": [[-1.1663, 0.7555], [4.4793, -2.0875], [2.4741, 3.719], [-4.4702, 2.1496]], "terms": [{"type": "lobes", "m": 2, "amp": 0.1286, "phase_deg": 11.0344, "twist_deg": 100.9965}]}, "metal": [{"type": "rod", "a": [0.0307, 0.5764, 27.6309], "b": [0.969, 0.4388, 133.3233], "ra": 4.9054, "rb": 4.5546}, {"type": "rod", "a": [-0.0405, 0.4911, 234.8233], "b": [1.0222, 0.5698, 302.8889], "ra": 4.7036, "rb": 4.7877}]}
```

</details>
