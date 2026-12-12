# Free exploration: F1_finish_s2_f6f599c9_metal_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (bent x4, radius x4, lobes m2, lobes m3) + rod x11 | 39.6 | 42.1 | 31.2 (25.2) | 31 | tube (bent x4, radius x4, lobes m2, lobes m3) + rod x11 | 137 |

## 1. tube (bent x4, radius x4, lobes m2, lobes m3) + rod x11

![tube (bent x4, radius x4, lobes m2, lobes m3) + rod x11](01_6399d941e6902119.png)

Objective 39.57 (nominal 42.06), 31 tracked lines, 295758 unknowns. Body scaled by 0.910: 142 mm long, radii 13.2-30.3 mm, centreline wander 7.4 mm, sharpest wall crease 4.3 mm; 6.6 mL of metal in 11 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.002 mL.

Tolerance copies: 37.1, 29.8, 29.5, 30.3, 26.7, 30.1, 33.8, 25.2, 37.7, 31.7.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 100.0, "radius": [21.0, 27.0, 25.0, 19.0], "centre": [[0.0, 0.0], [6.0, 2.0], [3.0, 8.0], [-4.0, 5.0]], "terms": [{"type": "lobes", "m": 2, "amp": 0.18, "phase_deg": 0.0, "twist_deg": 150.0}, {"type": "lobes", "m": 3, "amp": 0.07, "phase_deg": 35.0, "twist_deg": -80.0}]}, "metal": [{"type": "rod", "a": [0.0417, 0.998, 359.7152], "b": [0.2474, 0.4125, 12.4387], "ra": 3.0858, "rb": 2.4578, "repeat": {"n": 11, "dt": 0.0719, "dphi": 138.8198}}]}
```

</details>
