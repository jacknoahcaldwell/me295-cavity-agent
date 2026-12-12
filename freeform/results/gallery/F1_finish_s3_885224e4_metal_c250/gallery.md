# Free exploration: F1_finish_s3_885224e4_metal_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x4, radius x4, lobes m2) + 2 rod | 46.8 | 51.3 | 39.8 (28.3) | 27 | tube (bent x4, radius x4, lobes m2) + 2 rod | 159 |

## 1. tube (bent x4, radius x4, lobes m2) + 2 rod

![tube (bent x4, radius x4, lobes m2) + 2 rod](01_9ee119a5b6df3067.png)

Objective 46.77 (nominal 51.31), 27 tracked lines, 158289 unknowns. Body scaled by 0.929: 129 mm long, radii 18.9-29.2 mm, centreline wander 5.0 mm, sharpest wall crease 15.4 mm; 12.4 mL of metal in 2 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 44.4, 39.9, 41.2, 38.5, 42.3, 28.3, 39.2, 38.8, 44.0, 41.5.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 77.8434, "radius": [25.1442, 28.0617, 25.9906, 23.2614], "centre": [[-0.9291, 0.2021], [4.5141, -1.7229], [1.9075, 3.8475], [-4.1702, 1.7455]], "terms": [{"type": "lobes", "m": 2, "amp": 0.127, "phase_deg": 12.8755, "twist_deg": 88.4433}]}, "metal": [{"type": "rod", "a": [0.0307, 0.5764, 27.6309], "b": [0.969, 0.4388, 133.3233], "ra": 4.9054, "rb": 4.5546}, {"type": "rod", "a": [-0.0405, 0.4911, 234.8233], "b": [1.0222, 0.5698, 302.8889], "ra": 4.7036, "rb": 4.7877}]}
```

</details>
