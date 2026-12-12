# Free exploration: F1_free_s2

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 119 of 120 solver calls used, 119 designs solved, 11 structures tried, cost $20.38.

**Agent's summary.** Explored 11 structures with 119 of 120 charged calls. The score is the share of blob positions localizable in 3D (in percent), averaged over 16 jitter draws; ambiguity (far-away twins) was the main limiter. Body-only shapes topped out at 14.943 (twisted m2+m3 lobed tube, 21 tracked lines, ambiguous_3d 0.8044). Tilted metal wall rods were the decisive lever: 3 rods 14.886, 7 rods 21.446, 11 rods on a golden-angle helix 36.909, climbed to 38.663 (nominal 42.49, 30 of 35 lines tracked, ambiguous_3d 0.4947, median 3D error 2.752 mm). The rods add resonances at 2.0434-2.6089 GHz, below the first cavity line, and hot spots along their length. More or different metal did not beat it: 16 rods 25.789 and 30.728 (15 and 13 dark lines), 8 fins 24.648 (all 7 fin resonances dark), round sections 27.574, taller body 29.741, thicker rods 30.844, a tight 32.73 deg spiral 18.83. 64 further climb moves around the best returned 14.869-37.466, none better. The cones leading to the ports stay blind (bottom height fifth at most 0.166 in all returned diagnostics).

**Lessons.** What worked: coherent asymmetry plus field-concentrating metal. A twisted m2 ellipse with m3 lobes and a bent axis beat a near-circular m1 body (3.876, 13 m0 lines) and random wall roughness (0.152, precise 0.3961). Tilted wall rods at golden-angle spacing gave the jump, and the score follows the tracked-line count: rod-forest samples with 21-22 tracked lines scored 12.725-19.274, the best has 30. What did not: past about 11 rods the rod resonances localize on single rods and go dark, because a line needs peak S21 >= -20 dB between both wall probes (16 rods: 15 and 13 dark lines); fin resonances were all dark; a tight 32.73 deg spiral left sectors uncovered (one sector 0.127); equal rods in a round body left only 2 rod lines in band. The landscape is rugged: small climb moves scattered the objective between 12.725 and 38.663 and only one move was ever kept on the best structure, so the hill climb acts like random sampling. Next: make rod lines visible to both probes (rods whose tips approach the mid-height wall band, or coupled rod pairs), put a field-carrying feature into the blind port cones, and set rod lengths deliberately so all rod lines land in band with wide spacing.

Decision check: PASS

Print-tolerance copies: every dimension moved by about 0.15 mm, 6 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | Golden-angle helical rod forest | 38.7 | 42.5 | 28.1 (25.4) | 30 | tube (bent x4, radius x4, lobes m2, lobes m3) + rod x11 | 20 |
| 2 | Two-family rod forest | 30.7 | 36.0 | 29.2 (21.9) | 28 | tube (bent x4, radius x4, lobes m2, lobes m3) + 2 rod x8 | 28 |
| 3 | Rod forest in a round-section tube | 27.6 | 34.9 | 20.7 (18.0) | 26 | tube (bent x4, radius x4) + rod x11 | 32 |
| 4 | Helical fin forest | 24.6 | 34.5 | all failed | 23 | tube (bent x4, radius x4, lobes m2, lobes m3) + plate x8 | 61 |
| 5 | Chiral twisted lobed tube (no metal) | 14.9 | 18.2 | 12.9 (11.4) | 21 | tube (bent x4, radius x4, lobes m2, lobes m3) | 69 |
| 6 | Random potato grid body (no metal) | 0.2 | 0.2 | 0.8 (0.2) | 18 | grid 6x12 | 4 |

## 1. Golden-angle helical rod forest

![Golden-angle helical rod forest](01_f6f599c9b0a77377.png)

**Idea.** Eleven tilted metal rods grow from the wall of the chiral lobed tube, spaced 137.7578 deg and 0.0695 of the height apart on a helix (ra 3.0562, rb 2.4809 mm). Each rod is a quarter-wave post: it adds a line in the empty band below the first cavity mode and concentrates E along its length and tip, so a blob near any rod shifts several lines strongly; the helix spreads these hot spots over all heights and sectors, and the twisted body removes rotation and mirror twins.

**Evidence (agent).** objective 38.663, nominal 42.49 (jitter std 3.312, p10 34.88); 35 lines in band, 30 tracked, 4 dark, 1 crowded; 7 rod lines at 2.0434-2.6089 GHz below the first cavity line at 3.3861 GHz; localizable_3d 0.4249, precise 0.6259, ambiguous 0.4947 (twins: other 0.391, same-height ring 0.095, mirror top-bottom 0.003); median 3D error 2.752 mm; by height fifth 0.064/0.441/0.509/0.474/0.253 with axial zones 0-0.08 and 0.92-1.0 below 3 sigma (port cones blind); rod-count trend 3 rods 14.886, 7 rods 21.446, 11 rods 36.909 before climbing.

Objective 38.66 (nominal 42.49), 30 tracked lines, 302409 unknowns. Body scaled by 0.910: 142 mm long, radii 13.2-30.3 mm, centreline wander 7.4 mm, sharpest wall crease 4.3 mm; 6.7 mL of metal in 11 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.003 mL.

Tolerance copies: 28.7, 25.8, 29.6, 25.4, 31.7, 27.2.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 100.0, "radius": [21.0, 27.0, 25.0, 19.0], "centre": [[0.0, 0.0], [6.0, 2.0], [3.0, 8.0], [-4.0, 5.0]], "terms": [{"type": "lobes", "m": 2, "amp": 0.18, "phase_deg": 0.0, "twist_deg": 150.0}, {"type": "lobes", "m": 3, "amp": 0.07, "phase_deg": 35.0, "twist_deg": -80.0}]}, "metal": [{"type": "rod", "a": [0.0457, 0.9985, 358.8445], "b": [0.2556, 0.4083, 13.1861], "ra": 3.0562, "rb": 2.4809, "repeat": {"n": 11, "dt": 0.0695, "dphi": 137.7578}}]}
```

</details>

## 2. Two-family rod forest

![Two-family rod forest](02_f54c30549b618708.png)

**Idea.** Two interleaved golden-angle helices of 8 long and 8 short wall rods (the 16-primitive limit), so that rod resonances fill the whole gap below the first cavity line and the volume gets more hot spots than the single forest.

**Evidence (agent).** objective 30.728, nominal 36.04; 43 lines in band but only 28 tracked: 13 dark, 2 crowded, 8 of the dark lines between 2.3085 and 3.6682 GHz where the rod resonances sit; localizable_3d 0.3604, ambiguous 0.5072; the other samples returned 24.179, 27.485, 21.255; heavy mesh (512043 unknowns, one 40-min solver timeout). An earlier 12+4 variant with rods in the port cones scored 25.789 with 15 of 41 lines dark.

Objective 30.73 (nominal 36.04), 28 tracked lines, 512043 unknowns. Body scaled by 0.920: 143 mm long, radii 13.3-30.7 mm, centreline wander 7.5 mm, sharpest wall crease 4.3 mm; 12.0 mL of metal in 16 solids. Print check: overhang 25.8 mm2 (wall 0.0 mm2), air trapped 0.001 mL, not draining 0.007 mL.

Tolerance copies: 33.8, 30.7, 21.9, 28.0, failed, 31.8.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 100.0, "radius": [21.0, 27.0, 25.0, 19.0], "centre": [[0.0, 0.0], [6.0, 2.0], [3.0, 8.0], [-4.0, 5.0]], "terms": [{"type": "lobes", "m": 2, "amp": 0.18, "phase_deg": 0.0, "twist_deg": 150.0}, {"type": "lobes", "m": 3, "amp": 0.07, "phase_deg": 35.0, "twist_deg": -80.0}]}, "metal": [{"type": "rod", "a": [0.0552, 1.1535, 10.8985], "b": [0.4338, 0.5093, 45.2205], "ra": 2.3129, "rb": 1.992, "repeat": {"n": 8, "dt": 0.0817, "dphi": 127.5733}}, {"type": "rod", "a": [-0.0489, 1.0631, 104.9048], "b": [0.3522, 0.6364, 82.1107], "ra": 3.2973, "rb": 2.6071, "repeat": {"n": 8, "dt": 0.0893, "dphi": 131.0227}}]}
```

</details>

## 3. Rod forest in a round-section tube

![Rod forest in a round-section tube](03_936dcd0abd25fdb0.png)

**Idea.** The same 11-rod golden-angle helix in a bent, radius-varying tube without lobes: rods of nearly equal length were meant to share one resonance and hybridize into collective rod modes spread over many rods, which both wall probes could see.

**Evidence (agent).** objective 27.574, nominal 34.94; 35 lines in band, 26 tracked, 6 dark, 3 crowded; only 2 rod lines in band (2.0788 and 2.2019 GHz), both dark; localizable_3d 0.3494, ambiguous 0.5578 (same-height ring twins 0.121); height fifths 0.135/0.528/0.506/0.197/0.016; the other samples returned 22.861 and 22.083.

Objective 27.57 (nominal 34.94), 26 tracked lines, 282435 unknowns. Body scaled by 0.924: 135 mm long, radii 17.6-24.8 mm, centreline wander 7.5 mm, sharpest wall crease 17.6 mm; 7.3 mL of metal in 11 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.002 mL.

Tolerance copies: 18.0, 18.5, 23.0, 19.5, 24.0, 21.1.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 100.0, "radius": [21.0, 27.0, 25.0, 19.0], "centre": [[0.0, 0.0], [6.0, 2.0], [3.0, 8.0], [-4.0, 5.0]]}, "metal": [{"type": "rod", "a": [-0.0539, 1.0393, 10.8334], "b": [0.2134, 0.4777, 337.8209], "ra": 2.793, "rb": 2.6989, "repeat": {"n": 11, "dt": 0.0276, "dphi": 153.0461}}]}
```

</details>

## 4. Helical fin forest

![Helical fin forest](04_d26b9fdab0772152.png)

**Idea.** Eight tilted metal fins (narrow plates) on a golden-angle helix from the wall: fin edges concentrate E like ridges and the large asymmetric scatterers mix the cavity modes; a plate-based alternative to rods with a much cheaper mesh.

**Evidence (agent).** objective 24.648, nominal 34.52 (jitter std 6.652, p10 15.455); 34 lines in band, 23 tracked, 11 dark, including all 7 fin resonances at 2.2608-3.3512 GHz; localizable_3d 0.3452, precise 0.5994, ambiguous 0.5856; the other 8 samples returned 15.065-19.667.

Objective 24.65 (nominal 34.52), 23 tracked lines, 76089 unknowns. Body scaled by 0.909: 142 mm long, radii 13.2-30.3 mm, centreline wander 7.4 mm, sharpest wall crease 4.2 mm; 6.1 mL of metal in 8 solids. Print check: overhang 8.8 mm2 (wall 0.0 mm2), air trapped 0.001 mL, not draining 0.002 mL.

Tolerance copies: failed, failed, failed, failed, failed, failed.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 100.0, "radius": [21.0, 27.0, 25.0, 19.0], "centre": [[0.0, 0.0], [6.0, 2.0], [3.0, 8.0], [-4.0, 5.0]], "terms": [{"type": "lobes", "m": 2, "amp": 0.18, "phase_deg": 0.0, "twist_deg": 150.0}, {"type": "lobes", "m": 3, "amp": 0.07, "phase_deg": 35.0, "twist_deg": -80.0}]}, "metal": [{"type": "plate", "a": [0.0719, 1.0841, 10.7877], "b": [0.2796, 0.5091, 4.9815], "width": 13.2103, "thick": 3.0, "roll_deg": 0.3727, "repeat": {"n": 8, "dt": 0.0731, "dphi": 142.015}}]}
```

</details>

## 5. Chiral twisted lobed tube (no metal)

![Chiral twisted lobed tube (no metal)](05_ca956981405854f4.png)

**Idea.** Body only: a strong m2 ellipse twisted along the height, counter-twisted m3 lobes and a bent centreline, so no rotation or mirror maps the cavity onto itself and the |E|^2 patterns change with both height and angle.

**Evidence (agent).** objective 14.943, nominal 18.17; 25 lines in band, 21 tracked, 4 dark, 0 crowded; localizable_3d 0.1817, precise 0.5949, ambiguous 0.8044 (other twins 0.692, same-height ring 0.086); height fifths 0.077/0.159/0.212/0.224/0.073; the same body with a weak m1 lobe instead of m2 scored 3.876 with 13 m0 lines; 8 samples of this structure, best 14.943.

Objective 14.94 (nominal 18.17), 21 tracked lines, 84264 unknowns. Body scaled by 0.892: 143 mm long, radii 10.4-32.3 mm, centreline wander 8.0 mm, sharpest wall crease 2.2 mm; 0.0 mL of metal in 0 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 11.4, 11.4, 16.3, 14.1, 12.0, 11.9.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 103.8127, "radius": [20.1661, 27.8774, 24.1546, 17.1041], "centre": [[-1.3739, -0.7487], [4.161, 2.4193], [3.6183, 7.026], [-3.8683, 4.8738]], "terms": [{"type": "lobes", "m": 2, "amp": 0.2866, "phase_deg": 3.4809, "twist_deg": 264.249}, {"type": "lobes", "m": 3, "amp": 0.0675, "phase_deg": 36.3436, "twist_deg": -62.7398}]}, "metal": []}
```

</details>

## 6. Random potato grid body (no metal)

![Random potato grid body (no metal)](06_ad0eda9e24986b5f.png)

**Idea.** A free grid body (6 stations x 12 radii) with random radius bumps and a wandering centre, meant to make the cavity chaotic, with no symmetry and level repulsion, without any metal.

**Evidence (agent).** objective 0.152, nominal 0.22; 24 lines in band, 18 tracked, 6 dark; precise only 0.3961 and ambiguous 0.9924 (other twins 0.792, same-height ring 0.177); localizable_3d 0.0022 with no height fifth above 0.004; single solve: small random wall bumps gave low-contrast modes instead of useful chaos.

Objective 0.15 (nominal 0.22), 18 tracked lines, 66315 unknowns. Body scaled by 0.894: 139 mm long, radii 15.9-26.9 mm, centreline wander 6.0 mm, sharpest wall crease 6.3 mm; 0.0 mL of metal in 0 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 2.1, 0.2, 0.7, 0.6, 0.9, 0.5.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 100.0, "stations": [{"c": [0.0, 0.0], "r": [20.0, 22.0, 25.0, 24.0, 21.0, 19.0, 18.0, 19.0, 22.0, 24.0, 23.0, 21.0]}, {"c": [3.0, 1.0], "r": [24.0, 27.0, 29.0, 27.0, 23.0, 21.0, 22.0, 25.0, 28.0, 27.0, 24.0, 22.0]}, {"c": [5.0, 3.0], "r": [27.0, 28.0, 26.0, 23.0, 22.0, 24.0, 28.0, 30.0, 29.0, 25.0, 23.0, 25.0]}, {"c": [3.0, 6.0], "r": [28.0, 25.0, 22.0, 21.0, 24.0, 28.0, 30.0, 28.0, 24.0, 22.0, 24.0, 27.0]}, {"c": [0.0, 6.0], "r": [25.0, 22.0, 20.0, 22.0, 26.0, 28.0, 26.0, 23.0, 21.0, 21.0, 23.0, 25.0]}, {"c": [-2.0, 4.0], "r": [21.0, 19.0, 18.0, 20.0, 23.0, 24.0, 22.0, 20.0, 18.0, 18.0, 19.0, 20.0]}]}, "metal": []}
```

</details>
