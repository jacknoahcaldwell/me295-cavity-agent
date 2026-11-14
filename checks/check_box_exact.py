r"""Exact check of the general-solid FEM path: PEC rectangular box vs closed-form TE/TM modes.
No HFSS needed.  python -m checks.check_box_exact  ->  checks/box_exact.json"""
import json, sys, time
from pathlib import Path
import numpy as np
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO))
from cavity import fem, solid3d
a, b, d = 41.0, 57.0, 33.0              # mm, deliberately non-cubic (no accidental degeneracy)
pts, dV = solid3d.box_points(a, b, d)
t = time.time()
basis = fem.solve_solid(solid3d.box_solid(a, b, d), pts, dV, maxh_mm=5.0, order=2, verbose=True)
f_fem = np.sort(basis["freq_GHz"])
f_ex = solid3d.box_analytic_GHz(a, b, d, fem.EPS_OIL, 6.3)
f_ex = f_ex[f_ex >= fem.FMIN_OIL * 0.98]
n = min(len(f_fem), len(f_ex))
err = 100 * (f_fem[:n] - f_ex[:n]) / f_ex[:n]
out = dict(box_mm=[a, b, d], n_fem=len(f_fem), n_exact=len(f_ex), compared=n,
           median_abs_err_pct=float(np.median(np.abs(err))), max_abs_err_pct=float(np.max(np.abs(err))),
           fem_GHz=[round(float(x), 5) for x in f_fem], exact_GHz=[round(float(x), 5) for x in f_ex],
           solve_s=round(time.time() - t, 1), eigen_residual_max=basis["eigen_residual_max"])
(REPO / "checks" / "box_exact.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: out[k] for k in ("box_mm","n_fem","n_exact","compared","median_abs_err_pct","max_abs_err_pct","solve_s")}))
