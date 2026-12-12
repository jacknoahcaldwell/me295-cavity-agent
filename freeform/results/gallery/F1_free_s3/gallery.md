# Free exploration: F1_free_s3

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 120 of 120 solver calls used, 120 designs solved, 11 structures tried, cost $8.48.

**Agent's summary.** 12 structures in 120 charged calls. The objective is the mean over 16 jitter draws; its nominal equals 100 x localizable_3d. End-to-end metal conductors were decisive: metal-free shells scored 0.49 to 5.096; one tilted rod 21.626; two skew rods 30.246 in a plain tube and 38.108 in a bent, twisted-lobe shell, climbed to 43.208 (885224e420905207, round best). A third conductor through the funnel tips gave the most robust design (41.838, p10 37.015). A free-form grid shell reached 38.735 and a plate-strip pair 35.364 with half the metal. Failures: coupled chambers 0.49, wall bumps 1.573, C2-placed posts 9.212 (0683351d1ca2db41), three rods 20.373 (crowding under jitter).

**Lessons.** Worked: inner conductors joining the end walls (25 modes in band without metal, 29 with one rod, 31-32 with two, 34-35 with three) plus an asymmetric shell (two rods: 30.246 plain vs 38.108 bent and twisted, doublets gone). Climbs raised every concept (38.108 to 43.208, 34.235 to 41.838, 29.222 to 38.735, 26.229 to 35.364), but the landscape is rugged (climb moves scored 15.693 to 41.641) and the best stalled after its first 20 calls. Rank by jitter mean: crowded spectra lose lines under jitter. Did not work: wall-only shapes (accidental twins), coupled chambers (near-degenerate pairs under 15 MHz), bumps, C2-symmetric posts (top-bottom twins 0.323). Big edits reset a tuned spectrum: strip graft 29.866, narrowed ends 19.496 although the bottom fifth rose from 0.129 to 0.264. The bottom funnel remains the blind region; conductors near the ports help (0.303). Next: climb the three-conductor design with --free metal, put two rods plus a strip in the grid shell, place posts asymmetrically, shrink end radii in small steps.

Decision check: PASS

Print-tolerance copies: every dimension moved by about 0.15 mm, 6 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | Skew rod pair in a bent, twisted-lobe shell | 43.2 | 48.8 | 38.5 (34.1) | 28 | tube (bent x4, radius x4, lobes m2) + 2 rod | 25 |
| 2 | Two rods plus a port-to-port strip | 41.8 | 43.9 | 40.8 (40.8) | 28 | tube (bent x4, radius x4, lobes m2) + 2 rod, 1 plate | 88 |
| 3 | Lumpy free-form grid shell with a rod and a strip | 38.7 | 41.9 | 26.4 (22.7) | 27 | grid 4x8 + 1 plate, 1 rod | 108 |
| 4 | Strip-line pair in a plain tube | 35.4 | 41.6 | 30.2 (25.8) | 26 | tube (radius x3) + 2 plate | 112 |
| 5 | Single tilted rod (Sinai scatterer) | 21.6 | 26.0 | 20.0 (12.9) | 20 | tube (radius x3) + 1 rod | 4 |
| 6 | Metal-free bent, twisted, ribbed shell | 5.1 | 5.9 | 3.5 (1.7) | 20 | tube (bent x4, radius x4, lobes m2, ribs n3) | 1 |

## 1. Skew rod pair in a bent, twisted-lobe shell

![Skew rod pair in a bent, twisted-lobe shell](01_885224e420905207.png)

**Idea.** Two thick rods join the bottom and top end walls along skew, tilted lines inside a shell with a bent centreline and a twisting elliptical (m=2) section. Each rod is an inner conductor that adds coax-like modes (field falling as 1/r from the rod, standing along it) and scatters the shell modes like a Sinai obstacle; the bent, twisting shell removes the symmetries the rods leave.

**Evidence (agent).** objective 43.208 (nominal 48.76, jitter std 5.765, p10 34.415); 31 modes in band, 28 of 30 windows tracked, 0 dark, 2 crowded; localizable_3d 0.4876, ambiguous 0.4174, precise 0.669; twins mostly other (0.341), same-height ring 0.061. Blind region: bottom funnel (height fifths 0.129, 0.491, 0.551, 0.51, 0.41). Single solve a8b54a5905c0b541 38.108, climbed to 43.208 in 20 calls; 22 more calls found nothing higher. Same rods in a plain tube (3dc2f641ca62460c): 30.246 with 4 doublet windows.

Objective 43.21 (nominal 48.76), 28 tracked lines, 141213 unknowns. Body scaled by 0.930: 129 mm long, radii 18.9-29.2 mm, centreline wander 5.0 mm, sharpest wall crease 15.4 mm; 12.8 mL of metal in 2 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.001 mL.

Tolerance copies: 38.4, 34.1, 39.3, 35.3, 38.5, 45.4.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 77.8434, "radius": [25.1442, 28.0617, 25.9906, 23.2614], "centre": [[-0.9291, 0.2021], [4.5141, -1.7229], [1.9075, 3.8475], [-4.1702, 1.7455]], "terms": [{"type": "lobes", "m": 2, "amp": 0.127, "phase_deg": 12.8755, "twist_deg": 88.4433}]}, "metal": [{"type": "rod", "a": [0.007, 0.5895, 25.6223], "b": [1.0028, 0.4375, 133.2832], "ra": 4.8795, "rb": 4.694}, {"type": "rod", "a": [-0.0268, 0.4754, 233.3787], "b": [1.0142, 0.5688, 299.91], "ra": 4.7072, "rb": 4.8637}]}
```

</details>

## 2. Two rods plus a port-to-port strip

![Two rods plus a port-to-port strip](02_64c1e1f6495d3c7e.png)

**Idea.** Same shell and rods plus a thin plate strip passing near both ports: a third conductor that carries a coax-like field into the funnel tips, where the shell modes are cut off, and adds a third mode family.

**Evidence (agent).** objective 41.838 (nominal 43.88), most robust of the round (jitter std 3.066, p10 37.015); 34 modes, 28 tracked, 6 dark; localizable_3d 0.4388, ambiguous 0.4258; bottom fifth 0.303 vs 0.129 in the best. Single solve 100caba0f8f5fae1 34.235 (nominal 42.77), climbed to 41.838 in two climbs (20 and 15 calls). Grafting the strip onto the tuned best without a climb (471856f34f45e263) gave 29.866 with 9 dark lines.

Objective 41.84 (nominal 43.88), 28 tracked lines, 136275 unknowns. Body scaled by 0.904: 128 mm long, radii 19.3-29.7 mm, centreline wander 7.2 mm, sharpest wall crease 8.6 mm; 15.3 mL of metal in 3 solids. Print check: overhang 11.8 mm2 (wall 0.0 mm2), air trapped 0.001 mL, not draining 0.001 mL.

Tolerance copies: failed, failed, failed, failed, failed, 40.8.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 77.6596, "radius": [25.7042, 28.9994, 27.7599, 24.7917], "centre": [[2.5971, -2.9846], [4.7369, -1.7613], [2.0028, 2.5425], [-4.4671, 0.6953]], "terms": [{"type": "lobes", "m": 2, "amp": 0.1369, "phase_deg": 6.4239, "twist_deg": 139.8698}]}, "metal": [{"type": "rod", "a": [-0.0204, 0.6158, 24.0869], "b": [0.9941, 0.4539, 139.8095], "ra": 4.7278, "rb": 4.7017}, {"type": "rod", "a": [-0.0062, 0.515, 242.6851], "b": [0.9258, 0.6752, 303.7775], "ra": 4.8935, "rb": 4.6803}, {"type": "plate", "a": [-0.3686, 0.1129, 105.4049], "b": [1.2439, 0.2336, 229.2203], "width": 10.0843, "thick": 3.0328, "roll_deg": 30.9721}]}
```

</details>

## 3. Lumpy free-form grid shell with a rod and a strip

![Lumpy free-form grid shell with a rod and a strip](03_aaba4695f9773d00.png)

**Idea.** A 4x8 grid body with irregular radii and wandering centres (no repeated section, no symmetry), spanned end to end by one tilted rod and one tilted strip.

**Evidence (agent).** objective 38.735 (nominal 41.88, jitter std 3.641); 34 modes, 27 tracked, 7 dark; localizable_3d 0.4188, ambiguous 0.4583; top-bottom twins 0.006; 25 of 27 tracked windows top-bottom asymmetric above 0.05; both ends weak (fifths 0.194 and 0.176). Single solve d6a8d1ccd06c91cb 29.222, climbed to 38.735 in two 10-call climbs.

Objective 38.73 (nominal 41.88), 27 tracked lines, 111987 unknowns. Body scaled by 0.882: 137 mm long, radii 15.4-30.7 mm, centreline wander 11.1 mm, sharpest wall crease 3.6 mm; 12.0 mL of metal in 2 solids. Print check: overhang 0.2 mm2 (wall 1.8 mm2), air trapped 0.0 mL, not draining 0.047 mL.

Tolerance copies: failed, 27.0, 26.8, 22.7, 25.9, 29.8.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.8525, "stations": [{"c": [-4.5749, -2.1312], "r": [23.9286, 30.4353, 26.3632, 29.7155, 24.6359, 24.8742, 23.7172, 17.4712]}, {"c": [5.7793, 1.7426], "r": [28.5727, 29.9659, 23.5698, 26.4234, 23.7811, 25.7292, 29.4947, 34.7675]}, {"c": [-3.9236, 4.3453], "r": [28.8544, 20.845, 23.6782, 27.2018, 28.1332, 26.2213, 27.4019, 26.9603]}, {"c": [4.0376, 7.0842], "r": [20.8323, 20.764, 24.2438, 26.7012, 26.8844, 21.5742, 19.8947, 22.3247]}]}, "metal": [{"type": "plate", "a": [-0.2409, 0.5714, 44.5079], "b": [1.3106, 0.5714, 128.0569], "width": 15.0883, "thick": 3.4314, "roll_deg": 1.1987}, {"type": "rod", "a": [-0.0033, 0.4808, 263.8989], "b": [0.9876, 0.5525, 306.8575], "ra": 4.918, "rb": 4.4276}]}
```

</details>

## 4. Strip-line pair in a plain tube

![Strip-line pair in a plain tube](04_51559ec43974819f.png)

**Idea.** Two thin tilted plate strips as skew inner conductors in a nearly straight round tube: the coax-like modes and symmetry breaking of rods with half the metal and no slenderness limit.

**Evidence (agent).** objective 35.364 (nominal 41.56, jitter std 3.338); metal 6.304 mL vs 12.849 mL in the best; 31 modes, 26 tracked, 4 dark; localizable_3d 0.4156, ambiguous 0.5106, precise 0.6734 (highest in the gallery). Single solve e8c12e77167d64a0 26.229, 35.364 after a 9-call climb. Same strips in the bent shell: 22.134 single (a0333dcec6780ae6).

Objective 35.36 (nominal 41.56), 26 tracked lines, 53493 unknowns. Body scaled by 0.893: 128 mm long, radii 22.5-24.9 mm, centreline wander 0.0 mm, sharpest wall crease 22.5 mm; 6.3 mL of metal in 2 solids. Print check: overhang 0.2 mm2 (wall 0.2 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 28.1, 30.5, 31.7, 34.3, 25.8, 31.0.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 81.7514, "radius": [26.7825, 25.0329, 27.906]}, "metal": [{"type": "plate", "a": [-0.334, 0.5857, 25.3321], "b": [1.1151, 0.2564, 120.6575], "width": 12.7657, "thick": 3.0, "roll_deg": 5.4666}, {"type": "plate", "a": [-0.2993, 0.541, 226.0489], "b": [1.3217, 0.7345, 309.3701], "width": 9.0281, "thick": 3.1662, "roll_deg": 64.427}]}
```

</details>

## 5. Single tilted rod (Sinai scatterer)

![Single tilted rod (Sinai scatterer)](05_6a41c4c4a4166d6e.png)

**Idea.** One thick rod tilted across a nearly straight round tube from bottom wall to top wall: the minimal symmetry breaker, adding one coax-like mode family.

**Evidence (agent).** objective 21.626 (nominal 26.03); 29 modes in band vs 25 without metal; 20 tracked, 5 dark; localizable_3d 0.2603, ambiguous 0.6886; same-height-ring twins 0.255. Single solve. A second rod gave 30.246; a third (d896b71d17aceaa1) gave nominal 32.79 but jitter mean 20.373, tracked lines falling from 23 to 19.38 under jitter.

Objective 21.63 (nominal 26.03), 20 tracked lines, 95487 unknowns. Body scaled by 0.912: 127 mm long, radii 22.9-24.6 mm, centreline wander 0.0 mm, sharpest wall crease 22.9 mm; 6.4 mL of metal in 1 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.001 mL.

Tolerance copies: 23.6, 20.9, 19.1, 22.7, 20.9, 12.9.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 80.0, "radius": [26.0, 25.0, 27.0]}, "metal": [{"type": "rod", "a": [0.0, 0.55, 30.0], "b": [1.0, 0.45, 170.0], "ra": 4.8, "rb": 4.8}]}
```

</details>

## 6. Metal-free bent, twisted, ribbed shell

![Metal-free bent, twisted, ribbed shell](06_15fba98235cc9c4b.png)

**Idea.** Break all symmetry with the wall alone: tapered radius, bent centreline, twisting m=2 lobes, n=3 ribs, no metal.

**Evidence (agent).** objective 5.096 (nominal 5.86); 25 modes, 20 tracked, 4 dark; localizable_3d 0.0586, ambiguous 0.9338; twins other 0.763, same-height ring 0.139. Single solve. Other wall-only ideas were worse: coupled chambers (f080e172efc5e1dd) 0.49, helical wall bumps (388c2e5091b7ac13) 1.573.

Objective 5.10 (nominal 5.86), 20 tracked lines, 79416 unknowns. Body scaled by 0.925: 135 mm long, radii 14.7-30.4 mm, centreline wander 5.4 mm, sharpest wall crease 4.2 mm; 0.0 mL of metal in 0 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 3.4, 4.5, 3.1, 1.7, 4.9, 3.6.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.0, "radius": [22.0, 27.0, 24.0, 19.0], "centre": [[0.0, 0.0], [4.0, -2.0], [2.0, 5.0], [-5.0, 3.0]], "terms": [{"type": "lobes", "m": 2, "amp": 0.18, "phase_deg": 15.0, "twist_deg": 150.0}, {"type": "ribs", "n": 3, "amp": 0.05, "phase_deg": 40.0}]}, "metal": []}
```

</details>
