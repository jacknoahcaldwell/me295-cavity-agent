# Task: one diagnostician round on brief D4

Brief: Printed (EOS M290) fluid cavity, scored at a fixed reference fluid volume of 150 mL (shape only), usable modes 2-6 GHz with the cavity full of mineral oil, measured in transmission between two probes whose placement is optimized for each geometry. Goal: locate a small heptane blob ANYWHERE in the cavity in 3D. Objective = percent of the fluid volume where a blob of radius 7% of the cavity size can be located to within its own radius in every direction, with no other position giving the same frequency-shift signature within 3x the line noise. Trackability follows measured printed-cavity behaviour: a mode counts only if the chosen probe pair actually sees it (peak transmission >= -20 dB, from the field along each probe at its tip) and its line, about 10-20 MHz wide (loaded Q ~300), is at least 2 linewidths from every other visible line.

## What has been done (the no-agent baseline)
Bayesian optimization over the plain frustum family, 20 solver calls.
Template: {"family": "loft", "params": {"sections": [["$a0", "$b0", "$dx0", "$dz0", "$rot0"], ["$a1", "$b1", "$dx1", "$dz1", "$rot1"], ["$a2", "$b2", "$dx2", "$dz2", "$rot2"]]}}
Bounds: {"a0": [10.0, 40.0], "b0": [10.0, 40.0], "dx0": [-8.0, 8.0], "dz0": [-8.0, 8.0], "rot0": [0.0, 180.0], "a1": [10.0, 40.0], "b1": [10.0, 40.0], "dx1": [-8.0, 8.0], "dz1": [-8.0, 8.0], "rot1": [0.0, 180.0], "a2": [10.0, 40.0], "b2": [10.0, 40.0], "dx2": [-8.0, 8.0], "dz2": [-8.0, 8.0], "rot2": [0.0, 180.0]}

Every evaluation (dof = objective, higher is better):
```json
[
{
"i": 1,
"spec": {
"family": "loft",
"params": {
"sections": [
[
32.3561,
11.2664,
3.1935,
-3.4646,
87.7362
],
[
36.746,
17.3022,
-0.5068,
-2.3192,
34.2686
],
[
24.2095,
15.4489,
4.7841,
1.8371,
50.9635
]
]
}
},
"ok": true,
"dof": 8.81,
"n_resolvable": 15,
"reason": null
},
{
"i": 2,
"spec": {
"family": "loft",
"params": {
"sections": [
[
19.0062,
31.7567,
1.4162,
3.814,
112.3567
],
[
27.6351,
26.5695,
4.3828,
2.9334,
120.3605
],
[
20.2939,
16.4522,
4.441,
2.1519,
137.021
]
]
}
},
"ok": true,
"dof": 0.04,
"n_resolvable": 11,
"reason": null
},
{
"i": 3,
"spec": {
"family": "loft",
"params": {
"sections": [
[
14.0314,
11.1392,
4.6122,
0.9193,
80.8367
],
[
29.6272,
17.191,
-1.9929,
-3.5478,
28.4488
],
[
30.5695,
21.3988,
-1.7494,
1.2455,
117.191
]
]
}
},
"ok": true,
"dof": 7.72,
"n_resolvable": 15,
"reason": null
},
{
"i": 4,
"spec": {
"family": "loft",
"params": {
"sections": [
[
13.025,
19.7277,
-1.309,
-6.0688,
37.237
],
[
18.5635,
27.4202,
5.0417,
-4.6488,
74.1035
],
[
24.3753,
20.8248,
3.2977,
6.3774,
43.2823
]
]
}
},
"ok": true,
"dof": 12.3,
"n_resolvable": 15,
"reason": null
},
{
"i": 5,
"spec": {
"family": "loft",
"params": {
"sections": [
[
24.9139,
29.3375,
4.0992,
4.2121,
157.0523
],
[
19.5548,
14.0338,
-4.1649,
-3.3946,
68.8504
],
[
15.1001,
15.0068,
4.8672,
-0.1455,
97.972
]
]
}
},
"ok": true,
"dof": 1.76,
"n_resolvable": 15,
"reason": null
},
{
"i": 6,
"spec": {
"family": "loft",
"params": {
"sections": [
[
20.9633,
19.9432,
7.9631,
5.7572,
35.4026
],
[
36.9975,
19.2851,
5.0099,
0.0513,
77.0077
],
[
24.2095,
17.9412,
3.1226,
-3.3285,
89.0894
]
]
}
},
"ok": true,
"dof": 1.35,
"n_resolvable": 11,
"reason": null
},
{
"i": 7,
"spec": {
"family": "loft",
"params": {
"sections": [
[
15.9617,
13.4707,
-0.6683,
-5.6127,
55.2313
],
[
14.8122,
11.8272,
4.6169,
-0.8142,
58.1808
],
[
26.6373,
14.6909,
3.021,
3.4335,
24.623
]
]
}
},
"ok": true,
"dof": 2.25,
"n_resolvable": 16,
"reason": null
},
{
"i": 8,
"spec": {
"family": "loft",
"params": {
"sections": [
[
16.2115,
19.0918,
0.2043,
-7.6034,
36.2013
],
[
20.1057,
34.7376,
3.362,
-3.8266,
50.5994
],
[
26.851,
24.024,
4.1354,
-2.2909,
18.0523
]
]
}
},
"ok": true,
"dof": 5.23,
"n_resolvable": 11,
"reason": null
},
{
"i": 9,
"spec": {
"family": "loft",
"params": {
"sections": [
[
28.5512,
10.8186,
2.3889,
-4.2292,
94.3822
],
[
34.464,
18.8797,
5.5515,
-3.1051,
74.7529
],
[
31.1877,
20.7721,
7.3114,
-0.4131,
101.5786
]
]
}
},
"ok": true,
"dof": 6.53,
"n_resolvable": 12,
"reason": null
},
{
"i": 10,
"spec": {
"family": "loft",
"params": {
"sections": [
[
17.8206,
12.4254,
2.1659,
1.907,
75.705
],
[
30.3029,
16.6204,
-0.4785,
-5.4265,
46.2908
],
[
27.5101,
17.8368,
0.3897,
0.8223,
178.5753
]
]
}
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver timed out after 20 min (killed)"
},
{
"i": 11,
"spec": {
"family": "loft",
"params": {
"sections": [
[
20.0267,
13.5013,
-1.6064,
-4.566,
66.4294
],
[
24.037,
27.5757,
3.4262,
0.7549,
27.1131
],
[
22.1492,
15.8723,
-0.3583,
5.3661,
33.3181
]
]
}
},
"ok": true,
"dof": 2.59,
"n_resolvable": 12,
"reason": null
},
{
"i": 12,
"spec": {
"family": "loft",
"params": {
"sections": [
[
20.1334,
23.2048,
-1.0768,
-2.5729,
14.8182
],
[
20.3569,
30.0928,
4.801,
1.0092,
99.372
],
[
22.9454,
16.1858,
5.6393,
5.1101,
33.4923
]
]
}
},
"ok": true,
"dof": 7.38,
"n_resolvable": 14,
"reason": null
},
{
"i": 13,
"spec": {
"family": "loft",
"params": {
"sections": [
[
12.5591,
20.244,
0.804,
-0.1926,
72.727
],
[
27.6842,
13.4288,
-3.1455,
-5.6266,
47.1968
],
[
30.7316,
26.4798,
-3.3007,
0.6015,
151.0487
]
]
}
},
"ok": true,
"dof": 5.65,
"n_resolvable": 15,
"reason": null
},
{
"i": 14,
"spec": {
"family": "loft",
"params": {
"sections": [
[
29.2912,
13.8491,
2.19,
-2.4415,
61.3353
],
[
25.1324,
25.0361,
3.7779,
-3.5137,
91.4578
],
[
32.731,
26.3694,
1.9705,
-0.9673,
117.5409
]
]
}
},
"ok": true,
"dof": 9.12,
"n_resolvable": 11,
"reason": null
},
{
"i": 15,
"spec": {
"family": "loft",
"params": {
"sections": [
[
24.0219,
15.305,
-3.5043,
2.6897,
34.8025
],
[
21.2143,
21.707,
5.7233,
-1.6774,
80.1025
],
[
31.4829,
25.8003,
0.0465,
-1.2945,
84.9085
]
]
}
},
"ok": true,
"dof": 5.37,
"n_resolvable": 13,
"reason": null
},
{
"i": 16,
"spec": {
"family": "loft",
"params": {
"sections": [
[
20.243,
12.5764,
1.3678,
-2.5527,
88.5589
],
[
29.2105,
24.0992,
1.2564,
-1.6776,
84.016
],
[
32.0797,
27.7161,
-2.1212,
1.9022,
116.2711
]
]
}
},
"ok": true,
"dof": 0.49,
"n_resolvable": 11,
"reason": null
},
{
"i": 17,
"spec": {
"family": "loft",
"params": {
"sections": [
[
28.5615,
19.1009,
-3.1454,
2.224,
57.1126
],
[
22.9069,
24.7411,
2.9822,
-3.3462,
60.4928
],
[
27.6414,
24.6656,
2.8053,
-1.2702,
110.9939
]
]
}
},
"ok": true,
"dof": 13.2,
"n_resolvable": 12,
"reason": null
},
{
"i": 18,
"spec": {
"family": "loft",
"params": {
"sections": [
[
29.6705,
12.6101,
1.6657,
-4.213,
111.7344
],
[
26.1841,
19.6684,
3.6503,
-2.1944,
66.1567
],
[
26.2124,
15.0692,
3.278,
4.3833,
141.3497
]
]
}
},
"ok": true,
"dof": 5.89,
"n_resolvable": 16,
"reason": null
},
{
"i": 19,
"spec": {
"family": "loft",
"params": {
"sections": [
[
25.81,
17.3977,
3.2801,
-1.8102,
32.7998
],
[
25.1148,
22.2799,
5.8383,
-0.3498,
44.8579
],
[
31.0329,
22.2359,
-0.123,
-4.5391,
95.7042
]
]
}
},
"ok": true,
"dof": 9.1,
"n_resolvable": 13,
"reason": null
},
{
"i": 20,
"spec": {
"family": "loft",
"params": {
"sections": [
[
27.4507,
20.2875,
-5.1135,
1.9318,
39.1268
],
[
16.6776,
19.3255,
1.81,
-5.8015,
38.9818
],
[
32.7833,
19.6552,
-2.9101,
-2.651,
101.5959
]
]
}
},
"ok": true,
"dof": 0.27,
"n_resolvable": 13,
"reason": null
}
]
```

## Best design so far: full tool output (eval_id 2493e28e497865a4)
```json
{
 "spec": {
  "family": "loft",
  "params": {
   "sections": [
    [
     28.5615,
     19.1009,
     -3.1454,
     2.224,
     57.1126
    ],
    [
     22.9069,
     24.7411,
     2.9822,
     -3.3462,
     60.4928
    ],
    [
     27.6414,
     24.6656,
     2.8053,
     -1.2702,
     110.9939
    ]
   ]
  }
 },
 "build": {
  "barrel_len_mm": 61.1054,
  "length_mm": 139.125,
  "max_radius_mm": 30.128,
  "volume_mL": 150.0
 },
 "freq_GHz": [
  2.76974,
  2.88246,
  3.30697,
  3.49957,
  3.58789,
  3.83883,
  4.10006,
  4.29134,
  4.44681,
  4.48796,
  4.50908,
  4.79846,
  4.8335,
  4.95644,
  4.98135,
  5.3098,
  5.37834,
  5.4197,
  5.47305,
  5.51951,
  5.57839,
  5.64697,
  5.69255,
  5.87701,
  5.95067
 ],
 "score": {
  "zones": "axial_rel",
  "sigma_MHz": 0.3,
  "iso_MHz": 15.0,
  "n_modes_in_band": 25,
  "n_windows": 25,
  "n_trackable_windows": 20,
  "n_resolvable": 12,
  "dof": 12.179857392883383,
  "singular_values_MHz": [
   67.9796,
   54.4741,
   46.7163,
   40.1109,
   33.9419,
   18.574,
   16.6145,
   10.2526,
   8.5317,
   2.1839,
   1.2431,
   0.4613,
   0.23,
   0.1204,
   0.0585,
   0.0206
  ],
  "n_zones": 24,
  "n_observable_windows": 20,
  "blob": {
   "ell_mm": 3.719,
   "blob_mL": 0.2155,
   "n_windows": 20,
   "localizable_3d": 0.132,
   "localizable_axial": 0.3591,
   "precise_3d": 0.6109,
   "precise_axial": 0.7675,
   "ambiguous_3d": 0.8586,
   "ambiguous_axial": 0.6387,
   "median_error_3d_mm": 3.245,
   "median_error_axial_mm": 2.279
  },
  "objective": 13.2
 },
 "diagnostics": {
  "windows": [
   {
    "freq_GHz": [
     2.7697
    ],
    "kind": "m0",
    "isolation_MHz": 112.73,
    "trackable": true
   },
   {
    "freq_GHz": [
     2.8825
    ],
    "kind": "m>=1",
    "isolation_MHz": 112.73,
    "trackable": false
   },
   {
    "freq_GHz": [
     3.307
    ],
    "kind": "m>=1",
    "isolation_MHz": 192.6,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.4996
    ],
    "kind": "m0",
    "isolation_MHz": 88.32,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.5879
    ],
    "kind": "m>=1",
    "isolation_MHz": 88.32,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.8388
    ],
    "kind": "m0",
    "isolation_MHz": 250.94,
    "trackable": false
   },
   {
    "freq_GHz": [
     4.1001
    ],
    "kind": "m0",
    "isolation_MHz": 191.28,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.2913
    ],
    "kind": "m0",
    "isolation_MHz": 155.47,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.4468
    ],
    "kind": "m>=1",
    "isolation_MHz": 41.15,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.488
    ],
    "kind": "m0",
    "isolation_MHz": 21.12,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.5091
    ],
    "kind": "m0",
    "isolation_MHz": 21.12,
    "trackable": false
   },
   {
    "freq_GHz": [
     4.7985
    ],
    "kind": "m0",
    "isolation_MHz": 35.05,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.8335
    ],
    "kind": "m>=1",
    "isolation_MHz": 35.05,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.9564
    ],
    "kind": "m>=1",
    "isolation_MHz": 24.91,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.9814
    ],
    "kind": "m>=1",
    "isolation_MHz": 24.91,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.3098
    ],
    "kind": "m>=1",
    "isolation_MHz": 68.54,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.3783
    ],
    "kind": "m>=1",
    "isolation_MHz": 41.36,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.4197
    ],
    "kind": "m>=1",
    "isolation_MHz": 41.36,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.473
    ],
    "kind": "m>=1",
    "isolation_MHz": 46.47,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.5195
    ],
    "kind": "m>=1",
    "isolation_MHz": 46.47,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.5784
    ],
    "kind": "m0",
    "isolation_MHz": 58.88,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.647
    ],
    "kind": "m0",
    "isolation_MHz": 45.58,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.6925
    ],
    "kind": "m0",
    "isolation_MHz": 45.58,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.877
    ],
    "kind": "m>=1",
    "isolation_MHz": 73.67,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.9507
    ],
    "kind": "m>=1",
    "isolation_MHz": 73.67,
    "trackable": true
   }
  ],
  "n_m0": 11,
  "n_doublet_windows": 0,
  "untrackable_reason": "windows closer than 15 MHz to a neighbour are dropped; they carry no measurable information",
  "top_bottom_asymmetry_per_window": [
   0.324,
   0.206,
   0.085,
   0.053,
   0.064,
   0.014,
   0.297,
   0.187,
   0.116,
   0.102,
   0.015,
   0.001,
   0.236,
   0.516,
   0.006,
   0.154,
   0.125,
   0.034,
   0.049,
   0.213
  ],
  "n_windows_with_top_bottom_asymmetry_gt_0p05": 14,
  "max_first_azimuthal_harmonic": 0.2469,
  "axial_zone_sensitivity_MHz": {
   "0.00-0.04": 0.0,
   "0.04-0.08": 0.087,
   "0.08-0.12": 2.391,
   "0.12-0.17": 11.219,
   "0.17-0.21": 19.005,
   "0.21-0.25": 13.808,
   "0.25-0.29": 26.266,
   "0.29-0.33": 30.086,
   "0.33-0.38": 29.039,
   "0.38-0.42": 31.887,
   "0.42-0.46": 33.869,
   "0.46-0.50": 28.333,
   "0.50-0.54": 38.334,
   "0.54-0.58": 24.968,
   "0.58-0.62": 31.346,
   "0.62-0.67": 34.513,
   "0.67-0.71": 32.936,
   "0.71-0.75": 21.759,
   "0.75-0.79": 30.506,
   "0.79-0.83": 21.006,
   "0.83-0.88": 7.211,
   "0.88-0.92": 0.673,
   "0.92-0.96": 0.004,
   "0.96-1.00": 0.0
  },
  "axial_zones_below_3sigma": [
   "0.00-0.04",
   "0.04-0.08",
   "0.88-0.92",
   "0.92-0.96",
   "0.96-1.00"
  ],
  "blob": {
   "localizable_3d_by_height_fifth": [
    0.0,
    0.083,
    0.161,
    0.185,
    0.0
   ],
   "localizable_3d_by_60deg_sector": [
    0.109,
    0.115,
    0.112,
    0.12,
    0.151,
    0.177
   ],
   "twin_share_by_symmetry": {
    "mirror_top_bottom": 0.048,
    "same_height_ring": 0.272,
    "mirror_left_right": 0.022,
    "other": 0.516
   },
   "imprecise_share_3d": 0.389,
   "imprecise_share_axial": 0.232
  },
  "probes": {
   "pair": [
    {
     "kind": "wall",
     "height_frac": 0.276,
     "angle_deg": 120
    },
    {
     "kind": "wall",
     "height_frac": 0.332,
     "angle_deg": 180
    }
   ],
   "depth_mm": 3.0,
   "track_model": "linewidth",
   "rule": "visible: peak S21 >= -20 dB with beta = 0.05 x 1e6 x (E.n)^2; tracked: visible and >= 2 linewidths (Q0 600 / (1 + beta_a + beta_b)) from every other visible window",
   "n_windows": 25,
   "n_tracked": 20,
   "n_dark": 5,
   "n_crowded": 0,
   "n_windows_dark_to_every_pair": 0,
   "windows": [
    {
     "f_GHz": 2.7697,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.207,
     "beta_b": 0.426,
     "s21_peak_dB": -8.8,
     "linewidth_MHz": 7.5,
     "isolation_linewidths": 71.26,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 2.8825,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.034,
     "beta_b": 0.022,
     "s21_peak_dB": -25.8,
     "linewidth_MHz": 5.1,
     "isolation_linewidths": 22.23,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.307,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.184,
     "beta_b": 0.293,
     "s21_peak_dB": -10.1,
     "linewidth_MHz": 8.1,
     "isolation_linewidths": 23.66,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.4996,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.106,
     "beta_b": 0.268,
     "s21_peak_dB": -12.2,
     "linewidth_MHz": 8.0,
     "isolation_linewidths": 11.02,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.5879,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.184,
     "beta_b": 0.077,
     "s21_peak_dB": -14.5,
     "linewidth_MHz": 7.5,
     "isolation_linewidths": 11.72,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.8388,
     "kind": "m0",
     "status": "dark",
     "beta_a": 0.045,
     "beta_b": 0.002,
     "s21_peak_dB": -34.7,
     "linewidth_MHz": 6.7,
     "isolation_linewidths": 37.46,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.1001,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.187,
     "beta_b": 0.055,
     "s21_peak_dB": -15.7,
     "linewidth_MHz": 8.5,
     "isolation_linewidths": 22.54,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.2913,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.195,
     "beta_b": 0.281,
     "s21_peak_dB": -10.0,
     "linewidth_MHz": 10.6,
     "isolation_linewidths": 14.73,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.4468,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.141,
     "beta_b": 0.452,
     "s21_peak_dB": -10.0,
     "linewidth_MHz": 11.8,
     "isolation_linewidths": 3.49,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.488,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.079,
     "beta_b": 0.447,
     "s21_peak_dB": -12.1,
     "linewidth_MHz": 11.4,
     "isolation_linewidths": 3.61,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.5091,
     "kind": "m0",
     "status": "dark",
     "beta_a": 0.002,
     "beta_b": 0.055,
     "s21_peak_dB": -34.7,
     "linewidth_MHz": 7.9,
     "isolation_linewidths": 2.66,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.7985,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.052,
     "beta_b": 0.219,
     "s21_peak_dB": -15.5,
     "linewidth_MHz": 10.2,
     "isolation_linewidths": 3.45,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.8335,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.351,
     "beta_b": 0.683,
     "s21_peak_dB": -6.3,
     "linewidth_MHz": 16.4,
     "isolation_linewidths": 2.14,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.9564,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.059,
     "beta_b": 0.194,
     "s21_peak_dB": -15.4,
     "linewidth_MHz": 10.3,
     "isolation_linewidths": 2.41,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.9814,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.244,
     "beta_b": 0.047,
     "s21_peak_dB": -15.6,
     "linewidth_MHz": 10.7,
     "isolation_linewidths": 2.32,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.3098,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.219,
     "beta_b": 0.469,
     "s21_peak_dB": -8.4,
     "linewidth_MHz": 14.9,
     "isolation_linewidths": 4.59,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.3783,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.141,
     "beta_b": 0.034,
     "s21_peak_dB": -18.6,
     "linewidth_MHz": 10.5,
     "isolation_linewidths": 3.93,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.4197,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.26,
     "beta_b": 0.018,
     "s21_peak_dB": -19.4,
     "linewidth_MHz": 11.5,
     "isolation_linewidths": 3.58,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.473,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.057,
     "beta_b": 0.11,
     "s21_peak_dB": -17.3,
     "linewidth_MHz": 10.6,
     "isolation_linewidths": 5.01,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.5195,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.002,
     "beta_b": 0.357,
     "s21_peak_dB": -28.4,
     "linewidth_MHz": 12.5,
     "isolation_linewidths": 3.72,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.5784,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.064,
     "beta_b": 0.224,
     "s21_peak_dB": -14.6,
     "linewidth_MHz": 12.0,
     "isolation_linewidths": 5.73,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.647,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.282,
     "beta_b": 0.027,
     "s21_peak_dB": -17.5,
     "linewidth_MHz": 12.3,
     "isolation_linewidths": 5.57,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.6925,
     "kind": "m0",
     "status": "dark",
     "beta_a": 0.324,
     "beta_b": 0.0,
     "s21_peak_dB": -47.9,
     "linewidth_MHz": 12.6,
     "isolation_linewidths": 3.63,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.877,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.69,
     "beta_b": 0.135,
     "s21_peak_dB": -9.5,
     "linewidth_MHz": 17.9,
     "isolation_linewidths": 4.12,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.9507,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.063,
     "beta_b": 0.488,
     "s21_peak_dB": -12.9,
     "linewidth_MHz": 15.4,
     "isolation_linewidths": 4.79,
     "visible_to_some_pair": true
    }
   ]
  }
 }
}
```

## Your budget
12 more solver calls (./dk evaluate costs 1, ./dk optimize --budget N costs N; ./dk check and ./dk validate are free). The ledger is already set up: run ./dk status first.
Timing: one solver call takes about 1-2 minutes, so `./dk optimize --budget N` takes about
N x 1.5 minutes. Run it in the foreground with a Bash timeout of up to 10800000 ms (3 h);
do not run it in the background, and do not finish your turn while it is still running.
Designs with off-axis posts are full 3D solves: about 2-9 minutes each on this machine,
slowest for thin or long pins at large volume. A design whose mesh would not fit in memory
fails fast with a 'mesh too large' reason (it still costs its solver call).

## Deliverable
Diagnose, decide (parameter / structural / escalate), act with the tools, then return
the decision object. It must pass ./dk validate. best_eval_id is the eval_id of the best
design found in THIS round (null if you escalate without evaluating).