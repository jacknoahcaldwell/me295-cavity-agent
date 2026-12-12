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


# D5 (2026-12-01): D4 with the pin STRUCTURE free.  D4's three-pin family fixes the number of pins and
# which end each one grows from; here a design has 1-6 off-axis pins, each standing or hanging.  Same
# solver, score and trackability model as D4.  Three things differ, all declared here so that every
# arm (agent or not) gets the same rules:
#   * print_rules: up to 6 pins; pin length <= 10 diameters (a long thin pin is a print and a
#     vibration risk, and D4 had no such limit); a standing and a hanging pin that overlap in plan
#     keep 5 mm between their tips (D4: 2 mm, a gap narrower than one mesh cell);
#   * max_dofs_3d: the mesh cap is 330k unknowns instead of 260k, because designs with 5-6 pins mesh
#     to 220-300k (feasibility probe, 2026-11-30).  About 11 GB per solve at the cap: lab desktop only;
#   * nothing is reused from the D2/D4 cache (the cap differs, so a cached "mesh too large" would be wrong).
BRIEFS["D5"] = dict(BRIEFS["D4"], name="D5", reuse_basis_from=None, solver_budget=48,
                    print_rules=dict(max_posts=6, max_aspect=10.0, facing_gap_mm=5.0),
                    max_dofs_3d=330000,
                    description=BRIEFS["D4"]["description"] + (
                        " The body is a frustum with 1 to 6 off-axis pins, each standing on the floor or "
                        "hanging from the ceiling; a pin is at most 10 diameters long, and a standing and a "
                        "hanging pin that overlap in plan keep 5 mm between their tips."))


# D6 (2026-12-02): the OPEN vocabulary.  D5 left one structural choice (which end each axis-parallel
# pin grows from).  Here a design is a revolved base plus up to 8 free metal primitives (rod, plate,
# cut, bump: cavity/open3d.py), checked as a shape by a voxel print check (cavity/printcheck.py)
# instead of per-feature rules.  Same solver, score and trackability model as D4/D5.  Declared
# differences, the same for every arm:
#   * print_rules: the generic check's thresholds (2 mm minimum fluid gap, down-facing patches up to
#     30 mm2 accepted, added metal at most 35 % of the fluid) and rod free length <= 10 diameters;
#   * rod tips are rounded, so the sharp 45 deg tip cone of the D0-D5 hanging pin (the cause of the
#     D5 "Meshing failed" results, found 2026-12-02) does not exist here;
#   * mesh_retries: after a mesher failure the primitives are moved by 0.03 mm and meshed again, up
#     to 4 times; the result records which nudge was solved;
#   * max_dofs_3d: 400k unknowns (about 17 GB per solve: lab desktop only);
#   * cache_fields: the cache also keeps the E and H vectors on half of the sample points (float16,
#     about 3.5 MB per design), which cavity/predict.py needs;
#   * nothing is reused from an earlier brief's cache;
#   * jitter: the OBJECTIVE is the mean score over 16 draws of 0.2 % rms frequency error per mode
#     with the probe pair kept (cavity/robust.py), computed at evaluation time with no extra solve;
#     the nominal score is kept as score["objective_nominal"].  D4/D5 showed that the nominal score
#     can be gained by line spacing that does not survive on the bench;
#   * exact_lattice: the blob score indexes its grid from the grid's own corner (cavity/localize.py:
#     the earlier indexing collapses for bodies whose end radii differ by exactly 2, 6, 10 ... mm);
#   * free_fails: a design that fails BEFORE the eigen solve starts (mesher failure after the
#     retries, mesh over the cap, mesher crash) is not charged, for the first 20 such designs of a
#     run; in D5 they cost a full call and returned in 0.2 s.
BRIEFS["D6"] = dict(BRIEFS["D4"], name="D6", reuse_basis_from=None, solver_budget=48, open_vocab=True,
                    jitter=dict(sigma=0.002, draws=16, seed=0), exact_lattice=True, free_fails=20,
                    print_rules=dict(max_prims=8, max_aspect=10.0, min_gap_mm=2.0, max_start_mm2=30.0,
                                     max_metal_frac=0.35),
                    mesh_retries=4, max_dofs_3d=400000, cache_fields=True,
                    description=BRIEFS["D4"]["description"] + (
                        " The body is a revolved base (frustum or wall) with up to 8 metal primitives placed "
                        "freely inside it: rods at any tilt, plates, plane cuts and bumps. The shape as a whole "
                        "must print: connected fluid with a passage at least 2 mm wide from port to port, no "
                        "trapped pockets, no fluid gaps under 2 mm, all metal attached, and no down-facing "
                        "surface shallower than 45 degrees larger than 30 mm2."))


def print_rules(brief_name):
    """The brief's extra print rules for solid3d.audit (None for D0-D4)."""
    return BRIEFS[brief_name].get("print_rules")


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
