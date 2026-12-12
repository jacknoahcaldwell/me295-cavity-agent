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
25.1768,
12.1425,
3.2014,
0.4276,
126.8366
],
[
12.6451,
29.3445,
-2.0746,
-0.0111,
60.3868
],
[
29.0226,
27.0478,
1.8738,
-6.9859,
40.5255
]
]
}
},
"ok": true,
"dof": 7.23,
"n_resolvable": 14,
"reason": null
},
{
"i": 2,
"spec": {
"family": "loft",
"params": {
"sections": [
[
21.0424,
33.1147,
-3.3933,
1.0035,
63.1335
],
[
16.0439,
27.6614,
-4.4294,
0.1528,
45.5202
],
[
17.2064,
11.837,
-4.0311,
2.9296,
104.1338
]
]
}
},
"ok": true,
"dof": 3.21,
"n_resolvable": 13,
"reason": null
},
{
"i": 3,
"spec": {
"family": "loft",
"params": {
"sections": [
[
19.0192,
33.4569,
-0.6759,
-2.7367,
168.7067
],
[
22.2782,
20.8905,
7.635,
-2.0437,
37.7244
],
[
12.664,
32.9786,
4.0469,
-2.9334,
108.3903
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
"i": 4,
"spec": {
"family": "loft",
"params": {
"sections": [
[
13.8029,
24.4745,
-1.9355,
-1.9066,
159.5789
],
[
18.4184,
20.339,
-5.3114,
-2.2384,
27.2657
],
[
25.5071,
30.7604,
-5.2521,
-5.021,
35.8273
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
"i": 5,
"spec": {
"family": "loft",
"params": {
"sections": [
[
17.276,
32.1234,
5.3973,
0.8567,
79.1721
],
[
20.943,
11.3704,
2.755,
4.6148,
124.9712
],
[
23.7086,
22.4208,
6.5973,
3.9827,
89.4556
]
]
}
},
"ok": true,
"dof": 7.53,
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
10.1239,
14.095,
-3.5046,
-2.4576,
141.1521
],
[
15.5163,
24.8701,
5.3204,
-0.3109,
19.6075
],
[
23.8881,
39.2599,
-3.7805,
-3.9448,
174.6032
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
"i": 7,
"spec": {
"family": "loft",
"params": {
"sections": [
[
30.2768,
13.4921,
6.1267,
0.8411,
95.5134
],
[
15.9451,
30.0806,
-5.3938,
-1.7681,
51.1126
],
[
30.1846,
23.5485,
-3.6014,
-4.6919,
7.5037
]
]
}
},
"ok": true,
"dof": 20.41,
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
20.0057,
14.0653,
2.0503,
-1.5453,
43.8866
],
[
13.1185,
34.0811,
0.2539,
-5.9525,
43.3861
],
[
21.1261,
19.7163,
-4.181,
-2.3649,
22.9275
]
]
}
},
"ok": true,
"dof": 12.91,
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
31.1258,
14.0583,
6.3887,
-1.226,
66.8373
],
[
27.3301,
26.898,
-6.8669,
-7.9674,
101.8035
],
[
15.6361,
20.7967,
-6.6594,
-1.6213,
30.5186
]
]
}
},
"ok": true,
"dof": 16.66,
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
33.1075,
13.2339,
5.6906,
-0.5441,
62.6986
],
[
26.6077,
18.1511,
-3.2116,
-2.5923,
159.4555
],
[
21.5925,
21.6761,
-1.4748,
5.7179,
12.9418
]
]
}
},
"ok": true,
"dof": 1.82,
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
29.9902,
14.1535,
4.5257,
2.1498,
78.6785
],
[
29.8261,
22.6176,
-5.5051,
-3.8278,
82.3677
],
[
13.1722,
32.5752,
-0.4181,
-1.4576,
33.6292
]
]
}
},
"ok": true,
"dof": 15.76,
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
19.8046,
15.3483,
6.6155,
-0.2396,
23.8745
],
[
25.1854,
28.232,
-6.2258,
-4.337,
85.5161
],
[
18.6094,
20.2934,
-3.8918,
-1.6757,
57.8148
]
]
}
},
"ok": true,
"dof": 0.36,
"n_resolvable": 12,
"reason": null
},
{
"i": 13,
"spec": {
"family": "loft",
"params": {
"sections": [
[
28.6518,
18.3177,
-1.0521,
-3.7115,
31.3531
],
[
14.2842,
28.0842,
-1.5075,
-4.664,
13.2708
],
[
13.2354,
17.9058,
-4.2052,
-2.6595,
35.7913
]
]
}
},
"ok": true,
"dof": 3.43,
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
10.5222,
14.2912,
2.8205,
-1.4967,
58.6761
],
[
11.5098,
32.361,
2.0996,
-4.3153,
6.0944
],
[
20.1816,
17.5698,
-7.1197,
1.7905,
75.9777
]
]
}
},
"ok": true,
"dof": 2.14,
"n_resolvable": 18,
"reason": null
},
{
"i": 15,
"spec": {
"family": "loft",
"params": {
"sections": [
[
29.0083,
16.9439,
0.7458,
-1.8508,
67.7236
],
[
19.6043,
28.3802,
-3.8062,
0.2393,
78.4176
],
[
30.565,
23.5543,
-6.6769,
-5.3491,
99.6624
]
]
}
},
"ok": true,
"dof": 17.62,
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
24.7252,
14.6961,
3.7062,
-0.5705,
69.8459
],
[
23.7416,
22.222,
-1.2404,
-3.1558,
7.4334
],
[
18.4826,
26.9188,
-1.8281,
-1.9125,
50.4459
]
]
}
},
"ok": true,
"dof": 3.42,
"n_resolvable": 15,
"reason": null
},
{
"i": 17,
"spec": {
"family": "loft",
"params": {
"sections": [
[
31.6665,
16.1567,
-0.1596,
4.4154,
58.632
],
[
23.5307,
26.3993,
-6.5844,
0.3077,
56.6031
],
[
32.9182,
22.6785,
-0.0117,
-4.4579,
41.051
]
]
}
},
"ok": true,
"dof": 23.44,
"n_resolvable": 11,
"reason": null
},
{
"i": 18,
"spec": {
"family": "loft",
"params": {
"sections": [
[
26.0837,
17.3378,
-0.7156,
5.5709,
35.3899
],
[
26.7488,
25.6862,
-7.9921,
-2.7076,
79.8521
],
[
23.5526,
22.2052,
-1.8704,
-1.9913,
21.33
]
]
}
},
"ok": true,
"dof": 4.79,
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
26.6238,
19.7268,
3.8589,
2.2583,
86.0891
],
[
23.1752,
17.8625,
-0.7724,
-3.066,
112.4022
],
[
15.052,
34.7291,
-0.4025,
-0.3012,
62.3895
]
]
}
},
"ok": true,
"dof": 1.87,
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
31.8287,
13.2581,
0.5273,
-1.6342,
106.9733
],
[
10.1564,
32.9283,
-0.3812,
-5.0254,
32.1423
],
[
22.1719,
20.3307,
-6.1422,
-5.0086,
42.9065
]
]
}
},
"ok": true,
"dof": 9.56,
"n_resolvable": 15,
"reason": null
}
]
```

## Best design so far: full tool output (eval_id 5f4e2075439b6b2f)
```json
{
 "spec": {
  "family": "loft",
  "params": {
   "sections": [
    [
     31.6665,
     16.1567,
     -0.1596,
     4.4154,
     58.632
    ],
    [
     23.5307,
     26.3993,
     -6.5844,
     0.3077,
     56.6031
    ],
    [
     32.9182,
     22.6785,
     -0.0117,
     -4.4579,
     41.051
    ]
   ]
  }
 },
 "build": {
  "barrel_len_mm": 48.5094,
  "length_mm": 136.338,
  "max_radius_mm": 36.131,
  "volume_mL": 150.0
 },
 "freq_GHz": [
  2.61565,
  2.92444,
  3.15208,
  3.34665,
  3.83357,
  3.94082,
  4.01774,
  4.22625,
  4.31674,
  4.59019,
  4.65781,
  4.74288,
  4.78142,
  4.97901,
  5.02114,
  5.24794,
  5.33133,
  5.39664,
  5.45413,
  5.54007,
  5.5454,
  5.68674,
  5.69447,
  5.71711,
  5.83411,
  5.95533
 ],
 "score": {
  "zones": "axial_rel",
  "sigma_MHz": 0.3,
  "iso_MHz": 15.0,
  "n_modes_in_band": 26,
  "n_windows": 26,
  "n_trackable_windows": 21,
  "n_resolvable": 11,
  "dof": 11.613704914350091,
  "singular_values_MHz": [
   78.9758,
   41.8884,
   35.8602,
   32.2509,
   25.1622,
   15.3171,
   11.1534,
   9.2421,
   6.4459,
   4.3974,
   0.8622,
   0.2386,
   0.153,
   0.0956,
   0.0508,
   0.0322
  ],
  "n_zones": 24,
  "n_observable_windows": 21,
  "blob": {
   "ell_mm": 3.719,
   "blob_mL": 0.2155,
   "n_windows": 21,
   "localizable_3d": 0.2344,
   "localizable_axial": 0.3545,
   "precise_3d": 0.6442,
   "precise_axial": 0.7388,
   "ambiguous_3d": 0.758,
   "ambiguous_axial": 0.6424,
   "median_error_3d_mm": 3.027,
   "median_error_axial_mm": 2.373
  },
  "objective": 23.44
 },
 "diagnostics": {
  "windows": [
   {
    "freq_GHz": [
     2.6157
    ],
    "kind": "m>=1",
    "isolation_MHz": 308.79,
    "trackable": true
   },
   {
    "freq_GHz": [
     2.9244
    ],
    "kind": "m>=1",
    "isolation_MHz": 227.64,
    "trackable": false
   },
   {
    "freq_GHz": [
     3.1521
    ],
    "kind": "m>=1",
    "isolation_MHz": 194.57,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.3466
    ],
    "kind": "m>=1",
    "isolation_MHz": 194.57,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.8336
    ],
    "kind": "m>=1",
    "isolation_MHz": 107.25,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.9408
    ],
    "kind": "m>=1",
    "isolation_MHz": 76.92,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.0177
    ],
    "kind": "m>=1",
    "isolation_MHz": 76.92,
    "trackable": false
   },
   {
    "freq_GHz": [
     4.2262
    ],
    "kind": "m>=1",
    "isolation_MHz": 90.5,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.3167
    ],
    "kind": "m0",
    "isolation_MHz": 90.5,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.5902
    ],
    "kind": "m>=1",
    "isolation_MHz": 67.62,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.6578
    ],
    "kind": "m>=1",
    "isolation_MHz": 67.62,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.7429
    ],
    "kind": "m>=1",
    "isolation_MHz": 38.54,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.7814
    ],
    "kind": "m>=1",
    "isolation_MHz": 38.54,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.979
    ],
    "kind": "m>=1",
    "isolation_MHz": 42.13,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.0211
    ],
    "kind": "m0",
    "isolation_MHz": 42.13,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.2479
    ],
    "kind": "m0",
    "isolation_MHz": 83.39,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.3313
    ],
    "kind": "m>=1",
    "isolation_MHz": 65.31,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.3966
    ],
    "kind": "m>=1",
    "isolation_MHz": 57.49,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.4541
    ],
    "kind": "m>=1",
    "isolation_MHz": 57.49,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.5401
    ],
    "kind": "m0",
    "isolation_MHz": 5.33,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.5454
    ],
    "kind": "m>=1",
    "isolation_MHz": 5.33,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.6867
    ],
    "kind": "m0",
    "isolation_MHz": 7.72,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.6945
    ],
    "kind": "m>=1",
    "isolation_MHz": 7.72,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.7171
    ],
    "kind": "m0",
    "isolation_MHz": 22.64,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.8341
    ],
    "kind": "m0",
    "isolation_MHz": 117.0,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.9553
    ],
    "kind": "m>=1",
    "isolation_MHz": 121.22,
    "trackable": true
   }
  ],
  "n_m0": 7,
  "n_doublet_windows": 0,
  "untrackable_reason": "windows closer than 15 MHz to a neighbour are dropped; they carry no measurable information",
  "top_bottom_asymmetry_per_window": [
   0.13,
   0.001,
   0.426,
   0.125,
   0.073,
   0.432,
   0.428,
   0.159,
   0.074,
   0.053,
   0.172,
   0.092,
   0.166,
   0.135,
   0.095,
   0.189,
   0.14,
   0.396,
   0.304,
   0.293,
   0.299
  ],
  "n_windows_with_top_bottom_asymmetry_gt_0p05": 20,
  "max_first_azimuthal_harmonic": 0.3325,
  "axial_zone_sensitivity_MHz": {
   "0.00-0.04": 0.0,
   "0.04-0.08": 0.01,
   "0.08-0.12": 0.47,
   "0.12-0.17": 3.736,
   "0.17-0.21": 11.015,
   "0.21-0.25": 11.715,
   "0.25-0.29": 21.769,
   "0.29-0.33": 25.923,
   "0.33-0.38": 31.711,
   "0.38-0.42": 31.425,
   "0.42-0.46": 27.213,
   "0.46-0.50": 20.797,
   "0.50-0.54": 37.275,
   "0.54-0.58": 40.974,
   "0.58-0.62": 36.081,
   "0.62-0.67": 25.715,
   "0.67-0.71": 22.985,
   "0.71-0.75": 13.929,
   "0.75-0.79": 21.275,
   "0.79-0.83": 22.92,
   "0.83-0.88": 11.714,
   "0.88-0.92": 1.865,
   "0.92-0.96": 0.049,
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
    0.05,
    0.148,
    0.352,
    0.257,
    0.121
   ],
   "localizable_3d_by_60deg_sector": [
    0.115,
    0.193,
    0.362,
    0.203,
    0.206,
    0.39
   ],
   "twin_share_by_symmetry": {
    "mirror_top_bottom": 0.016,
    "same_height_ring": 0.128,
    "mirror_left_right": 0.009,
    "other": 0.605
   },
   "imprecise_share_3d": 0.356,
   "imprecise_share_axial": 0.261
  },
  "probes": {
   "pair": [
    {
     "kind": "wall",
     "height_frac": 0.359,
     "angle_deg": 300
    },
    {
     "kind": "wall",
     "height_frac": 0.381,
     "angle_deg": 300
    }
   ],
   "depth_mm": 3.0,
   "track_model": "linewidth",
   "rule": "visible: peak S21 >= -20 dB with beta = 0.05 x 1e6 x (E.n)^2; tracked: visible and >= 2 linewidths (Q0 600 / (1 + beta_a + beta_b)) from every other visible window",
   "n_windows": 26,
   "n_tracked": 21,
   "n_dark": 5,
   "n_crowded": 0,
   "n_windows_dark_to_every_pair": 0,
   "windows": [
    {
     "f_GHz": 2.6157,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.541,
     "beta_b": 0.572,
     "s21_peak_dB": -5.6,
     "linewidth_MHz": 9.2,
     "isolation_linewidths": 58.24,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 2.9244,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.005,
     "beta_b": 0.001,
     "s21_peak_dB": -49.5,
     "linewidth_MHz": 4.9,
     "isolation_linewidths": 46.46,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.1521,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.402,
     "beta_b": 0.309,
     "s21_peak_dB": -7.7,
     "linewidth_MHz": 9.0,
     "isolation_linewidths": 21.65,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.3466,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.352,
     "beta_b": 0.304,
     "s21_peak_dB": -8.1,
     "linewidth_MHz": 9.2,
     "isolation_linewidths": 21.06,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.8336,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.129,
     "beta_b": 0.16,
     "s21_peak_dB": -13.0,
     "linewidth_MHz": 8.2,
     "isolation_linewidths": 13.02,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.9408,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.115,
     "beta_b": 0.03,
     "s21_peak_dB": -19.7,
     "linewidth_MHz": 7.5,
     "isolation_linewidths": 14.26,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.0177,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.002,
     "beta_b": 0.03,
     "s21_peak_dB": -37.5,
     "linewidth_MHz": 6.9,
     "isolation_linewidths": 11.13,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.2262,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.111,
     "beta_b": 0.08,
     "s21_peak_dB": -16.0,
     "linewidth_MHz": 8.4,
     "isolation_linewidths": 10.79,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.3167,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.299,
     "beta_b": 0.402,
     "s21_peak_dB": -7.8,
     "linewidth_MHz": 12.2,
     "isolation_linewidths": 7.4,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.5902,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.346,
     "beta_b": 0.277,
     "s21_peak_dB": -8.4,
     "linewidth_MHz": 12.4,
     "isolation_linewidths": 5.45,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.6578,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.163,
     "beta_b": 0.148,
     "s21_peak_dB": -12.5,
     "linewidth_MHz": 10.2,
     "isolation_linewidths": 6.65,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.7429,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.231,
     "beta_b": 0.417,
     "s21_peak_dB": -8.5,
     "linewidth_MHz": 13.0,
     "isolation_linewidths": 2.96,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.7814,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.079,
     "beta_b": 0.081,
     "s21_peak_dB": -17.2,
     "linewidth_MHz": 9.2,
     "isolation_linewidths": 4.17,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.979,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.015,
     "beta_b": 0.064,
     "s21_peak_dB": -24.7,
     "linewidth_MHz": 9.0,
     "isolation_linewidths": 4.7,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.0211,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.706,
     "beta_b": 0.74,
     "s21_peak_dB": -4.6,
     "linewidth_MHz": 20.5,
     "isolation_linewidths": 11.08,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.2479,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.042,
     "beta_b": 0.123,
     "s21_peak_dB": -18.2,
     "linewidth_MHz": 10.2,
     "isolation_linewidths": 8.19,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.3313,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.172,
     "beta_b": 0.201,
     "s21_peak_dB": -11.4,
     "linewidth_MHz": 12.2,
     "isolation_linewidths": 5.36,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.3966,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.138,
     "beta_b": 0.05,
     "s21_peak_dB": -17.1,
     "linewidth_MHz": 10.7,
     "isolation_linewidths": 5.38,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.4541,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.132,
     "beta_b": 0.032,
     "s21_peak_dB": -19.0,
     "linewidth_MHz": 10.6,
     "isolation_linewidths": 5.43,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.5401,
     "kind": "m0",
     "status": "dark",
     "beta_a": 0.0,
     "beta_b": 0.008,
     "s21_peak_dB": -52.9,
     "linewidth_MHz": 9.3,
     "isolation_linewidths": 0.57,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.5454,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.141,
     "beta_b": 0.119,
     "s21_peak_dB": -13.7,
     "linewidth_MHz": 11.6,
     "isolation_linewidths": 7.84,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.6867,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.057,
     "beta_b": 0.11,
     "s21_peak_dB": -17.3,
     "linewidth_MHz": 11.1,
     "isolation_linewidths": 2.74,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.6945,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.0,
     "beta_b": 0.007,
     "s21_peak_dB": -61.4,
     "linewidth_MHz": 9.6,
     "isolation_linewidths": 0.81,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.7171,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.258,
     "beta_b": 0.136,
     "s21_peak_dB": -11.4,
     "linewidth_MHz": 13.3,
     "isolation_linewidths": 2.29,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.8341,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.823,
     "beta_b": 0.541,
     "s21_peak_dB": -5.0,
     "linewidth_MHz": 23.0,
     "isolation_linewidths": 5.09,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.9553,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.259,
     "beta_b": 0.317,
     "s21_peak_dB": -8.8,
     "linewidth_MHz": 15.7,
     "isolation_linewidths": 7.75,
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