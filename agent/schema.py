r"""schema.py -- the agent's typed decision and its deterministic validator.

decision:
  "parameter"   the family is right, the optimizer needs new bounds (or more budget)
  "structural"  the family cannot reach a good design: propose a new/combined family
  "escalate"    the brief looks infeasible or contradictory: a human must decide
"""
from __future__ import annotations

from cavity import template as tpl

DEFICIENCIES = ["degenerate_or_clustered_modes", "untrackable_windows", "top_bottom_symmetry",
                "unsensed_axial_zones", "too_few_modes_in_band", "too_many_modes_in_band",
                "no_azimuthal_information", "probe_blind_windows", "symmetry_twins", "imprecise_regions", "other"]

DECISION_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["decision", "diagnosis", "targeted_deficiency", "rationale", "template", "bounds",
                 "binding_constraint", "proposed_relaxation", "best_eval_id", "expected_effect"],
    "properties": {
        "decision": {"type": "string", "enum": ["parameter", "structural", "escalate"]},
        "diagnosis": {"type": "string", "description": "What the tool diagnostics show, citing their numbers."},
        "targeted_deficiency": {"type": "string", "enum": DEFICIENCIES},
        "rationale": {"type": "string"},
        "template": {"type": ["object", "null"],
                     "description": "Design spec with free numbers as \"$name\" strings (null for escalate)."},
        "bounds": {"type": ["object", "null"], "description": "{name: [lo, hi]} for every $name."},
        "binding_constraint": {"type": ["string", "null"]},
        "proposed_relaxation": {"type": ["string", "null"]},
        "best_eval_id": {"type": ["string", "null"], "description": "eval_id of the best design found in this round."},
        "expected_effect": {"type": "string", "description": "Which diagnostic should change, and which way."},
    },
}


def structure(t):
    """What counts as the STRUCTURE of a template: family, number of loft sections or wall
    knots, and which features it carries."""
    p = t.get("params") or {}
    if isinstance(p.get("sections"), list):
        n = len(p["sections"])
    elif isinstance(p.get("knots"), list):
        n = len(p["knots"])
    else:
        n = None
    feats = tuple(sorted((f.get("type"), f.get("end"))
                         for f in (t.get("features") or []) + (t.get("features3d") or [])))
    return (t.get("family"), n, feats)


def validate_decision(d, base_template=None):
    """Deterministic checks.  Returns {"verdict": "PASS"|"FAIL", "errors": [...]}.
    base_template: the baseline's template (default: the plain frustum of briefs D0/D1)."""
    base = structure(base_template) if base_template else ("frustum", None, ())
    errs = []
    if not isinstance(d, dict):
        return dict(verdict="FAIL", errors=["decision must be a JSON object"])
    for k in DECISION_SCHEMA["required"]:
        if k not in d:
            errs.append("missing field: %s" % k)
    dec = d.get("decision")
    if dec not in ("parameter", "structural", "escalate"):
        errs.append("decision must be parameter | structural | escalate")
    if d.get("targeted_deficiency") not in DEFICIENCIES:
        errs.append("targeted_deficiency must be one of %s" % DEFICIENCIES)
    for k in ("diagnosis", "rationale", "expected_effect"):
        if not (isinstance(d.get(k), str) and len(d[k].strip()) >= 20):
            errs.append("%s must be a substantive string (>= 20 chars)" % k)
    if dec in ("parameter", "structural"):
        t, b = d.get("template"), d.get("bounds")
        if not isinstance(t, dict) or not isinstance(b, dict):
            errs.append("%s decision needs a template object and a bounds object" % dec)
        else:
            errs += ["template: " + p for p in tpl.check(t, b)]
            if dec == "structural" and structure(t) == base:
                errs.append("a structural decision must change the structure (family, number of sections/knots, "
                            "or features); the baseline structure is %s" % (base,))
            if dec == "parameter" and structure(t) != base:
                errs.append("a parameter decision keeps the baseline structure %s (only numbers and bounds change)"
                            % (base,))
    if dec == "escalate":
        if not (isinstance(d.get("binding_constraint"), str) and d["binding_constraint"].strip()):
            errs.append("escalate needs binding_constraint")
        if not (isinstance(d.get("proposed_relaxation"), str) and d["proposed_relaxation"].strip()):
            errs.append("escalate needs proposed_relaxation (minimal change + predicted gain)")
    return dict(verdict="FAIL" if errs else "PASS", errors=errs)
