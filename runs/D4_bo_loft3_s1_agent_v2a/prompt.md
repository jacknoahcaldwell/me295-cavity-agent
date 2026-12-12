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
18.2215,
10.2128,
2.3315,
3.5186,
150.4025
],
[
18.4563,
16.4565,
2.2293,
4.8809,
173.4608
],
[
14.5157,
24.4664,
6.3155,
-1.2365,
106.1104
]
]
}
},
"ok": true,
"dof": 0.05,
"n_resolvable": 16,
"reason": null
},
{
"i": 2,
"spec": {
"family": "loft",
"params": {
"sections": [
[
29.9569,
14.5344,
4.1068,
1.2993,
97.4843
],
[
22.5921,
29.8867,
-6.9874,
0.0613,
168.3912
],
[
16.146,
14.1104,
-1.4317,
0.3122,
67.7747
]
]
}
},
"ok": true,
"dof": 9.64,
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
24.79,
16.8814,
-0.7504,
-5.2652,
62.2095
],
[
29.2961,
18.3006,
2.4458,
4.754,
113.3248
],
[
24.0786,
21.7221,
-6.8421,
4.2598,
171.982
]
]
}
},
"ok": true,
"dof": 5.32,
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
15.4164,
20.6117,
2.9364,
-4.1586,
151.6847
],
[
25.2236,
29.4147,
-0.7197,
4.931,
142.4585
],
[
34.1271,
20.955,
-2.2771,
-4.1177,
161.9138
]
]
}
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: NgException('Meshing failed!')"
},
{
"i": 5,
"spec": {
"family": "loft",
"params": {
"sections": [
[
14.5899,
15.9633,
0.1734,
7.1697,
81.2765
],
[
16.324,
27.2464,
-2.8356,
-6.1628,
113.1892
],
[
23.0336,
38.6751,
-1.8542,
-5.5562,
58.2339
]
]
}
},
"ok": true,
"dof": 10.52,
"n_resolvable": 13,
"reason": null
},
{
"i": 6,
"spec": {
"family": "loft",
"params": {
"sections": [
[
26.0571,
19.4143,
-4.5308,
-5.0686,
20.0586
],
[
21.3753,
34.9042,
1.2103,
-3.2324,
163.2472
],
[
20.987,
23.4042,
4.5693,
-1.3997,
45.8775
]
]
}
},
"ok": true,
"dof": 3.45,
"n_resolvable": 14,
"reason": null
},
{
"i": 7,
"spec": {
"family": "loft",
"params": {
"sections": [
[
19.473,
18.1127,
-0.8318,
4.9384,
78.6697
],
[
16.7508,
20.7547,
-3.265,
-5.2834,
107.7866
],
[
18.5263,
37.4566,
-6.6109,
-3.1077,
116.6733
]
]
}
},
"ok": true,
"dof": 13.19,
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
20.8568,
20.1305,
0.2167,
2.5832,
57.2763
],
[
19.7493,
21.2202,
1.8096,
-5.2406,
94.6316
],
[
21.3927,
32.7818,
-3.7329,
-2.1771,
51.739
]
]
}
},
"ok": true,
"dof": 4.18,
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
25.3633,
12.2284,
2.6511,
5.3145,
100.7775
],
[
16.1832,
24.8596,
3.5105,
-6.5192,
78.4661
],
[
17.7479,
39.8371,
-5.2409,
-4.9091,
96.0003
]
]
}
},
"ok": true,
"dof": 1.14,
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
10.8121,
25.0339,
-2.6896,
0.4895,
85.3614
],
[
22.4041,
17.82,
-1.907,
-0.6697,
111.7354
],
[
26.2588,
37.601,
-5.9928,
-5.226,
106.6467
]
]
}
},
"ok": true,
"dof": 14.03,
"n_resolvable": 12,
"reason": null
},
{
"i": 11,
"spec": {
"family": "loft",
"params": {
"sections": [
[
19.5029,
18.9686,
-2.6595,
0.1288,
155.4337
],
[
24.3615,
22.2115,
-4.107,
-2.8422,
89.2748
],
[
25.3332,
31.2632,
-3.9576,
-4.0496,
102.1386
]
]
}
},
"ok": true,
"dof": 4.38,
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
13.9123,
15.8927,
0.6211,
5.179,
106.7832
],
[
27.8412,
24.4564,
-0.9974,
1.8062,
94.3111
],
[
24.1609,
37.5702,
-3.3549,
-2.6008,
91.6925
]
]
}
},
"ok": true,
"dof": 1.3,
"n_resolvable": 10,
"reason": null
},
{
"i": 13,
"spec": {
"family": "loft",
"params": {
"sections": [
[
11.1299,
24.5516,
-4.3606,
-1.4151,
28.1191
],
[
22.9456,
22.2294,
-4.4157,
5.5041,
100.8208
],
[
25.8572,
29.2707,
-7.0136,
-2.6923,
60.2961
]
]
}
},
"ok": true,
"dof": 14.15,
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
13.5331,
22.3533,
-4.5246,
2.9408,
48.7177
],
[
20.2291,
16.3863,
-4.8326,
3.1196,
115.973
],
[
26.9892,
31.046,
-3.389,
-4.749,
73.2482
]
]
}
},
"ok": true,
"dof": 3.07,
"n_resolvable": 14,
"reason": null
},
{
"i": 15,
"spec": {
"family": "loft",
"params": {
"sections": [
[
10.6524,
27.9698,
-0.5488,
4.6415,
106.7739
],
[
21.3432,
11.3959,
-3.8503,
1.2091,
118.6357
],
[
29.5599,
27.9153,
-6.0412,
-6.3244,
123.1615
]
]
}
},
"ok": true,
"dof": 5.14,
"n_resolvable": 16,
"reason": null
},
{
"i": 16,
"spec": {
"family": "loft",
"params": {
"sections": [
[
13.3098,
20.6874,
-2.5037,
-1.6376,
6.3298
],
[
20.4518,
14.8254,
-4.2993,
4.5779,
112.7847
],
[
26.0805,
17.2371,
-3.6099,
-3.5823,
104.8095
]
]
}
},
"ok": true,
"dof": 1.87,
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
10.7379,
24.0956,
-4.1051,
1.5607,
44.4142
],
[
19.4969,
25.463,
-5.127,
-1.0154,
103.7965
],
[
24.232,
30.3801,
-5.1128,
0.5268,
158.8923
]
]
}
},
"ok": true,
"dof": 12.67,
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
12.4485,
19.7685,
-3.7293,
-1.1707,
58.9968
],
[
22.9288,
15.8508,
-5.8721,
-3.1529,
124.1599
],
[
15.2122,
29.8436,
-4.9672,
-4.3631,
146.747
]
]
}
},
"ok": true,
"dof": 0.69,
"n_resolvable": 15,
"reason": null
},
{
"i": 19,
"spec": {
"family": "loft",
"params": {
"sections": [
[
11.9478,
31.546,
-1.5815,
0.0434,
50.7694
],
[
28.8252,
14.9937,
-5.4894,
0.6556,
70.7933
],
[
23.9702,
35.4836,
-6.2464,
-3.6143,
61.6836
]
]
}
},
"ok": true,
"dof": 5.87,
"n_resolvable": 14,
"reason": null
},
{
"i": 20,
"spec": {
"family": "loft",
"params": {
"sections": [
[
18.3002,
31.0328,
-3.071,
2.5759,
85.3621
],
[
17.315,
24.1713,
-4.6282,
-1.0457,
116.5401
],
[
21.0272,
39.831,
-5.85,
3.4484,
97.9905
]
]
}
},
"ok": true,
"dof": 9.42,
"n_resolvable": 13,
"reason": null
}
]
```

## Best design so far: full tool output (eval_id dc8d2f478ceed8b7)
```json
{
 "spec": {
  "family": "loft",
  "params": {
   "sections": [
    [
     11.1299,
     24.5516,
     -4.3606,
     -1.4151,
     28.1191
    ],
    [
     22.9456,
     22.2294,
     -4.4157,
     5.5041,
     100.8208
    ],
    [
     25.8572,
     29.2707,
     -7.0136,
     -2.6923,
     60.2961
    ]
   ]
  }
 },
 "build": {
  "barrel_len_mm": 78.5589,
  "length_mm": 154.851,
  "max_radius_mm": 35.485,
  "volume_mL": 150.0
 },
 "freq_GHz": [
  2.80747,
  2.97469,
  3.37367,
  3.40457,
  3.73257,
  3.83673,
  4.07326,
  4.38675,
  4.4475,
  4.47526,
  4.52516,
  4.96218,
  5.00077,
  5.08613,
  5.17067,
  5.19344,
  5.36104,
  5.41756,
  5.47838,
  5.58124,
  5.68017,
  5.78897,
  5.86326,
  5.91281,
  5.92552,
  5.94491,
  5.99029
 ],
 "score": {
  "zones": "axial_rel",
  "sigma_MHz": 0.3,
  "iso_MHz": 15.0,
  "n_modes_in_band": 27,
  "n_windows": 26,
  "n_trackable_windows": 19,
  "n_resolvable": 14,
  "dof": 13.937454057566173,
  "singular_values_MHz": [
   96.6596,
   72.6024,
   41.3323,
   34.4562,
   29.1724,
   26.2296,
   21.2435,
   17.1437,
   10.9698,
   4.9589,
   2.553,
   2.0821,
   1.0419,
   0.4627,
   0.1841,
   0.0665
  ],
  "n_zones": 24,
  "n_observable_windows": 19,
  "blob": {
   "ell_mm": 3.719,
   "blob_mL": 0.2155,
   "n_windows": 19,
   "localizable_3d": 0.1415,
   "localizable_axial": 0.3384,
   "precise_3d": 0.5765,
   "precise_axial": 0.7292,
   "ambiguous_3d": 0.8442,
   "ambiguous_axial": 0.6598,
   "median_error_3d_mm": 3.363,
   "median_error_axial_mm": 2.398
  },
  "objective": 14.15
 },
 "diagnostics": {
  "windows": [
   {
    "freq_GHz": [
     2.8075
    ],
    "kind": "m>=1",
    "isolation_MHz": 167.23,
    "trackable": false
   },
   {
    "freq_GHz": [
     2.9747
    ],
    "kind": "m>=1",
    "isolation_MHz": 167.23,
    "trackable": false
   },
   {
    "freq_GHz": [
     3.3737
    ],
    "kind": "m>=1",
    "isolation_MHz": 30.91,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.4046
    ],
    "kind": "m>=1",
    "isolation_MHz": 30.91,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.7326
    ],
    "kind": "m>=1",
    "isolation_MHz": 104.15,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.8367
    ],
    "kind": "m>=1",
    "isolation_MHz": 104.15,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.0733
    ],
    "kind": "m>=1",
    "isolation_MHz": 236.54,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.3867
    ],
    "kind": "m>=1",
    "isolation_MHz": 60.75,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.4475
    ],
    "kind": "m>=1",
    "isolation_MHz": 27.76,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.4753
    ],
    "kind": "m>=1",
    "isolation_MHz": 27.76,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.5252
    ],
    "kind": "m>=1",
    "isolation_MHz": 49.9,
    "trackable": false
   },
   {
    "freq_GHz": [
     4.9622
    ],
    "kind": "m>=1",
    "isolation_MHz": 38.59,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.0008
    ],
    "kind": "m>=1",
    "isolation_MHz": 38.59,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.0861
    ],
    "kind": "m>=1",
    "isolation_MHz": 84.54,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.1707
    ],
    "kind": "m>=1",
    "isolation_MHz": 22.76,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.1934
    ],
    "kind": "m>=1",
    "isolation_MHz": 22.76,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.361
    ],
    "kind": "m>=1",
    "isolation_MHz": 56.53,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.4176
    ],
    "kind": "m>=1",
    "isolation_MHz": 56.53,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.4784
    ],
    "kind": "m>=1",
    "isolation_MHz": 60.82,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.5812
    ],
    "kind": "m>=1",
    "isolation_MHz": 98.93,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.6802
    ],
    "kind": "m>=1",
    "isolation_MHz": 98.93,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.789
    ],
    "kind": "m>=1",
    "isolation_MHz": 74.29,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.8633
    ],
    "kind": "m>=1",
    "isolation_MHz": 49.54,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.9128,
     5.9255
    ],
    "kind": "doublet",
    "isolation_MHz": 19.39,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.9449
    ],
    "kind": "m>=1",
    "isolation_MHz": 19.39,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.9903
    ],
    "kind": "m>=1",
    "isolation_MHz": 45.38,
    "trackable": true
   }
  ],
  "n_m0": 0,
  "n_doublet_windows": 1,
  "untrackable_reason": "windows closer than 15 MHz to a neighbour are dropped; they carry no measurable information",
  "top_bottom_asymmetry_per_window": [
   0.295,
   0.682,
   0.166,
   0.019,
   0.13,
   0.189,
   0.762,
   0.739,
   0.242,
   0.403,
   0.286,
   0.519,
   0.549,
   0.767,
   0.011,
   0.056,
   0.168,
   0.504,
   0.348
  ],
  "n_windows_with_top_bottom_asymmetry_gt_0p05": 17,
  "max_first_azimuthal_harmonic": 0.4645,
  "axial_zone_sensitivity_MHz": {
   "0.00-0.04": 0.004,
   "0.04-0.08": 0.527,
   "0.08-0.12": 5.648,
   "0.12-0.17": 16.032,
   "0.17-0.21": 18.622,
   "0.21-0.25": 23.814,
   "0.25-0.29": 38.284,
   "0.29-0.33": 24.396,
   "0.33-0.38": 24.613,
   "0.38-0.42": 26.669,
   "0.42-0.46": 33.0,
   "0.46-0.50": 39.888,
   "0.50-0.54": 48.575,
   "0.54-0.58": 25.153,
   "0.58-0.62": 43.621,
   "0.62-0.67": 55.462,
   "0.67-0.71": 48.452,
   "0.71-0.75": 28.519,
   "0.75-0.79": 27.823,
   "0.79-0.83": 22.793,
   "0.83-0.88": 15.765,
   "0.88-0.92": 3.992,
   "0.92-0.96": 0.227,
   "0.96-1.00": 0.001
  },
  "axial_zones_below_3sigma": [
   "0.00-0.04",
   "0.04-0.08",
   "0.92-0.96",
   "0.96-1.00"
  ],
  "blob": {
   "localizable_3d_by_height_fifth": [
    0.008,
    0.106,
    0.129,
    0.205,
    0.019
   ],
   "localizable_3d_by_60deg_sector": [
    0.123,
    0.202,
    0.157,
    0.168,
    0.093,
    0.022
   ],
   "twin_share_by_symmetry": {
    "mirror_top_bottom": 0.026,
    "same_height_ring": 0.138,
    "mirror_left_right": 0.035,
    "other": 0.645
   },
   "imprecise_share_3d": 0.423,
   "imprecise_share_axial": 0.271
  },
  "probes": {
   "pair": [
    {
     "kind": "wall",
     "height_frac": 0.244,
     "angle_deg": 180
    },
    {
     "kind": "wall",
     "height_frac": 0.672,
     "angle_deg": 0
    }
   ],
   "depth_mm": 3.0,
   "track_model": "linewidth",
   "rule": "visible: peak S21 >= -20 dB with beta = 0.05 x 1e6 x (E.n)^2; tracked: visible and >= 2 linewidths (Q0 600 / (1 + beta_a + beta_b)) from every other visible window",
   "n_windows": 26,
   "n_tracked": 19,
   "n_dark": 7,
   "n_crowded": 0,
   "n_windows_dark_to_every_pair": 0,
   "windows": [
    {
     "f_GHz": 2.8075,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.03,
     "beta_b": 0.103,
     "s21_peak_dB": -20.2,
     "linewidth_MHz": 5.3,
     "isolation_linewidths": 106.88,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 2.9747,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.011,
     "beta_b": 0.429,
     "s21_peak_dB": -20.3,
     "linewidth_MHz": 7.1,
     "isolation_linewidths": 55.87,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.3737,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.749,
     "beta_b": 0.051,
     "s21_peak_dB": -13.2,
     "linewidth_MHz": 10.1,
     "isolation_linewidths": 3.05,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.4046,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.163,
     "beta_b": 0.05,
     "s21_peak_dB": -16.5,
     "linewidth_MHz": 6.9,
     "isolation_linewidths": 4.49,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.7326,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.133,
     "beta_b": 0.109,
     "s21_peak_dB": -14.3,
     "linewidth_MHz": 7.7,
     "isolation_linewidths": 13.48,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.8367,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 1.021,
     "beta_b": 0.056,
     "s21_peak_dB": -12.7,
     "linewidth_MHz": 13.3,
     "isolation_linewidths": 7.84,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.0733,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.1,
     "beta_b": 0.084,
     "s21_peak_dB": -16.2,
     "linewidth_MHz": 8.0,
     "isolation_linewidths": 29.44,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.3867,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.393,
     "beta_b": 0.036,
     "s21_peak_dB": -15.5,
     "linewidth_MHz": 10.4,
     "isolation_linewidths": 5.81,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.4475,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.023,
     "beta_b": 0.576,
     "s21_peak_dB": -16.9,
     "linewidth_MHz": 11.9,
     "isolation_linewidths": 2.34,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.4753,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.046,
     "beta_b": 0.193,
     "s21_peak_dB": -16.3,
     "linewidth_MHz": 9.2,
     "isolation_linewidths": 3.0,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.5252,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.007,
     "beta_b": 0.684,
     "s21_peak_dB": -21.7,
     "linewidth_MHz": 12.8,
     "isolation_linewidths": 3.91,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.9622,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.063,
     "beta_b": 0.285,
     "s21_peak_dB": -14.0,
     "linewidth_MHz": 11.2,
     "isolation_linewidths": 11.11,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.0008,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.073,
     "beta_b": 0.001,
     "s21_peak_dB": -34.3,
     "linewidth_MHz": 9.0,
     "isolation_linewidths": 4.31,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.0861,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.07,
     "beta_b": 0.276,
     "s21_peak_dB": -13.7,
     "linewidth_MHz": 11.4,
     "isolation_linewidths": 7.41,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.1707,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.018,
     "beta_b": 0.213,
     "s21_peak_dB": -20.0,
     "linewidth_MHz": 10.6,
     "isolation_linewidths": 7.97,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.1934,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.001,
     "beta_b": 0.043,
     "s21_peak_dB": -36.3,
     "linewidth_MHz": 9.0,
     "isolation_linewidths": 2.52,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.361,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.119,
     "beta_b": 0.229,
     "s21_peak_dB": -12.2,
     "linewidth_MHz": 12.0,
     "isolation_linewidths": 4.7,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.4176,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.062,
     "beta_b": 0.096,
     "s21_peak_dB": -17.5,
     "linewidth_MHz": 10.5,
     "isolation_linewidths": 5.41,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.4784,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.157,
     "beta_b": 0.143,
     "s21_peak_dB": -12.7,
     "linewidth_MHz": 11.9,
     "isolation_linewidths": 5.12,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.5812,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.334,
     "beta_b": 0.003,
     "s21_peak_dB": -26.1,
     "linewidth_MHz": 12.4,
     "isolation_linewidths": 7.95,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.6802,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.834,
     "beta_b": 0.087,
     "s21_peak_dB": -11.0,
     "linewidth_MHz": 18.2,
     "isolation_linewidths": 5.98,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.789,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.512,
     "beta_b": 0.02,
     "s21_peak_dB": -17.5,
     "linewidth_MHz": 14.8,
     "isolation_linewidths": 5.02,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.8633,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.391,
     "beta_b": 0.263,
     "s21_peak_dB": -8.2,
     "linewidth_MHz": 16.2,
     "isolation_linewidths": 3.07,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.9192,
     "kind": "doublet",
     "status": "tracked",
     "beta_a": 0.464,
     "beta_b": 0.415,
     "s21_peak_dB": -6.6,
     "linewidth_MHz": 18.5,
     "isolation_linewidths": 2.67,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.9449,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.004,
     "beta_b": 0.726,
     "s21_peak_dB": -23.6,
     "linewidth_MHz": 17.1,
     "isolation_linewidths": 1.13,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.9903,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.085,
     "beta_b": 0.338,
     "s21_peak_dB": -12.5,
     "linewidth_MHz": 14.2,
     "isolation_linewidths": 4.56,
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