# Does the score reward cavity size?  400 cached D0 designs re-scored (no new solves)

Spearman rank correlation with fluid volume (1 = bigger always scores higher), and the top-5 designs' median volume.

| score | rho(volume) | rho, revolved only | median vol of top 5 (mL) | best design |
|---|---|---|---|---|
| axial 6 mm (D0) | +0.60 | +0.60 | 240 | 22.93 (frustum+coax, 220 mL) |
| axial_rel K=12 | +0.50 | +0.49 | 250 | 11.00 (wall, 250 mL) |
| axial_rel K=16 | +0.56 | +0.55 | 241 | 15.00 (frustum, 241 mL) |
| axial_rel K=24 | +0.59 | +0.59 | 240 | 21.15 (frustum+coax, 240 mL) |
| axial_rel K=32 | +0.60 | +0.60 | 240 | 22.91 (frustum+coax, 220 mL) |

Mean score by volume bin:

| score | 100-140 mL | 140-180 mL | 180-220 mL | 220-251 mL |
|---|---|---|---|---|
| axial 6 mm (D0) | 8.34 (n=35) | 10.04 (n=66) | 13.90 (n=104) | 16.18 (n=195) |
| axial_rel K=12 | 7.65 (n=35) | 8.69 (n=66) | 9.93 (n=104) | 10.35 (n=195) |
| axial_rel K=16 | 8.28 (n=35) | 9.87 (n=66) | 12.31 (n=104) | 13.28 (n=195) |
| axial_rel K=24 | 8.50 (n=35) | 10.19 (n=66) | 13.95 (n=104) | 15.98 (n=195) |
| axial_rel K=32 | 8.47 (n=35) | 10.18 (n=66) | 14.04 (n=104) | 16.24 (n=195) |
