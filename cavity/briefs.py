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
