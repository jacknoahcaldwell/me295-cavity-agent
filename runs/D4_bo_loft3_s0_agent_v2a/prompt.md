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
30.6534,
21.6676,
-5.8385,
3.5438,
94.5638
],
[
19.3073,
24.5751,
6.2318,
6.9447,
64.4031
],
[
27.1459,
19.6561,
1.5088,
-2.5934,
70.4914
]
]
}
},
"ok": true,
"dof": 16.96,
"n_resolvable": 12,
"reason": null
},
{
"i": 2,
"spec": {
"family": "loft",
"params": {
"sections": [
[
29.253,
20.3453,
0.9564,
-7.6557,
101.2791
],
[
35.704,
12.3416,
-1.8669,
-5.3622,
68.4014
],
[
10.3902,
34.8329,
-0.0601,
-1.0253,
108.323
]
]
}
},
"ok": true,
"dof": 9.45,
"n_resolvable": 14,
"reason": null
},
{
"i": 3,
"spec": {
"family": "loft",
"params": {
"sections": [
[
22.0931,
11.0695,
-0.5657,
2.3985,
60.88
],
[
14.8522,
24.1187,
-5.4029,
0.9269,
82.2593
],
[
39.8442,
14.8869,
2.1634,
-4.8094,
75.3248
]
]
}
},
"ok": true,
"dof": 3.58,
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
21.6087,
18.8093,
5.5926,
5.1344,
109.2644
],
[
21.4366,
33.6881,
-5.589,
-1.6004,
75.8291
],
[
14.7706,
22.0973,
-2.1178,
-5.7058,
26.69
]
]
}
},
"ok": true,
"dof": 18.75,
"n_resolvable": 12,
"reason": null
},
{
"i": 5,
"spec": {
"family": "loft",
"params": {
"sections": [
[
23.0922,
21.0816,
-6.6414,
4.8242,
104.4205
],
[
26.3628,
25.8662,
-5.4197,
5.2605,
121.6822
],
[
23.3922,
20.6393,
-6.8509,
5.805,
112.2433
]
]
}
},
"ok": true,
"dof": 0.0,
"n_resolvable": 11,
"reason": null
},
{
"i": 6,
"spec": {
"family": "loft",
"params": {
"sections": [
[
10.5948,
25.1048,
-1.3696,
4.4744,
35.7651
],
[
13.9365,
13.808,
2.5292,
-5.1434,
50.2514
],
[
30.5052,
24.6163,
-3.6724,
0.2277,
26.9623
]
]
}
},
"ok": true,
"dof": 1.36,
"n_resolvable": 15,
"reason": null
},
{
"i": 7,
"spec": {
"family": "loft",
"params": {
"sections": [
[
29.6909,
20.9025,
1.4601,
-4.4167,
48.8767
],
[
36.2083,
11.9833,
2.2542,
-3.3456,
69.8149
],
[
12.0697,
37.5841,
2.8212,
-1.0409,
78.0338
]
]
}
},
"ok": true,
"dof": 9.68,
"n_resolvable": 14,
"reason": null
},
{
"i": 8,
"spec": {
"family": "loft",
"params": {
"sections": [
[
20.7831,
20.3795,
3.3657,
0.4451,
121.2934
],
[
22.503,
33.4373,
-6.776,
-5.0084,
128.0926
],
[
14.738,
15.9644,
-3.8844,
-6.0513,
66.1578
]
]
}
},
"ok": true,
"dof": 9.24,
"n_resolvable": 13,
"reason": null
},
{
"i": 9,
"spec": {
"family": "loft",
"params": {
"sections": [
[
20.4725,
19.6873,
-6.1363,
5.3684,
118.9358
],
[
15.6654,
23.8788,
1.7054,
7.5088,
61.2925
],
[
24.887,
31.2023,
-3.3552,
-2.8447,
79.1908
]
]
}
},
"ok": true,
"dof": 4.09,
"n_resolvable": 14,
"reason": null
},
{
"i": 10,
"spec": {
"family": "loft",
"params": {
"sections": [
[
34.1266,
13.7068,
-2.0139,
-0.6454,
61.3301
],
[
23.7236,
21.1257,
4.9266,
5.6109,
63.8381
],
[
20.6913,
22.622,
0.4262,
-4.174,
100.7712
]
]
}
},
"ok": true,
"dof": 6.5,
"n_resolvable": 13,
"reason": null
},
{
"i": 11,
"spec": {
"family": "loft",
"params": {
"sections": [
[
14.8652,
18.5287,
6.0624,
4.1536,
58.1531
],
[
12.428,
27.7483,
-5.9366,
1.8122,
76.2585
],
[
19.305,
24.8078,
2.1331,
-1.6675,
44.0927
]
]
}
},
"ok": true,
"dof": 15.93,
"n_resolvable": 16,
"reason": null
},
{
"i": 12,
"spec": {
"family": "loft",
"params": {
"sections": [
[
25.9933,
19.3183,
-4.4529,
6.9865,
57.7629
],
[
18.1255,
26.6613,
4.2751,
4.5089,
99.8285
],
[
25.8958,
23.4776,
0.8688,
-4.721,
55.7664
]
]
}
},
"ok": true,
"dof": 4.05,
"n_resolvable": 13,
"reason": null
},
{
"i": 13,
"spec": {
"family": "loft",
"params": {
"sections": [
[
20.8222,
15.8755,
4.989,
4.9383,
144.1314
],
[
21.0749,
27.8472,
-0.7794,
-4.9274,
50.6502
],
[
17.7587,
16.7949,
-3.2923,
-5.5573,
46.6273
]
]
}
},
"ok": true,
"dof": 0.86,
"n_resolvable": 14,
"reason": null
},
{
"i": 14,
"spec": {
"family": "loft",
"params": {
"sections": [
[
29.6229,
20.9229,
3.3979,
3.9108,
113.2619
],
[
22.9374,
25.4444,
5.0292,
2.7898,
75.6498
],
[
33.2642,
16.239,
3.9682,
-3.4006,
68.9866
]
]
}
},
"ok": true,
"dof": 12.6,
"n_resolvable": 13,
"reason": null
},
{
"i": 15,
"spec": {
"family": "loft",
"params": {
"sections": [
[
33.522,
25.2706,
7.6714,
1.4239,
73.675
],
[
25.1978,
15.8034,
4.1243,
2.2612,
78.9113
],
[
36.2731,
12.7256,
3.6518,
-3.4801,
95.747
]
]
}
},
"ok": true,
"dof": 11.69,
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
28.5471,
28.7773,
-0.1607,
2.5447,
111.7575
],
[
22.8824,
27.6448,
6.7191,
3.2668,
63.0969
],
[
23.7712,
14.107,
0.2227,
0.6277,
23.3316
]
]
}
},
"ok": true,
"dof": 11.61,
"n_resolvable": 12,
"reason": null
},
{
"i": 17,
"spec": {
"family": "loft",
"params": {
"sections": [
[
28.7321,
20.837,
4.6196,
1.3336,
109.425
],
[
18.8562,
14.7179,
4.9815,
-0.7318,
56.8528
],
[
38.0551,
14.9595,
4.3842,
-0.6833,
21.2165
]
]
}
},
"ok": true,
"dof": 11.28,
"n_resolvable": 14,
"reason": null
},
{
"i": 18,
"spec": {
"family": "loft",
"params": {
"sections": [
[
13.8826,
18.1122,
4.7686,
4.4028,
39.8875
],
[
17.5695,
17.3157,
-1.3523,
0.3489,
82.6171
],
[
23.2838,
25.3847,
-0.1516,
-2.0232,
104.9124
]
]
}
},
"ok": true,
"dof": 0.64,
"n_resolvable": 13,
"reason": null
},
{
"i": 19,
"spec": {
"family": "loft",
"params": {
"sections": [
[
15.4076,
16.5335,
4.0301,
3.0949,
26.2487
],
[
17.845,
19.2924,
-6.9412,
-1.7807,
100.5643
],
[
18.0942,
20.8381,
4.82,
-2.646,
34.2681
]
]
}
},
"ok": true,
"dof": 0.0,
"n_resolvable": 15,
"reason": null
},
{
"i": 20,
"spec": {
"family": "loft",
"params": {
"sections": [
[
25.0696,
17.398,
-7.6619,
3.6627,
80.4038
],
[
22.3123,
19.3105,
3.0606,
7.8776,
74.3584
],
[
33.975,
21.0007,
-0.7742,
-1.7904,
77.4061
]
]
}
},
"ok": true,
"dof": 2.34,
"n_resolvable": 13,
"reason": null
}
]
```

## Best design so far: full tool output (eval_id 8bf03a7eb06421df)
```json
{
 "spec": {
  "family": "loft",
  "params": {
   "sections": [
    [
     21.6087,
     18.8093,
     5.5926,
     5.1344,
     109.2644
    ],
    [
     21.4366,
     33.6881,
     -5.589,
     -1.6004,
     75.8291
    ],
    [
     14.7706,
     22.0973,
     -2.1178,
     -5.7058,
     26.69
    ]
   ]
  }
 },
 "build": {
  "barrel_len_mm": 81.4337,
  "length_mm": 151.484,
  "max_radius_mm": 38.881,
  "volume_mL": 150.0
 },
 "freq_GHz": [
  2.52931,
  3.15451,
  3.26419,
  3.56877,
  3.75888,
  3.92892,
  4.12051,
  4.25307,
  4.36775,
  4.54682,
  4.58759,
  4.74813,
  4.91842,
  4.97448,
  5.08607,
  5.16203,
  5.26117,
  5.35234,
  5.51283,
  5.61415,
  5.67486,
  5.73426,
  5.82936,
  5.84629,
  5.92369,
  5.96978
 ],
 "score": {
  "zones": "axial_rel",
  "sigma_MHz": 0.3,
  "iso_MHz": 15.0,
  "n_modes_in_band": 26,
  "n_windows": 25,
  "n_trackable_windows": 21,
  "n_resolvable": 12,
  "dof": 12.64046376624282,
  "singular_values_MHz": [
   93.4052,
   41.3299,
   34.4066,
   28.1015,
   26.7655,
   20.3912,
   17.0901,
   11.2911,
   9.1709,
   4.6839,
   2.8683,
   0.5387,
   0.2336,
   0.1854,
   0.1374,
   0.0696
  ],
  "n_zones": 24,
  "n_observable_windows": 21,
  "blob": {
   "ell_mm": 3.719,
   "blob_mL": 0.2155,
   "n_windows": 21,
   "localizable_3d": 0.1875,
   "localizable_axial": 0.3517,
   "precise_3d": 0.6348,
   "precise_axial": 0.7416,
   "ambiguous_3d": 0.8048,
   "ambiguous_axial": 0.6465,
   "median_error_3d_mm": 3.123,
   "median_error_axial_mm": 2.268
  },
  "objective": 18.75
 },
 "diagnostics": {
  "windows": [
   {
    "freq_GHz": [
     2.5293
    ],
    "kind": "m0",
    "isolation_MHz": 625.2,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.1545
    ],
    "kind": "m0",
    "isolation_MHz": 109.69,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.2642
    ],
    "kind": "m0",
    "isolation_MHz": 109.69,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.5688
    ],
    "kind": "m0",
    "isolation_MHz": 190.11,
    "trackable": false
   },
   {
    "freq_GHz": [
     3.7589
    ],
    "kind": "m0",
    "isolation_MHz": 170.04,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.9289
    ],
    "kind": "m0",
    "isolation_MHz": 170.04,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.1205
    ],
    "kind": "m>=1",
    "isolation_MHz": 132.55,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.2531
    ],
    "kind": "m>=1",
    "isolation_MHz": 114.68,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.3677
    ],
    "kind": "m0",
    "isolation_MHz": 114.68,
    "trackable": false
   },
   {
    "freq_GHz": [
     4.5468
    ],
    "kind": "m>=1",
    "isolation_MHz": 40.76,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.5876
    ],
    "kind": "m>=1",
    "isolation_MHz": 40.76,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.7481
    ],
    "kind": "m0",
    "isolation_MHz": 160.54,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.9184
    ],
    "kind": "m>=1",
    "isolation_MHz": 56.06,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.9745
    ],
    "kind": "m>=1",
    "isolation_MHz": 56.06,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.0861
    ],
    "kind": "m>=1",
    "isolation_MHz": 75.96,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.162
    ],
    "kind": "m0",
    "isolation_MHz": 75.96,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.2612
    ],
    "kind": "m>=1",
    "isolation_MHz": 91.17,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.3523
    ],
    "kind": "m0",
    "isolation_MHz": 91.17,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.5128
    ],
    "kind": "m>=1",
    "isolation_MHz": 101.32,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.6142
    ],
    "kind": "m>=1",
    "isolation_MHz": 60.71,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.6749
    ],
    "kind": "m>=1",
    "isolation_MHz": 59.39,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.7343
    ],
    "kind": "m>=1",
    "isolation_MHz": 59.39,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.8294,
     5.8463
    ],
    "kind": "doublet",
    "isolation_MHz": 77.4,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.9237
    ],
    "kind": "m>=1",
    "isolation_MHz": 46.09,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.9698
    ],
    "kind": "m0",
    "isolation_MHz": 46.09,
    "trackable": true
   }
  ],
  "n_m0": 11,
  "n_doublet_windows": 1,
  "untrackable_reason": "windows closer than 15 MHz to a neighbour are dropped; they carry no measurable information",
  "top_bottom_asymmetry_per_window": [
   0.15,
   0.036,
   0.359,
   0.11,
   0.009,
   0.032,
   0.265,
   0.024,
   0.027,
   0.151,
   0.146,
   0.033,
   0.012,
   0.008,
   0.015,
   0.042,
   0.04,
   0.027,
   0.015,
   0.186,
   0.05
  ],
  "n_windows_with_top_bottom_asymmetry_gt_0p05": 8,
  "max_first_azimuthal_harmonic": 0.3017,
  "axial_zone_sensitivity_MHz": {
   "0.00-0.04": 0.0,
   "0.04-0.08": 0.009,
   "0.08-0.12": 0.681,
   "0.12-0.17": 6.85,
   "0.17-0.21": 19.789,
   "0.21-0.25": 24.466,
   "0.25-0.29": 22.206,
   "0.29-0.33": 23.163,
   "0.33-0.38": 22.483,
   "0.38-0.42": 25.895,
   "0.42-0.46": 37.01,
   "0.46-0.50": 46.363,
   "0.50-0.54": 58.79,
   "0.54-0.58": 31.783,
   "0.58-0.62": 20.008,
   "0.62-0.67": 19.104,
   "0.67-0.71": 21.185,
   "0.71-0.75": 22.389,
   "0.75-0.79": 23.709,
   "0.79-0.83": 20.827,
   "0.83-0.88": 11.174,
   "0.88-0.92": 2.749,
   "0.92-0.96": 0.194,
   "0.96-1.00": 0.001
  },
  "axial_zones_below_3sigma": [
   "0.00-0.04",
   "0.04-0.08",
   "0.08-0.12",
   "0.92-0.96",
   "0.96-1.00"
  ],
  "blob": {
   "localizable_3d_by_height_fifth": [
    0.03,
    0.194,
    0.273,
    0.095,
    0.036
   ],
   "localizable_3d_by_60deg_sector": [
    0.282,
    0.123,
    0.159,
    0.195,
    0.214,
    0.127
   ],
   "twin_share_by_symmetry": {
    "mirror_top_bottom": 0.02,
    "same_height_ring": 0.101,
    "mirror_left_right": 0.02,
    "other": 0.664
   },
   "imprecise_share_3d": 0.365,
   "imprecise_share_axial": 0.258
  },
  "probes": {
   "pair": [
    {
     "kind": "wall",
     "height_frac": 0.359,
     "angle_deg": 120
    },
    {
     "kind": "wall",
     "height_frac": 0.429,
     "angle_deg": 240
    }
   ],
   "depth_mm": 3.0,
   "track_model": "linewidth",
   "rule": "visible: peak S21 >= -20 dB with beta = 0.05 x 1e6 x (E.n)^2; tracked: visible and >= 2 linewidths (Q0 600 / (1 + beta_a + beta_b)) from every other visible window",
   "n_windows": 25,
   "n_tracked": 21,
   "n_dark": 4,
   "n_crowded": 0,
   "n_windows_dark_to_every_pair": 0,
   "windows": [
    {
     "f_GHz": 2.5293,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.119,
     "beta_b": 0.611,
     "s21_peak_dB": -10.1,
     "linewidth_MHz": 7.3,
     "isolation_linewidths": 85.72,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.1545,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.475,
     "beta_b": 0.104,
     "s21_peak_dB": -11.0,
     "linewidth_MHz": 8.3,
     "isolation_linewidths": 13.21,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.2642,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.034,
     "beta_b": 0.141,
     "s21_peak_dB": -18.6,
     "linewidth_MHz": 6.4,
     "isolation_linewidths": 17.17,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.5688,
     "kind": "m0",
     "status": "dark",
     "beta_a": 0.148,
     "beta_b": 0.004,
     "s21_peak_dB": -27.8,
     "linewidth_MHz": 6.9,
     "isolation_linewidths": 27.75,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.7589,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.316,
     "beta_b": 0.031,
     "s21_peak_dB": -16.7,
     "linewidth_MHz": 8.4,
     "isolation_linewidths": 20.16,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.9289,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.026,
     "beta_b": 0.189,
     "s21_peak_dB": -18.8,
     "linewidth_MHz": 8.0,
     "isolation_linewidths": 21.38,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.1205,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.286,
     "beta_b": 0.028,
     "s21_peak_dB": -17.3,
     "linewidth_MHz": 9.0,
     "isolation_linewidths": 14.69,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.2531,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.02,
     "beta_b": 0.395,
     "s21_peak_dB": -18.1,
     "linewidth_MHz": 10.0,
     "isolation_linewidths": 13.22,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.3677,
     "kind": "m0",
     "status": "dark",
     "beta_a": 0.006,
     "beta_b": 0.449,
     "s21_peak_dB": -22.9,
     "linewidth_MHz": 10.6,
     "isolation_linewidths": 10.83,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.5468,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.215,
     "beta_b": 0.455,
     "s21_peak_dB": -8.5,
     "linewidth_MHz": 12.7,
     "isolation_linewidths": 3.22,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.5876,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.037,
     "beta_b": 0.582,
     "s21_peak_dB": -14.8,
     "linewidth_MHz": 12.4,
     "isolation_linewidths": 3.29,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.7481,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.381,
     "beta_b": 0.032,
     "s21_peak_dB": -16.1,
     "linewidth_MHz": 11.2,
     "isolation_linewidths": 14.35,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.9184,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.068,
     "beta_b": 0.217,
     "s21_peak_dB": -14.5,
     "linewidth_MHz": 10.5,
     "isolation_linewidths": 5.32,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.9745,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.965,
     "beta_b": 0.031,
     "s21_peak_dB": -15.2,
     "linewidth_MHz": 16.5,
     "isolation_linewidths": 3.39,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.0861,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.006,
     "beta_b": 0.099,
     "s21_peak_dB": -27.5,
     "linewidth_MHz": 9.4,
     "isolation_linewidths": 8.11,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.162,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.578,
     "beta_b": 0.2,
     "s21_peak_dB": -8.4,
     "linewidth_MHz": 15.3,
     "isolation_linewidths": 12.26,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.2612,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.002,
     "beta_b": 0.002,
     "s21_peak_dB": -48.6,
     "linewidth_MHz": 8.8,
     "isolation_linewidths": 10.36,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.3523,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.07,
     "beta_b": 0.139,
     "s21_peak_dB": -15.8,
     "linewidth_MHz": 10.8,
     "isolation_linewidths": 14.88,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.5128,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.082,
     "beta_b": 0.241,
     "s21_peak_dB": -13.5,
     "linewidth_MHz": 12.2,
     "isolation_linewidths": 8.33,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.6142,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.407,
     "beta_b": 0.047,
     "s21_peak_dB": -14.4,
     "linewidth_MHz": 13.6,
     "isolation_linewidths": 4.46,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.6749,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.879,
     "beta_b": 0.657,
     "s21_peak_dB": -4.4,
     "linewidth_MHz": 24.0,
     "isolation_linewidths": 2.48,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.7343,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.085,
     "beta_b": 0.037,
     "s21_peak_dB": -20.0,
     "linewidth_MHz": 10.7,
     "isolation_linewidths": 5.54,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.8378,
     "kind": "doublet",
     "status": "tracked",
     "beta_a": 0.015,
     "beta_b": 0.416,
     "s21_peak_dB": -19.2,
     "linewidth_MHz": 13.9,
     "isolation_linewidths": 5.56,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.9237,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.063,
     "beta_b": 0.214,
     "s21_peak_dB": -14.8,
     "linewidth_MHz": 12.6,
     "isolation_linewidths": 3.65,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.9698,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.045,
     "beta_b": 0.16,
     "s21_peak_dB": -17.0,
     "linewidth_MHz": 12.0,
     "isolation_linewidths": 3.84,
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