# Free exploration: F1_finish_rand_s2_ec027ae6_metal_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 250 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | grid 6x16 + 3 rod, 2 bump, rod x2 | 49.6 | 51.2 | 38.0 (31.5) | 29 | grid 6x16 + 3 rod, 2 bump, rod x2 | 48 |

## 1. grid 6x16 + 3 rod, 2 bump, rod x2

![grid 6x16 + 3 rod, 2 bump, rod x2](01_78b7d6063a51a5fd.png)

Objective 49.55 (nominal 51.19), 29 tracked lines, 187491 unknowns. Body scaled by 1.025: 127 mm long, radii 18.3-29.7 mm, centreline wander 3.4 mm, sharpest wall crease 3.7 mm; 10.0 mL of metal in 7 solids. Print check: overhang 29.0 mm2 (wall 0.8 mm2), air trapped 0.009 mL, not draining 0.001 mL.

Tolerance copies: failed, 40.1, 46.1, 39.3, 32.3, 34.1, 31.5, 44.8, 32.4, 41.1.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 65.6953, "stations": [{"c": [2.0433, -0.1748], "r": [23.4631, 19.8559, 17.9873, 21.8908, 23.8668, 21.9884, 19.0016, 20.4824, 21.8679, 20.9617, 22.0464, 21.7227, 20.2758, 20.3168, 20.9712, 22.3831]}, {"c": [1.9655, 0.838], "r": [22.0093, 20.6653, 22.9951, 24.2909, 25.2694, 22.4949, 18.7232, 23.2496, 25.6108, 23.6797, 21.8912, 22.1294, 23.6703, 23.4399, 23.3372, 24.3749]}, {"c": [0.7183, 0.0949], "r": [22.3901, 22.283, 23.7999, 24.6994, 23.4203, 21.1816, 22.119, 25.2215, 25.3953, 23.0179, 19.9866, 21.8725, 25.6625, 23.975, 21.2775, 22.5939]}, {"c": [-0.0261, -0.5111], "r": [26.0163, 25.7722, 22.7515, 23.9942, 23.5485, 22.3323, 24.8902, 25.3584, 24.2214, 22.2953, 21.7635, 25.0096, 26.3076, 24.1451, 21.7062, 22.1241]}, {"c": [0.0016, -0.6761], "r": [27.4107, 26.8687, 23.5714, 23.8824, 26.2954, 26.7071, 25.5363, 25.4115, 25.8357, 23.0611, 24.1269, 28.6069, 26.2277, 23.3079, 23.583, 25.0786]}, {"c": [-1.0624, 0.9394], "r": [27.7302, 22.9714, 23.5972, 24.8902, 26.8596, 27.0295, 23.0881, 23.3769, 25.8802, 25.5661, 25.8108, 26.2459, 25.5822, 23.0981, 23.0833, 28.156]}]}, "metal": [{"type": "rod", "a": [0.2298, 1.0048, 51.4222], "b": [0.0576, 0.491, 49.9221], "ra": 2.413, "rb": 1.8349}, {"type": "bump", "c": [0.1534, 0.9562, 197.2074], "r": 5.1634}, {"type": "rod", "a": [0.9513, 0.2941, 310.909], "b": [0.8442, 0.2914, 305.0665], "ra": 4.7177, "rb": 4.6084, "repeat": {"n": 2, "dt": 0.1459, "dphi": 58.6397}}, {"type": "rod", "a": [0.9923, 0.8565, 347.5188], "b": [0.1819, 0.9166, 351.9875], "ra": 4.2662, "rb": 2.4996}, {"type": "bump", "c": [0.7511, 0.9742, 108.4026], "r": 9.4123}, {"type": "rod", "a": [-0.0064, 0.4972, 141.0587], "b": [0.4142, 0.409, 124.6894], "ra": 3.6643, "rb": 3.5632}]}
```

</details>
