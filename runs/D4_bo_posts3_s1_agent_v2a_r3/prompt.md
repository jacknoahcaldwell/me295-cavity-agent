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
"r_bot": 21.3115,
"r_top": 28.6087
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8947,
"angle_deg": 152.1781,
"post_r": 4.1528,
"post_len": 6.347
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6735,
"angle_deg": 330.8719,
"post_r": 5.2207,
"post_len": 53.7036
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.6604,
"angle_deg": 88.3988,
"post_r": 4.9583,
"post_len": 16.6421
}
]
},
"ok": true,
"dof": 30.16,
"n_resolvable": 15,
"reason": null
},
{
"i": 2,
"spec": {
"family": "frustum",
"params": {
"r_bot": 20.6172,
"r_top": 22.7516
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3872,
"angle_deg": 317.1443,
"post_r": 3.0029,
"post_len": 30.4695
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.4808,
"angle_deg": 116.9119,
"post_r": 5.0392,
"post_len": 8.0155
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.2259,
"angle_deg": 297.0307,
"post_r": 4.2735,
"post_len": 33.1504
}
]
},
"ok": true,
"dof": 11.08,
"n_resolvable": 15,
"reason": null
},
{
"i": 3,
"spec": {
"family": "frustum",
"params": {
"r_bot": 21.7175,
"r_top": 27.775
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9555,
"angle_deg": 228.4844,
"post_r": 3.7821,
"post_len": 30.8653
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9151,
"angle_deg": 2.7802,
"post_r": 5.9574,
"post_len": 30.8981
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.8218,
"angle_deg": 174.0049,
"post_r": 5.2212,
"post_len": 10.4141
}
]
},
"ok": true,
"dof": 12.9,
"n_resolvable": 15,
"reason": null
},
{
"i": 4,
"spec": {
"family": "frustum",
"params": {
"r_bot": 27.332,
"r_top": 29.324
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.4009,
"angle_deg": 292.5917,
"post_r": 5.1457,
"post_len": 13.3083
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6238,
"angle_deg": 188.3638,
"post_r": 1.7521,
"post_len": 9.8441
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.8141,
"angle_deg": 257.7303,
"post_r": 2.2102,
"post_len": 37.2741
}
]
},
"ok": true,
"dof": 4.17,
"n_resolvable": 13,
"reason": null
},
{
"i": 5,
"spec": {
"family": "frustum",
"params": {
"r_bot": 26.2716,
"r_top": 22.3599
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9842,
"angle_deg": 161.0035,
"post_r": 2.7207,
"post_len": 40.7979
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.675,
"angle_deg": 214.1072,
"post_r": 5.4499,
"post_len": 38.396
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.3819,
"angle_deg": 33.5201,
"post_r": 2.0431,
"post_len": 32.1582
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: NgException('Meshing failed!')"
},
{
"i": 6,
"spec": {
"family": "frustum",
"params": {
"r_bot": 24.7624,
"r_top": 27.1019
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.957,
"angle_deg": 128.065,
"post_r": 2.3863,
"post_len": 50.7168
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.2178,
"angle_deg": 224.4395,
"post_r": 4.2243,
"post_len": 13.8086
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.7927,
"angle_deg": 231.3584,
"post_r": 1.9278,
"post_len": 45.6836
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: ValueError('mesh too large for this machine: 302283 unknowns > 260000 (thin or long pins and large volumes refine the mesh; use a thicker/shorter pin or less volume)')"
},
{
"i": 7,
"spec": {
"family": "frustum",
"params": {
"r_bot": 18.9047,
"r_top": 19.3842
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8932,
"angle_deg": 248.4442,
"post_r": 2.7766,
"post_len": 5.3668
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5953,
"angle_deg": 325.4795,
"post_r": 4.856,
"post_len": 57.9867
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.9079,
"angle_deg": 72.6503,
"post_r": 4.002,
"post_len": 18.2772
}
]
},
"ok": true,
"dof": 14.95,
"n_resolvable": 18,
"reason": null
},
{
"i": 8,
"spec": {
"family": "frustum",
"params": {
"r_bot": 21.5834,
"r_top": 29.4127
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8034,
"angle_deg": 168.6999,
"post_r": 4.0108,
"post_len": 7.238
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6765,
"angle_deg": 332.5266,
"post_r": 5.3843,
"post_len": 46.0298
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.7025,
"angle_deg": 75.1609,
"post_r": 2.417,
"post_len": 31.3567
}
]
},
"ok": true,
"dof": 17.61,
"n_resolvable": 14,
"reason": null
},
{
"i": 9,
"spec": {
"family": "frustum",
"params": {
"r_bot": 21.1147,
"r_top": 28.2987
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6025,
"angle_deg": 121.2944,
"post_r": 4.9667,
"post_len": 19.9191
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.2546,
"angle_deg": 287.4981,
"post_r": 4.8918,
"post_len": 56.3011
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.6588,
"angle_deg": 52.4903,
"post_r": 4.0534,
"post_len": 23.7031
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: NgException('Meshing failed!')"
},
{
"i": 10,
"spec": {
"family": "frustum",
"params": {
"r_bot": 20.7404,
"r_top": 30.192
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8692,
"angle_deg": 190.3216,
"post_r": 3.0447,
"post_len": 7.8054
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9696,
"angle_deg": 332.1303,
"post_r": 4.703,
"post_len": 46.7689
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.3635,
"angle_deg": 62.1981,
"post_r": 2.747,
"post_len": 21.4675
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: NgException('Meshing failed!')"
},
{
"i": 11,
"spec": {
"family": "frustum",
"params": {
"r_bot": 22.04,
"r_top": 22.5556
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5764,
"angle_deg": 145.5532,
"post_r": 3.29,
"post_len": 12.3476
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8414,
"angle_deg": 309.3975,
"post_r": 5.8319,
"post_len": 41.646
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.6061,
"angle_deg": 1.3263,
"post_r": 4.1555,
"post_len": 30.3685
}
]
},
"ok": true,
"dof": 26.45,
"n_resolvable": 16,
"reason": null
},
{
"i": 12,
"spec": {
"family": "frustum",
"params": {
"r_bot": 28.6258,
"r_top": 20.1846
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5932,
"angle_deg": 194.0092,
"post_r": 4.0954,
"post_len": 23.8969
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.908,
"angle_deg": 330.1783,
"post_r": 5.3109,
"post_len": 38.5529
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.5011,
"angle_deg": 57.4004,
"post_r": 2.8892,
"post_len": 10.8585
}
]
},
"ok": true,
"dof": 39.42,
"n_resolvable": 15,
"reason": null
},
{
"i": 13,
"spec": {
"family": "frustum",
"params": {
"r_bot": 29.967,
"r_top": 26.4447
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.1592,
"angle_deg": 182.6328,
"post_r": 2.9214,
"post_len": 13.9901
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6164,
"angle_deg": 294.8156,
"post_r": 4.9824,
"post_len": 31.0373
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.4736,
"angle_deg": 96.4162,
"post_r": 1.7559,
"post_len": 14.85
}
]
},
"ok": true,
"dof": 10.08,
"n_resolvable": 14,
"reason": null
},
{
"i": 14,
"spec": {
"family": "frustum",
"params": {
"r_bot": 22.4337,
"r_top": 20.5198
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6729,
"angle_deg": 89.9219,
"post_r": 1.881,
"post_len": 12.5292
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9696,
"angle_deg": 262.9479,
"post_r": 4.9436,
"post_len": 44.6859
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.5384,
"angle_deg": 51.1962,
"post_r": 3.4112,
"post_len": 18.085
}
]
},
"ok": true,
"dof": 19.71,
"n_resolvable": 16,
"reason": null
},
{
"i": 15,
"spec": {
"family": "frustum",
"params": {
"r_bot": 25.2645,
"r_top": 25.0348
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6021,
"angle_deg": 207.0366,
"post_r": 4.1174,
"post_len": 21.0131
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.4667,
"angle_deg": 318.1653,
"post_r": 5.4191,
"post_len": 39.214
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.3509,
"angle_deg": 71.4182,
"post_r": 2.2989,
"post_len": 8.7865
}
]
},
"ok": true,
"dof": 25.43,
"n_resolvable": 15,
"reason": null
},
{
"i": 16,
"spec": {
"family": "frustum",
"params": {
"r_bot": 31.0619,
"r_top": 20.2284
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.2015,
"angle_deg": 215.1731,
"post_r": 3.1145,
"post_len": 23.0136
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.7001,
"angle_deg": 351.7328,
"post_r": 5.231,
"post_len": 39.3016
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.4455,
"angle_deg": 32.6626,
"post_r": 1.8709,
"post_len": 19.7136
}
]
},
"ok": true,
"dof": 23.33,
"n_resolvable": 13,
"reason": null
},
{
"i": 17,
"spec": {
"family": "frustum",
"params": {
"r_bot": 22.3568,
"r_top": 21.5278
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6882,
"angle_deg": 70.1699,
"post_r": 2.42,
"post_len": 16.4081
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6682,
"angle_deg": 264.3807,
"post_r": 5.4714,
"post_len": 57.4907
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.6545,
"angle_deg": 52.8091,
"post_r": 4.6305,
"post_len": 33.1146
}
]
},
"ok": true,
"dof": 18.46,
"n_resolvable": 17,
"reason": null
},
{
"i": 18,
"spec": {
"family": "frustum",
"params": {
"r_bot": 24.7065,
"r_top": 23.2004
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8555,
"angle_deg": 261.2073,
"post_r": 4.1382,
"post_len": 25.4695
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8786,
"angle_deg": 340.9244,
"post_r": 5.2265,
"post_len": 35.2339
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.1117,
"angle_deg": 35.807,
"post_r": 2.668,
"post_len": 7.3611
}
]
},
"ok": true,
"dof": 20.87,
"n_resolvable": 15,
"reason": null
},
{
"i": 19,
"spec": {
"family": "frustum",
"params": {
"r_bot": 24.5551,
"r_top": 21.7845
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.653,
"angle_deg": 255.4459,
"post_r": 3.0584,
"post_len": 20.7707
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8328,
"angle_deg": 356.4355,
"post_r": 4.5694,
"post_len": 46.6425
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.2854,
"angle_deg": 24.2669,
"post_r": 5.4978,
"post_len": 6.6718
}
]
},
"ok": true,
"dof": 22.36,
"n_resolvable": 15,
"reason": null
},
{
"i": 20,
"spec": {
"family": "frustum",
"params": {
"r_bot": 28.3627,
"r_top": 23.7345
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.4982,
"angle_deg": 214.4368,
"post_r": 3.0861,
"post_len": 16.0011
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5101,
"angle_deg": 267.7719,
"post_r": 3.6566,
"post_len": 30.8107
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.4506,
"angle_deg": 0.3593,
"post_r": 5.0128,
"post_len": 7.4745
}
]
},
"ok": true,
"dof": 23.49,
"n_resolvable": 14,
"reason": null
}
]
```

## Best design so far: full tool output (eval_id 5a09fa3ace221653)
```json
{
 "spec": {
  "family": "frustum",
  "params": {
   "r_bot": 28.6258,
   "r_top": 20.1846
  },
  "features3d": [
   {
    "type": "offaxis_post",
    "end": "bottom",
    "r_frac": 0.5932,
    "angle_deg": 194.0092,
    "post_r": 4.0954,
    "post_len": 23.8969
   },
   {
    "type": "offaxis_post",
    "end": "bottom",
    "r_frac": 0.908,
    "angle_deg": 330.1783,
    "post_r": 5.3109,
    "post_len": 38.5529
   },
   {
    "type": "offaxis_post",
    "end": "top",
    "r_frac": 0.5011,
    "angle_deg": 57.4004,
    "post_r": 2.8892,
    "post_len": 10.8585
   }
  ]
 },
 "build": {
  "barrel_len_mm": 64.2656,
  "length_mm": 119.076,
  "max_radius_mm": 28.626,
  "volume_mL": 150.0,
  "posts_metal_mL": 4.9096
 },
 "freq_GHz": [
  2.50734,
  2.65337,
  2.72956,
  2.87798,
  3.38581,
  3.49366,
  3.58187,
  3.93992,
  3.9985,
  4.16486,
  4.21282,
  4.34249,
  4.55229,
  4.70389,
  4.77254,
  4.8051,
  4.83619,
  5.03116,
  5.18624,
  5.2313,
  5.37545,
  5.4637,
  5.50613,
  5.52854,
  5.61058,
  5.66236,
  5.78184,
  5.87385,
  5.93067
 ],
 "score": {
  "zones": "axial_rel",
  "sigma_MHz": 0.3,
  "iso_MHz": 15.0,
  "n_modes_in_band": 29,
  "n_windows": 29,
  "n_trackable_windows": 25,
  "n_resolvable": 15,
  "dof": 15.283604676749073,
  "singular_values_MHz": [
   84.446,
   48.2992,
   44.2554,
   33.4216,
   29.7565,
   16.7273,
   16.2301,
   11.8885,
   7.4132,
   3.4939,
   2.3593,
   1.3702,
   1.1111,
   0.6978,
   0.4629,
   0.2478
  ],
  "n_zones": 24,
  "n_observable_windows": 25,
  "blob": {
   "ell_mm": 3.719,
   "blob_mL": 0.2155,
   "n_windows": 25,
   "localizable_3d": 0.3942,
   "localizable_axial": 0.4868,
   "precise_3d": 0.6693,
   "precise_axial": 0.7568,
   "ambiguous_3d": 0.54,
   "ambiguous_axial": 0.4473,
   "median_error_3d_mm": 2.746,
   "median_error_axial_mm": 2.067
  },
  "objective": 39.42
 },
 "diagnostics": {
  "windows": [
   {
    "freq_GHz": [
     2.5073
    ],
    "kind": "m>=1",
    "isolation_MHz": 146.02,
    "trackable": false
   },
   {
    "freq_GHz": [
     2.6534
    ],
    "kind": "m>=1",
    "isolation_MHz": 76.19,
    "trackable": true
   },
   {
    "freq_GHz": [
     2.7296
    ],
    "kind": "m>=1",
    "isolation_MHz": 76.19,
    "trackable": true
   },
   {
    "freq_GHz": [
     2.878
    ],
    "kind": "m>=1",
    "isolation_MHz": 148.42,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.3858
    ],
    "kind": "m0",
    "isolation_MHz": 107.85,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.4937
    ],
    "kind": "m>=1",
    "isolation_MHz": 88.21,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.5819
    ],
    "kind": "m>=1",
    "isolation_MHz": 88.21,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.9399
    ],
    "kind": "m>=1",
    "isolation_MHz": 58.58,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.9985
    ],
    "kind": "m>=1",
    "isolation_MHz": 58.58,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.1649
    ],
    "kind": "m>=1",
    "isolation_MHz": 47.96,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.2128
    ],
    "kind": "m0",
    "isolation_MHz": 47.96,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.3425
    ],
    "kind": "m>=1",
    "isolation_MHz": 129.67,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.5523
    ],
    "kind": "m>=1",
    "isolation_MHz": 151.6,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.7039
    ],
    "kind": "m0",
    "isolation_MHz": 68.65,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.7725
    ],
    "kind": "m0",
    "isolation_MHz": 32.56,
    "trackable": false
   },
   {
    "freq_GHz": [
     4.8051
    ],
    "kind": "m>=1",
    "isolation_MHz": 31.09,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.8362
    ],
    "kind": "m0",
    "isolation_MHz": 31.09,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.0312
    ],
    "kind": "m>=1",
    "isolation_MHz": 155.08,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.1862
    ],
    "kind": "m0",
    "isolation_MHz": 45.06,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.2313
    ],
    "kind": "m>=1",
    "isolation_MHz": 45.06,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.3755
    ],
    "kind": "m>=1",
    "isolation_MHz": 88.25,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.4637
    ],
    "kind": "m0",
    "isolation_MHz": 42.42,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.5061
    ],
    "kind": "m>=1",
    "isolation_MHz": 22.41,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.5285
    ],
    "kind": "m0",
    "isolation_MHz": 22.41,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.6106
    ],
    "kind": "m>=1",
    "isolation_MHz": 51.78,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.6624
    ],
    "kind": "m>=1",
    "isolation_MHz": 51.78,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.7818
    ],
    "kind": "m>=1",
    "isolation_MHz": 92.01,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.8738
    ],
    "kind": "m>=1",
    "isolation_MHz": 56.83,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.9307
    ],
    "kind": "m0",
    "isolation_MHz": 56.83,
    "trackable": true
   }
  ],
  "n_m0": 9,
  "n_doublet_windows": 0,
  "untrackable_reason": "windows closer than 15 MHz to a neighbour are dropped; they carry no measurable information",
  "top_bottom_asymmetry_per_window": [
   0.223,
   0.158,
   0.024,
   0.183,
   0.112,
   0.127,
   0.386,
   0.485,
   0.124,
   0.17,
   0.016,
   0.422,
   0.302,
   0.036,
   0.106,
   0.104,
   0.14,
   0.082,
   0.519,
   0.115,
   0.338,
   0.019,
   0.012,
   0.098,
   0.003
  ],
  "n_windows_with_top_bottom_asymmetry_gt_0p05": 19,
  "max_first_azimuthal_harmonic": 0.468,
  "axial_zone_sensitivity_MHz": {
   "0.00-0.04": 0.001,
   "0.04-0.08": 0.104,
   "0.08-0.12": 3.661,
   "0.12-0.17": 10.012,
   "0.17-0.21": 29.5,
   "0.21-0.25": 22.726,
   "0.25-0.29": 17.712,
   "0.29-0.33": 34.564,
   "0.33-0.38": 30.662,
   "0.38-0.42": 51.281,
   "0.42-0.46": 31.481,
   "0.46-0.50": 26.04,
   "0.50-0.54": 28.105,
   "0.54-0.58": 15.682,
   "0.58-0.62": 36.997,
   "0.62-0.67": 20.643,
   "0.67-0.71": 30.892,
   "0.71-0.75": 23.836,
   "0.75-0.79": 23.909,
   "0.79-0.83": 29.065,
   "0.83-0.88": 11.925,
   "0.88-0.92": 5.147,
   "0.92-0.96": 0.203,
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
    0.232,
    0.461,
    0.459,
    0.426,
    0.175
   ],
   "localizable_3d_by_60deg_sector": [
    0.416,
    0.385,
    0.351,
    0.393,
    0.436,
    0.384
   ],
   "twin_share_by_symmetry": {
    "mirror_top_bottom": 0.009,
    "same_height_ring": 0.157,
    "mirror_left_right": 0.004,
    "other": 0.37
   },
   "imprecise_share_3d": 0.331,
   "imprecise_share_axial": 0.243
  },
  "probes": {
   "pair": [
    {
     "kind": "wall",
     "height_frac": 0.694,
     "angle_deg": 120
    },
    {
     "kind": "wall",
     "height_frac": 0.804,
     "angle_deg": 60
    }
   ],
   "depth_mm": 3.0,
   "track_model": "linewidth",
   "rule": "visible: peak S21 >= -20 dB with beta = 0.05 x 1e6 x (E.n)^2; tracked: visible and >= 2 linewidths (Q0 600 / (1 + beta_a + beta_b)) from every other visible window",
   "n_windows": 29,
   "n_tracked": 25,
   "n_dark": 4,
   "n_crowded": 0,
   "n_windows_dark_to_every_pair": 0,
   "windows": [
    {
     "f_GHz": 2.5073,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.093,
     "beta_b": 0.029,
     "s21_peak_dB": -20.7,
     "linewidth_MHz": 4.7,
     "isolation_linewidths": 31.14,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 2.6534,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.017,
     "beta_b": 2.157,
     "s21_peak_dB": -18.4,
     "linewidth_MHz": 14.0,
     "isolation_linewidths": 5.43,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 2.7296,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.076,
     "beta_b": 4.588,
     "s21_peak_dB": -13.6,
     "linewidth_MHz": 25.8,
     "isolation_linewidths": 2.96,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 2.878,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.264,
     "beta_b": 2.132,
     "s21_peak_dB": -7.1,
     "linewidth_MHz": 16.3,
     "isolation_linewidths": 9.11,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.3858,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.042,
     "beta_b": 0.436,
     "s21_peak_dB": -14.8,
     "linewidth_MHz": 8.3,
     "isolation_linewidths": 12.93,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.4937,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.771,
     "beta_b": 0.949,
     "s21_peak_dB": -4.0,
     "linewidth_MHz": 15.8,
     "isolation_linewidths": 5.57,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.5819,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.041,
     "beta_b": 0.173,
     "s21_peak_dB": -17.1,
     "linewidth_MHz": 7.3,
     "isolation_linewidths": 12.17,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.9399,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.054,
     "beta_b": 0.28,
     "s21_peak_dB": -14.7,
     "linewidth_MHz": 8.8,
     "isolation_linewidths": 6.69,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.9985,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.207,
     "beta_b": 0.189,
     "s21_peak_dB": -11.0,
     "linewidth_MHz": 9.3,
     "isolation_linewidths": 6.3,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.1649,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.249,
     "beta_b": 0.503,
     "s21_peak_dB": -7.9,
     "linewidth_MHz": 12.2,
     "isolation_linewidths": 3.94,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.2128,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.078,
     "beta_b": 0.074,
     "s21_peak_dB": -17.6,
     "linewidth_MHz": 8.1,
     "isolation_linewidths": 5.93,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.3425,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.016,
     "beta_b": 2.15,
     "s21_peak_dB": -18.7,
     "linewidth_MHz": 22.9,
     "isolation_linewidths": 5.66,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.5523,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.127,
     "beta_b": 0.546,
     "s21_peak_dB": -10.0,
     "linewidth_MHz": 12.7,
     "isolation_linewidths": 11.95,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.7039,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.267,
     "beta_b": 0.115,
     "s21_peak_dB": -11.9,
     "linewidth_MHz": 10.8,
     "isolation_linewidths": 9.34,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.7725,
     "kind": "m0",
     "status": "dark",
     "beta_a": 0.045,
     "beta_b": 0.028,
     "s21_peak_dB": -23.6,
     "linewidth_MHz": 8.5,
     "isolation_linewidths": 3.82,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.8051,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.112,
     "beta_b": 0.39,
     "s21_peak_dB": -11.1,
     "linewidth_MHz": 12.0,
     "isolation_linewidths": 2.58,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.8362,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.431,
     "beta_b": 0.086,
     "s21_peak_dB": -11.9,
     "linewidth_MHz": 12.2,
     "isolation_linewidths": 2.54,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.0312,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.469,
     "beta_b": 0.443,
     "s21_peak_dB": -6.4,
     "linewidth_MHz": 16.0,
     "isolation_linewidths": 9.67,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.1862,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.08,
     "beta_b": 0.875,
     "s21_peak_dB": -11.4,
     "linewidth_MHz": 16.9,
     "isolation_linewidths": 2.67,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.2313,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.029,
     "beta_b": 0.353,
     "s21_peak_dB": -16.7,
     "linewidth_MHz": 12.1,
     "isolation_linewidths": 3.74,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.3755,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.159,
     "beta_b": 0.234,
     "s21_peak_dB": -11.1,
     "linewidth_MHz": 12.5,
     "isolation_linewidths": 7.07,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.4637,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.9,
     "beta_b": 0.037,
     "s21_peak_dB": -14.5,
     "linewidth_MHz": 17.6,
     "isolation_linewidths": 2.4,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.5061,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.025,
     "beta_b": 0.465,
     "s21_peak_dB": -16.8,
     "linewidth_MHz": 13.7,
     "isolation_linewidths": 3.1,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.5285,
     "kind": "m0",
     "status": "dark",
     "beta_a": 0.003,
     "beta_b": 1.139,
     "s21_peak_dB": -24.6,
     "linewidth_MHz": 19.7,
     "isolation_linewidths": 1.14,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.6106,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.025,
     "beta_b": 0.387,
     "s21_peak_dB": -17.2,
     "linewidth_MHz": 13.2,
     "isolation_linewidths": 3.92,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.6624,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.149,
     "beta_b": 0.242,
     "s21_peak_dB": -11.3,
     "linewidth_MHz": 13.1,
     "isolation_linewidths": 3.94,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.7818,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.521,
     "beta_b": 0.657,
     "s21_peak_dB": -5.4,
     "linewidth_MHz": 21.0,
     "isolation_linewidths": 5.69,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.8738,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.126,
     "beta_b": 0.003,
     "s21_peak_dB": -30.0,
     "linewidth_MHz": 11.0,
     "isolation_linewidths": 5.15,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.9307,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.142,
     "beta_b": 0.817,
     "s21_peak_dB": -9.2,
     "linewidth_MHz": 19.4,
     "isolation_linewidths": 7.69,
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