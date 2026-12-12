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
"r_bot": 33.8228,
"r_top": 18.3518
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.758,
"angle_deg": 184.5931,
"post_r": 5.681,
"post_len": 8.6345
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8413,
"angle_deg": 24.0084,
"post_r": 3.0494,
"post_len": 28.6664
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.9661,
"angle_deg": 202.4035,
"post_r": 2.6649,
"post_len": 18.2922
}
]
},
"ok": true,
"dof": 21.88,
"n_resolvable": 14,
"reason": null
},
{
"i": 2,
"spec": {
"family": "frustum",
"params": {
"r_bot": 21.948,
"r_top": 28.4549
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5825,
"angle_deg": 277.1353,
"post_r": 5.7344,
"post_len": 35.2834
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9216,
"angle_deg": 121.1612,
"post_r": 4.9394,
"post_len": 47.0049
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.5513,
"angle_deg": 62.5639,
"post_r": 3.2379,
"post_len": 20.9968
}
]
},
"ok": true,
"dof": 30.08,
"n_resolvable": 15,
"reason": null
},
{
"i": 3,
"spec": {
"family": "frustum",
"params": {
"r_bot": 19.8055,
"r_top": 30.915
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.0041,
"angle_deg": 263.4196,
"post_r": 3.1585,
"post_len": 19.4554
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.951,
"angle_deg": 8.0537,
"post_r": 4.3213,
"post_len": 5.9826
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.382,
"angle_deg": 112.5213,
"post_r": 1.8615,
"post_len": 48.0754
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: NgException('Meshing failed!')"
},
{
"i": 4,
"spec": {
"family": "frustum",
"params": {
"r_bot": 28.5056,
"r_top": 25.5588
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.1478,
"angle_deg": 321.4655,
"post_r": 2.6559,
"post_len": 5.0181
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.315,
"angle_deg": 92.7976,
"post_r": 3.2821,
"post_len": 18.0145
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.3381,
"angle_deg": 200.2737,
"post_r": 1.8032,
"post_len": 8.7548
}
]
},
"ok": true,
"dof": 15.31,
"n_resolvable": 14,
"reason": null
},
{
"i": 5,
"spec": {
"family": "frustum",
"params": {
"r_bot": 29.8188,
"r_top": 22.5334
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5254,
"angle_deg": 359.6774,
"post_r": 2.8145,
"post_len": 18.0055
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.7403,
"angle_deg": 320.5847,
"post_r": 2.3789,
"post_len": 44.2058
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.9535,
"angle_deg": 202.8587,
"post_r": 5.4817,
"post_len": 42.6284
}
]
},
"ok": true,
"dof": 21.38,
"n_resolvable": 15,
"reason": null
},
{
"i": 6,
"spec": {
"family": "frustum",
"params": {
"r_bot": 25.3039,
"r_top": 25.5806
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.4719,
"angle_deg": 354.7982,
"post_r": 3.1711,
"post_len": 19.8409
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3919,
"angle_deg": 291.8061,
"post_r": 1.8476,
"post_len": 46.4228
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.896,
"angle_deg": 117.7963,
"post_r": 5.7762,
"post_len": 54.2685
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: ValueError('mesh too large for this machine: 293265 unknowns > 260000 (thin or long pins and large volumes refine the mesh; use a thicker/shorter pin or less volume)')"
},
{
"i": 7,
"spec": {
"family": "frustum",
"params": {
"r_bot": 23.9536,
"r_top": 25.127
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.4558,
"angle_deg": 258.1358,
"post_r": 5.0854,
"post_len": 37.3756
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.681,
"angle_deg": 186.7372,
"post_r": 3.8088,
"post_len": 53.5613
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.6766,
"angle_deg": 6.3977,
"post_r": 3.5752,
"post_len": 10.052
}
]
},
"ok": true,
"dof": 16.0,
"n_resolvable": 15,
"reason": null
},
{
"i": 8,
"spec": {
"family": "frustum",
"params": {
"r_bot": 26.7683,
"r_top": 18.2016
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.7877,
"angle_deg": 245.3005,
"post_r": 1.7649,
"post_len": 21.8328
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6742,
"angle_deg": 323.7983,
"post_r": 2.1529,
"post_len": 46.0396
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.9359,
"angle_deg": 108.4858,
"post_r": 5.8543,
"post_len": 44.5183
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
"r_bot": 22.944,
"r_top": 21.8532
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3533,
"angle_deg": 162.92,
"post_r": 5.6106,
"post_len": 29.1246
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.7346,
"angle_deg": 58.4889,
"post_r": 5.706,
"post_len": 59.5082
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.476,
"angle_deg": 123.3874,
"post_r": 2.6361,
"post_len": 11.4166
}
]
},
"ok": true,
"dof": 44.26,
"n_resolvable": 17,
"reason": null
},
{
"i": 10,
"spec": {
"family": "frustum",
"params": {
"r_bot": 25.8298,
"r_top": 19.611
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3391,
"angle_deg": 159.0079,
"post_r": 4.2716,
"post_len": 33.4059
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.425,
"angle_deg": 83.2207,
"post_r": 5.9565,
"post_len": 53.2817
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.5378,
"angle_deg": 152.3907,
"post_r": 2.5617,
"post_len": 24.883
}
]
},
"ok": true,
"dof": 21.82,
"n_resolvable": 16,
"reason": null
},
{
"i": 11,
"spec": {
"family": "frustum",
"params": {
"r_bot": 24.6884,
"r_top": 22.0954
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.1851,
"angle_deg": 295.9541,
"post_r": 5.2069,
"post_len": 35.5746
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6082,
"angle_deg": 11.5151,
"post_r": 4.7445,
"post_len": 46.1065
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.5811,
"angle_deg": 97.0311,
"post_r": 3.1951,
"post_len": 24.5316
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
"r_bot": 18.8792,
"r_top": 25.9507
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.768,
"angle_deg": 243.2876,
"post_r": 5.8525,
"post_len": 11.5308
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6728,
"angle_deg": 141.4912,
"post_r": 4.4377,
"post_len": 36.2969
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.7801,
"angle_deg": 62.6925,
"post_r": 1.6071,
"post_len": 25.3433
}
]
},
"ok": true,
"dof": 14.24,
"n_resolvable": 17,
"reason": null
},
{
"i": 13,
"spec": {
"family": "frustum",
"params": {
"r_bot": 19.8014,
"r_top": 27.3623
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5386,
"angle_deg": 354.6195,
"post_r": 5.8751,
"post_len": 27.9201
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8685,
"angle_deg": 204.2552,
"post_r": 4.5223,
"post_len": 32.2896
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.6061,
"angle_deg": 48.9822,
"post_r": 3.185,
"post_len": 15.5299
}
]
},
"ok": true,
"dof": 22.08,
"n_resolvable": 14,
"reason": null
},
{
"i": 14,
"spec": {
"family": "frustum",
"params": {
"r_bot": 19.3239,
"r_top": 25.5251
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.7534,
"angle_deg": 286.9237,
"post_r": 3.963,
"post_len": 28.8393
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9854,
"angle_deg": 245.6008,
"post_r": 4.0487,
"post_len": 55.9475
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.6033,
"angle_deg": 84.7393,
"post_r": 4.1507,
"post_len": 26.8606
}
]
},
"ok": true,
"dof": 18.57,
"n_resolvable": 17,
"reason": null
},
{
"i": 15,
"spec": {
"family": "frustum",
"params": {
"r_bot": 25.7713,
"r_top": 20.5493
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.4058,
"angle_deg": 82.2935,
"post_r": 4.4293,
"post_len": 31.8602
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6062,
"angle_deg": 150.3062,
"post_r": 5.9688,
"post_len": 53.7575
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.8705,
"angle_deg": 54.3467,
"post_r": 2.5289,
"post_len": 8.7307
}
]
},
"ok": true,
"dof": 19.61,
"n_resolvable": 16,
"reason": null
},
{
"i": 16,
"spec": {
"family": "frustum",
"params": {
"r_bot": 26.6318,
"r_top": 29.8668
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.415,
"angle_deg": 326.0663,
"post_r": 5.3513,
"post_len": 16.5537
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8034,
"angle_deg": 226.8791,
"post_r": 5.2611,
"post_len": 33.2604
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.7096,
"angle_deg": 111.4353,
"post_r": 2.6316,
"post_len": 13.993
}
]
},
"ok": true,
"dof": 23.64,
"n_resolvable": 13,
"reason": null
},
{
"i": 17,
"spec": {
"family": "frustum",
"params": {
"r_bot": 20.1573,
"r_top": 22.6285
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3915,
"angle_deg": 43.7031,
"post_r": 5.8836,
"post_len": 17.856
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.7767,
"angle_deg": 162.5218,
"post_r": 5.8538,
"post_len": 54.3024
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.3109,
"angle_deg": 254.3019,
"post_r": 3.3562,
"post_len": 30.1031
}
]
},
"ok": true,
"dof": 40.15,
"n_resolvable": 18,
"reason": null
},
{
"i": 18,
"spec": {
"family": "frustum",
"params": {
"r_bot": 20.7649,
"r_top": 22.3418
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3046,
"angle_deg": 34.9471,
"post_r": 5.5456,
"post_len": 36.2317
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3381,
"angle_deg": 205.2966,
"post_r": 5.7501,
"post_len": 37.7309
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.3908,
"angle_deg": 207.2362,
"post_r": 3.6415,
"post_len": 17.626
}
]
},
"ok": true,
"dof": 5.55,
"n_resolvable": 16,
"reason": null
},
{
"i": 19,
"spec": {
"family": "frustum",
"params": {
"r_bot": 25.3415,
"r_top": 21.5459
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3743,
"angle_deg": 131.1125,
"post_r": 4.1494,
"post_len": 30.7859
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6113,
"angle_deg": 188.6314,
"post_r": 5.3435,
"post_len": 57.7167
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.3354,
"angle_deg": 189.1526,
"post_r": 3.2911,
"post_len": 14.6104
}
]
},
"ok": true,
"dof": 33.01,
"n_resolvable": 16,
"reason": null
},
{
"i": 20,
"spec": {
"family": "frustum",
"params": {
"r_bot": 23.7279,
"r_top": 21.736
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5925,
"angle_deg": 20.1264,
"post_r": 5.5284,
"post_len": 15.3157
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.717,
"angle_deg": 106.7165,
"post_r": 5.0778,
"post_len": 43.4
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.2236,
"angle_deg": 146.8656,
"post_r": 4.4416,
"post_len": 9.9982
}
]
},
"ok": true,
"dof": 39.34,
"n_resolvable": 16,
"reason": null
}
]
```

## Best design so far: full tool output (eval_id d7515190c4343b59)
```json
{
 "spec": {
  "family": "frustum",
  "params": {
   "r_bot": 22.944,
   "r_top": 21.8532
  },
  "features3d": [
   {
    "type": "offaxis_post",
    "end": "bottom",
    "r_frac": 0.3533,
    "angle_deg": 162.92,
    "post_r": 5.6106,
    "post_len": 29.1246
   },
   {
    "type": "offaxis_post",
    "end": "bottom",
    "r_frac": 0.7346,
    "angle_deg": 58.4889,
    "post_r": 5.706,
    "post_len": 59.5082
   },
   {
    "type": "offaxis_post",
    "end": "top",
    "r_frac": 0.476,
    "angle_deg": 123.3874,
    "post_r": 2.6361,
    "post_len": 11.4166
   }
  ]
 },
 "build": {
  "barrel_len_mm": 85.8377,
  "length_mm": 136.635,
  "max_radius_mm": 22.944,
  "volume_mL": 150.0,
  "posts_metal_mL": 9.1779
 },
 "freq_GHz": [
  2.21386,
  2.48019,
  2.60165,
  2.81238,
  3.16556,
  3.27937,
  3.52793,
  3.67725,
  3.90257,
  3.99137,
  4.18052,
  4.18305,
  4.44169,
  4.52977,
  4.60854,
  4.65026,
  4.75194,
  4.8245,
  5.037,
  5.07318,
  5.13342,
  5.23323,
  5.30135,
  5.3859,
  5.50626,
  5.59059,
  5.62501,
  5.71792,
  5.78691,
  5.84242,
  5.90713,
  5.98586
 ],
 "score": {
  "zones": "axial_rel",
  "sigma_MHz": 0.3,
  "iso_MHz": 15.0,
  "n_modes_in_band": 32,
  "n_windows": 32,
  "n_trackable_windows": 26,
  "n_resolvable": 17,
  "dof": 16.813019293856104,
  "singular_values_MHz": [
   88.99,
   63.1991,
   48.1414,
   43.5555,
   39.7862,
   36.2109,
   26.9739,
   22.3935,
   15.0043,
   13.1231,
   7.3844,
   3.5401,
   2.4857,
   1.6018,
   1.3918,
   0.6435
  ],
  "n_zones": 24,
  "n_observable_windows": 26,
  "blob": {
   "ell_mm": 3.719,
   "blob_mL": 0.2155,
   "n_windows": 26,
   "localizable_3d": 0.4426,
   "localizable_axial": 0.5522,
   "precise_3d": 0.7043,
   "precise_axial": 0.7727,
   "ambiguous_3d": 0.478,
   "ambiguous_axial": 0.3651,
   "median_error_3d_mm": 2.62,
   "median_error_axial_mm": 1.898
  },
  "objective": 44.26
 },
 "diagnostics": {
  "windows": [
   {
    "freq_GHz": [
     2.2139
    ],
    "kind": "m>=1",
    "isolation_MHz": 266.33,
    "trackable": false
   },
   {
    "freq_GHz": [
     2.4802
    ],
    "kind": "m>=1",
    "isolation_MHz": 121.46,
    "trackable": true
   },
   {
    "freq_GHz": [
     2.6016
    ],
    "kind": "m>=1",
    "isolation_MHz": 121.46,
    "trackable": true
   },
   {
    "freq_GHz": [
     2.8124
    ],
    "kind": "m>=1",
    "isolation_MHz": 210.73,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.1656
    ],
    "kind": "m>=1",
    "isolation_MHz": 113.81,
    "trackable": false
   },
   {
    "freq_GHz": [
     3.2794
    ],
    "kind": "m0",
    "isolation_MHz": 113.81,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.5279
    ],
    "kind": "m>=1",
    "isolation_MHz": 149.32,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.6772
    ],
    "kind": "m>=1",
    "isolation_MHz": 149.32,
    "trackable": false
   },
   {
    "freq_GHz": [
     3.9026
    ],
    "kind": "m>=1",
    "isolation_MHz": 88.81,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.9914
    ],
    "kind": "m>=1",
    "isolation_MHz": 88.81,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.1805
    ],
    "kind": "m>=1",
    "isolation_MHz": 2.53,
    "trackable": false
   },
   {
    "freq_GHz": [
     4.1831
    ],
    "kind": "m0",
    "isolation_MHz": 2.53,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.4417
    ],
    "kind": "m>=1",
    "isolation_MHz": 88.08,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.5298
    ],
    "kind": "m>=1",
    "isolation_MHz": 78.77,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.6085
    ],
    "kind": "m0",
    "isolation_MHz": 41.72,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.6503
    ],
    "kind": "m0",
    "isolation_MHz": 41.72,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.7519
    ],
    "kind": "m>=1",
    "isolation_MHz": 72.56,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.8245
    ],
    "kind": "m>=1",
    "isolation_MHz": 72.56,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.037
    ],
    "kind": "m0",
    "isolation_MHz": 36.18,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.0732
    ],
    "kind": "m>=1",
    "isolation_MHz": 36.18,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.1334
    ],
    "kind": "m>=1",
    "isolation_MHz": 60.24,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.2332
    ],
    "kind": "m0",
    "isolation_MHz": 68.12,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.3014
    ],
    "kind": "m0",
    "isolation_MHz": 68.12,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.3859
    ],
    "kind": "m>=1",
    "isolation_MHz": 84.55,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.5063
    ],
    "kind": "m>=1",
    "isolation_MHz": 84.32,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.5906
    ],
    "kind": "m>=1",
    "isolation_MHz": 34.43,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.625
    ],
    "kind": "m0",
    "isolation_MHz": 34.43,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.7179
    ],
    "kind": "m0",
    "isolation_MHz": 68.99,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.7869
    ],
    "kind": "m>=1",
    "isolation_MHz": 55.51,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.8424
    ],
    "kind": "m>=1",
    "isolation_MHz": 55.51,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.9071
    ],
    "kind": "m0",
    "isolation_MHz": 64.72,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.9859
    ],
    "kind": "m>=1",
    "isolation_MHz": 78.72,
    "trackable": true
   }
  ],
  "n_m0": 10,
  "n_doublet_windows": 0,
  "untrackable_reason": "windows closer than 15 MHz to a neighbour are dropped; they carry no measurable information",
  "top_bottom_asymmetry_per_window": [
   0.942,
   0.2,
   0.341,
   0.184,
   0.531,
   0.31,
   0.119,
   0.422,
   0.363,
   0.066,
   0.077,
   0.104,
   0.106,
   0.186,
   0.537,
   0.042,
   0.147,
   0.185,
   0.017,
   0.195,
   0.056,
   0.083,
   0.011,
   0.389,
   0.09,
   0.358
  ],
  "n_windows_with_top_bottom_asymmetry_gt_0p05": 23,
  "max_first_azimuthal_harmonic": 0.757,
  "axial_zone_sensitivity_MHz": {
   "0.00-0.04": 0.004,
   "0.04-0.08": 1.2,
   "0.08-0.12": 11.755,
   "0.12-0.17": 16.494,
   "0.17-0.21": 29.109,
   "0.21-0.25": 34.291,
   "0.25-0.29": 31.933,
   "0.29-0.33": 23.289,
   "0.33-0.38": 38.62,
   "0.38-0.42": 40.582,
   "0.42-0.46": 32.48,
   "0.46-0.50": 20.268,
   "0.50-0.54": 29.959,
   "0.54-0.58": 32.547,
   "0.58-0.62": 40.25,
   "0.62-0.67": 24.285,
   "0.67-0.71": 32.35,
   "0.71-0.75": 43.137,
   "0.75-0.79": 59.555,
   "0.79-0.83": 24.0,
   "0.83-0.88": 27.506,
   "0.88-0.92": 13.058,
   "0.92-0.96": 1.424,
   "0.96-1.00": 0.005
  },
  "axial_zones_below_3sigma": [
   "0.00-0.04",
   "0.96-1.00"
  ],
  "blob": {
   "localizable_3d_by_height_fifth": [
    0.35,
    0.405,
    0.539,
    0.529,
    0.294
   ],
   "localizable_3d_by_60deg_sector": [
    0.405,
    0.521,
    0.508,
    0.426,
    0.363,
    0.447
   ],
   "twin_share_by_symmetry": {
    "mirror_top_bottom": 0.005,
    "same_height_ring": 0.142,
    "mirror_left_right": 0.0,
    "other": 0.33
   },
   "imprecise_share_3d": 0.296,
   "imprecise_share_axial": 0.227
  },
  "probes": {
   "pair": [
    {
     "kind": "wall",
     "height_frac": 0.698,
     "angle_deg": 180
    },
    {
     "kind": "wall",
     "height_frac": 0.812,
     "angle_deg": 120
    }
   ],
   "depth_mm": 3.0,
   "track_model": "linewidth",
   "rule": "visible: peak S21 >= -20 dB with beta = 0.05 x 1e6 x (E.n)^2; tracked: visible and >= 2 linewidths (Q0 600 / (1 + beta_a + beta_b)) from every other visible window",
   "n_windows": 32,
   "n_tracked": 26,
   "n_dark": 6,
   "n_crowded": 0,
   "n_windows_dark_to_every_pair": 0,
   "windows": [
    {
     "f_GHz": 2.2139,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.002,
     "beta_b": 0.103,
     "s21_peak_dB": -31.0,
     "linewidth_MHz": 4.1,
     "isolation_linewidths": 65.33,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 2.4802,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.078,
     "beta_b": 7.697,
     "s21_peak_dB": -15.1,
     "linewidth_MHz": 36.3,
     "isolation_linewidths": 3.35,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 2.6016,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.113,
     "beta_b": 0.04,
     "s21_peak_dB": -18.7,
     "linewidth_MHz": 5.0,
     "isolation_linewidths": 24.3,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 2.8124,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.103,
     "beta_b": 0.216,
     "s21_peak_dB": -12.9,
     "linewidth_MHz": 6.2,
     "isolation_linewidths": 34.09,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.1656,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.452,
     "beta_b": 0.0,
     "s21_peak_dB": -49.6,
     "linewidth_MHz": 7.7,
     "isolation_linewidths": 14.85,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.2794,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.31,
     "beta_b": 0.639,
     "s21_peak_dB": -6.8,
     "linewidth_MHz": 10.7,
     "isolation_linewidths": 23.33,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.5279,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.231,
     "beta_b": 0.234,
     "s21_peak_dB": -10.0,
     "linewidth_MHz": 8.6,
     "isolation_linewidths": 28.86,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.6772,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.002,
     "beta_b": 0.017,
     "s21_peak_dB": -38.1,
     "linewidth_MHz": 6.2,
     "isolation_linewidths": 23.9,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.9026,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.03,
     "beta_b": 0.809,
     "s21_peak_dB": -15.5,
     "linewidth_MHz": 12.0,
     "isolation_linewidths": 7.43,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.9914,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.247,
     "beta_b": 0.55,
     "s21_peak_dB": -7.7,
     "linewidth_MHz": 12.0,
     "isolation_linewidths": 7.43,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.1805,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.011,
     "beta_b": 0.003,
     "s21_peak_dB": -39.1,
     "linewidth_MHz": 7.1,
     "isolation_linewidths": 0.36,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.1831,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.052,
     "beta_b": 0.993,
     "s21_peak_dB": -13.1,
     "linewidth_MHz": 14.3,
     "isolation_linewidths": 13.45,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.4417,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.095,
     "beta_b": 0.222,
     "s21_peak_dB": -13.1,
     "linewidth_MHz": 9.8,
     "isolation_linewidths": 9.03,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.5298,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.164,
     "beta_b": 0.188,
     "s21_peak_dB": -11.7,
     "linewidth_MHz": 10.2,
     "isolation_linewidths": 7.72,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.6085,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.12,
     "beta_b": 0.116,
     "s21_peak_dB": -14.4,
     "linewidth_MHz": 9.5,
     "isolation_linewidths": 4.4,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.6503,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.025,
     "beta_b": 0.229,
     "s21_peak_dB": -18.4,
     "linewidth_MHz": 9.7,
     "isolation_linewidths": 4.29,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.7519,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.043,
     "beta_b": 0.304,
     "s21_peak_dB": -15.4,
     "linewidth_MHz": 10.7,
     "isolation_linewidths": 6.8,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.8245,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.856,
     "beta_b": 0.971,
     "s21_peak_dB": -3.8,
     "linewidth_MHz": 22.7,
     "isolation_linewidths": 3.19,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.037,
     "kind": "m0",
     "status": "dark",
     "beta_a": 0.182,
     "beta_b": 0.013,
     "s21_peak_dB": -21.9,
     "linewidth_MHz": 10.0,
     "isolation_linewidths": 9.62,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.0732,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.001,
     "beta_b": 0.209,
     "s21_peak_dB": -31.9,
     "linewidth_MHz": 10.2,
     "isolation_linewidths": 5.88,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.1334,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.143,
     "beta_b": 0.239,
     "s21_peak_dB": -11.5,
     "linewidth_MHz": 11.8,
     "isolation_linewidths": 8.44,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.2332,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.373,
     "beta_b": 0.204,
     "s21_peak_dB": -9.1,
     "linewidth_MHz": 13.8,
     "isolation_linewidths": 4.95,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.3014,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.205,
     "beta_b": 0.026,
     "s21_peak_dB": -18.5,
     "linewidth_MHz": 10.9,
     "isolation_linewidths": 6.26,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.3859,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.638,
     "beta_b": 1.24,
     "s21_peak_dB": -4.2,
     "linewidth_MHz": 25.8,
     "isolation_linewidths": 3.27,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.5063,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.087,
     "beta_b": 0.04,
     "s21_peak_dB": -19.5,
     "linewidth_MHz": 10.4,
     "isolation_linewidths": 8.15,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.5906,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.105,
     "beta_b": 0.261,
     "s21_peak_dB": -12.3,
     "linewidth_MHz": 12.7,
     "isolation_linewidths": 2.7,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.625,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.441,
     "beta_b": 0.035,
     "s21_peak_dB": -15.5,
     "linewidth_MHz": 13.8,
     "isolation_linewidths": 2.49,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.7179,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.151,
     "beta_b": 0.155,
     "s21_peak_dB": -12.6,
     "linewidth_MHz": 12.5,
     "isolation_linewidths": 5.54,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.7869,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.164,
     "beta_b": 0.102,
     "s21_peak_dB": -13.8,
     "linewidth_MHz": 12.2,
     "isolation_linewidths": 4.54,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.8424,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.022,
     "beta_b": 0.218,
     "s21_peak_dB": -19.1,
     "linewidth_MHz": 12.1,
     "isolation_linewidths": 4.6,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.9071,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.041,
     "beta_b": 0.152,
     "s21_peak_dB": -17.5,
     "linewidth_MHz": 11.7,
     "isolation_linewidths": 5.51,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.9859,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.183,
     "beta_b": 0.049,
     "s21_peak_dB": -16.3,
     "linewidth_MHz": 12.3,
     "isolation_linewidths": 6.4,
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