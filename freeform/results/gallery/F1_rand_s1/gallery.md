# Free exploration: F1_rand_s1

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 120 of 120 solver calls used, 120 designs solved, 44 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 6 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x3, radius x3, dimple, lobes m4) + 4 rod, 1 plate, 1 bump, rod x3 | 43.3 | 48.0 | 36.2 (32.5) | 27 | tube (bent x3, radius x3, dimple, lobes m4) + 4 rod, 1 plate, 1 bump, rod x3 | 118 |

## 1. tube (bent x3, radius x3, dimple, lobes m4) + 4 rod, 1 plate, 1 bump, rod x3

![tube (bent x3, radius x3, dimple, lobes m4) + 4 rod, 1 plate, 1 bump, rod x3](01_e1f68e3369977907.png)

Objective 43.32 (nominal 47.97), 27 tracked lines, 269628 unknowns. Body scaled by 0.889: 136 mm long, radii 15.1-35.1 mm, centreline wander 9.5 mm, sharpest wall crease 2.2 mm; 8.4 mL of metal in 9 solids. Print check: overhang 28.5 mm2 (wall 0.0 mm2), air trapped 0.001 mL, not draining 0.001 mL.

Tolerance copies: 36.5, 32.5, 36.3, 37.7, 33.8, 40.4.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 77.3476, "radius": [32.4697, 20.7708, 24.8029], "centre": [[0.1354, 0.3296], [0.9118, -1.0917], [9.2844, -5.2466]], "terms": [{"type": "dimple", "t": 0.3649, "phi_deg": 189.2418, "depth": -0.1702, "size_t": 0.2405, "size_deg": 51.8371}, {"type": "lobes", "m": 4, "amp": 0.2009, "phase_deg": 1.4974, "twist_deg": -93.8533}]}, "metal": [{"type": "rod", "a": [0.0857, 0.9838, 113.4889], "b": [0.7099, 0.3884, 135.8355], "ra": 2.8871, "rb": 2.221}, {"type": "rod", "a": [0.8306, 1.0141, 306.9901], "b": [0.2837, 0.0, 296.4264], "ra": 4.8798, "rb": 4.7324}, {"type": "plate", "a": [0.3877, 1.1003, 85.5908], "b": [0.7922, 1.1238, 90.4975], "width": 13.0897, "thick": 4.0205, "roll_deg": 179.2621}, {"type": "bump", "c": [0.0971, 0.9539, 254.4432], "r": 4.5022}, {"type": "rod", "a": [0.01, 0.793, 66.758], "b": [0.2051, 0.6727, 35.9321], "ra": 1.5425, "rb": 1.7194, "repeat": {"n": 3, "dt": -0.0343, "dphi": -40.2375}}, {"type": "rod", "a": [0.0085, 0.4015, 130.2358], "b": [0.5934, 0.6128, 87.334], "ra": 3.6209, "rb": 3.5838}, {"type": "rod", "a": [-0.0275, 0.3655, 136.823], "b": [0.2922, 0.4028, 126.1753], "ra": 2.7983, "rb": 2.9501}]}
```

</details>
