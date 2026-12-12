# Free exploration: F1_finish_s5_8a11d1ff_metal_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (radius x3) + 4 rod | 43.9 | 47.6 | 30.6 (21.0) | 29 | tube (radius x3) + 4 rod | 1 |

## 1. tube (radius x3) + 4 rod

![tube (radius x3) + 4 rod](01_8a11d1ffc755094f.png)

Objective 43.88 (nominal 47.56), 29 tracked lines, 242220 unknowns. Body scaled by 0.907: 133 mm long, radii 21.1-24.3 mm, centreline wander 0.0 mm, sharpest wall crease 21.1 mm; 16.4 mL of metal in 4 solids. Print check: overhang 6.0 mm2 (wall 2.8 mm2), air trapped 0.001 mL, not draining 0.002 mL.

Tolerance copies: 29.9, 26.1, 38.0, 33.5, 25.1, 29.0, 36.6, failed, 21.0, 36.3.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.2654, "radius": [23.2298, 26.8387, 26.5167]}, "metal": [{"type": "rod", "a": [0.2362, 0.7215, 345.5485], "b": [0.9927, 0.6783, 85.4306], "ra": 4.6157, "rb": 3.9889}, {"type": "rod", "a": [0.118, 0.6939, 171.6472], "b": [0.7661, 0.2368, 278.0764], "ra": 4.7363, "rb": 2.8614}, {"type": "rod", "a": [1.2031, 0.5203, 296.2075], "b": [0.2358, 0.2876, 329.1897], "ra": 5.1864, "rb": 2.3706}, {"type": "rod", "a": [-0.1483, 0.487, 168.2121], "b": [0.9516, 0.6089, 186.6088], "ra": 5.1206, "rb": 3.9831}]}
```

</details>
