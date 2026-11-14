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
}
