# Free exploration: F1_finish_rand_s5_0b48fc71_metal_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 182 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x2, radius x2, lobes m4, ribs n2) + 2 rod, 2 bump, 1 plate, rod x2 | 46.3 | 50.4 | 33.7 (26.3) | 30 | tube (bent x2, radius x2, lobes m4, ribs n2) + 2 rod, 2 bump, 1 plate, rod x2 | 159 |

## 1. tube (bent x2, radius x2, lobes m4, ribs n2) + 2 rod, 2 bump, 1 plate, rod x2

![tube (bent x2, radius x2, lobes m4, ribs n2) + 2 rod, 2 bump, 1 plate, rod x2](01_29e8945bda3f14a3.png)

Objective 46.32 (nominal 50.39), 30 tracked lines, 209100 unknowns. Body scaled by 0.821: 127 mm long, radii 17.3-30.9 mm, centreline wander 6.4 mm, sharpest wall crease 3.2 mm; 9.6 mL of metal in 7 solids. Print check: overhang 27.5 mm2 (wall 1.0 mm2), air trapped 0.001 mL, not draining 0.001 mL.

Tolerance copies: 31.0, failed, 30.7, failed, failed, 26.3, 39.2, 46.1, failed, 28.6.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 87.2974, "radius": [26.521, 32.267], "centre": [[0.0, 0.0], [0.2386, 7.8035]], "terms": [{"type": "lobes", "m": 4, "amp": 0.1218, "phase_deg": 348.7562, "twist_deg": 176.7668}, {"type": "ribs", "n": 2, "amp": 0.1222, "phase_deg": 314.8436}]}, "metal": [{"type": "rod", "a": [0.758, 1.0001, 296.2944], "b": [0.4019, 0.29, 243.3253], "ra": 3.1942, "rb": 3.1739}, {"type": "bump", "c": [0.5469, 0.9233, 72.8526], "r": 4.981}, {"type": "plate", "a": [0.0315, 1.1037, 300.118], "b": [0.3971, 1.0916, 298.4402], "width": 16.6623, "thick": 4.6512, "roll_deg": 179.3439}, {"type": "rod", "a": [0.9082, 0.9899, 48.4792], "b": [0.3886, 0.5675, 344.6532], "ra": 4.7207, "rb": 4.6353}, {"type": "rod", "a": [0.0112, 0.2399, 16.562], "b": [0.2224, 0.1473, 354.4033], "ra": 4.4242, "rb": 3.3004, "repeat": {"n": 2, "dt": 0.1147, "dphi": -24.3732}}, {"type": "bump", "c": [0.9351, 0.8618, 40.3805], "r": 5.0717}]}
```

</details>
