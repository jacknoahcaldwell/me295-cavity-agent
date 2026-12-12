# Free exploration: F1_rand_s5

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 120 of 120 solver calls used, 115 designs solved, 43 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 6 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x2, radius x2, lobes m4, ribs n2) + 2 rod, 2 bump, 1 plate, rod x2 | 39.7 | 44.4 | 30.8 (23.6) | 26 | tube (bent x2, radius x2, lobes m4, ribs n2) + 2 rod, 2 bump, 1 plate, rod x2 | 35 |

## 1. tube (bent x2, radius x2, lobes m4, ribs n2) + 2 rod, 2 bump, 1 plate, rod x2

![tube (bent x2, radius x2, lobes m4, ribs n2) + 2 rod, 2 bump, 1 plate, rod x2](01_0b48fc719ebff6d1.png)

Objective 39.69 (nominal 44.38), 26 tracked lines, 212994 unknowns. Body scaled by 0.820: 127 mm long, radii 17.3-30.9 mm, centreline wander 6.4 mm, sharpest wall crease 3.2 mm; 9.3 mL of metal in 7 solids. Print check: overhang 27.2 mm2 (wall 3.2 mm2), air trapped 0.002 mL, not draining 0.001 mL.

Tolerance copies: 35.5, failed, 36.2, 27.9, 23.6, failed.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 87.2974, "radius": [26.521, 32.267], "centre": [[0.0, 0.0], [0.2386, 7.8035]], "terms": [{"type": "lobes", "m": 4, "amp": 0.1218, "phase_deg": 348.7562, "twist_deg": 176.7668}, {"type": "ribs", "n": 2, "amp": 0.1222, "phase_deg": 314.8436}]}, "metal": [{"type": "rod", "a": [0.7668, 1.0, 295.7475], "b": [0.3845, 0.3078, 243.6169], "ra": 3.1753, "rb": 3.1753}, {"type": "bump", "c": [0.5387, 0.9191, 69.0627], "r": 5.0419}, {"type": "plate", "a": [0.0516, 1.1, 299.0326], "b": [0.3998, 1.1, 299.0326], "width": 16.3558, "thick": 4.6097, "roll_deg": 0.0}, {"type": "rod", "a": [0.9009, 1.0, 45.8437], "b": [0.3896, 0.5639, 346.2812], "ra": 4.7833, "rb": 4.4942}, {"type": "rod", "a": [0.0, 0.2454, 18.0356], "b": [0.2262, 0.1432, 352.3269], "ra": 4.3224, "rb": 3.2542, "repeat": {"n": 2, "dt": 0.1072, "dphi": -24.4579}}, {"type": "bump", "c": [0.9422, 0.8663, 40.1527], "r": 5.0538}]}
```

</details>
