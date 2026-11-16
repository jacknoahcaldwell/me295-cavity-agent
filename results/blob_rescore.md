# Blob localizability of 428 cached designs (no new solves, 625 s)

ell = 10% of the cube-root size (about 5.3 mm at 150 mL); blob = ball of radius ell.

| family | n | localizable 3D: median (max) | localizable axial: median (max) | precise 3D | ambiguous 3D | ambiguous axial | old dof: median |
|---|---|---|---|---|---|---|---|
| frustum | 217 | 0.000 (0.000) | 0.789 (0.880) | 0.000 (0.000) | 0.948 (0.998) | 0.118 (0.957) | 11.00 |
| frustum+coax | 98 | 0.000 (0.000) | 0.768 (0.887) | 0.000 (0.111) | 0.958 (0.998) | 0.054 (0.605) | 17.98 |
| frustum+pin | 10 | 0.155 (0.304) | 0.829 (0.890) | 0.749 (0.893) | 0.759 (0.816) | 0.072 (0.142) | 13.55 |
| wall | 103 | 0.000 (0.000) | 0.805 (0.868) | 0.000 (0.000) | 0.937 (0.998) | 0.069 (0.946) | 16.23 |

Rank correlation with volume: old dof +0.60, localizable axial +0.34; between old dof and localizable axial +0.33

Top 5 by localizable 3D:

- 0.304 3D, 0.867 axial, dof 13.65: frustum+pin {"r_bot": 31.8033, "r_top": 31.0464}; twins {'mirror_top_bottom': 0.08, 'same_height_ring': 0.601, 'mirror_left_right': 0.0, 'other': 0.0}
- 0.210 3D, 0.890 axial, dof 13.85: frustum+pin {"r_bot": 23.3573, "r_top": 22.0613}; twins {'mirror_top_bottom': 0.075, 'same_height_ring': 0.702, 'mirror_left_right': 0.0, 'other': 0.002}
- 0.197 3D, 0.836 axial, dof 18.93: frustum+pin {"r_bot": 25.812, "r_top": 19.9883}; twins {'mirror_top_bottom': 0.026, 'same_height_ring': 0.655, 'mirror_left_right': 0.0, 'other': 0.0}
- 0.182 3D, 0.817 axial, dof 12.46: frustum+pin {"r_bot": 21.8177, "r_top": 28.719}; twins {'mirror_top_bottom': 0.09, 'same_height_ring': 0.601, 'mirror_left_right': 0.0, 'other': 0.0}
- 0.157 3D, 0.849 axial, dof 14.86: frustum+pin {"r_bot": 22.4603, "r_top": 31.3298}; twins {'mirror_top_bottom': 0.044, 'same_height_ring': 0.772, 'mirror_left_right': 0.0, 'other': 0.0}
