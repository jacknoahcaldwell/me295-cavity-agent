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
"r_bot": 20.3586,
"r_top": 20.3
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.2019,
"angle_deg": 318.4019,
"post_r": 4.5592,
"post_len": 51.708
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6444,
"angle_deg": 146.3553,
"post_r": 3.8246,
"post_len": 37.6394
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.8621,
"angle_deg": 157.747,
"post_r": 5.5151,
"post_len": 38.7544
}
]
},
"ok": true,
"dof": 27.19,
"n_resolvable": 18,
"reason": null
},
{
"i": 2,
"spec": {
"family": "frustum",
"params": {
"r_bot": 21.9099,
"r_top": 25.5519
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3967,
"angle_deg": 339.1467,
"post_r": 3.3763,
"post_len": 37.4964
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9241,
"angle_deg": 159.9132,
"post_r": 2.7399,
"post_len": 36.1987
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.8247,
"angle_deg": 102.2403,
"post_r": 4.818,
"post_len": 31.4703
}
]
},
"ok": true,
"dof": 26.35,
"n_resolvable": 14,
"reason": null
},
{
"i": 3,
"spec": {
"family": "frustum",
"params": {
"r_bot": 33.4694,
"r_top": 18.1558
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.0383,
"angle_deg": 2.2792,
"post_r": 3.9638,
"post_len": 36.6243
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.561,
"angle_deg": 317.1552,
"post_r": 2.4407,
"post_len": 34.1963
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.8658,
"angle_deg": 251.772,
"post_r": 3.1563,
"post_len": 8.505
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
"r_bot": 20.7226,
"r_top": 27.0212
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5969,
"angle_deg": 270.669,
"post_r": 1.9591,
"post_len": 30.5408
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.7862,
"angle_deg": 165.5325,
"post_r": 2.6725,
"post_len": 55.2771
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.3622,
"angle_deg": 48.407,
"post_r": 3.6901,
"post_len": 39.3407
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: ValueError('mesh too large for this machine: 299166 unknowns > 260000 (thin or long pins and large volumes refine the mesh; use a thicker/shorter pin or less volume)')"
},
{
"i": 5,
"spec": {
"family": "frustum",
"params": {
"r_bot": 26.7274,
"r_top": 28.0309
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.1409,
"angle_deg": 200.7819,
"post_r": 2.9612,
"post_len": 12.0385
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3904,
"angle_deg": 14.6749,
"post_r": 1.5003,
"post_len": 27.234
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.4904,
"angle_deg": 91.1742,
"post_r": 4.5013,
"post_len": 6.1061
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: ValueError('mesh too large for this machine: 289908 unknowns > 260000 (thin or long pins and large volumes refine the mesh; use a thicker/shorter pin or less volume)')"
},
{
"i": 6,
"spec": {
"family": "frustum",
"params": {
"r_bot": 23.4506,
"r_top": 20.5135
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.866,
"angle_deg": 208.7568,
"post_r": 5.9176,
"post_len": 24.8389
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.0356,
"angle_deg": 339.5819,
"post_r": 1.6652,
"post_len": 56.9649
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.5636,
"angle_deg": 208.3757,
"post_r": 5.7885,
"post_len": 16.7036
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: ValueError('mesh too large for this machine: 339117 unknowns > 260000 (thin or long pins and large volumes refine the mesh; use a thicker/shorter pin or less volume)')"
},
{
"i": 7,
"spec": {
"family": "frustum",
"params": {
"r_bot": 23.5726,
"r_top": 19.8189
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.2869,
"angle_deg": 349.6928,
"post_r": 4.9207,
"post_len": 32.6363
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8786,
"angle_deg": 58.3254,
"post_r": 4.9936,
"post_len": 25.3146
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.4959,
"angle_deg": 163.506,
"post_r": 4.548,
"post_len": 56.4867
}
]
},
"ok": true,
"dof": 34.7,
"n_resolvable": 17,
"reason": null
},
{
"i": 8,
"spec": {
"family": "frustum",
"params": {
"r_bot": 25.3991,
"r_top": 23.6966
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3952,
"angle_deg": 301.6859,
"post_r": 5.6142,
"post_len": 34.3509
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6035,
"angle_deg": 12.7744,
"post_r": 4.4854,
"post_len": 22.2508
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.3082,
"angle_deg": 117.0965,
"post_r": 3.103,
"post_len": 44.3642
}
]
},
"ok": true,
"dof": 30.82,
"n_resolvable": 15,
"reason": null
},
{
"i": 9,
"spec": {
"family": "frustum",
"params": {
"r_bot": 21.9919,
"r_top": 23.5633
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.592,
"angle_deg": 286.2276,
"post_r": 5.8926,
"post_len": 36.9063
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8472,
"angle_deg": 20.9969,
"post_r": 4.1146,
"post_len": 12.2239
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.527,
"angle_deg": 25.166,
"post_r": 5.9028,
"post_len": 50.0494
}
]
},
"ok": true,
"dof": 31.27,
"n_resolvable": 16,
"reason": null
},
{
"i": 10,
"spec": {
"family": "frustum",
"params": {
"r_bot": 19.5473,
"r_top": 23.0529
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.5828,
"angle_deg": 268.876,
"post_r": 5.38,
"post_len": 56.072
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8264,
"angle_deg": 116.5459,
"post_r": 5.7052,
"post_len": 11.8541
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.6462,
"angle_deg": 136.4813,
"post_r": 2.9816,
"post_len": 36.9854
}
]
},
"ok": true,
"dof": 30.22,
"n_resolvable": 18,
"reason": null
},
{
"i": 11,
"spec": {
"family": "frustum",
"params": {
"r_bot": 21.5678,
"r_top": 24.8494
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.7296,
"angle_deg": 352.4034,
"post_r": 4.551,
"post_len": 12.992
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8963,
"angle_deg": 56.7766,
"post_r": 4.8125,
"post_len": 11.2653
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.8611,
"angle_deg": 323.2405,
"post_r": 5.1386,
"post_len": 58.632
}
]
},
"ok": true,
"dof": 12.28,
"n_resolvable": 14,
"reason": null
},
{
"i": 12,
"spec": {
"family": "frustum",
"params": {
"r_bot": 21.198,
"r_top": 24.1961
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.4321,
"angle_deg": 314.5365,
"post_r": 5.78,
"post_len": 47.0248
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3868,
"angle_deg": 27.0657,
"post_r": 3.2722,
"post_len": 11.1363
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.7393,
"angle_deg": 163.9667,
"post_r": 2.4097,
"post_len": 57.1943
}
]
},
"ok": true,
"dof": 16.4,
"n_resolvable": 15,
"reason": null
},
{
"i": 13,
"spec": {
"family": "frustum",
"params": {
"r_bot": 20.6383,
"r_top": 20.5236
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6978,
"angle_deg": 278.4677,
"post_r": 5.6224,
"post_len": 57.247
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9272,
"angle_deg": 20.6329,
"post_r": 4.6388,
"post_len": 34.2808
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.8599,
"angle_deg": 146.2198,
"post_r": 3.999,
"post_len": 57.956
}
]
},
"ok": true,
"dof": 42.34,
"n_resolvable": 18,
"reason": null
},
{
"i": 14,
"spec": {
"family": "frustum",
"params": {
"r_bot": 19.655,
"r_top": 27.6461
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3761,
"angle_deg": 355.2216,
"post_r": 5.355,
"post_len": 34.3927
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9211,
"angle_deg": 71.9593,
"post_r": 4.5442,
"post_len": 38.7524
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.7601,
"angle_deg": 130.4283,
"post_r": 4.5998,
"post_len": 41.7215
}
]
},
"ok": true,
"dof": 34.35,
"n_resolvable": 15,
"reason": null
},
{
"i": 15,
"spec": {
"family": "frustum",
"params": {
"r_bot": 29.2495,
"r_top": 21.8811
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.6877,
"angle_deg": 307.1832,
"post_r": 5.6156,
"post_len": 33.5562
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9904,
"angle_deg": 4.5948,
"post_r": 1.6034,
"post_len": 49.7731
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.8216,
"angle_deg": 224.2399,
"post_r": 5.6735,
"post_len": 52.2517
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: ValueError('mesh too large for this machine: 470157 unknowns > 260000 (thin or long pins and large volumes refine the mesh; use a thicker/shorter pin or less volume)')"
},
{
"i": 16,
"spec": {
"family": "frustum",
"params": {
"r_bot": 22.0203,
"r_top": 19.0285
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3069,
"angle_deg": 141.8991,
"post_r": 5.1181,
"post_len": 46.3902
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8707,
"angle_deg": 7.3707,
"post_r": 5.0866,
"post_len": 19.8851
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.4569,
"angle_deg": 54.2779,
"post_r": 2.617,
"post_len": 46.9499
}
]
},
"ok": true,
"dof": 26.49,
"n_resolvable": 18,
"reason": null
},
{
"i": 17,
"spec": {
"family": "frustum",
"params": {
"r_bot": 20.458,
"r_top": 29.8989
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.0543,
"angle_deg": 347.806,
"post_r": 1.6992,
"post_len": 52.8053
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.916,
"angle_deg": 40.6426,
"post_r": 3.7965,
"post_len": 12.8147
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.7657,
"angle_deg": 107.1429,
"post_r": 4.294,
"post_len": 45.8683
}
]
},
"ok": false,
"dof": null,
"n_resolvable": null,
"reason": "solver: ValueError('mesh too large for this machine: 340860 unknowns > 260000 (thin or long pins and large volumes refine the mesh; use a thicker/shorter pin or less volume)')"
},
{
"i": 18,
"spec": {
"family": "frustum",
"params": {
"r_bot": 24.0774,
"r_top": 21.4249
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.7628,
"angle_deg": 318.6231,
"post_r": 5.8271,
"post_len": 18.7525
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.8249,
"angle_deg": 111.3204,
"post_r": 5.3763,
"post_len": 36.1203
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.8474,
"angle_deg": 140.8282,
"post_r": 3.5834,
"post_len": 41.8255
}
]
},
"ok": true,
"dof": 25.31,
"n_resolvable": 17,
"reason": null
},
{
"i": 19,
"spec": {
"family": "frustum",
"params": {
"r_bot": 21.6862,
"r_top": 22.4188
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3978,
"angle_deg": 292.9602,
"post_r": 5.7711,
"post_len": 40.4668
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9718,
"angle_deg": 166.0183,
"post_r": 5.878,
"post_len": 57.7333
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.5248,
"angle_deg": 50.9179,
"post_r": 3.4263,
"post_len": 29.8343
}
]
},
"ok": true,
"dof": 30.59,
"n_resolvable": 16,
"reason": null
},
{
"i": 20,
"spec": {
"family": "frustum",
"params": {
"r_bot": 19.162,
"r_top": 20.8039
},
"features3d": [
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.3339,
"angle_deg": 290.3076,
"post_r": 3.6048,
"post_len": 55.0816
},
{
"type": "offaxis_post",
"end": "bottom",
"r_frac": 0.9859,
"angle_deg": 52.7695,
"post_r": 5.9686,
"post_len": 26.4823
},
{
"type": "offaxis_post",
"end": "top",
"r_frac": 0.1181,
"angle_deg": 169.2759,
"post_r": 5.6374,
"post_len": 39.0587
}
]
},
"ok": true,
"dof": 34.69,
"n_resolvable": 18,
"reason": null
}
]
```

## Best design so far: full tool output (eval_id d9ae397469ce1676)
```json
{
 "spec": {
  "family": "frustum",
  "params": {
   "r_bot": 20.6383,
   "r_top": 20.5236
  },
  "features3d": [
   {
    "type": "offaxis_post",
    "end": "bottom",
    "r_frac": 0.6978,
    "angle_deg": 278.4677,
    "post_r": 5.6224,
    "post_len": 57.247
   },
   {
    "type": "offaxis_post",
    "end": "bottom",
    "r_frac": 0.9272,
    "angle_deg": 20.6329,
    "post_r": 4.6388,
    "post_len": 34.2808
   },
   {
    "type": "offaxis_post",
    "end": "top",
    "r_frac": 0.8599,
    "angle_deg": 146.2198,
    "post_r": 3.999,
    "post_len": 57.956
   }
  ]
 },
 "build": {
  "barrel_len_mm": 106.8901,
  "length_mm": 154.052,
  "max_radius_mm": 20.638,
  "volume_mL": 150.0,
  "posts_metal_mL": 10.7805
 },
 "freq_GHz": [
  2.34609,
  2.51454,
  2.76904,
  2.94959,
  3.23789,
  3.29153,
  3.63335,
  3.6739,
  3.82267,
  3.88676,
  4.0969,
  4.33088,
  4.38041,
  4.42983,
  4.49837,
  4.6793,
  4.79666,
  4.87519,
  4.9223,
  4.98409,
  5.00466,
  5.08342,
  5.26906,
  5.30866,
  5.32373,
  5.43456,
  5.5607,
  5.63071,
  5.67829,
  5.74595,
  5.78428,
  5.82085,
  5.91739,
  5.98302
 ],
 "score": {
  "zones": "axial_rel",
  "sigma_MHz": 0.3,
  "iso_MHz": 15.0,
  "n_modes_in_band": 34,
  "n_windows": 33,
  "n_trackable_windows": 26,
  "n_resolvable": 18,
  "dof": 17.824830444377866,
  "singular_values_MHz": [
   104.5453,
   56.4724,
   46.5429,
   41.1623,
   37.2494,
   32.5367,
   29.9301,
   26.5096,
   19.4287,
   16.3671,
   12.7443,
   5.968,
   4.5917,
   3.1467,
   2.7836,
   1.3876
  ],
  "n_zones": 24,
  "n_observable_windows": 26,
  "blob": {
   "ell_mm": 3.719,
   "blob_mL": 0.2155,
   "n_windows": 26,
   "localizable_3d": 0.4234,
   "localizable_axial": 0.5357,
   "precise_3d": 0.6621,
   "precise_axial": 0.7281,
   "ambiguous_3d": 0.4866,
   "ambiguous_axial": 0.377,
   "median_error_3d_mm": 2.711,
   "median_error_axial_mm": 1.95
  },
  "objective": 42.34
 },
 "diagnostics": {
  "windows": [
   {
    "freq_GHz": [
     2.3461
    ],
    "kind": "m>=1",
    "isolation_MHz": 168.45,
    "trackable": false
   },
   {
    "freq_GHz": [
     2.5145
    ],
    "kind": "m>=1",
    "isolation_MHz": 168.45,
    "trackable": true
   },
   {
    "freq_GHz": [
     2.769
    ],
    "kind": "m0",
    "isolation_MHz": 180.55,
    "trackable": false
   },
   {
    "freq_GHz": [
     2.9496
    ],
    "kind": "m>=1",
    "isolation_MHz": 180.55,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.2379
    ],
    "kind": "m>=1",
    "isolation_MHz": 53.64,
    "trackable": false
   },
   {
    "freq_GHz": [
     3.2915
    ],
    "kind": "m0",
    "isolation_MHz": 53.64,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.6333
    ],
    "kind": "m>=1",
    "isolation_MHz": 40.55,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.6739
    ],
    "kind": "m>=1",
    "isolation_MHz": 40.55,
    "trackable": false
   },
   {
    "freq_GHz": [
     3.8227
    ],
    "kind": "m>=1",
    "isolation_MHz": 64.09,
    "trackable": true
   },
   {
    "freq_GHz": [
     3.8868
    ],
    "kind": "m>=1",
    "isolation_MHz": 64.09,
    "trackable": false
   },
   {
    "freq_GHz": [
     4.0969
    ],
    "kind": "m>=1",
    "isolation_MHz": 210.14,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.3309
    ],
    "kind": "m>=1",
    "isolation_MHz": 49.53,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.3804
    ],
    "kind": "m>=1",
    "isolation_MHz": 49.42,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.4298
    ],
    "kind": "m>=1",
    "isolation_MHz": 49.42,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.4984
    ],
    "kind": "m>=1",
    "isolation_MHz": 68.54,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.6793
    ],
    "kind": "m>=1",
    "isolation_MHz": 117.36,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.7967
    ],
    "kind": "m>=1",
    "isolation_MHz": 78.53,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.8752
    ],
    "kind": "m0",
    "isolation_MHz": 47.11,
    "trackable": false
   },
   {
    "freq_GHz": [
     4.9223
    ],
    "kind": "m>=1",
    "isolation_MHz": 47.11,
    "trackable": true
   },
   {
    "freq_GHz": [
     4.9841
    ],
    "kind": "m0",
    "isolation_MHz": 20.58,
    "trackable": false
   },
   {
    "freq_GHz": [
     5.0047
    ],
    "kind": "m0",
    "isolation_MHz": 20.58,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.0834
    ],
    "kind": "m>=1",
    "isolation_MHz": 78.76,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.2691
    ],
    "kind": "m0",
    "isolation_MHz": 39.6,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.3087,
     5.3237
    ],
    "kind": "doublet",
    "isolation_MHz": 39.6,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.4346
    ],
    "kind": "m>=1",
    "isolation_MHz": 110.83,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.5607
    ],
    "kind": "m>=1",
    "isolation_MHz": 70.0,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.6307
    ],
    "kind": "m>=1",
    "isolation_MHz": 47.58,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.6783
    ],
    "kind": "m0",
    "isolation_MHz": 47.58,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.746
    ],
    "kind": "m>=1",
    "isolation_MHz": 38.33,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.7843
    ],
    "kind": "m0",
    "isolation_MHz": 36.57,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.8209
    ],
    "kind": "m>=1",
    "isolation_MHz": 36.57,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.9174
    ],
    "kind": "m0",
    "isolation_MHz": 65.64,
    "trackable": true
   },
   {
    "freq_GHz": [
     5.983
    ],
    "kind": "m>=1",
    "isolation_MHz": 65.64,
    "trackable": true
   }
  ],
  "n_m0": 9,
  "n_doublet_windows": 1,
  "untrackable_reason": "windows closer than 15 MHz to a neighbour are dropped; they carry no measurable information",
  "top_bottom_asymmetry_per_window": [
   0.606,
   0.149,
   0.387,
   0.302,
   0.111,
   0.547,
   0.002,
   0.674,
   0.198,
   0.831,
   0.451,
   0.168,
   0.094,
   0.029,
   0.284,
   0.269,
   0.284,
   0.018,
   0.538,
   0.126,
   0.181,
   0.264,
   0.115,
   0.089,
   0.301,
   0.407
  ],
  "n_windows_with_top_bottom_asymmetry_gt_0p05": 23,
  "max_first_azimuthal_harmonic": 0.716,
  "axial_zone_sensitivity_MHz": {
   "0.00-0.04": 0.009,
   "0.04-0.08": 1.294,
   "0.08-0.12": 10.779,
   "0.12-0.17": 25.405,
   "0.17-0.21": 29.825,
   "0.21-0.25": 30.64,
   "0.25-0.29": 50.675,
   "0.29-0.33": 41.776,
   "0.33-0.38": 43.152,
   "0.38-0.42": 31.723,
   "0.42-0.46": 25.826,
   "0.46-0.50": 23.973,
   "0.50-0.54": 40.173,
   "0.54-0.58": 29.226,
   "0.58-0.62": 37.706,
   "0.62-0.67": 40.472,
   "0.67-0.71": 34.694,
   "0.71-0.75": 35.376,
   "0.75-0.79": 45.873,
   "0.79-0.83": 28.952,
   "0.83-0.88": 26.401,
   "0.88-0.92": 16.246,
   "0.92-0.96": 2.768,
   "0.96-1.00": 0.026
  },
  "axial_zones_below_3sigma": [
   "0.00-0.04",
   "0.96-1.00"
  ],
  "blob": {
   "localizable_3d_by_height_fifth": [
    0.254,
    0.491,
    0.544,
    0.423,
    0.213
   ],
   "localizable_3d_by_60deg_sector": [
    0.42,
    0.496,
    0.357,
    0.494,
    0.293,
    0.397
   ],
   "twin_share_by_symmetry": {
    "mirror_top_bottom": 0.007,
    "same_height_ring": 0.151,
    "mirror_left_right": 0.004,
    "other": 0.325
   },
   "imprecise_share_3d": 0.338,
   "imprecise_share_axial": 0.272
  },
  "probes": {
   "pair": [
    {
     "kind": "wall",
     "height_frac": 0.471,
     "angle_deg": 300
    },
    {
     "kind": "wall",
     "height_frac": 0.818,
     "angle_deg": 60
    }
   ],
   "depth_mm": 3.0,
   "track_model": "linewidth",
   "rule": "visible: peak S21 >= -20 dB with beta = 0.05 x 1e6 x (E.n)^2; tracked: visible and >= 2 linewidths (Q0 600 / (1 + beta_a + beta_b)) from every other visible window",
   "n_windows": 33,
   "n_tracked": 26,
   "n_dark": 7,
   "n_crowded": 0,
   "n_windows_dark_to_every_pair": 0,
   "windows": [
    {
     "f_GHz": 2.3461,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 2.637,
     "beta_b": 0.004,
     "s21_peak_dB": -24.5,
     "linewidth_MHz": 14.2,
     "isolation_linewidths": 11.83,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 2.5145,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.568,
     "beta_b": 0.076,
     "s21_peak_dB": -11.9,
     "linewidth_MHz": 6.9,
     "isolation_linewidths": 63.12,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 2.769,
     "kind": "m0",
     "status": "dark",
     "beta_a": 1.018,
     "beta_b": 0.002,
     "s21_peak_dB": -27.8,
     "linewidth_MHz": 9.3,
     "isolation_linewidths": 19.37,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 2.9496,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.491,
     "beta_b": 0.016,
     "s21_peak_dB": -18.7,
     "linewidth_MHz": 7.4,
     "isolation_linewidths": 46.18,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.2379,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.067,
     "beta_b": 0.001,
     "s21_peak_dB": -37.9,
     "linewidth_MHz": 5.8,
     "isolation_linewidths": 9.31,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.2915,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.075,
     "beta_b": 0.303,
     "s21_peak_dB": -13.2,
     "linewidth_MHz": 7.6,
     "isolation_linewidths": 45.22,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.6333,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.544,
     "beta_b": 0.226,
     "s21_peak_dB": -8.0,
     "linewidth_MHz": 10.7,
     "isolation_linewidths": 17.67,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.6739,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.798,
     "beta_b": 0.0,
     "s21_peak_dB": -46.4,
     "linewidth_MHz": 11.0,
     "isolation_linewidths": 3.68,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.8227,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.036,
     "beta_b": 0.466,
     "s21_peak_dB": -15.2,
     "linewidth_MHz": 9.6,
     "isolation_linewidths": 19.78,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 3.8868,
     "kind": "m>=1",
     "status": "dark",
     "beta_a": 0.05,
     "beta_b": 0.056,
     "s21_peak_dB": -20.4,
     "linewidth_MHz": 7.2,
     "isolation_linewidths": 8.95,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.0969,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.295,
     "beta_b": 0.028,
     "s21_peak_dB": -17.3,
     "linewidth_MHz": 9.0,
     "isolation_linewidths": 25.9,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.3309,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.763,
     "beta_b": 0.231,
     "s21_peak_dB": -7.5,
     "linewidth_MHz": 14.4,
     "isolation_linewidths": 3.44,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.3804,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.026,
     "beta_b": 0.196,
     "s21_peak_dB": -18.7,
     "linewidth_MHz": 8.9,
     "isolation_linewidths": 5.54,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.4298,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.384,
     "beta_b": 0.261,
     "s21_peak_dB": -8.3,
     "linewidth_MHz": 12.1,
     "isolation_linewidths": 4.07,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.4984,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.235,
     "beta_b": 0.023,
     "s21_peak_dB": -18.7,
     "linewidth_MHz": 9.4,
     "isolation_linewidths": 7.27,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.6793,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.898,
     "beta_b": 0.215,
     "s21_peak_dB": -7.6,
     "linewidth_MHz": 16.5,
     "isolation_linewidths": 7.12,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.7967,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 1.544,
     "beta_b": 0.374,
     "s21_peak_dB": -5.7,
     "linewidth_MHz": 23.3,
     "isolation_linewidths": 5.03,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.8752,
     "kind": "m0",
     "status": "dark",
     "beta_a": 0.031,
     "beta_b": 0.004,
     "s21_peak_dB": -33.2,
     "linewidth_MHz": 8.4,
     "isolation_linewidths": 5.6,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.9223,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.669,
     "beta_b": 0.26,
     "s21_peak_dB": -7.3,
     "linewidth_MHz": 15.8,
     "isolation_linewidths": 5.21,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 4.9841,
     "kind": "m0",
     "status": "dark",
     "beta_a": 0.516,
     "beta_b": 0.001,
     "s21_peak_dB": -30.1,
     "linewidth_MHz": 12.6,
     "isolation_linewidths": 1.63,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.0047,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.907,
     "beta_b": 0.567,
     "s21_peak_dB": -4.7,
     "linewidth_MHz": 20.6,
     "isolation_linewidths": 3.82,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.0834,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.11,
     "beta_b": 0.14,
     "s21_peak_dB": -14.1,
     "linewidth_MHz": 10.6,
     "isolation_linewidths": 7.44,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.2691,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.965,
     "beta_b": 0.107,
     "s21_peak_dB": -10.2,
     "linewidth_MHz": 18.2,
     "isolation_linewidths": 2.18,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.3162,
     "kind": "doublet",
     "status": "tracked",
     "beta_a": 0.016,
     "beta_b": 0.43,
     "s21_peak_dB": -18.8,
     "linewidth_MHz": 12.8,
     "isolation_linewidths": 3.09,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.4346,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.599,
     "beta_b": 0.04,
     "s21_peak_dB": -14.5,
     "linewidth_MHz": 14.8,
     "isolation_linewidths": 7.47,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.5607,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.5,
     "beta_b": 0.079,
     "s21_peak_dB": -12.0,
     "linewidth_MHz": 14.6,
     "isolation_linewidths": 4.78,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.6307,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.927,
     "beta_b": 0.273,
     "s21_peak_dB": -6.8,
     "linewidth_MHz": 20.6,
     "isolation_linewidths": 2.3,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.6783,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.302,
     "beta_b": 0.203,
     "s21_peak_dB": -9.7,
     "linewidth_MHz": 14.2,
     "isolation_linewidths": 3.34,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.746,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.319,
     "beta_b": 0.21,
     "s21_peak_dB": -9.4,
     "linewidth_MHz": 14.6,
     "isolation_linewidths": 2.62,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.7843,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.175,
     "beta_b": 0.236,
     "s21_peak_dB": -10.8,
     "linewidth_MHz": 13.6,
     "isolation_linewidths": 2.69,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.8209,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.509,
     "beta_b": 0.174,
     "s21_peak_dB": -9.0,
     "linewidth_MHz": 16.3,
     "isolation_linewidths": 2.24,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.9174,
     "kind": "m0",
     "status": "tracked",
     "beta_a": 0.031,
     "beta_b": 0.371,
     "s21_peak_dB": -16.4,
     "linewidth_MHz": 13.8,
     "isolation_linewidths": 4.75,
     "visible_to_some_pair": true
    },
    {
     "f_GHz": 5.983,
     "kind": "m>=1",
     "status": "tracked",
     "beta_a": 0.058,
     "beta_b": 0.42,
     "s21_peak_dB": -13.5,
     "linewidth_MHz": 14.7,
     "isolation_linewidths": 4.45,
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