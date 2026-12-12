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
"r_bot": 19.8843,
"r_top": 23.2098
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8013,
"angle_deg": 209.5783,
"post_r": 1.9236,
"post_len": 28.822
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.4791,
"angle_deg": 57.506,
"post_r": 4.8056,
"post_len": 11.252
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.3912,
"angle_deg": 186.0265,
"post_r": 3.4378,
"post_len": 37.2739
}
]
},
"ok": true,
"dof": 7.79,
"n_resolvable": 14,
"reason": null
},
{
"i": 2,
"spec": {
"family": "frustum",
"params": {
"r_bot": 22.9064,
"r_top": 20.3031
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.4847,
"angle_deg": 265.4495,
"post_r": 4.0924,
"post_len": 54.8259
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.4904,
"angle_deg": 161.7361,
"post_r": 2.0733,
"post_len": 57.4507
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.6725,
"angle_deg": 352.9375,
"post_r": 5.7062,
"post_len": 9.684
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: ValueError('mesh too large for this machine: 278457 unknowns > 260000 (thin or long pins and large volumes refine the mesh; use a thicker/shorter pin or less volume)')"
},
{
"i": 3,
"spec": {
"family": "frustum",
"params": {
"r_bot": 25.713,
"r_top": 19.3944
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3183,
"angle_deg": 135.1787,
"post_r": 1.566,
"post_len": 22.488
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6744,
"angle_deg": 166.9913,
"post_r": 2.0512,
"post_len": 27.3588
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.0193,
"angle_deg": 51.9485,
"post_r": 3.4285,
"post_len": 13.766
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: ValueError('mesh too large for this machine: 314868 unknowns > 260000 (thin or long pins and large volumes refine the mesh; use a thicker/shorter pin or less volume)')"
},
{
"i": 4,
"spec": {
"family": "frustum",
"params": {
"r_bot": 22.8359,
"r_top": 27.0977
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.1138,
"angle_deg": 286.4444,
"post_r": 3.0284,
"post_len": 14.1256
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.2981,
"angle_deg": 210.3285,
"post_r": 3.473,
"post_len": 21.4274
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.2926,
"angle_deg": 124.8219,
"post_r": 3.6109,
"post_len": 24.8178
}
]
},
"ok": true,
"dof": 6.76,
"n_resolvable": 14,
"reason": null
},
{
"i": 5,
"spec": {
"family": "frustum",
"params": {
"r_bot": 29.7939,
"r_top": 22.8382
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5919,
"angle_deg": 219.7397,
"post_r": 1.5861,
"post_len": 8.0152
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9863,
"angle_deg": 265.6537,
"post_r": 5.645,
"post_len": 38.8935
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.7946,
"angle_deg": 20.6317,
"post_r": 3.0523,
"post_len": 36.3334
}
]
},
"ok": true,
"dof": 17.34,
"n_resolvable": 15,
"reason": null
},
{
"i": 6,
"spec": {
"family": "frustum",
"params": {
"r_bot": 27.0476,
"r_top": 23.6405
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3752,
"angle_deg": 36.4655,
"post_r": 2.1312,
"post_len": 40.1825
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6129,
"angle_deg": 19.3086,
"post_r": 1.6456,
"post_len": 47.0719
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.4465,
"angle_deg": 139.2505,
"post_r": 1.7627,
"post_len": 50.2339
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: NgException('Meshing failed!')"
},
{
"i": 7,
"spec": {
"family": "frustum",
"params": {
"r_bot": 35.1405,
"r_top": 21.8441
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.2007,
"angle_deg": 112.1293,
"post_r": 2.4277,
"post_len": 10.9252
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8699,
"angle_deg": 306.1601,
"post_r": 5.755,
"post_len": 28.2138
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.9128,
"angle_deg": 39.589,
"post_r": 3.6518,
"post_len": 23.2661
}
]
},
"ok": true,
"dof": 15.38,
"n_resolvable": 14,
"reason": null
},
{
"i": 8,
"spec": {
"family": "frustum",
"params": {
"r_bot": 35.8894,
"r_top": 24.8797
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8089,
"angle_deg": 303.0362,
"post_r": 1.5152,
"post_len": 22.2184
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5939,
"angle_deg": 244.8806,
"post_r": 4.8956,
"post_len": 11.5736
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.9575,
"angle_deg": 32.2156,
"post_r": 1.5407,
"post_len": 25.438
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: ValueError('mesh too large for this machine: 326055 unknowns > 260000 (thin or long pins and large volumes refine the mesh; use a thicker/shorter pin or less volume)')"
},
{
"i": 9,
"spec": {
"family": "frustum",
"params": {
"r_bot": 30.3373,
"r_top": 20.0371
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.1727,
"angle_deg": 153.7423,
"post_r": 1.9366,
"post_len": 5.4217
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5797,
"angle_deg": 336.5988,
"post_r": 4.2674,
"post_len": 24.2168
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.6656,
"angle_deg": 80.8083,
"post_r": 4.6254,
"post_len": 26.4609
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: ValueError('mesh too large for this machine: 284103 unknowns > 260000 (thin or long pins and large volumes refine the mesh; use a thicker/shorter pin or less volume)')"
},
{
"i": 10,
"spec": {
"family": "frustum",
"params": {
"r_bot": 32.7894,
"r_top": 21.1481
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3333,
"angle_deg": 107.3703,
"post_r": 2.1177,
"post_len": 29.3899
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.7719,
"angle_deg": 343.162,
"post_r": 5.2555,
"post_len": 34.515
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.6564,
"angle_deg": 62.8719,
"post_r": 1.7075,
"post_len": 5.8964
}
]
},
"ok": true,
"dof": 18.79,
"n_resolvable": 13,
"reason": null
},
{
"i": 11,
"spec": {
"family": "frustum",
"params": {
"r_bot": 34.7074,
"r_top": 25.0608
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6119,
"angle_deg": 27.8136,
"post_r": 2.8048,
"post_len": 22.7309
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8815,
"angle_deg": 155.6299,
"post_r": 5.1921,
"post_len": 27.6619
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.8957,
"angle_deg": 111.0731,
"post_r": 3.6887,
"post_len": 23.1037
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: NgException('Meshing failed!')"
},
{
"i": 12,
"spec": {
"family": "frustum",
"params": {
"r_bot": 24.441,
"r_top": 19.2734
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9242,
"angle_deg": 196.7188,
"post_r": 3.1365,
"post_len": 28.6989
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.1892,
"angle_deg": 126.391,
"post_r": 4.7078,
"post_len": 20.5792
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.4814,
"angle_deg": 188.5088,
"post_r": 3.1895,
"post_len": 35.1655
}
]
},
"ok": true,
"dof": 14.01,
"n_resolvable": 15,
"reason": null
},
{
"i": 13,
"spec": {
"family": "frustum",
"params": {
"r_bot": 19.46,
"r_top": 21.1484
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5209,
"angle_deg": 181.1543,
"post_r": 2.2772,
"post_len": 29.9339
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.1616,
"angle_deg": 61.8504,
"post_r": 5.3983,
"post_len": 17.1124
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.3389,
"angle_deg": 273.3864,
"post_r": 4.0109,
"post_len": 29.0136
}
]
},
"ok": true,
"dof": 15.55,
"n_resolvable": 17,
"reason": null
},
{
"i": 14,
"spec": {
"family": "frustum",
"params": {
"r_bot": 28.1272,
"r_top": 18.9916
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.813,
"angle_deg": 318.379,
"post_r": 2.6143,
"post_len": 35.6712
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.1161,
"angle_deg": 140.631,
"post_r": 4.7473,
"post_len": 14.26
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.3992,
"angle_deg": 172.851,
"post_r": 4.6908,
"post_len": 32.3361
}
]
},
"ok": true,
"dof": 24.16,
"n_resolvable": 15,
"reason": null
},
{
"i": 15,
"spec": {
"family": "frustum",
"params": {
"r_bot": 31.0292,
"r_top": 21.4369
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6431,
"angle_deg": 316.2326,
"post_r": 1.5217,
"post_len": 30.589
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3127,
"angle_deg": 134.0331,
"post_r": 4.1373,
"post_len": 8.3339
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.6044,
"angle_deg": 75.6305,
"post_r": 5.091,
"post_len": 22.3159
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: ValueError('mesh too large for this machine: 297822 unknowns > 260000 (thin or long pins and large volumes refine the mesh; use a thicker/shorter pin or less volume)')"
},
{
"i": 16,
"spec": {
"family": "frustum",
"params": {
"r_bot": 33.0504,
"r_top": 23.4113
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5519,
"angle_deg": 13.7806,
"post_r": 2.0208,
"post_len": 25.0751
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.7727,
"angle_deg": 314.7105,
"post_r": 4.2173,
"post_len": 27.8573
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.5007,
"angle_deg": 82.3517,
"post_r": 1.79,
"post_len": 9.98
}
]
},
"ok": true,
"dof": 14.71,
"n_resolvable": 13,
"reason": null
},
{
"i": 17,
"spec": {
"family": "frustum",
"params": {
"r_bot": 22.6965,
"r_top": 21.3476
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5798,
"angle_deg": 337.4645,
"post_r": 3.3586,
"post_len": 25.0022
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3293,
"angle_deg": 155.3062,
"post_r": 4.7226,
"post_len": 10.6639
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.247,
"angle_deg": 222.0712,
"post_r": 5.8517,
"post_len": 41.6901
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: NgException('Meshing failed!')"
},
{
"i": 18,
"spec": {
"family": "frustum",
"params": {
"r_bot": 22.086,
"r_top": 25.1685
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3288,
"angle_deg": 273.6567,
"post_r": 2.662,
"post_len": 36.7351
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.2847,
"angle_deg": 146.2805,
"post_r": 5.6177,
"post_len": 7.1388
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.4691,
"angle_deg": 213.6216,
"post_r": 4.243,
"post_len": 33.2706
}
]
},
"ok": true,
"dof": 16.86,
"n_resolvable": 14,
"reason": null
},
{
"i": 19,
"spec": {
"family": "frustum",
"params": {
"r_bot": 21.7336,
"r_top": 25.2356
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8095,
"angle_deg": 322.475,
"post_r": 2.5695,
"post_len": 36.0089
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.1705,
"angle_deg": 205.9489,
"post_r": 5.1003,
"post_len": 13.014
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.3645,
"angle_deg": 167.8299,
"post_r": 5.2393,
"post_len": 18.8878
}
]
},
"ok": true,
"dof": 19.94,
"n_resolvable": 15,
"reason": null
},
{
"i": 20,
"spec": {
"family": "frustum",
"params": {
"r_bot": 19.5148,
"r_top": 22.5602
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.7599,
"angle_deg": 346.6629,
"post_r": 2.5248,
"post_len": 54.7143
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.0857,
"angle_deg": 87.5681,
"post_r": 5.6825,
"post_len": 21.1976
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.5974,
"angle_deg": 163.0594,
"post_r": 5.5405,
"post_len": 33.8077
}
]
},
"ok": true,
"dof": 36.53,
"n_resolvable": 18,
"reason": null
}
]
```

## Best design so far: full tool output (eval_id 4ea6cd179456bd94)
```json
{
 "spec": {
  "family": "frustum",
  "params": {
   "r_bot": 19.5148,
   "r_top": 22.5602
  },
  "features3d": [
   {
    "type": "offaxis_post",
    "end": "bottom",
    "r_frac": 0.7599,
    "angle_deg": 346.6629,
    "post_r": 2.5248,
    "post_len": 54.7143
   },
   {
    "type": "offaxis_post",
    "end": "bottom",
    "r_frac": 0.0857,
    "angle_deg": 87.5681,
    "post_r": 5.6825,
    "post_len": 21.1976
   },
   {
    "type": "offaxis_post",
    "end": "top",
    "r_frac": 0.5974,
    "angle_deg": 163.0594,
    "post_r": 5.5405,
    "post_len": 33.8077
   }
  ]
 },
 "build": {
  "barrel_len_mm": 97.687,
  "length_mm": 145.762,
  "max_radius_mm": 22.56,
  "volume_mL": 150.0,
  "posts_metal_mL": 6.1502
 },
 "freq_GHz": [
  2.47752,
  2.84301,
  2.9683,
  3.21711,
  3.2873,
  3.50816,
  3.78808,
  3.8456,
  4.06514,
  4.2788,
  4.43565,
  4.49219,
  4.5675,
  4.61586,
  4.66312,
  4.77169,
  4.89193,
  5.0153,
  5.07161,
  5.21827,
  5.27509,
  5.37048,
  5.38501,
  5.63246,
  5.68662,
  5.73037,
  5.77076,
  5.82003,
  5.86077,
  5.92035,
  5.97845
 ],
 "score": {
  "zones": "axial_rel",
  "sigma_MHz": 0.3,
  "iso_MHz": 15.0,
  "n_modes_in_band": 31,
  "n_windows": 30,
  "n_trackable_windows": 26,
  "n_resolvable": 18,
  "dof": 17.844458662807252,
  "singular_values_MHz": [
   118.4312,
   57.9415,
   55.0034,
   42.5477,
   37.0771,
   30.9936,
   25.5428,
   20.0961,
   19.0526,
   15.0413,
   10.1885,
   5.5337,
   3.2186,
   2.5688,
   2.2016,
   1.6669
  ],
  "n_zones": 24,
  "n_observable_windows": 26,
  "blob": {
   "ell_mm": 3.719,
   "blob_mL": 0.2155,
   "n_windows": 26,
   "localizable_3d": 0.3653,
   "localizable_axial": 0.5476,
   "precise_3d": 0.661,
   "precise_axial": 0.7472,
   "ambiguous_3d": 0.548,
   "ambiguous_axial": 0.3663,
   "median_error_3d_mm": 2.775,
   "median_error_axial_mm": 1.901
  },
  "objective": 36.53
 },
 "diagnostics": {
  "windows": [
   {
    "freq_GHz": [
     2.4775
    ],
    "kind": "m>=1",
    "isolation_MHz": 365.48,
    "trackable": true
   },
   {
    "freq_GHz": [
     2.843
    ],
    "kind": "m>=1",
    "isolation_MHz": 125.3,
    "trackable": false
   },
   {
    "freq_GHz": [
     2.9683
    ],
    "kind": "m>=1",
    "isolation_MHz": 125.3,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.2171
    ],
    "kind": "m0",
    "isolation_MHz": 70.19,
    "trackable": false
   },
   {
    "freq_GHz": [
     3.2873
    ],
    "kind": "m>=1",
    "isolation_MHz": 70.19,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.5082
    ],
    "kind": "m>=1",
    "isolation_MHz": 220.86,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.7881
    ],
    "kind": "m0",
    "isolation_MHz": 57.51,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.8456
    ],
    "kind": "m0",
    "isolation_MHz": 57.51,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.0651
    ],
    "kind": "m>=1",
    "isolation_MHz": 213.65,
    "trackable": false
   },
   {
    "freq_GHz": [
     4.2788
    ],
    "kind": "m0",
    "isolation_MHz": 156.86,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.4357
    ],
    "kind": "m>=1",
    "isolation_MHz": 56.53,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.4922
    ],
    "kind": "m>=1",
    "isolation_MHz": 56.53,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.5675
    ],
    "kind": "m0",
    "isolation_MHz": 48.36,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.6159
    ],
    "kind": "m>=1",
    "isolation_MHz": 47.26,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.6631
    ],
    "kind": "m>=1",
    "isolation_MHz": 47.26,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.7717
    ],
    "kind": "m0",
    "isolation_MHz": 108.57,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.8919
    ],
    "kind": "m>=1",
    "isolation_MHz": 120.24,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.0153
    ],
    "kind": "m>=1",
    "isolation_MHz": 56.31,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.0716
    ],
    "kind": "m>=1",
    "isolation_MHz": 56.31,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.2183
    ],
    "kind": "m0",
    "isolation_MHz": 56.82,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.2751
    ],
    "kind": "m>=1",
    "isolation_MHz": 56.82,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.3705,
     5.385
    ],
    "kind": "doublet",
    "isolation_MHz": 95.39,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.6325
    ],
    "kind": "m>=1",
    "isolation_MHz": 54.17,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.6866
    ],
    "kind": "m>=1",
    "isolation_MHz": 43.74,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.7304
    ],
    "kind": "m>=1",
    "isolation_MHz": 40.4,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.7708
    ],
    "kind": "m0",
    "isolation_MHz": 40.4,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.82
    ],
    "kind": "m>=1",
    "isolation_MHz": 40.74,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.8608
    ],
    "kind": "m>=1",
    "isolation_MHz": 40.74,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.9204
    ],
    "kind": "m0",
    "isolation_MHz": 58.1,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.9784
    ],
    "kind": "m0",
    "isolation_MHz": 58.1,
    "trackable": true
   }
  ],
  "n_m0": 10,
  "n_doublet_windows": 1,
  "untrackable_reason": "windows closer than 15 MHz to a neighbour are dropped; they carry no measurable information",
  "top_bottom_asymmetry_per_window": [
   0.503,
   0.209,
   0.251,
   0.712,
   0.134,
   0.128,
   0.758,
   0.143,
   0.451,
   0.4,
   0.577,
   0.765,
   0.34,
   0.539,
   0.458,
   0.093,
   0.023,
   0.185,
   0.11,
   0.529,
   0.528,
   0.036,
   0.043,
   0.118,
   0.191,
   0.182
  ],
  "n_windows_with_top_bottom_asymmetry_gt_0p05": 23,
  "max_first_azimuthal_harmonic": 0.8543,
  "axial_zone_sensitivity_MHz": {
   "0.00-0.04": 0.001,
   "0.04-0.08": 0.737,
   "0.08-0.12": 10.551,
   "0.12-0.17": 26.469,
   "0.17-0.21": 36.09,
   "0.21-0.25": 38.013,
   "0.25-0.29": 44.823,
   "0.29-0.33": 44.535,
   "0.33-0.38": 41.221,
   "0.38-0.42": 36.131,
   "0.42-0.46": 28.687,
   "0.46-0.50": 29.352,
   "0.50-0.54": 38.071,
   "0.54-0.58": 24.261,
   "0.58-0.62": 39.479,
   "0.62-0.67": 48.903,
   "0.67-0.71": 47.614,
   "0.71-0.75": 41.59,
   "0.75-0.79": 41.066,
   "0.79-0.83": 36.216,
   "0.83-0.88": 30.384,
   "0.88-0.92": 14.487,
   "0.92-0.96": 1.709,
   "0.96-1.00": 0.011
  },
  "axial_zones_below_3sigma": [
   "0.00-0.04",
   "0.04-0.08",
   "0.96-1.00"
  ],
  "blob": {
   "localizable_3d_by_height_fifth": [
    0.322,
    0.396,
    0.284,
    0.451,
    0.378
   ],
   "localizable_3d_by_60deg_sector": [
    0.45,
    0.29,
    0.341,
    0.384,
    0.293,
    0.412
   ],
   "twin_share_by_symmetry": {
    "mirror_top_bottom": 0.028,
    "same_height_ring": 0.22,
    "mirror_left_right": 0.003,
    "other": 0.297
   },
   "imprecise_share_3d": 0.339,
   "imprecise_share_axial": 0.253
  },
  "probes": {
   "pair": [
    {
     "kind": "wall",
     "height_frac": 0.183,
     "angle_deg": 60
    },
    {
     "kind": "wall",
     "height_frac": 0.529,
     "angle_deg": 0
    }
   ],
   "depth_mm": 3.0,
   "track_model": "linewidth",
   "rule": "visible: peak S21 >= -20 dB with beta = 0.05 x 1e6 x (E.n)^2; tracked: visible and >= 2 linewidths (Q0 600 / (1 + beta_a + beta_b)) from every other visible window",
   "n_windows": 30,
   "n_tracked": 26,
   "n_dark": 4,
   "n_crowded": 0,
   "n_windows_dark_to_every_pair": 0,
   "windows": [
    {
     "f_GHz": 2.4775,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.128,
     "beta_b": 4.786,
     "s21_peak_dB": -11.5,
     "linewidth_MHz": 24.4,
     "isolation_linewidths": 20.09,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 2.843,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.003,
     "beta_b": 0.592,
     "s21_peak_dB": -25.8,
     "linewidth_MHz": 7.6,
     "isolation_linewidths": 16.58,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 2.9683,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.191,
     "beta_b": 0.15,
     "s21_peak_dB": -12.0,
     "linewidth_MHz": 6.6,
     "isolation_linewidths": 48.07,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.2171,
     "kind": "m0",
     "status": "dark",
     "beta_a": 0.001,
     "beta_b": 0.039,
     "s21_peak_dB": -38.1,
     "linewidth_MHz": 5.6,
     "isolation_linewidths": 12.59,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.2873,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.985,
     "beta_b": 0.043,
     "s21_peak_dB": -13.8,
     "linewidth_MHz": 11.1,
     "isolation_linewidths": 19.87,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.5082,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.035,
     "beta_b": 0.155,
     "s21_peak_dB": -18.2,
     "linewidth_MHz": 7.0,
     "isolation_linewidths": 31.76,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.7881,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.034,
     "beta_b": 0.517,
     "s21_peak_dB": -15.4,
     "linewidth_MHz": 9.8,
     "isolation_linewidths": 5.87,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.8456,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 1.023,
     "beta_b": 1.254,
     "s21_peak_dB": -3.2,
     "linewidth_MHz": 21.0,
     "isolation_linewidths": 2.74,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.0651,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.008,
     "beta_b": 0.895,
     "s21_peak_dB": -21.3,
     "linewidth_MHz": 12.9,
     "isolation_linewidths": 16.57,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.2788,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 1.514,
     "beta_b": 0.51,
     "s21_peak_dB": -4.7,
     "linewidth_MHz": 21.6,
     "isolation_linewidths": 7.27,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.4357,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.151,
     "beta_b": 0.086,
     "s21_peak_dB": -14.7,
     "linewidth_MHz": 9.1,
     "isolation_linewidths": 6.18,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.4922,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.377,
     "beta_b": 0.044,
     "s21_peak_dB": -14.9,
     "linewidth_MHz": 10.6,
     "isolation_linewidths": 5.31,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.5675,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 1.29,
     "beta_b": 0.037,
     "s21_peak_dB": -14.6,
     "linewidth_MHz": 17.7,
     "isolation_linewidths": 2.73,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.6159,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.199,
     "beta_b": 1.323,
     "s21_peak_dB": -7.8,
     "linewidth_MHz": 19.4,
     "isolation_linewidths": 2.44,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.6631,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.184,
     "beta_b": 0.243,
     "s21_peak_dB": -10.6,
     "linewidth_MHz": 11.1,
     "isolation_linewidths": 4.26,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.7717,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.286,
     "beta_b": 0.353,
     "s21_peak_dB": -8.2,
     "linewidth_MHz": 13.0,
     "isolation_linewidths": 8.33,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.8919,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.048,
     "beta_b": 0.285,
     "s21_peak_dB": -15.1,
     "linewidth_MHz": 10.9,
     "isolation_linewidths": 11.06,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.0153,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.739,
     "beta_b": 0.319,
     "s21_peak_dB": -6.5,
     "linewidth_MHz": 17.2,
     "isolation_linewidths": 3.27,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.0716,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.158,
     "beta_b": 0.465,
     "s21_peak_dB": -9.5,
     "linewidth_MHz": 13.7,
     "isolation_linewidths": 4.1,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.2183,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 1.05,
     "beta_b": 0.846,
     "s21_peak_dB": -3.7,
     "linewidth_MHz": 25.2,
     "isolation_linewidths": 2.26,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.2751,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.705,
     "beta_b": 0.54,
     "s21_peak_dB": -5.2,
     "linewidth_MHz": 19.7,
     "isolation_linewidths": 2.88,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.3777,
     "kind": "doublet",
     "status": "tracked",
     "beta_a": 3.268,
     "beta_b": 0.739,
     "s21_peak_dB": -4.1,
     "linewidth_MHz": 44.9,
     "isolation_linewidths": 2.13,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.6325,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.471,
     "beta_b": 0.093,
     "s21_peak_dB": -11.4,
     "linewidth_MHz": 14.7,
     "isolation_linewidths": 3.69,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.6866,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.582,
     "beta_b": 0.048,
     "s21_peak_dB": -13.8,
     "linewidth_MHz": 15.4,
     "isolation_linewidths": 2.83,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.7304,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.811,
     "beta_b": 0.298,
     "s21_peak_dB": -6.6,
     "linewidth_MHz": 20.1,
     "isolation_linewidths": 2.01,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.7708,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.146,
     "beta_b": 0.102,
     "s21_peak_dB": -14.2,
     "linewidth_MHz": 12.0,
     "isolation_linewidths": 3.36,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.82,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.508,
     "beta_b": 0.068,
     "s21_peak_dB": -12.6,
     "linewidth_MHz": 15.3,
     "isolation_linewidths": 3.22,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.8608,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.665,
     "beta_b": 0.002,
     "s21_peak_dB": -27.8,
     "linewidth_MHz": 16.3,
     "isolation_linewidths": 2.5,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.9204,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.036,
     "beta_b": 0.361,
     "s21_peak_dB": -15.7,
     "linewidth_MHz": 13.8,
     "isolation_linewidths": 4.21,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.9784,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.892,
     "beta_b": 0.036,
     "s21_peak_dB": -14.6,
     "linewidth_MHz": 19.2,
     "isolation_linewidths": 3.02,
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