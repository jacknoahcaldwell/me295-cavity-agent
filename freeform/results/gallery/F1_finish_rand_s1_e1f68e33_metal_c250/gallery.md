# Free exploration: F1_finish_rand_s1_e1f68e33_metal_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x3, radius x3, dimple, lobes m4) + 4 rod, 1 plate, 1 bump, rod x3 | 43.5 | 48.8 | 38.0 (32.1) | 30 | tube (bent x3, radius x3, dimple, lobes m4) + 4 rod, 1 plate, 1 bump, rod x3 | 107 |

## 1. tube (bent x3, radius x3, dimple, lobes m4) + 4 rod, 1 plate, 1 bump, rod x3

![tube (bent x3, radius x3, dimple, lobes m4) + 4 rod, 1 plate, 1 bump, rod x3](01_ce8f6a52ac4b4eb7.png)

Objective 43.50 (nominal 48.79), 30 tracked lines, 268689 unknowns. Body scaled by 0.889: 136 mm long, radii 15.1-35.1 mm, centreline wander 9.5 mm, sharpest wall crease 2.2 mm; 8.5 mL of metal in 9 solids. Print check: overhang 28.5 mm2 (wall 0.0 mm2), air trapped 0.001 mL, not draining 0.001 mL.

Tolerance copies: 39.8, 37.5, 38.9, 45.7, 37.8, 38.0, 32.1, 37.2, 39.2, 33.4.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 77.3476, "radius": [32.4697, 20.7708, 24.8029], "centre": [[0.1354, 0.3296], [0.9118, -1.0917], [9.2844, -5.2466]], "terms": [{"type": "dimple", "t": 0.3649, "phi_deg": 189.2418, "depth": -0.1702, "size_t": 0.2405, "size_deg": 51.8371}, {"type": "lobes", "m": 4, "amp": 0.2009, "phase_deg": 1.4974, "twist_deg": -93.8533}]}, "metal": [{"type": "rod", "a": [0.081, 0.9824, 111.5677], "b": [0.7069, 0.3904, 139.0431], "ra": 2.877, "rb": 2.2315}, {"type": "rod", "a": [0.8427, 0.9966, 308.6454], "b": [0.2709, 0.0, 296.1662], "ra": 4.8463, "rb": 4.7003}, {"type": "plate", "a": [0.3873, 1.102, 86.0293], "b": [0.8001, 1.132, 93.9746], "width": 12.8479, "thick": 4.0376, "roll_deg": 178.9242}, {"type": "bump", "c": [0.1007, 0.9517, 253.6503], "r": 4.5748}, {"type": "rod", "a": [0.0147, 0.7954, 68.8503], "b": [0.1991, 0.6679, 36.5006], "ra": 1.5925, "rb": 1.681, "repeat": {"n": 3, "dt": -0.0371, "dphi": -42.2669}}, {"type": "rod", "a": [-0.0037, 0.4074, 132.0633], "b": [0.5864, 0.6161, 86.7407], "ra": 3.6217, "rb": 3.6108}, {"type": "rod", "a": [-0.0221, 0.3591, 136.7104], "b": [0.2757, 0.3984, 127.536], "ra": 2.808, "rb": 2.9462}]}
```

</details>
