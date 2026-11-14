r"""briefs.py -- design briefs (the task definitions every arm is scored on).

Only the DEVELOPMENT brief D0 is fixed here.  Held-out briefs are drafted in
docs/briefs_draft.md and are NOT used during development (evaluation hygiene).
"""
BRIEFS = {
    "D0": dict(
        name="D0",
        description=("Printed (EOS M290) fluid cavity, fluid volume anywhere in 100-500 mL "
                     "(a design choice), usable modes 2-6 GHz with the cavity full of mineral "
                     "oil. Goal: localize heptane along the cavity axis."),
        volume_range_mL=(100.0, 500.0),
        zones="axial",
        max_length_mm=None,
        forbidden_features=[],
        solver_budget=20,
    ),
}
