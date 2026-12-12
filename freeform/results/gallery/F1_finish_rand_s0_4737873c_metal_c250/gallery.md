# Free exploration: F1_finish_rand_s0_4737873c_metal_c250

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 250 of 250 solver calls used, 190 designs solved, 1 structures tried.

Print-tolerance copies: every dimension moved by about 0.15 mm, 10 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | tube (radius x3, dimple, dimple) + 2 bump, 2 plate, plate x5 | 39.8 | 46.9 | 31.3 (23.9) | 29 | tube (radius x3, dimple, dimple) + 2 bump, 2 plate, plate x5 | 17 |

## 1. tube (radius x3, dimple, dimple) + 2 bump, 2 plate, plate x5

![tube (radius x3, dimple, dimple) + 2 bump, 2 plate, plate x5](01_7f1b18256ebdc236.png)

Objective 39.76 (nominal 46.85), 29 tracked lines, 69474 unknowns. Body scaled by 0.965: 115 mm long, radii 17.6-31.6 mm, centreline wander 0.0 mm, sharpest wall crease 10.4 mm; 6.8 mL of metal in 9 solids. Print check: overhang 29.0 mm2 (wall 1.0 mm2), air trapped 0.003 mL, not draining 0.004 mL.

Tolerance copies: 35.7, 37.2, 31.7, failed, 27.6, failed, failed, 36.7, 23.9, 26.1.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 66.8215, "radius": [24.7154, 30.9479, 21.0565], "terms": [{"type": "dimple", "t": 0.8346, "phi_deg": 343.0112, "depth": 0.241, "size_t": 0.1727, "size_deg": 78.5236}, {"type": "dimple", "t": 0.4779, "phi_deg": 34.7194, "depth": -0.0799, "size_t": 0.1728, "size_deg": 51.7904}]}, "metal": [{"type": "bump", "c": [0.267, 0.9675, 220.9238], "r": 4.099}, {"type": "plate", "a": [0.3955, 1.0978, 30.471], "b": [0.8389, 1.1053, 26.8514], "width": 22.1841, "thick": 5.0908, "roll_deg": 179.2831}, {"type": "plate", "a": [0.122, 1.0667, 212.534], "b": [0.766, 1.077, 321.6005], "width": 4.8138, "thick": 3.4637, "roll_deg": 51.9314, "repeat": {"n": 5, "dt": 0.131, "dphi": -53.6345}}, {"type": "plate", "a": [0.2425, 1.0912, 37.5151], "b": [0.4416, 1.1133, 35.6796], "width": 25.6265, "thick": 4.0788, "roll_deg": 178.763}, {"type": "bump", "c": [0.158, 0.9746, 101.2072], "r": 6.0207}]}
```

</details>
