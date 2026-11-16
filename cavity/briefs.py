r"""briefs.py -- design briefs (the task definitions every arm is scored on).

Only the DEVELOPMENT brief D0 is fixed here.  Held-out briefs are drafted in
docs/briefs_draft.md and are NOT used during development (evaluation hygiene).
"""
BRIEFS = {
    "D0": dict(
        name="D0",
        description=("Printed (EOS M290) fluid cavity, fluid volume anywhere in 100-250 mL "
                     "(a design choice), usable modes 2-6 GHz with the cavity full of mineral "
                     "oil. Goal: localize heptane along the cavity axis."),
        # User allows 100-500 mL.  Capped at 250 mL for the 2026-11-13 overnight runs: a solve
        # takes ~25 min at 500 mL vs ~2.7 min at 300 mL on this 2-vCPU machine (see HANDOFF.md).
        volume_range_mL=(100.0, 250.0),
        zones="axial",
        max_length_mm=None,
        forbidden_features=[],
        solver_budget=20,
    ),
    # D1 (2026-11-15): scale-fair + probes.  Every design is solved at ONE reference volume, so
    # the score depends on shape only (D0 rewarded size: rank correlation of score with volume
    # +0.60 over 400 designs, and relative zones alone only brought it to +0.59, see
    # results/scale_bias.md).  The build volume (100-500 mL) is chosen afterwards by scaling.
    "D1": dict(
        name="D1",
        description=("Printed (EOS M290) fluid cavity, scored at a fixed reference fluid volume of "
                     "150 mL (shape only: the build volume, 100-500 mL, is chosen afterwards by "
                     "scaling). Usable modes 2-6 GHz with the cavity full of mineral oil, measured "
                     "in transmission between TWO probes whose placement is optimized for each "
                     "geometry. Goal: localize heptane along the cavity axis, in 24 slabs of equal "
                     "height relative to the cavity."),
        volume_mL=150.0,
        zones="axial_rel",
        n_rel=24,
        probes=2,
        max_length_mm=None,
        forbidden_features=[],
        solver_budget=20,
    ),
}


# D2 (2026-11-15): zone-free 3D localization.  Objective = percent of the fluid where a small
# heptane blob (radius = 10 % of the cavity's cube-root size) can be located to within its own
# radius in every direction with no confusable twin elsewhere (cavity/localize.py).  Every
# symmetry of the cavity creates twins, so the score rewards breaking symmetry: a body of
# revolution scores 0 (428 cached designs, results/blob_rescore.md).
BRIEFS["D2"] = dict(
    name="D2",
    description=("Printed (EOS M290) fluid cavity, scored at a fixed reference fluid volume of 150 mL "
                 "(shape only), usable modes 2-6 GHz with the cavity full of mineral oil, measured in "
                 "transmission between two probes whose placement is optimized for each geometry. Goal: "
                 "locate a small heptane blob ANYWHERE in the cavity in 3D. Objective = percent of the "
                 "fluid volume where a blob of radius 7% of the cavity size can be located to within its "
                 "own radius in every direction, with no other position giving the same frequency-shift "
                 "signature within 3x the line noise."),
    volume_mL=150.0,
    zones="axial_rel",
    n_rel=24,
    probes=2,
    objective="blob3d",
    blob_ell_frac=0.07,        # 10 % left no headroom (a hand-made loft already scored 77 %); 7 % -> 23 %
    max_length_mm=None,
    forbidden_features=[],
    solver_budget=20,
)


# D4 (2026-11-16): D2 with a bench-calibrated trackability model (cavity/trackability.py, LW).
# A sim-vs-measurement comparison on a printed cavity found that about half of the modes the
# 15 MHz rule calls trackable never gave a usable line: some are dark to the probes, and printed
# metal in oil has loaded Q ~250-450, so lines are 8-20 MHz wide and crowd each other.  D4 counts
# a window only if the probe pair sees it (peak transmission >= -20 dB) AND it sits >= 2 of its
# own linewidths from every other visible window.  Same geometry, solver and blob objective as
# D2, so every D2 solve is reused (rescored, not re-solved).
BRIEFS["D4"] = dict(BRIEFS["D2"], name="D4", track_model="linewidth", reuse_basis_from="D2",
                    description=BRIEFS["D2"]["description"] + (
                        " Trackability follows measured printed-cavity behaviour: a mode counts only if the "
                        "chosen probe pair actually sees it (peak transmission >= -20 dB, from the field "
                        "along each probe at its tip) and its line, about 10-20 MHz wide (loaded Q ~300), "
                        "is at least 2 linewidths from every other visible line."))


def brief_volume(spec, brief_name):
    """The fluid volume a spec is evaluated at.  Raises ValueError if it conflicts with the brief."""
    b = BRIEFS[brief_name]
    vol = spec.get("volume_mL")
    if "volume_range_mL" in b:
        lo, hi = b["volume_range_mL"]
        if not isinstance(vol, (int, float)) or not lo <= vol <= hi:
            raise ValueError("spec volume_mL must be a number in %g..%g mL for brief %s" % (lo, hi, brief_name))
        return float(vol)
    if vol is not None and abs(float(vol) - b["volume_mL"]) > 1e-6:
        raise ValueError("brief %s fixes the fluid volume at %g mL: leave volume_mL out of the spec"
                         % (brief_name, b["volume_mL"]))
    return float(b["volume_mL"])
