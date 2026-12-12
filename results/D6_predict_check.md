# D6: the first-order predictor against real solves

Each row: a solved base design, one primitive added, the pair solved again. Predicted shifts come from the base's cached fields (`cavity/predict.py`, gain 1); actual shifts are solved minus base, mode by mode in frequency order, in-band modes only. The solved body is re-sized to keep the fluid volume; the prediction allows for that with a uniform shift.

| base | added | metal mL | modes | actual shift, median / max MHz | correlation | best gain | rms error MHz: gain 1 / best gain / predicting no change | sign right (shifts over 5 MHz) |
|---|---|---|---|---|---|---|---|---|
| A | wall bump r6 | 0.35 | 27 | 8.5 / 88.8 | 0.92 | 2.76 | 16.1 / 9.2 / 22.7 | 19 of 19 |
| A | standing rod r3 | 0.86 | 27 | 29.3 / 210.7 | 0.45 | 1.67 | 57.7 / 56.2 / 65.2 | 15 of 23 |
| A | hanging rod r3 | 0.89 | 27 | 24.6 / 244.3 | 0.41 | 1.85 | 57.0 / 54.6 / 65.4 | 14 of 21 |
| A | wall fin | 0.35 | 27 | 17.2 / 285.1 | 0.73 | 6.00 | 61.0 / 44.5 / 67.0 | 20 of 24 |
| A | small bump r4 | 0.13 | 27 | 2.7 / 17.9 | 0.93 | 2.25 | 3.9 / 2.6 / 5.8 | 5 of 5 |
| B | wall bump r6 | 0.37 | 26 | 8.9 / 76.8 | 0.81 | 2.93 | 15.0 / 10.8 / 19.2 | 16 of 18 |
| B | standing rod r3 | 1.04 | 26 | 21.4 / 207.6 | 0.60 | 2.11 | 73.2 / 67.6 / 86.3 | 16 of 23 |
| B | tilted rod | 0.70 | 26 | 31.4 / 217.4 | 0.14 | 1.64 | 68.5 / 68.0 / 71.3 | 15 of 23 |
| B | standing rod r4 | 1.65 | 26 | 23.8 / 204.6 | 0.37 | 0.79 | 61.2 / 60.7 / 66.4 | 15 of 25 |
| B | bottom cut 15 deg | 31.29 | 26 | 49.2 / 316.3 | 0.07 | 0.11 | 302.7 / 91.5 / 98.7 | 15 of 23 |

All 265 mode shifts together: correlation 0.14, best single gain 0.15, rms error 107.0 MHz at gain 1 and 61.5 MHz at that gain (predicting no change: 63.5 MHz); sign right on 149 of 203 shifts over 5 MHz.
(The pooled figures are dominated by the cut, which is far outside first order.)

## By kind of primitive

| kind | pairs | correlation (mean) | best gain (range) | sign right (shifts over 5 MHz) | verdict |
|---|---|---|---|---|---|
| wall bump | 3 | 0.89 | 2.25 - 2.93 | 40 of 42 | good for ranking |
| wall fin | 1 | 0.73 | 6.00 - 6.00 | 20 of 24 | usable for ranking |
| rod | 5 | 0.39 | 0.79 - 2.11 | 75 of 115 | not reliable: solve it |
| cut | 1 | 0.07 | 0.11 - 0.11 | 15 of 23 | not reliable: solve it |

Mean correlation per pair when each mode is given only its own Slater integral (no mixing between modes): 0.43; with mixing: 0.54.

Why rods fail: a rod of 20-35 mm is a quarter-wave resonator inside the band (oil, 2-6 GHz). It moves modes by 100-200 MHz, sometimes upward where first order says downward, and can bring an extra line into the band (the number of modes in the list changed in 4 of the 6 rod and cut pairs).
