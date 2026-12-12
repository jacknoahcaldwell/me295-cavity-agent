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
12.5695,
17.1043,
4.8204,
1.3146,
16.9432
],
[
22.9938,
24.3715,
-5.4442,
3.7532,
20.461
],
[
21.7368,
25.5022,
-1.11,
1.3888,
132.8108
]
]
}
},
"ok": true,
"dof": 7.02,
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
13.7126,
32.9947,
1.0987,
-5.1301,
60.7258
],
[
32.022,
15.6093,
1.716,
0.529,
95.5281
],
[
15.4652,
34.7579,
0.647,
3.0282,
112.9497
]
]
}
},
"ok": true,
"dof": 15.25,
"n_resolvable": 15,
"reason": null
},
{
"i": 3,
"spec": {
"family": "loft",
"params": {
"sections": [
[
20.7126,
21.8969,
-6.1091,
-7.4069,
126.6391
],
[
10.4052,
18.6089,
1.7808,
4.627,
48.2587
],
[
12.2318,
37.6338,
2.7342,
4.1985,
121.3486
]
]
}
},
"ok": true,
"dof": 4.03,
"n_resolvable": 14,
"reason": null
},
{
"i": 4,
"spec": {
"family": "loft",
"params": {
"sections": [
[
10.8703,
17.777,
1.3613,
4.0648,
69.2545
],
[
25.5104,
20.9702,
-3.2471,
-2.0321,
126.4041
],
[
28.4166,
12.861,
1.6182,
5.8166,
71.3317
]
]
}
},
"ok": true,
"dof": 5.57,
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
15.2834,
18.114,
-6.4516,
-2.863,
140.73
],
[
23.2157,
35.7923,
-3.3589,
-7.9523,
126.9644
],
[
13.4523,
33.1171,
0.2021,
-3.3473,
109.7339
]
]
}
},
"ok": true,
"dof": 2.52,
"n_resolvable": 12,
"reason": null
},
{
"i": 6,
"spec": {
"family": "loft",
"params": {
"sections": [
[
25.7927,
10.9667,
-1.9848,
3.6858,
123.5243
],
[
23.5111,
17.4225,
-3.2686,
-6.8659,
13.3356
],
[
32.041,
28.4163,
4.3516,
3.5315,
147.6363
]
]
}
},
"ok": true,
"dof": 7.06,
"n_resolvable": 10,
"reason": null
},
{
"i": 7,
"spec": {
"family": "loft",
"params": {
"sections": [
[
10.666,
25.9802,
-1.0399,
-1.5336,
21.8413
],
[
22.0545,
21.5072,
-0.3941,
0.2757,
54.1625
],
[
14.3607,
35.4923,
3.1636,
0.9007,
48.878
]
]
}
},
"ok": true,
"dof": 0.0,
"n_resolvable": 13,
"reason": null
},
{
"i": 8,
"spec": {
"family": "loft",
"params": {
"sections": [
[
16.1797,
37.9496,
1.5827,
-7.6667,
112.1448
],
[
27.1304,
14.0798,
2.328,
3.3478,
104.1067
],
[
17.1496,
25.1513,
2.1933,
-0.4631,
160.3841
]
]
}
},
"ok": true,
"dof": 17.19,
"n_resolvable": 14,
"reason": null
},
{
"i": 9,
"spec": {
"family": "loft",
"params": {
"sections": [
[
17.9593,
39.1345,
4.0006,
-4.0114,
98.0068
],
[
17.3874,
15.6859,
5.215,
-3.5874,
99.0664
],
[
14.9283,
31.5182,
4.5321,
-1.6843,
120.7171
]
]
}
},
"ok": true,
"dof": 0.14,
"n_resolvable": 15,
"reason": null
},
{
"i": 10,
"spec": {
"family": "loft",
"params": {
"sections": [
[
12.6819,
29.3437,
1.0929,
-1.5667,
59.0014
],
[
26.4118,
18.8185,
-0.3216,
2.9547,
130.9301
],
[
12.5442,
22.239,
-0.4763,
3.2677,
65.2134
]
]
}
},
"ok": true,
"dof": 1.87,
"n_resolvable": 16,
"reason": null
},
{
"i": 11,
"spec": {
"family": "loft",
"params": {
"sections": [
[
16.0776,
27.9805,
-0.0136,
-5.7664,
91.7531
],
[
35.3842,
15.4356,
-2.5238,
6.277,
80.9083
],
[
16.823,
18.3997,
2.0755,
1.167,
117.9355
]
]
}
},
"ok": true,
"dof": 14.07,
"n_resolvable": 13,
"reason": null
},
{
"i": 12,
"spec": {
"family": "loft",
"params": {
"sections": [
[
12.8172,
22.8549,
-1.7278,
-3.1364,
86.3452
],
[
30.5236,
12.8048,
-1.4588,
2.5678,
109.4399
],
[
17.555,
11.8835,
5.1289,
2.3212,
110.4289
]
]
}
},
"ok": true,
"dof": 0.37,
"n_resolvable": 15,
"reason": null
},
{
"i": 13,
"spec": {
"family": "loft",
"params": {
"sections": [
[
15.6743,
33.5055,
-0.1433,
-2.717,
80.1656
],
[
29.62,
15.3507,
-0.0723,
-1.8419,
119.0328
],
[
19.7601,
26.5044,
4.1429,
3.9158,
160.9336
]
]
}
},
"ok": true,
"dof": 1.36,
"n_resolvable": 13,
"reason": null
},
{
"i": 14,
"spec": {
"family": "loft",
"params": {
"sections": [
[
25.0851,
31.7498,
-0.2626,
-2.5662,
63.2412
],
[
28.5399,
26.6564,
1.798,
0.2002,
85.149
],
[
18.985,
33.3199,
-0.5828,
2.0929,
82.7951
]
]
}
},
"ok": true,
"dof": 1.79,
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
18.7067,
35.5197,
0.8269,
-6.2257,
115.9503
],
[
27.7915,
13.1658,
1.4017,
2.2471,
113.4472
],
[
21.4348,
24.0828,
1.6364,
0.1252,
94.551
]
]
}
},
"ok": true,
"dof": 9.63,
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
11.3301,
32.8143,
-0.9818,
-1.9715,
63.6466
],
[
31.2966,
18.2925,
2.3539,
1.853,
98.2683
],
[
17.1913,
31.4835,
-0.8113,
-4.4139,
143.8608
]
]
}
},
"ok": true,
"dof": 5.43,
"n_resolvable": 13,
"reason": null
},
{
"i": 17,
"spec": {
"family": "loft",
"params": {
"sections": [
[
15.6691,
24.5991,
1.3297,
-6.0511,
137.5376
],
[
33.3791,
21.7484,
-1.4392,
7.7339,
103.7859
],
[
15.138,
14.5067,
2.2097,
-2.6123,
54.2602
]
]
}
},
"ok": true,
"dof": 2.16,
"n_resolvable": 13,
"reason": null
},
{
"i": 18,
"spec": {
"family": "loft",
"params": {
"sections": [
[
17.4282,
23.1875,
5.9947,
-1.6592,
30.2138
],
[
36.3214,
15.4893,
3.037,
4.9151,
57.9103
],
[
17.6009,
30.079,
0.624,
3.9714,
101.8952
]
]
}
},
"ok": true,
"dof": 1.21,
"n_resolvable": 12,
"reason": null
},
{
"i": 19,
"spec": {
"family": "loft",
"params": {
"sections": [
[
15.7644,
25.4155,
1.0927,
-7.4403,
157.4999
],
[
29.8977,
20.8012,
-1.9434,
6.8609,
147.3882
],
[
17.9757,
19.0522,
-1.7607,
3.7371,
121.9945
]
]
}
},
"ok": true,
"dof": 19.05,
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
18.7478,
19.6188,
6.1516,
-5.0493,
151.0222
],
[
26.3218,
18.9797,
-3.9077,
6.2037,
134.0361
],
[
21.2438,
18.9334,
-5.8,
0.7773,
68.282
]
]
}
},
"ok": true,
"dof": 6.31,
"n_resolvable": 13,
"reason": null
}
]
```

## Best design so far: full tool output (eval_id ab277363bea3d7e9)
```json
{
 "spec": {
  "family": "loft",
  "params": {
   "sections": [
    [
     15.7644,
     25.4155,
     1.0927,
     -7.4403,
     157.4999
    ],
    [
     29.8977,
     20.8012,
     -1.9434,
     6.8609,
     147.3882
    ],
    [
     17.9757,
     19.0522,
     -1.7607,
     3.7371,
     121.9945
    ]
   ]
  }
 },
 "build": {
  "barrel_len_mm": 82.7133,
  "length_mm": 160.306,
  "max_radius_mm": 35.767,
  "volume_mL": 150.0
 },
 "freq_GHz": [
  2.69708,
  2.99825,
  3.42333,
  3.44954,
  3.65437,
  4.01905,
  4.06614,
  4.22292,
  4.4011,
  4.56122,
  4.59992,
  4.67969,
  4.88251,
  5.00939,
  5.13325,
  5.1649,
  5.2981,
  5.35554,
  5.43238,
  5.5732,
  5.69658,
  5.76233,
  5.83381,
  5.87139,
  5.90414
 ],
 "score": {
  "zones": "axial_rel",
  "sigma_MHz": 0.3,
  "iso_MHz": 15.0,
  "n_modes_in_band": 25,
  "n_windows": 25,
  "n_trackable_windows": 21,
  "n_resolvable": 13,
  "dof": 13.16020580025866,
  "singular_values_MHz": [
   78.7425,
   50.4541,
   42.6005,
   39.6822,
   31.8072,
   26.0218,
   19.6487,
   12.2386,
   4.9389,
   3.076,
   2.0905,
   1.0039,
   0.4133,
   0.2501,
   0.1088,
   0.0957
  ],
  "n_zones": 24,
  "n_observable_windows": 21,
  "blob": {
   "ell_mm": 3.719,
   "blob_mL": 0.2155,
   "n_windows": 21,
   "localizable_3d": 0.1905,
   "localizable_axial": 0.3828,
   "precise_3d": 0.6356,
   "precise_axial": 0.7508,
   "ambiguous_3d": 0.8001,
   "ambiguous_axial": 0.6132,
   "median_error_3d_mm": 3.105,
   "median_error_axial_mm": 2.22
  },
  "objective": 19.05
 },
 "diagnostics": {
  "windows": [
   {
    "freq_GHz": [
     2.6971
    ],
    "kind": "m>=1",
    "isolation_MHz": 301.17,
    "trackable": true
   },
   {
    "freq_GHz": [
     2.9982
    ],
    "kind": "m>=1",
    "isolation_MHz": 301.17,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.4233
    ],
    "kind": "m>=1",
    "isolation_MHz": 26.21,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.4495
    ],
    "kind": "m>=1",
    "isolation_MHz": 26.21,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.6544
    ],
    "kind": "m0",
    "isolation_MHz": 204.84,
    "trackable": false
   },
   {
    "freq_GHz": [
     4.0191
    ],
    "kind": "m0",
    "isolation_MHz": 47.09,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.0661
    ],
    "kind": "m>=1",
    "isolation_MHz": 47.09,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.2229
    ],
    "kind": "m0",
    "isolation_MHz": 156.78,
    "trackable": false
   },
   {
    "freq_GHz": [
     4.4011
    ],
    "kind": "m>=1",
    "isolation_MHz": 160.12,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.5612
    ],
    "kind": "m>=1",
    "isolation_MHz": 38.69,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.5999
    ],
    "kind": "m>=1",
    "isolation_MHz": 38.69,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.6797
    ],
    "kind": "m>=1",
    "isolation_MHz": 79.77,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.8825
    ],
    "kind": "m0",
    "isolation_MHz": 126.88,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.0094
    ],
    "kind": "m0",
    "isolation_MHz": 123.86,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.1332
    ],
    "kind": "m>=1",
    "isolation_MHz": 31.66,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.1649
    ],
    "kind": "m>=1",
    "isolation_MHz": 31.66,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.2981
    ],
    "kind": "m>=1",
    "isolation_MHz": 57.44,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.3555
    ],
    "kind": "m0",
    "isolation_MHz": 57.44,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.4324
    ],
    "kind": "m0",
    "isolation_MHz": 76.84,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.5732
    ],
    "kind": "m>=1",
    "isolation_MHz": 123.38,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.6966
    ],
    "kind": "m0",
    "isolation_MHz": 65.75,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.7623
    ],
    "kind": "m>=1",
    "isolation_MHz": 65.75,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.8338
    ],
    "kind": "m0",
    "isolation_MHz": 37.58,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.8714
    ],
    "kind": "m>=1",
    "isolation_MHz": 32.75,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.9041
    ],
    "kind": "m0",
    "isolation_MHz": 32.75,
    "trackable": true
   }
  ],
  "n_m0": 10,
  "n_doublet_windows": 0,
  "untrackable_reason": "windows closer than 15 MHz to a neighbour are dropped; they carry no measurable information",
  "top_bottom_asymmetry_per_window": [
   0.398,
   0.399,
   0.01,
   0.363,
   0.041,
   0.035,
   0.337,
   0.135,
   0.26,
   0.172,
   0.062,
   0.31,
   0.06,
   0.105,
   0.132,
   0.13,
   0.076,
   0.001,
   0.071,
   0.036,
   0.005
  ],
  "n_windows_with_top_bottom_asymmetry_gt_0p05": 15,
  "max_first_azimuthal_harmonic": 0.2669,
  "axial_zone_sensitivity_MHz": {
   "0.00-0.04": 0.0,
   "0.04-0.08": 0.0,
   "0.08-0.12": 0.02,
   "0.12-0.17": 1.977,
   "0.17-0.21": 8.824,
   "0.21-0.25": 14.616,
   "0.25-0.29": 21.074,
   "0.29-0.33": 24.866,
   "0.33-0.38": 26.103,
   "0.38-0.42": 34.024,
   "0.42-0.46": 25.076,
   "0.46-0.50": 26.369,
   "0.50-0.54": 49.523,
   "0.54-0.58": 42.317,
   "0.58-0.62": 33.488,
   "0.62-0.67": 31.258,
   "0.67-0.71": 30.283,
   "0.71-0.75": 28.806,
   "0.75-0.79": 34.183,
   "0.79-0.83": 23.22,
   "0.83-0.88": 9.015,
   "0.88-0.92": 1.101,
   "0.92-0.96": 0.001,
   "0.96-1.00": 0.0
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
    0.0,
    0.133,
    0.33,
    0.112,
    0.0
   ],
   "localizable_3d_by_60deg_sector": [
    0.192,
    0.285,
    0.236,
    0.159,
    0.104,
    0.122
   ],
   "twin_share_by_symmetry": {
    "mirror_top_bottom": 0.021,
    "same_height_ring": 0.186,
    "mirror_left_right": 0.024,
    "other": 0.57
   },
   "imprecise_share_3d": 0.364,
   "imprecise_share_axial": 0.249
  },
  "probes": {
   "pair": [
    {
     "kind": "wall",
     "height_frac": 0.391,
     "angle_deg": 0
    },
    {
     "kind": "wall",
     "height_frac": 0.693,
     "angle_deg": 0
    }
   ],
   "depth_mm": 3.0,
   "track_model": "linewidth",
   "rule": "visible: peak S21 >= -20 dB with beta = 0.05 x 1e6 x (E.n)^2; tracked: visible and >= 2 linewidths (Q0 600 / (1 + beta_a + beta_b)) from every other visible window",
   "n_windows": 25,
   "n_tracked": 21,
   "n_dark": 3,
   "n_crowded": 1,
   "n_windows_dark_to_every_pair": 0,
   "windows": [
    {
     "f_GHz": 2.6971,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.091,
     "beta_b": 0.073,
     "s21_peak_dB": -17.1,
     "linewidth_MHz": 5.2,
     "isolation_linewidths": 57.58,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 2.9982,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.529,
     "beta_b": 0.137,
     "s21_peak_dB": -9.8,
     "linewidth_MHz": 8.3,
     "isolation_linewidths": 36.18,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.4233,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.564,
     "beta_b": 0.31,
     "s21_peak_dB": -7.0,
     "linewidth_MHz": 10.7,
     "isolation_linewidths": 2.45,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.4495,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.031,
     "beta_b": 0.37,
     "s21_peak_dB": -16.3,
     "linewidth_MHz": 8.1,
     "isolation_linewidths": 3.25,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.6544,
     "kind": "m0",
     "status": "dark",
     "beta_a": 0.003,
     "beta_b": 0.022,
     "s21_peak_dB": -36.2,
     "linewidth_MHz": 6.2,
     "isolation_linewidths": 32.82,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.0191,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.076,
     "beta_b": 0.352,
     "s21_peak_dB": -12.8,
     "linewidth_MHz": 9.6,
     "isolation_linewidths": 4.92,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.0661,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.066,
     "beta_b": 0.13,
     "s21_peak_dB": -16.2,
     "linewidth_MHz": 8.1,
     "isolation_linewidths": 5.81,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.2229,
     "kind": "m0",
     "status": "dark",
     "beta_a": 0.205,
     "beta_b": 0.008,
     "s21_peak_dB": -23.4,
     "linewidth_MHz": 8.5,
     "isolation_linewidths": 18.37,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.4011,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.122,
     "beta_b": 0.193,
     "s21_peak_dB": -12.6,
     "linewidth_MHz": 9.6,
     "isolation_linewidths": 16.6,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.5612,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.248,
     "beta_b": 0.039,
     "s21_peak_dB": -16.3,
     "linewidth_MHz": 9.8,
     "isolation_linewidths": 3.95,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.5999,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.226,
     "beta_b": 0.186,
     "s21_peak_dB": -10.7,
     "linewidth_MHz": 10.8,
     "isolation_linewidths": 3.58,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.6797,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.295,
     "beta_b": 0.194,
     "s21_peak_dB": -9.8,
     "linewidth_MHz": 11.6,
     "isolation_linewidths": 6.86,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.8825,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.436,
     "beta_b": 0.093,
     "s21_peak_dB": -11.6,
     "linewidth_MHz": 12.4,
     "isolation_linewidths": 10.2,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.0094,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.609,
     "beta_b": 0.165,
     "s21_peak_dB": -8.9,
     "linewidth_MHz": 14.8,
     "isolation_linewidths": 8.36,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.1332,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.042,
     "beta_b": 0.145,
     "s21_peak_dB": -17.6,
     "linewidth_MHz": 10.2,
     "isolation_linewidths": 3.12,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.1649,
     "kind": "m>=1",
     "status": "crowded",
     "beta_a": 0.79,
     "beta_b": 0.184,
     "s21_peak_dB": -8.3,
     "linewidth_MHz": 17.0,
     "isolation_linewidths": 1.86,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.2981,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.035,
     "beta_b": 0.786,
     "s21_peak_dB": -14.7,
     "linewidth_MHz": 16.1,
     "isolation_linewidths": 3.57,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.3555,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.09,
     "beta_b": 0.484,
     "s21_peak_dB": -11.6,
     "linewidth_MHz": 14.0,
     "isolation_linewidths": 4.09,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.4324,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.074,
     "beta_b": 0.178,
     "s21_peak_dB": -14.7,
     "linewidth_MHz": 11.3,
     "isolation_linewidths": 6.78,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.5732,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.011,
     "beta_b": 0.008,
     "s21_peak_dB": -34.6,
     "linewidth_MHz": 9.5,
     "isolation_linewidths": 13.03,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.6966,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.048,
     "beta_b": 0.53,
     "s21_peak_dB": -13.9,
     "linewidth_MHz": 15.0,
     "isolation_linewidths": 4.39,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.7623,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.178,
     "beta_b": 0.066,
     "s21_peak_dB": -15.2,
     "linewidth_MHz": 11.9,
     "isolation_linewidths": 5.5,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.8338,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.107,
     "beta_b": 0.04,
     "s21_peak_dB": -18.9,
     "linewidth_MHz": 11.1,
     "isolation_linewidths": 3.37,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.8714,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.222,
     "beta_b": 0.105,
     "s21_peak_dB": -12.8,
     "linewidth_MHz": 13.0,
     "isolation_linewidths": 2.52,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.9041,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.22,
     "beta_b": 0.324,
     "s21_peak_dB": -9.2,
     "linewidth_MHz": 15.2,
     "isolation_linewidths": 2.16,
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