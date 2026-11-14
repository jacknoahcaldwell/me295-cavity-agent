r"""Tier-2 self-consistency: an off-axis post must split the degenerate doublets of a body of
revolution, more for a bigger post, keep the fluid volume, pass the print audit, and give the
3D-zone score azimuthal information that the axisymmetric base lacks.
python -m checks.check_offaxis_post  ->  checks/offaxis_post.json"""
import json, sys, time
from pathlib import Path
import numpy as np
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO))
from cavity import fem, forecast, solid3d, trackability as trk

def run(spec, vol=150.0):
    solid, prof, posts, info, issues = solid3d.build(spec, vol)
    pts, dV = solid3d.sample_points(prof, posts)
    t = time.time()
    b = fem.solve_solid(solid, pts, dV, maxh_mm=5.0, order=2)
    ymid = 0.5 * (prof[:, 1].min() + prof[:, 1].max())
    f = np.sort(b["freq_GHz"]); f = f[(f >= 2) & (f <= 6)]
    gaps = np.diff(f) * 1e3
    s_ax = forecast.localization_score(b, ymid, zones="axial", diagnostics=False)
    s_3d = forecast.localization_score(b, ymid, zones="3d", diagnostics=True)
    return dict(spec=spec, build=info, print_issues=issues, solve_s=round(time.time() - t, 1),
                n_modes=len(f), n_pairs_within_1MHz=int((gaps < 1.0).sum()),
                smallest_gaps_MHz=[round(float(g), 3) for g in np.sort(gaps)[:8]],
                axial=dict(n_res=s_ax["n_resolvable"], dof=round(s_ax["dof"], 3)),
                zones3d=dict(n_res=s_3d["n_resolvable"], dof=round(s_3d["dof"], 3),
                             trackable=s_3d["n_trackable_windows"], windows=s_3d["n_windows"],
                             az1=s_3d["diagnostics"]["max_first_azimuthal_harmonic"]))

base = {"family": "frustum", "params": {"r_bot": 27.0, "r_top": 27.0}}
cases = {"axisymmetric": base}
for r in (2.5, 5.0):
    cases["offaxis_post_r%.1f" % r] = dict(base, features3d=[{"type": "offaxis_post", "end": "bottom",
                                          "r_center": 14.0, "angle_deg": 0.0, "post_r": r, "post_len": 35.0}])
cases["hanging_offaxis_post_r5.0"] = dict(base, features3d=[{"type": "offaxis_post", "end": "top",
                                          "r_center": 14.0, "angle_deg": 0.0, "post_r": 5.0, "post_len": 35.0}])
out = {}
for k, spec in cases.items():
    out[k] = run(spec); print(k, json.dumps({x: out[k][x] for x in ("print_issues","n_modes","n_pairs_within_1MHz","smallest_gaps_MHz","axial","zones3d","solve_s")}), flush=True)
(REPO / "checks" / "offaxis_post.json").write_text(json.dumps(out, indent=1))
