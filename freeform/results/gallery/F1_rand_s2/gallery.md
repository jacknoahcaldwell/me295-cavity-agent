# Free exploration: F1_rand_s2

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 120 of 120 solver calls used, 120 designs solved, 42 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 6 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | grid 6x16 + 3 rod, 2 bump, rod x2 | 42.3 | 48.8 | 36.9 (29.7) | 28 | grid 6x16 + 3 rod, 2 bump, rod x2 | 114 |

## 1. grid 6x16 + 3 rod, 2 bump, rod x2

![grid 6x16 + 3 rod, 2 bump, rod x2](01_ec027ae6bfa4f770.png)

Objective 42.29 (nominal 48.82), 28 tracked lines, 188472 unknowns. Body scaled by 1.025: 128 mm long, radii 18.3-29.7 mm, centreline wander 3.4 mm, sharpest wall crease 3.7 mm; 10.2 mL of metal in 7 solids. Print check: overhang 27.5 mm2 (wall 1.5 mm2), air trapped 0.006 mL, not draining 0.002 mL.

Tolerance copies: 39.8, 41.1, 29.7, 36.0, 35.8, 39.0.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 65.6953, "stations": [{"c": [2.0433, -0.1748], "r": [23.4631, 19.8559, 17.9873, 21.8908, 23.8668, 21.9884, 19.0016, 20.4824, 21.8679, 20.9617, 22.0464, 21.7227, 20.2758, 20.3168, 20.9712, 22.3831]}, {"c": [1.9655, 0.838], "r": [22.0093, 20.6653, 22.9951, 24.2909, 25.2694, 22.4949, 18.7232, 23.2496, 25.6108, 23.6797, 21.8912, 22.1294, 23.6703, 23.4399, 23.3372, 24.3749]}, {"c": [0.7183, 0.0949], "r": [22.3901, 22.283, 23.7999, 24.6994, 23.4203, 21.1816, 22.119, 25.2215, 25.3953, 23.0179, 19.9866, 21.8725, 25.6625, 23.975, 21.2775, 22.5939]}, {"c": [-0.0261, -0.5111], "r": [26.0163, 25.7722, 22.7515, 23.9942, 23.5485, 22.3323, 24.8902, 25.3584, 24.2214, 22.2953, 21.7635, 25.0096, 26.3076, 24.1451, 21.7062, 22.1241]}, {"c": [0.0016, -0.6761], "r": [27.4107, 26.8687, 23.5714, 23.8824, 26.2954, 26.7071, 25.5363, 25.4115, 25.8357, 23.0611, 24.1269, 28.6069, 26.2277, 23.3079, 23.583, 25.0786]}, {"c": [-1.0624, 0.9394], "r": [27.7302, 22.9714, 23.5972, 24.8902, 26.8596, 27.0295, 23.0881, 23.3769, 25.8802, 25.5661, 25.8108, 26.2459, 25.5822, 23.0981, 23.0833, 28.156]}]}, "metal": [{"type": "rod", "a": [0.225, 1.0159, 52.4458], "b": [0.0615, 0.4905, 50.4489], "ra": 2.3906, "rb": 1.6829}, {"type": "bump", "c": [0.1398, 0.9571, 197.41], "r": 5.1903}, {"type": "rod", "a": [0.986, 0.2831, 311.5731], "b": [0.8208, 0.2716, 298.6988], "ra": 4.7336, "rb": 4.6486, "repeat": {"n": 2, "dt": 0.1525, "dphi": 58.9179}}, {"type": "rod", "a": [0.9874, 0.8463, 346.2627], "b": [0.1719, 0.8992, 350.0883], "ra": 4.3595, "rb": 2.4855}, {"type": "bump", "c": [0.7586, 0.9554, 107.4329], "r": 9.4598}, {"type": "rod", "a": [0.0167, 0.4996, 141.1146], "b": [0.4074, 0.4037, 126.4678], "ra": 3.6322, "rb": 3.5578}]}
```

</details>
