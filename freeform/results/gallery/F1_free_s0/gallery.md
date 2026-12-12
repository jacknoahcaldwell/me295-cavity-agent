# Free exploration: F1_free_s0

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 120 of 120 solver calls used, 119 designs solved, 9 structures tried, cost $6.59.

**Agent's summary.** Explored 9 structures in 120 charged calls (1 charged solver failure: a rod joining both caps). The objective is 100 x the share of blob positions localizable in 3D, averaged over 16 geometry-jitter draws, and it rose with the number of tracked lines (e.g. grid with 18 tracked: nominal 3.41; plain cone with 22: 27.58; best with 24: 44.06). Bodies alone: barrel twisted trefoil 19.131; tapering it into a cone (radius 31/28/23/18 bottom to top) 25.027 with top-bottom twins down to 0.013; m3+m2 lobes 12.069; dimples 6.223; corkscrew 2.335; freeform grid 2.135; tall tube 0.003. All-number climbs (25 calls) kept nothing. One long slanted rod standing on the floor lifted the cone to 26.412 on its first solve; rod-only and rod-tip-only climbs raised it to 42.154 (nominal 44.06, 24 of 27 lines tracked, ambiguous 0.5109, median 3D error 2.744 mm). The same rod in the m3+m2 cone gave 33.989, then 37.894 (nominal 45.19, 25 tracked). A second hanging rod (18.958) and three short end posts (5.068) did not help.

**Lessons.** 1) Every leftover symmetry became a twin class or dark lines. A twisted trefoil has a hidden top-bottom flip: one barrel climb neighbour collapsed to 0.104 with top-bottom twins 0.313; a taper removes it. The 3-fold symmetry leaves doublets split only by the bend, and in the plain cone all 5 dark lines were in such close pairs; an m2 term or a rod fixes that. Weak random ripples (grid) left 11 m0 lines. 2) A long rod standing on the floor was the largest gain: it lit the bottom fifth (0.01 to 0.172) and cut ambiguity (0.7076 to 0.5109). Short end posts (5.068) and a second hanging rod (18.958) reshuffled the spectrum instead. 3) Print and solver rules learned: a rod joining two walls forms a loop and the eigen solve failed (charged); tilted cuts trap air or leave undrained fluid (4.643 mL); twist times lobe amplitude is capped by the 45 deg wall overhang. 4) The landscape is rugged at the climb step: all-number climbs drew 0.104-21.955 and kept nothing in 25 calls, while rod-only (13.253-38.074) and rod-tip-only (17.234-42.154) climbs were productive, and climbing from a fragile high-nominal neighbour (nominal 47.46) found the best. 5) Next: tip-only climbs on the m3+m2 + rod design (nominal 45.19 but jitter mean 37.894, so robustness is the gap), and a hanging rod climbed alone to light the still weak top fifth (0.11).

Decision check: PASS

Print-tolerance copies: every dimension moved by about 0.15 mm, 6 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | Tapered trefoil + long floor rod | 42.2 | 44.1 | 38.8 (34.3) | 24 | tube (bent x4, radius x4, lobes m3) + 1 rod | 113 |
| 2 | Symmetry-free m3+m2 cone + floor rod | 37.9 | 45.2 | 31.2 (24.7) | 25 | tube (bent x4, radius x4, lobes m3, lobes m2) + 1 rod | 73 |
| 3 | Tapered twisted trefoil, no metal | 25.0 | 27.6 | 12.7 (10.1) | 22 | tube (bent x4, radius x4, lobes m3) | 19 |
| 4 | Cone + floor rod + hanging ceiling rod | 19.0 | 26.6 | 25.2 (18.4) | 22 | tube (bent x4, radius x4, lobes m3) + 2 rod | 64 |
| 5 | Counter-twisted m3+m2 lobes, no metal | 12.1 | 14.6 | 11.2 (7.9) | 19 | tube (bent x4, radius x4, lobes m3, lobes m2) | 5 |
| 6 | Freeform 6x8 grid body | 2.1 | 3.4 | 1.8 (0.8) | 18 | grid 6x8 | 2 |

## 1. Tapered trefoil + long floor rod

![Tapered trefoil + long floor rod](01_afb9f1c8fd476185.png)

**Idea.** Cone body (radius 31/28/23/18 bottom to top, bent axis, m=3 lobes twisted 200 deg) plus one long slanted rod standing on the floor (radius 5.1 to 3.3 mm, tip at t=0.88). The taper breaks the hidden top-bottom flip symmetry of a twisted trefoil, the bend breaks its 3-fold rotation, and the rod adds a line family along its length that lights the volume around it, including the blind bottom, and changes which lines go dark.

**Evidence (agent).** objective 42.154 (nominal 44.06; jitter p10 34.38, min 33.14, std 5.212); 27 modes in band, 24 tracked, 2 dark, 1 crowded; dof 15.305, 15 resolvable; localizable_3d 0.4406, precise 0.6455, ambiguous 0.5109, median 3D error 2.744 mm; twins other 0.425, same-height ring 0.067, top-bottom 0.01; height fifths 0.172/0.506/0.51/0.432/0.11, sectors 0.372-0.502. Path: first solve 26.412, rod-only climb 35.978 then 38.074, tip-only climb from a nominal-47.46 neighbour 38.8, 40.787, 42.154.

Objective 42.15 (nominal 44.06), 24 tracked lines, 143946 unknowns. Body scaled by 0.877: 134 mm long, radii 13.4-31.3 mm, centreline wander 6.6 mm, sharpest wall crease 2.8 mm; 5.1 mL of metal in 1 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 39.8, 43.8, 40.0, 40.5, 34.6, 34.3.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.0, "radius": [31.0, 28.0, 23.0, 18.0], "centre": [[0.0, 0.0], [4.0, 1.0], [6.0, 5.0], [2.0, 7.0]], "terms": [{"type": "lobes", "m": 3, "amp": 0.15, "phase_deg": 10.0, "twist_deg": 200.0}]}, "metal": [{"type": "rod", "a": [-0.0333, 0.5371, 195.5796], "b": [0.8799, 0.2654, 348.0769], "ra": 5.1242, "rb": 3.3473}]}
```

</details>

## 2. Symmetry-free m3+m2 cone + floor rod

![Symmetry-free m3+m2 cone + floor rod](02_8bf6309d21db0dd1.png)

**Idea.** Same cone and rod, but a counter-twisted m=2 lobe term (amp 0.08, twist -60 deg) removes the residual 3-fold symmetry, so doublets split widely instead of leaving one dark partner per pair.

**Evidence (agent).** objective 37.894 (nominal 45.19, the highest nominal seen; jitter std 4.467, min 28.11, tracked mean 23.12 of 25); 27 windows, 25 tracked, 2 dark, 0 crowded; localizable_3d 0.4519, precise 0.6417, ambiguous 0.4957, median 3D error 2.751 mm; height fifths 0.293/0.574/0.523/0.403/0.123 (best bottom fifth seen); twins other 0.414, same-height ring 0.075. First solve with the rod 33.989 (nominal 41.61); 24 rod-only climb calls kept one move.

Objective 37.89 (nominal 45.19), 25 tracked lines, 184662 unknowns. Body scaled by 0.873: 136 mm long, radii 12.2-32.9 mm, centreline wander 6.6 mm, sharpest wall crease 2.3 mm; 5.1 mL of metal in 1 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 24.7, 34.6, 32.1, 36.7, 29.3, 29.6.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.0, "radius": [31.0, 28.0, 23.0, 18.0], "centre": [[0.0, 0.0], [4.0, 1.0], [6.0, 5.0], [2.0, 7.0]], "terms": [{"type": "lobes", "m": 3, "amp": 0.15, "phase_deg": 10.0, "twist_deg": 200.0}, {"type": "lobes", "m": 2, "amp": 0.08, "phase_deg": 50.0, "twist_deg": -60.0}]}, "metal": [{"type": "rod", "a": [-0.0318, 0.5378, 197.8596], "b": [0.8484, 0.2671, 341.4897], "ra": 5.1178, "rb": 3.4248}]}
```

</details>

## 3. Tapered twisted trefoil, no metal

![Tapered twisted trefoil, no metal](03_25710990ed86a23d.png)

**Idea.** The same cone body with no metal: a strong taper (wide bottom, narrow top) plus bend and twist, to break every symmetry with the wall alone.

**Evidence (agent).** objective 25.027 (nominal 27.58; jitter std 2.047, min 20.6, the most robust design); 27 windows, 22 tracked, 5 dark, and each dark line sits in a close pair 19.93-32.07 MHz apart, the signature of 3-fold doublets split only by the bend; 21 of 22 windows top-bottom asymmetric above 0.05, top-bottom twins 0.013 but same-height-ring twins 0.114; height fifths 0.01/0.225/0.406/0.364/0.044. Barrel version 19.131; widening cone nominal 27.07 but jitter mean 11.345; 15-call all-number climb kept nothing (3.369-21.955).

Objective 25.03 (nominal 27.58), 22 tracked lines, 72852 unknowns. Body scaled by 0.867: 133 mm long, radii 13.3-30.9 mm, centreline wander 6.5 mm, sharpest wall crease 2.8 mm; 0.0 mL of metal in 0 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 11.1, 17.6, 12.2, 15.1, 10.1, 10.2.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.0, "radius": [31.0, 28.0, 23.0, 18.0], "centre": [[0.0, 0.0], [4.0, 1.0], [6.0, 5.0], [2.0, 7.0]], "terms": [{"type": "lobes", "m": 3, "amp": 0.15, "phase_deg": 10.0, "twist_deg": 200.0}]}, "metal": []}
```

</details>

## 4. Cone + floor rod + hanging ceiling rod

![Cone + floor rod + hanging ceiling rod](04_faf62aafb5f74be7.png)

**Idea.** The best cone with its floor rod plus a tapered rod hanging into the narrow top, where ordinary modes are cut off, so a coaxial line family would live in the blind top fifth.

**Evidence (agent).** objective 18.958 (nominal 26.55, std 5.329): 28 modes in band (one more than with one rod), dof 15.581, 16 resolvable, but only 22 tracked, precise 0.5777, ambiguous 0.6736, median 3D error 3.253 mm. With the untuned floor rod the same idea gave 16.538. Not climbed: the extra rod reshuffled the spectrum.

Objective 18.96 (nominal 26.55), 22 tracked lines, 168381 unknowns. Body scaled by 0.879: 135 mm long, radii 13.4-31.3 mm, centreline wander 6.6 mm, sharpest wall crease 2.8 mm; 6.1 mL of metal in 2 solids. Print check: overhang 2.2 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 21.4, 26.0, 21.5, 18.4, 25.7, 38.3.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.0, "radius": [31.0, 28.0, 23.0, 18.0], "centre": [[0.0, 0.0], [4.0, 1.0], [6.0, 5.0], [2.0, 7.0]], "terms": [{"type": "lobes", "m": 3, "amp": 0.15, "phase_deg": 10.0, "twist_deg": 200.0}]}, "metal": [{"type": "rod", "a": [-0.0333, 0.5371, 195.5796], "b": [0.8632, 0.2895, 340.9141], "ra": 5.1242, "rb": 3.481}, {"type": "rod", "a": [1.05, 0.6, 150.0], "b": [0.62, 0.6, 165.0], "ra": 3.5, "rb": 1.6}]}
```

</details>

## 5. Counter-twisted m3+m2 lobes, no metal

![Counter-twisted m3+m2 lobes, no metal](05_1d2e1ca8140a5489.png)

**Idea.** No metal; two lobe terms with opposite twists (m=3 amp 0.22 twist 220 deg, m=2 amp 0.10 twist -120 deg) on a barrel, leaving no rotational symmetry.

**Evidence (agent).** objective 12.069 (nominal 14.62); 26 modes, 19 tracked, precise 0.5502, ambiguous 0.8339, median 3D error 3.451 mm. The cone version (m2 amp 0.08) scored 11.038 with 6 dark lines, one at 5.0549 GHz with beta 0.001/0.0, although its lowest pair split to 2.6703/2.9519 GHz. With the floor rod that cone body reached 37.894.

Objective 12.07 (nominal 14.62), 19 tracked lines, 142488 unknowns. Body scaled by 0.856: 135 mm long, radii 12.9-32.5 mm, centreline wander 6.5 mm, sharpest wall crease 1.3 mm; 0.0 mL of metal in 0 solids. Print check: overhang 0.0 mm2 (wall 2.2 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 13.0, 7.9, 12.6, 14.5, 8.4, 10.5.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.0, "radius": [24.0, 29.0, 27.0, 22.0], "centre": [[0.0, 0.0], [4.0, 1.0], [6.0, 5.0], [2.0, 7.0]], "terms": [{"type": "lobes", "m": 3, "amp": 0.22, "phase_deg": 10.0, "twist_deg": 220.0}, {"type": "lobes", "m": 2, "amp": 0.1, "phase_deg": 70.0, "twist_deg": -120.0}]}, "metal": []}
```

</details>

## 6. Freeform 6x8 grid body

![Freeform 6x8 grid body](06_66b27c8062dceda3.png)

**Idea.** Chaotic-billiard style freeform body: 6 stations of 8 irregular radii (24 to 31) with a wandering centre, breaking symmetry by random ripples rather than by structured features.

**Evidence (agent).** objective 2.135 (nominal 3.41): 26 windows, 11 classified m0, 18 tracked, 8 dark; precise 0.4455, ambiguous 0.9579, median 3D error 3.974 mm; twins same-height ring 0.17, top-bottom 0.111. Weak ripples left the near-cylindrical symmetries in place.

Objective 2.13 (nominal 3.41), 18 tracked lines, 51948 unknowns. Body scaled by 0.853: 126 mm long, radii 20.2-26.6 mm, centreline wander 5.7 mm, sharpest wall crease 3.4 mm; 0.0 mL of metal in 0 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 2.1, 1.3, 2.3, 2.1, 2.4, 0.8.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 80.0, "stations": [{"c": [0.0, 0.0], "r": [28.0, 30.0, 27.0, 24.0, 25.0, 29.0, 31.0, 29.0]}, {"c": [2.0, 1.0], "r": [30.0, 27.0, 24.0, 26.0, 30.0, 31.0, 28.0, 27.0]}, {"c": [4.0, 3.0], "r": [27.0, 24.0, 27.0, 31.0, 30.0, 26.0, 24.0, 26.0]}, {"c": [3.0, 6.0], "r": [24.0, 27.0, 31.0, 28.0, 25.0, 24.0, 27.0, 30.0]}, {"c": [0.0, 5.0], "r": [28.0, 31.0, 27.0, 24.0, 26.0, 30.0, 30.0, 26.0]}, {"c": [-2.0, 3.0], "r": [30.0, 28.0, 25.0, 26.0, 29.0, 30.0, 27.0, 28.0]}]}, "metal": []}
```

</details>
