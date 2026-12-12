# Free exploration: F1_free_s0_b10

Unconstrained exploration by one agent (free-tube body, metal primitives). Not part of the comparison of the arms; localization performance is model-only. 10 of 10 solver calls used, 10 designs solved, 6 structures tried, cost $1.35.

**Agent's summary.** 10 charged calls: 6 concepts each solved once (calls 1-6), then a 4-call climb of the metal only on the baffle plus posts combination (calls 7-10). A bare twisted lobed bent tube scored 7.212 (nominal 11.56). Body-only alternatives were worse: an irregular 5x8 grid body scored 2.28 and a near-cylinder with seven helical wall bumps scored 0.641. Adding metal to the lobed body helped most: two slanted end posts gave 12.218 (nominal 16.17, jitter p10 9.25), and one inclined mid-height baffle plate gave 15.322 (nominal 21.57, but jitter std 8.98 and p10 5.08). Baffle plus both posts gave 15.632 (nominal 18.81, p10 9.925). The first climb step on its metal raised it to 28.464 (nominal 38.01, 26 tracked lines, localizable_3d 0.38, p10 19.255). The other three climb steps (24.941, 15.878, 16.873) were rejected. Round best: b1794fd6ca843c3f.

**Lessons.** Wall shaping alone (lobes, twist, grid irregularity) gave at most 7.2. Wall-mounted metal that reaches into the volume (posts, a baffle) gave the large gains, by splitting degenerate lines, adding top/bottom asymmetry and creating low re-entrant lines. Small bumps did nothing. The posts mainly bought robustness (jitter p10), the baffle mainly bought nominal score, and combining them kept both. Even a few climb steps on the metal alone almost doubled the objective (15.6 to 28.5), so the metal geometry is very sensitive and worth a longer climb. Print rules: rods need free length/diameter of 10 or less, and slanted metal must rise at 45 deg or more on its underside. Long axial vanes fail on thin gaps against the curved, bent wall. Next: a 15-25 call climb on b1794fd6ca843c3f, more posts or baffles aimed at the still-blind end zones (t<0.08, t>0.92), and baffle plus posts on a less extreme body.

Decision check: PASS

Print-tolerance copies: every dimension moved by about 0.15 mm, 5 copies per design (`freeform/post.py`). The mean of the solved copies, the lowest in brackets.

| # | concept | objective | nominal | tolerance copies: mean (lowest) | tracked lines | structure | found at call |
|---|---|---|---|---|---|---|---|
| 1 | Lobed tube + mid baffle + two end posts (climbed) | 28.5 | 38.0 | 23.8 (17.2) | 26 | tube (bent x4, radius x4, lobes m3, ribs n3) + 1 plate, 2 rod | 7 |
| 2 | Lobed tube + single mid-height baffle plate | 15.3 | 21.6 | 11.1 (8.3) | 21 | tube (bent x4, radius x4, lobes m3, ribs n3) + 1 plate | 5 |
| 3 | Lobed tube + two slanted end posts | 12.2 | 16.2 | 15.8 (13.5) | 22 | tube (bent x4, radius x4, lobes m3, ribs n3) + 2 rod | 4 |
| 4 | Bare twisted lobed bent tube | 7.2 | 11.6 | 11.4 (7.2) | 22 | tube (bent x4, radius x4, lobes m3, ribs n3) | 1 |
| 5 | Irregular free-grid body (5x8) | 2.3 | 5.0 | 1.6 (0.1) | 17 | grid 5x8 | 3 |
| 6 | Near-cylinder + helical bump train | 0.6 | 1.1 | 0.9 (0.5) | 17 | tube (bent x3, radius x3) + bump x7 | 2 |

## 1. Lobed tube + mid baffle + two end posts (climbed)

![Lobed tube + mid baffle + two end posts (climbed)](01_b1794fd6ca843c3f.png)

**Idea.** The mid-height inclined plate splits the cavity into two coupled halves and makes the field depend on height and side. The upward-slanted posts near each end pull modes down into re-entrant, strongly top/bottom-asymmetric low lines and spread the lines apart, which makes them robust to jitter.

**Evidence (agent).** Objective 28.464, nominal 38.01, jitter p10 19.255, std 6.735. 26 of 30 windows tracked, 4 dark, 0 crowded, 0 doublets. 21 windows with top/bottom asymmetry above 0.05. Twins: mirror_top_bottom 0.005, same_height_ring 0.10. Localizable_3d by height fifth 0.238/0.461/0.292/0.502/0.192. Still blind in axial zones 0-0.08 and 0.92-1.0.

Objective 28.46 (nominal 38.01), 26 tracked lines, 128070 unknowns. Body scaled by 0.919: 126 mm long, radii 18.2-28.7 mm, centreline wander 7.6 mm, sharpest wall crease 6.5 mm; 2.3 mL of metal in 3 solids. Print check: overhang 14.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.001 mL.

Tolerance copies: 24.2, 25.2, 26.4, 17.2, 26.0.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 80.0, "radius": [24.0, 28.0, 26.0, 22.0], "centre": [[0.0, 0.0], [5.0, 0.0], [8.0, 3.0], [4.0, 6.0]], "terms": [{"type": "lobes", "m": 3, "amp": 0.1, "phase_deg": 20.0, "twist_deg": 120.0}, {"type": "ribs", "n": 3, "amp": 0.04, "phase_deg": 0.0}]}, "metal": [{"type": "plate", "a": [0.2905, 0.9245, 299.8868], "b": [0.514, 0.4402, 300.7942], "width": 14.1949, "thick": 3.1566, "roll_deg": 173.9429}, {"type": "rod", "a": [-0.0556, 0.9705, 52.2171], "b": [0.3364, 0.2024, 57.5847], "ra": 3.4078, "rb": 2.4218}, {"type": "rod", "a": [0.5796, 1.0546, 131.3786], "b": [0.8251, 0.3393, 127.9405], "ra": 3.9701, "rb": 1.9756}]}
```

</details>

## 2. Lobed tube + single mid-height baffle plate

![Lobed tube + single mid-height baffle plate](02_f32aede651e3c2d4.png)

**Idea.** One inclined plate fixed to the wall at mid height acts as a partial iris between upper and lower sub-cavities, so line shifts depend strongly on which half the blob is in.

**Evidence (agent).** Objective 15.322 with nominal 21.57: the best nominal of the single-solve designs, but fragile (jitter std 8.977, p10 5.08). A near-degenerate pair at 4.165/4.1664 GHz (1.37 MHz apart). Localizable_3d 0.2157. Weakest in the bottom height fifth (0.022).

Objective 15.32 (nominal 21.57), 21 tracked lines, 61143 unknowns. Body scaled by 0.917: 126 mm long, radii 18.1-28.6 mm, centreline wander 7.5 mm, sharpest wall crease 6.4 mm; 1.2 mL of metal in 1 solids. Print check: overhang 13.2 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 9.8, 12.4, 8.3, 14.1, 11.0.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 80.0, "radius": [24.0, 28.0, 26.0, 22.0], "centre": [[0.0, 0.0], [5.0, 0.0], [8.0, 3.0], [4.0, 6.0]], "terms": [{"type": "lobes", "m": 3, "amp": 0.1, "phase_deg": 20.0, "twist_deg": 120.0}, {"type": "ribs", "n": 3, "amp": 0.04, "phase_deg": 0.0}]}, "metal": [{"type": "plate", "a": [0.32, 1.0, 300.0], "b": [0.6, 0.45, 300.0], "width": 12.0, "thick": 4.0, "roll_deg": 0.0}]}
```

</details>

## 3. Lobed tube + two slanted end posts

![Lobed tube + two slanted end posts](03_ff1ac9f0ba8825cd.png)

**Idea.** Re-entrant metal posts slanted upward from the wall near the bottom and top break the top/bottom symmetry and create low-frequency post modes.

**Evidence (agent).** Objective 12.218, nominal 16.17, p10 9.25 (robust). Lowest lines moved down to 2.10/2.19 GHz with top/bottom asymmetry 0.757/0.737. 22 of 29 windows tracked. The bottom height fifth was still 0.0 localizable.

Objective 12.22 (nominal 16.17), 22 tracked lines, 110625 unknowns. Body scaled by 0.917: 126 mm long, radii 18.2-28.6 mm, centreline wander 7.5 mm, sharpest wall crease 6.4 mm; 1.6 mL of metal in 2 solids. Print check: overhang 18.8 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 16.9, 14.9, 13.5, 17.4, 16.4.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 80.0, "radius": [24.0, 28.0, 26.0, 22.0], "centre": [[0.0, 0.0], [5.0, 0.0], [8.0, 3.0], [4.0, 6.0]], "terms": [{"type": "lobes", "m": 3, "amp": 0.1, "phase_deg": 20.0, "twist_deg": 120.0}, {"type": "ribs", "n": 3, "amp": 0.04, "phase_deg": 0.0}]}, "metal": [{"type": "rod", "a": [0.02, 1.0, 30.0], "b": [0.18, 0.25, 30.0], "ra": 4.0, "rb": 2.5}, {"type": "rod", "a": [0.72, 1.0, 230.0], "b": [0.93, 0.3, 230.0], "ra": 4.0, "rb": 2.5}]}
```

</details>

## 4. Bare twisted lobed bent tube

![Bare twisted lobed bent tube](04_e99caf58cbab19b0.png)

**Idea.** Chiral m=3 lobes twisted 120 deg, plus ribs and a bent centreline, break the rotational and mirror symmetries with the wall shape alone.

**Evidence (agent).** Objective 7.212, nominal 11.56, jitter std 3.563. 22 of 25 windows tracked. Localizable_3d 0.1156. Axial zones 0-0.08 and 0.92-1.0 below 3 sigma.

Objective 7.21 (nominal 11.56), 22 tracked lines, 63189 unknowns. Body scaled by 0.914: 125 mm long, radii 18.1-28.5 mm, centreline wander 7.5 mm, sharpest wall crease 6.4 mm; 0.0 mL of metal in 0 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 7.8, 8.6, 7.2, 15.5, 17.8.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 80.0, "radius": [24.0, 28.0, 26.0, 22.0], "centre": [[0.0, 0.0], [5.0, 0.0], [8.0, 3.0], [4.0, 6.0]], "terms": [{"type": "lobes", "m": 3, "amp": 0.1, "phase_deg": 20.0, "twist_deg": 120.0}, {"type": "ribs", "n": 3, "amp": 0.04, "phase_deg": 0.0}]}, "metal": []}
```

</details>

## 5. Irregular free-grid body (5x8)

![Irregular free-grid body (5x8)](05_fb05e294429c2080.png)

**Idea.** Random-looking per-station radii and centre offsets, to break every symmetry without metal.

**Evidence (agent).** Objective 2.28, nominal 5.01. 12 m0-type windows, 9 dark lines, only 17 tracked. Localizable_3d 0.0501. Top height fifth 0.0.

Objective 2.28 (nominal 5.01), 17 tracked lines, 46287 unknowns. Body scaled by 0.893: 131 mm long, radii 17.8-27.8 mm, centreline wander 4.8 mm, sharpest wall crease 3.6 mm; 0.0 mL of metal in 0 solids. Print check: overhang 0.0 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 1.3, 1.1, 1.7, 3.9, 0.1.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 85.0, "stations": [{"c": [0.0, 0.0], "r": [24.0, 26.0, 29.0, 27.0, 23.0, 21.0, 22.0, 23.0]}, {"c": [3.0, 1.0], "r": [28.0, 27.0, 24.0, 22.0, 24.0, 28.0, 31.0, 30.0]}, {"c": [5.0, -2.0], "r": [22.0, 25.0, 28.0, 30.0, 27.0, 23.0, 20.0, 21.0]}, {"c": [2.0, 2.0], "r": [27.0, 23.0, 21.0, 24.0, 28.0, 30.0, 29.0, 28.0]}, {"c": [-1.0, 0.0], "r": [23.0, 24.0, 26.0, 25.0, 22.0, 21.0, 23.0, 24.0]}]}, "metal": []}
```

</details>

## 6. Near-cylinder + helical bump train

![Near-cylinder + helical bump train](06_5f5fe274fcfec1d7.png)

**Idea.** Seven small metal bumps on a helix, meant to perturb the modes of a smooth tube at every height.

**Evidence (agent).** Objective 0.641, nominal 1.11. Only 6 windows with top/bottom asymmetry above 0.05, 7 dark lines, 17 tracked. Localizable_3d 0.0111. The small bumps barely break the symmetry.

Objective 0.64 (nominal 1.11), 17 tracked lines, 71091 unknowns. Body scaled by 0.894: 133 mm long, radii 21.6-23.2 mm, centreline wander 3.6 mm, sharpest wall crease 21.6 mm; 3.0 mL of metal in 7 solids. Print check: overhang 25.2 mm2 (wall 0.0 mm2), air trapped 0.0 mL, not draining 0.0 mL.

Tolerance copies: 1.6, 0.8, 0.8, 1.0, 0.5.

<details><summary>design as written</summary>

```json
{"body": {"kind": "tube", "height_mm": 90.0, "radius": [26.0, 24.0, 26.0], "centre": [[0.0, 0.0], [3.0, 2.0], [0.0, 4.0]], "terms": []}, "metal": [{"type": "bump", "c": [0.08, 1.0, 0.0], "r": 6.0, "repeat": {"n": 7, "dt": 0.14, "dphi": 77.0}}]}
```

</details>
