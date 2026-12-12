# Scoring history: what a "score" means in each brief

Read this before putting numbers from different briefs side by side (deck, paper, summaries).
**Scores are comparable within a brief, across arms. They are not comparable across briefs
without the conversions below.** Definitions are in `cavity/briefs.py`; this file is the summary
and the list of traps. Written 2026-12-03.

## What changed, brief by brief

| brief | what the score is | what changed from the one before |
|---|---|---|
| D0 | axial localization in fixed zones, fluid volume free (100-250 mL) | first version; rewards size (rank correlation with volume +0.60) |
| D1 | axial localization in 24 relative slabs, at a fixed 150 mL, two optimized probes | volume fixed so the score is shape only; probes added |
| D2 (D3 uses it) | percent of the fluid where a small heptane blob is localizable in 3D with no twin | new objective: 3D, zone-free; a body of revolution scores 0 |
| D4 | D2's score, counting only lines the probe pair sees (>= -20 dB) and that sit >= 2 linewidths from other visible lines | bench-calibrated trackability; same solves as D2, rescored |
| D5 | D4's score, NOMINAL (computed frequencies taken as exact) | geometry: 1-6 pins; print rules (pin length, 5 mm tip gap); mesh cap 330k |
| D6 | D4's score as the MEAN over 16 draws of 0.2 % rms frequency error per mode, probe pair kept; nominal kept beside it | objective is the jitter mean; open primitives; rounded rod tips; generic voxel print check (2 mm gaps); exact lattice; uncharged pre-solve failures (first 20); mesh cap 400k |

## Three numbers exist for a design; say which one

- **nominal**: computed lines taken as exact. D5's headline and search objective. In D6 it is
  `objective_nominal`.
- **under frequency error (jitter mean)**: D6's objective. For D4 and D5 it exists only as an
  after-the-fact rescore of delivered designs (`results/D4_robust.md`, the jitter column of
  `results/D5_varpins.md`).
- **print-tolerance copies**: the best design re-solved with every dimension moved by about
  0.15 mm. Reported as the mean with a failed copy counted as 0, and (D6 finalists) as the mean of
  the solved copies. State which.

For one design the nominal is the highest and the tolerance mean the lowest. D6 bests lose 2-11
points from nominal to objective and keep about 74 % of the objective in tolerance copies.

## Like for like, 48 calls (as of 2026-12-03; D6 agent rounds not finished)

| score | D5 agent | D5 fixed three pins | D6 no-agent arms (fixed3 / random grammar / predictor greedy) |
|---|---|---|---|
| nominal | 41.3 | 41.3 | 32.8 / 39.6 / 31.7 |
| under frequency error | 36.0 | 33.2 | 30.9 / 34.6 / 29.7 |
| tolerance copies, mean | 33.0 | 27.9 | 20.7 / 22.7 / 18.3 (failed copy = 0) |

## Traps

1. **"D6 scores are lower than D5" is mostly a change of yardstick.** D5's 41 is nominal; D6's
   31-35 is under frequency error. Like for like the briefs are close (33-36 against 30-35).
2. **D5 searched on the nominal score, D6 on the jitter mean.** D5 designs were selected for line
   spacing that the nominal score rewards and the bench would not; their nominal is inflated
   relative to D6's by selection, not only by definition.
3. **D5 carries two defects that D6 does not** (D5 stays as run): hanging pins failed to mesh and
   were charged (agent 38 % failed calls against 20 %), and the scoring lattice under-scored
   hand-written round radii (27 of 224 agent designs, 0 of 984 no-agent; mean 14.5 recorded, 19.9
   corrected on 16 re-scored). Both lean against the D5 agent arm.
4. **D6 carries its own defect**: the geometry kernel can drop a primitive near the wall without an
   error (40 of 751 solved designs at first count; `results/D6_dropped.md`). An affected best
   design is reported as it was solved.
5. **Tolerance copies are 8-10 points lower in D6 than in D5 and this is NOT yet explained.** The
   geometry and print rules differ and the two tolerance passes are separate code
   (`baselines/varpins_post.py`, `baselines/open_post.py`). Do not present it as "D6 designs are
   less robust" until the two passes have been checked to perturb comparably. OPEN.
6. **Budgets and starts differ**: D1-D4 gains are "over a starting design" with 12-20 extra
   solves; D5 and D6 are "best of 48 calls from nothing". A "+8.3" (D1) and a "35.3" (D6) are
   different kinds of number.
7. **Fluid volume**: D0-D5 designs with pins hold slightly less than 150 mL (147.95 mL measured on
   one D5 design: pin metal inside the end cone was not counted); D6 measures the solid.
8. **A run's best is the best of 48 noisy solves.** One solve carries about +-5 points (tolerance
   copies of one design differ by 4.7 sd). Pick final designs on tolerance copies, not on the
   objective, and quote the spread.
9. **The 48-call arm comparison and the finishing stage (long climbs, `D6_finish_*`) are separate
   experiments.** Do not mix their scores in one table without saying so.
10. **Everything is model-only.** No bench localization experiment exists.
