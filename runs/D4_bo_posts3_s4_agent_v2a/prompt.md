# Task: one diagnostician round on brief D4

Brief: Printed (EOS M290) fluid cavity, scored at a fixed reference fluid volume of 150 mL (shape only), usable modes 2-6 GHz with the cavity full of mineral oil, measured in transmission between two probes whose placement is optimized for each geometry. Goal: locate a small heptane blob ANYWHERE in the cavity in 3D. Objective = percent of the fluid volume where a blob of radius 7% of the cavity size can be located to within its own radius in every direction, with no other position giving the same frequency-shift signature within 3x the line noise. Trackability follows measured printed-cavity behaviour: a mode counts only if the chosen probe pair actually sees it (peak transmission >= -20 dB, from the field along each probe at its tip) and its line, about 10-20 MHz wide (loaded Q ~300), is at least 2 linewidths from every other visible line.

## What has been done (the no-agent baseline)
Bayesian optimization over the plain frustum family, 20 solver calls.
Template: {"family": "frustum", "params": {"r_bot": "$r_bot", "r_top": "$r_top"}, "features3d": [{"type": "offaxis_post", "end": "bottom", "r_frac": "$rf0", "angle_deg": "$th0", "post_r": "$pr0", "post_len": "$pl0"}, {"type": "offaxis_post", "end": "bottom", "r_frac": "$rf1", "angle_deg": "$th1", "post_r": "$pr1", "post_len": "$pl1"}, {"type": "offaxis_post", "end": "top", "r_frac": "$rf2", "angle_deg": "$th2", "post_r": "$pr2", "post_len": "$pl2"}]}
Bounds: {"r_bot": [18.0, 40.0], "r_top": [18.0, 40.0], "rf0": [0.0, 1.0], "th0": [0.0, 360.0], "pr0": [1.5, 6.0], "pl0": [5.0, 60.0], "rf1": [0.0, 1.0], "th1": [0.0, 360.0], "pr1": [1.5, 6.0], "pl1": [5.0, 60.0], "rf2": [0.0, 1.0], "th2": [0.0, 360.0], "pr2": [1.5, 6.0], "pl2": [5.0, 60.0]}

Every evaluation (dof = objective, higher is better):
```json
[
{
"i": 1,
"spec": {
"family": "frustum",
"params": {
"r_bot": 25.6986,
"r_top": 22.923
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5221,
"angle_deg": 230.8215,
"post_r": 5.726,
"post_len": 37.0109
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.2678,
"angle_deg": 334.7189,
"post_r": 3.7128,
"post_len": 42.169
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.476,
"angle_deg": 78.1128,
"post_r": 4.6165,
"post_len": 47.3847
}
]
},
"ok": true,
"dof": 34.07,
"n_resolvable": 16,
"reason": null
},
{
"i": 2,
"spec": {
"family": "frustum",
"params": {
"r_bot": 25.0198,
"r_top": 27.3109
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5603,
"angle_deg": 69.8235,
"post_r": 5.5692,
"post_len": 22.5461
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.761,
"angle_deg": 234.1831,
"post_r": 2.2435,
"post_len": 5.5289
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.4666,
"angle_deg": 271.1386,
"post_r": 2.1007,
"post_len": 49.1771
}
]
},
"ok": true,
"dof": 31.19,
"n_resolvable": 15,
"reason": null
},
{
"i": 3,
"spec": {
"family": "frustum",
"params": {
"r_bot": 24.8274,
"r_top": 23.368
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8892,
"angle_deg": 345.1974,
"post_r": 2.6815,
"post_len": 48.3693
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3151,
"angle_deg": 108.3039,
"post_r": 4.6443,
"post_len": 38.9075
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.5967,
"angle_deg": 289.5948,
"post_r": 1.5192,
"post_len": 54.8218
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: ValueError('mesh too large for this machine: 392355 unknowns > 260000 (thin or long pins and large volumes refine the mesh; use a thicker/shorter pin or less volume)')"
},
{
"i": 4,
"spec": {
"family": "frustum",
"params": {
"r_bot": 25.8022,
"r_top": 18.4084
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5344,
"angle_deg": 234.0717,
"post_r": 2.0191,
"post_len": 29.3144
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3012,
"angle_deg": 186.9542,
"post_r": 2.3137,
"post_len": 17.0603
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.8001,
"angle_deg": 352.8451,
"post_r": 5.912,
"post_len": 58.6406
}
]
},
"ok": true,
"dof": 21.92,
"n_resolvable": 16,
"reason": null
},
{
"i": 5,
"spec": {
"family": "frustum",
"params": {
"r_bot": 18.7606,
"r_top": 21.3523
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.0604,
"angle_deg": 122.5508,
"post_r": 3.5989,
"post_len": 23.1051
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6993,
"angle_deg": 350.3003,
"post_r": 3.1719,
"post_len": 7.1295
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.2855,
"angle_deg": 341.2673,
"post_r": 1.6425,
"post_len": 21.7199
}
]
},
"ok": true,
"dof": 8.44,
"n_resolvable": 16,
"reason": null
},
{
"i": 6,
"spec": {
"family": "frustum",
"params": {
"r_bot": 22.8377,
"r_top": 22.9371
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3193,
"angle_deg": 44.9765,
"post_r": 3.7447,
"post_len": 21.8287
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8451,
"angle_deg": 219.6194,
"post_r": 2.3228,
"post_len": 34.85
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.0495,
"angle_deg": 349.2929,
"post_r": 3.4004,
"post_len": 20.8379
}
]
},
"ok": true,
"dof": 17.04,
"n_resolvable": 15,
"reason": null
},
{
"i": 7,
"spec": {
"family": "frustum",
"params": {
"r_bot": 25.4613,
"r_top": 24.2663
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6035,
"angle_deg": 97.827,
"post_r": 5.4215,
"post_len": 25.3919
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.1645,
"angle_deg": 322.5097,
"post_r": 3.2501,
"post_len": 36.684
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.4658,
"angle_deg": 16.5527,
"post_r": 5.8211,
"post_len": 47.363
}
]
},
"ok": true,
"dof": 36.1,
"n_resolvable": 15,
"reason": null
},
{
"i": 8,
"spec": {
"family": "frustum",
"params": {
"r_bot": 22.8586,
"r_top": 20.185
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.4917,
"angle_deg": 90.6167,
"post_r": 5.6885,
"post_len": 11.8292
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.072,
"angle_deg": 347.4179,
"post_r": 3.2346,
"post_len": 45.3301
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.0734,
"angle_deg": 143.7395,
"post_r": 5.3813,
"post_len": 57.4102
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: NgException('Meshing failed!')"
},
{
"i": 9,
"spec": {
"family": "frustum",
"params": {
"r_bot": 24.2824,
"r_top": 22.4254
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8179,
"angle_deg": 201.871,
"post_r": 4.4496,
"post_len": 26.8109
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.1428,
"angle_deg": 249.0128,
"post_r": 3.0472,
"post_len": 50.5519
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.654,
"angle_deg": 106.0961,
"post_r": 3.7893,
"post_len": 44.7841
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver process crashed (exit 3221226356)"
},
{
"i": 10,
"spec": {
"family": "frustum",
"params": {
"r_bot": 18.1123,
"r_top": 19.5851
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6526,
"angle_deg": 209.8504,
"post_r": 4.7637,
"post_len": 36.6057
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5847,
"angle_deg": 164.686,
"post_r": 2.1668,
"post_len": 9.7547
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.2784,
"angle_deg": 278.6105,
"post_r": 2.9554,
"post_len": 44.4335
}
]
},
"ok": true,
"dof": 19.15,
"n_resolvable": 17,
"reason": null
},
{
"i": 11,
"spec": {
"family": "frustum",
"params": {
"r_bot": 26.8157,
"r_top": 26.2226
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.7117,
"angle_deg": 94.7687,
"post_r": 3.6592,
"post_len": 37.3461
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9312,
"angle_deg": 177.3483,
"post_r": 1.5583,
"post_len": 20.8219
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.4669,
"angle_deg": 258.9193,
"post_r": 1.8309,
"post_len": 47.8523
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: ValueError('mesh too large for this machine: 579459 unknowns > 260000 (thin or long pins and large volumes refine the mesh; use a thicker/shorter pin or less volume)')"
},
{
"i": 12,
"spec": {
"family": "frustum",
"params": {
"r_bot": 25.2918,
"r_top": 24.7046
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.7611,
"angle_deg": 106.3384,
"post_r": 5.6085,
"post_len": 13.4748
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6317,
"angle_deg": 55.346,
"post_r": 2.1118,
"post_len": 5.449
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.687,
"angle_deg": 247.8005,
"post_r": 1.9233,
"post_len": 46.7602
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: ValueError('mesh too large for this machine: 267918 unknowns > 260000 (thin or long pins and large volumes refine the mesh; use a thicker/shorter pin or less volume)')"
},
{
"i": 13,
"spec": {
"family": "frustum",
"params": {
"r_bot": 19.8651,
"r_top": 20.8576
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5985,
"angle_deg": 187.0703,
"post_r": 5.95,
"post_len": 21.423
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9181,
"angle_deg": 227.0059,
"post_r": 2.7629,
"post_len": 6.6015
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.4093,
"angle_deg": 214.7438,
"post_r": 2.1452,
"post_len": 50.4812
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: NgException('Meshing failed!')"
},
{
"i": 14,
"spec": {
"family": "frustum",
"params": {
"r_bot": 18.0569,
"r_top": 27.2341
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.22,
"angle_deg": 51.3152,
"post_r": 4.8762,
"post_len": 38.7666
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9325,
"angle_deg": 162.8712,
"post_r": 1.7601,
"post_len": 25.4195
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.0442,
"angle_deg": 321.5316,
"post_r": 3.9144,
"post_len": 21.7548
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: NgException('Meshing failed!')"
},
{
"i": 15,
"spec": {
"family": "frustum",
"params": {
"r_bot": 23.1783,
"r_top": 20.5811
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6901,
"angle_deg": 175.9555,
"post_r": 3.7289,
"post_len": 32.2998
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5416,
"angle_deg": 343.8062,
"post_r": 3.5436,
"post_len": 40.4586
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.3176,
"angle_deg": 82.6778,
"post_r": 3.9872,
"post_len": 53.4724
}
]
},
"ok": true,
"dof": 20.8,
"n_resolvable": 15,
"reason": null
},
{
"i": 16,
"spec": {
"family": "frustum",
"params": {
"r_bot": 24.8524,
"r_top": 18.5949
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3501,
"angle_deg": 48.1743,
"post_r": 5.3774,
"post_len": 21.7352
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.2454,
"angle_deg": 233.1747,
"post_r": 3.7731,
"post_len": 44.5041
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.2256,
"angle_deg": 16.5403,
"post_r": 5.9709,
"post_len": 46.2274
}
]
},
"ok": true,
"dof": 26.93,
"n_resolvable": 16,
"reason": null
},
{
"i": 17,
"spec": {
"family": "frustum",
"params": {
"r_bot": 24.96,
"r_top": 26.1223
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6453,
"angle_deg": 92.3872,
"post_r": 3.67,
"post_len": 40.5472
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.7249,
"angle_deg": 281.5898,
"post_r": 3.441,
"post_len": 26.7017
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.0183,
"angle_deg": 117.7766,
"post_r": 4.041,
"post_len": 47.9577
}
]
},
"ok": true,
"dof": 25.25,
"n_resolvable": 15,
"reason": null
},
{
"i": 18,
"spec": {
"family": "frustum",
"params": {
"r_bot": 23.476,
"r_top": 24.2415
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3807,
"angle_deg": 32.8956,
"post_r": 5.5014,
"post_len": 22.2322
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5453,
"angle_deg": 211.2537,
"post_r": 2.656,
"post_len": 24.0102
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.644,
"angle_deg": 355.0259,
"post_r": 2.0993,
"post_len": 47.3072
}
]
},
"ok": true,
"dof": 26.63,
"n_resolvable": 14,
"reason": null
},
{
"i": 19,
"spec": {
"family": "frustum",
"params": {
"r_bot": 26.923,
"r_top": 23.0917
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.2232,
"angle_deg": 261.3534,
"post_r": 5.9062,
"post_len": 15.0723
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.2835,
"angle_deg": 359.4024,
"post_r": 2.6409,
"post_len": 30.0117
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.3815,
"angle_deg": 54.6097,
"post_r": 4.8553,
"post_len": 34.8689
}
]
},
"ok": true,
"dof": 17.71,
"n_resolvable": 14,
"reason": null
},
{
"i": 20,
"spec": {
"family": "frustum",
"params": {
"r_bot": 23.3514,
"r_top": 22.3216
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8099,
"angle_deg": 75.539,
"post_r": 3.8257,
"post_len": 25.8388
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3183,
"angle_deg": 338.4135,
"post_r": 4.4711,
"post_len": 29.4662
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.4955,
"angle_deg": 59.1602,
"post_r": 4.7253,
"post_len": 47.2612
}
]
},
"ok": true,
"dof": 30.67,
"n_resolvable": 15,
"reason": null
}
]
```

## Best design so far: full tool output (eval_id b075424b58eaa30c)
```json
{
 "spec": {
  "family": "frustum",
  "params": {
   "r_bot": 25.4613,
   "r_top": 24.2663
  },
  "features3d": [
   {
    "type": "offaxis_post",
    "end": "bottom",
    "r_frac": 0.6035,
    "angle_deg": 97.827,
    "post_r": 5.4215,
    "post_len": 25.3919
   },
   {
    "type": "offaxis_post",
    "end": "bottom",
    "r_frac": 0.1645,
    "angle_deg": 322.5097,
    "post_r": 3.2501,
    "post_len": 36.684
   },
   {
    "type": "offaxis_post",
    "end": "top",
    "r_frac": 0.4658,
    "angle_deg": 16.5527,
    "post_r": 5.8211,
    "post_len": 47.363
   }
  ]
 },
 "build": {
  "barrel_len_mm": 64.6884,
  "length_mm": 120.416,
  "max_radius_mm": 25.461,
  "volume_mL": 150.0,
  "posts_metal_mL": 8.1909
 },
 "freq_GHz": [
  2.51239,
  2.58363,
  2.67785,
  3.14913,
  3.34631,
  3.3762,
  3.82594,
  3.85977,
  4.05767,
  4.0871,
  4.25907,
  4.38473,
  4.52478,
  4.54546,
  4.64051,
  4.70479,
  4.83195,
  4.8763,
  5.03405,
  5.19615,
  5.2742,
  5.31072,
  5.40427,
  5.44123,
  5.5199,
  5.60527,
  5.61503,
  5.66159,
  5.85547,
  5.90524,
  5.97696
 ],
 "score": {
  "zones": "axial_rel",
  "sigma_MHz": 0.3,
  "iso_MHz": 15.0,
  "n_modes_in_band": 31,
  "n_windows": 30,
  "n_trackable_windows": 26,
  "n_resolvable": 15,
  "dof": 14.786940793018664,
  "singular_values_MHz": [
   67.3245,
   48.8916,
   45.6961,
   35.9897,
   22.7334,
   18.2906,
   13.4998,
   12.6656,
   5.4559,
   4.2203,
   3.3404,
   1.8551,
   1.299,
   0.9886,
   0.3092,
   0.1738
  ],
  "n_zones": 24,
  "n_observable_windows": 26,
  "blob": {
   "ell_mm": 3.719,
   "blob_mL": 0.2155,
   "n_windows": 26,
   "localizable_3d": 0.361,
   "localizable_axial": 0.4765,
   "precise_3d": 0.6285,
   "precise_axial": 0.7288,
   "ambiguous_3d": 0.5382,
   "ambiguous_axial": 0.4314,
   "median_error_3d_mm": 2.88,
   "median_error_axial_mm": 2.102
  },
  "objective": 36.1
 },
 "diagnostics": {
  "windows": [
   {
    "freq_GHz": [
     2.5124
    ],
    "kind": "m>=1",
    "isolation_MHz": 71.24,
    "trackable": true
   },
   {
    "freq_GHz": [
     2.5836
    ],
    "kind": "m>=1",
    "isolation_MHz": 71.24,
    "trackable": true
   },
   {
    "freq_GHz": [
     2.6778
    ],
    "kind": "m>=1",
    "isolation_MHz": 94.22,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.1491
    ],
    "kind": "m>=1",
    "isolation_MHz": 197.18,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.3463
    ],
    "kind": "m>=1",
    "isolation_MHz": 29.89,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.3762
    ],
    "kind": "m>=1",
    "isolation_MHz": 29.89,
    "trackable": false
   },
   {
    "freq_GHz": [
     3.8259
    ],
    "kind": "m>=1",
    "isolation_MHz": 33.82,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.8598
    ],
    "kind": "m>=1",
    "isolation_MHz": 33.82,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.0577
    ],
    "kind": "m>=1",
    "isolation_MHz": 29.43,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.0871
    ],
    "kind": "m>=1",
    "isolation_MHz": 29.43,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.2591
    ],
    "kind": "m0",
    "isolation_MHz": 125.66,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.3847
    ],
    "kind": "m>=1",
    "isolation_MHz": 125.66,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.5248
    ],
    "kind": "m0",
    "isolation_MHz": 20.68,
    "trackable": false
   },
   {
    "freq_GHz": [
     4.5455
    ],
    "kind": "m0",
    "isolation_MHz": 20.68,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.6405
    ],
    "kind": "m>=1",
    "isolation_MHz": 64.28,
    "trackable": false
   },
   {
    "freq_GHz": [
     4.7048
    ],
    "kind": "m>=1",
    "isolation_MHz": 64.28,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.832
    ],
    "kind": "m>=1",
    "isolation_MHz": 44.35,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.8763
    ],
    "kind": "m>=1",
    "isolation_MHz": 44.35,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.034
    ],
    "kind": "m0",
    "isolation_MHz": 157.75,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.1961
    ],
    "kind": "m>=1",
    "isolation_MHz": 78.05,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.2742
    ],
    "kind": "m0",
    "isolation_MHz": 36.52,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.3107
    ],
    "kind": "m0",
    "isolation_MHz": 36.52,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.4043
    ],
    "kind": "m0",
    "isolation_MHz": 36.97,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.4412
    ],
    "kind": "m>=1",
    "isolation_MHz": 36.97,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.5199
    ],
    "kind": "m0",
    "isolation_MHz": 78.66,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.6053,
     5.615
    ],
    "kind": "doublet",
    "isolation_MHz": 46.56,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.6616
    ],
    "kind": "m>=1",
    "isolation_MHz": 46.56,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.8555
    ],
    "kind": "m0",
    "isolation_MHz": 49.78,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.9052
    ],
    "kind": "m0",
    "isolation_MHz": 49.78,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.977
    ],
    "kind": "m>=1",
    "isolation_MHz": 71.72,
    "trackable": true
   }
  ],
  "n_m0": 10,
  "n_doublet_windows": 1,
  "untrackable_reason": "windows closer than 15 MHz to a neighbour are dropped; they carry no measurable information",
  "top_bottom_asymmetry_per_window": [
   0.032,
   0.246,
   0.12,
   0.232,
   0.05,
   0.331,
   0.155,
   0.504,
   0.125,
   0.043,
   0.174,
   0.039,
   0.231,
   0.377,
   0.034,
   0.019,
   0.148,
   0.079,
   0.114,
   0.298,
   0.036,
   0.227,
   0.071,
   0.016,
   0.014,
   0.161
  ],
  "n_windows_with_top_bottom_asymmetry_gt_0p05": 17,
  "max_first_azimuthal_harmonic": 0.5461,
  "axial_zone_sensitivity_MHz": {
   "0.00-0.04": 0.003,
   "0.04-0.08": 0.262,
   "0.08-0.12": 5.819,
   "0.12-0.17": 12.79,
   "0.17-0.21": 28.656,
   "0.21-0.25": 20.001,
   "0.25-0.29": 22.684,
   "0.29-0.33": 31.035,
   "0.33-0.38": 19.232,
   "0.38-0.42": 37.194,
   "0.42-0.46": 29.725,
   "0.46-0.50": 29.203,
   "0.50-0.54": 32.085,
   "0.54-0.58": 17.22,
   "0.58-0.62": 26.785,
   "0.62-0.67": 22.147,
   "0.67-0.71": 32.738,
   "0.71-0.75": 19.609,
   "0.75-0.79": 18.63,
   "0.79-0.83": 26.348,
   "0.83-0.88": 11.133,
   "0.88-0.92": 4.872,
   "0.92-0.96": 0.229,
   "0.96-1.00": 0.002
  },
  "axial_zones_below_3sigma": [
   "0.00-0.04",
   "0.04-0.08",
   "0.92-0.96",
   "0.96-1.00"
  ],
  "blob": {
   "localizable_3d_by_height_fifth": [
    0.17,
    0.324,
    0.457,
    0.399,
    0.099
   ],
   "localizable_3d_by_60deg_sector": [
    0.435,
    0.458,
    0.364,
    0.28,
    0.275,
    0.387
   ],
   "twin_share_by_symmetry": {
    "mirror_top_bottom": 0.013,
    "same_height_ring": 0.121,
    "mirror_left_right": 0.012,
    "other": 0.393
   },
   "imprecise_share_3d": 0.372,
   "imprecise_share_axial": 0.271
  },
  "probes": {
   "pair": [
    {
     "kind": "wall",
     "height_frac": 0.583,
     "angle_deg": 0
    },
    {
     "kind": "wall",
     "height_frac": 0.694,
     "angle_deg": 0
    }
   ],
   "depth_mm": 3.0,
   "track_model": "linewidth",
   "rule": "visible: peak S21 >= -20 dB with beta = 0.05 x 1e6 x (E.n)^2; tracked: visible and >= 2 linewidths (Q0 600 / (1 + beta_a + beta_b)) from every other visible window",
   "n_windows": 30,
   "n_tracked": 26,
   "n_dark": 1,
   "n_crowded": 3,
   "n_windows_dark_to_every_pair": 0,
   "windows": [
    {
     "f_GHz": 2.5124,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 1.732,
     "beta_b": 0.879,
     "s21_peak_dB": -3.3,
     "linewidth_MHz": 15.1,
     "isolation_linewidths": 4.71,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 2.5836,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.589,
     "beta_b": 0.401,
     "s21_peak_dB": -6.2,
     "linewidth_MHz": 8.6,
     "isolation_linewidths": 8.31,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 2.6778,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.552,
     "beta_b": 1.918,
     "s21_peak_dB": -4.5,
     "linewidth_MHz": 15.5,
     "isolation_linewidths": 6.08,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.1491,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.361,
     "beta_b": 2.173,
     "s21_peak_dB": -6.0,
     "linewidth_MHz": 18.6,
     "isolation_linewidths": 10.63,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.3463,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.119,
     "beta_b": 0.334,
     "s21_peak_dB": -11.2,
     "linewidth_MHz": 8.1,
     "isolation_linewidths": 3.69,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.3762,
     "kind": "m>=1",
     "status": "crowded",
     "beta_a": 1.282,
     "beta_b": 2.359,
     "s21_peak_dB": -2.5,
     "linewidth_MHz": 26.1,
     "isolation_linewidths": 1.14,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.8259,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.159,
     "beta_b": 0.171,
     "s21_peak_dB": -12.1,
     "linewidth_MHz": 8.5,
     "isolation_linewidths": 3.99,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.8598,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.368,
     "beta_b": 0.015,
     "s21_peak_dB": -19.5,
     "linewidth_MHz": 8.9,
     "isolation_linewidths": 3.8,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.0577,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.35,
     "beta_b": 0.132,
     "s21_peak_dB": -10.7,
     "linewidth_MHz": 10.0,
     "isolation_linewidths": 2.94,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.0871,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.665,
     "beta_b": 0.413,
     "s21_peak_dB": -5.9,
     "linewidth_MHz": 14.2,
     "isolation_linewidths": 2.08,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.2591,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.016,
     "beta_b": 0.989,
     "s21_peak_dB": -18.1,
     "linewidth_MHz": 14.2,
     "isolation_linewidths": 8.83,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.3847,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.054,
     "beta_b": 0.49,
     "s21_peak_dB": -13.5,
     "linewidth_MHz": 11.3,
     "isolation_linewidths": 11.14,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.5248,
     "kind": "m0",
     "status": "crowded",
     "beta_a": 2.048,
     "beta_b": 1.189,
     "s21_peak_dB": -2.7,
     "linewidth_MHz": 32.0,
     "isolation_linewidths": 0.65,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.5455,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.085,
     "beta_b": 0.256,
     "s21_peak_dB": -13.1,
     "linewidth_MHz": 10.2,
     "isolation_linewidths": 2.03,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.6405,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.01,
     "beta_b": 0.258,
     "s21_peak_dB": -22.0,
     "linewidth_MHz": 9.8,
     "isolation_linewidths": 6.56,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.7048,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.752,
     "beta_b": 2.935,
     "s21_peak_dB": -4.0,
     "linewidth_MHz": 36.8,
     "isolation_linewidths": 3.46,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.832,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.119,
     "beta_b": 0.059,
     "s21_peak_dB": -17.0,
     "linewidth_MHz": 9.5,
     "isolation_linewidths": 4.68,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.8763,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.294,
     "beta_b": 0.123,
     "s21_peak_dB": -11.4,
     "linewidth_MHz": 11.5,
     "isolation_linewidths": 3.85,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.034,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.106,
     "beta_b": 0.231,
     "s21_peak_dB": -12.6,
     "linewidth_MHz": 11.2,
     "isolation_linewidths": 14.06,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.1961,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 1.883,
     "beta_b": 0.067,
     "s21_peak_dB": -12.4,
     "linewidth_MHz": 25.5,
     "isolation_linewidths": 3.06,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.2742,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.092,
     "beta_b": 0.054,
     "s21_peak_dB": -18.2,
     "linewidth_MHz": 10.1,
     "isolation_linewidths": 3.63,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.3107,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.011,
     "beta_b": 1.01,
     "s21_peak_dB": -19.8,
     "linewidth_MHz": 17.9,
     "isolation_linewidths": 2.04,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.4043,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.35,
     "beta_b": 0.412,
     "s21_peak_dB": -7.3,
     "linewidth_MHz": 15.9,
     "isolation_linewidths": 2.33,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.4412,
     "kind": "m>=1",
     "status": "crowded",
     "beta_a": 1.608,
     "beta_b": 0.346,
     "s21_peak_dB": -5.9,
     "linewidth_MHz": 26.8,
     "isolation_linewidths": 1.38,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.5199,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.051,
     "beta_b": 0.661,
     "s21_peak_dB": -13.4,
     "linewidth_MHz": 15.7,
     "isolation_linewidths": 5.0,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.6101,
     "kind": "doublet",
     "status": "tracked",
     "beta_a": 0.268,
     "beta_b": 0.321,
     "s21_peak_dB": -8.7,
     "linewidth_MHz": 14.8,
     "isolation_linewidths": 3.14,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.6616,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.048,
     "beta_b": 0.466,
     "s21_peak_dB": -14.1,
     "linewidth_MHz": 14.3,
     "isolation_linewidths": 3.26,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.8555,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.12,
     "beta_b": 1.014,
     "s21_peak_dB": -9.7,
     "linewidth_MHz": 20.8,
     "isolation_linewidths": 2.39,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.9052,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.285,
     "beta_b": 0.068,
     "s21_peak_dB": -13.8,
     "linewidth_MHz": 13.3,
     "isolation_linewidths": 3.74,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.977,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.673,
     "beta_b": 0.118,
     "s21_peak_dB": -10.0,
     "linewidth_MHz": 17.8,
     "isolation_linewidths": 4.02,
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