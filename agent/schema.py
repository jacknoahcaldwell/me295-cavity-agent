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


# ----------------------------------------------------------------------------- brief D5
# In D5 the agent does not hand over a template: it PROPOSES pin structures during the round (the
# harness tunes the numbers by hill climb), and returns what it proposed, why, and what came of it.
D5_DEFICIENCIES = ["symmetry_twins", "blind_sector_or_height", "dark_windows", "crowded_windows",
                   "too_few_windows", "imprecise_regions", "mesh_or_print_failure", "other"]

DECISION_SCHEMA_D5 = {
    "type": "object",
    "additionalProperties": False,
    "required": ["decision", "diagnosis", "proposals", "best_eval_id", "final_assessment",
                 "binding_constraint", "proposed_relaxation"],
    "properties": {
        "decision": {"type": "string", "enum": ["deliver", "escalate"]},
        "diagnosis": {"type": "string", "description": "What the tool diagnostics showed during the round, citing their numbers."},
        "proposals": {
            "type": "array", "minItems": 1,
            "description": "Every pin structure you proposed, in order.",
            "items": {
                "type": "object", "additionalProperties": False,
                "required": ["ends", "targeted_deficiency", "rationale", "outcome"],
                "properties": {
                    "ends": {"type": "array", "items": {"type": "string", "enum": ["bottom", "top"]},
                             "description": "One entry per pin: bottom = standing, top = hanging."},
                    "targeted_deficiency": {"type": "string", "enum": D5_DEFICIENCIES},
                    "rationale": {"type": "string", "description": "Why this structure, from which diagnostic."},
                    "outcome": {"type": "string", "description": "Best score it reached and what changed in the diagnostics."},
                },
            },
        },
        "best_eval_id": {"type": ["string", "null"], "description": "eval_id of the best design of the round."},
        "final_assessment": {"type": "string", "description": "What still limits the best design."},
        "binding_constraint": {"type": ["string", "null"]},
        "proposed_relaxation": {"type": ["string", "null"]},
    },
}


def validate_decision_d5(d, history, max_pins=6):
    """Deterministic checks of a D5 decision against the round's own evaluation history
    (a list of dicts with eval_id, ends, ok, dof).  Returns {"verdict", "errors"}."""
    errs = []
    if not isinstance(d, dict):
        return dict(verdict="FAIL", errors=["decision must be a JSON object"])
    for k in DECISION_SCHEMA_D5["required"]:
        if k not in d:
            errs.append("missing field: %s" % k)
    dec = d.get("decision")
    if dec not in ("deliver", "escalate"):
        errs.append("decision must be deliver | escalate")
    for k in ("diagnosis", "final_assessment"):
        if not (isinstance(d.get(k), str) and len(d[k].strip()) >= 20):
            errs.append("%s must be a substantive string (>= 20 chars)" % k)
    tried = {tuple(sorted(h.get("ends") or [])) for h in history}
    props = d.get("proposals")
    if not isinstance(props, list) or not props:
        errs.append("proposals must list at least one structure")
    else:
        for i, p in enumerate(props):
            ends = p.get("ends") if isinstance(p, dict) else None
            if not (isinstance(ends, list) and 1 <= len(ends) <= max_pins and all(e in ("bottom", "top") for e in ends)):
                errs.append("proposal %d: ends must be 1-%d entries of \"bottom\" / \"top\"" % (i + 1, max_pins))
                continue
            if tuple(sorted(ends)) not in tried:
                errs.append("proposal %d: no design with this structure (%d standing, %d hanging) was evaluated "
                            "in this round" % (i + 1, ends.count("bottom"), ends.count("top")))
            if p.get("targeted_deficiency") not in D5_DEFICIENCIES:
                errs.append("proposal %d: targeted_deficiency must be one of %s" % (i + 1, D5_DEFICIENCIES))
            for k in ("rationale", "outcome"):
                if not (isinstance(p.get(k), str) and len(p[k].strip()) >= 20):
                    errs.append("proposal %d: %s must be a substantive string (>= 20 chars)" % (i + 1, k))
    ok = [h for h in history if h.get("ok") and h.get("dof") is not None]
    if dec == "deliver":
        if not ok:
            errs.append("deliver needs at least one solved design")
        elif d.get("best_eval_id") not in {h["eval_id"] for h in ok if h["dof"] >= max(x["dof"] for x in ok) - 1e-9}:
            errs.append("best_eval_id must be the eval_id of the best solved design of this round (./dk status)")
    if dec == "escalate":
        if not (isinstance(d.get("binding_constraint"), str) and d["binding_constraint"].strip()):
            errs.append("escalate needs binding_constraint")
        if not (isinstance(d.get("proposed_relaxation"), str) and d["proposed_relaxation"].strip()):
            errs.append("escalate needs proposed_relaxation (minimal change + predicted gain)")
    return dict(verdict="FAIL" if errs else "PASS", errors=errs)


DECISION_SCHEMA_D6 = {
    "type": "object",
    "additionalProperties": False,
    "required": ["decision", "diagnosis", "proposals", "best_eval_id", "final_assessment",
                 "binding_constraint", "proposed_relaxation"],
    "properties": {
        "decision": {"type": "string", "enum": ["deliver", "escalate"]},
        "diagnosis": {"type": "string", "description": "What the tool diagnostics showed during the round, citing their numbers."},
        "proposals": {
            "type": "array", "minItems": 1,
            "description": "Every structure you proposed, in order (one entry per structure, not per call).",
            "items": {
                "type": "object", "additionalProperties": False,
                "required": ["eval_id", "structure", "targeted_deficiency", "rationale", "outcome"],
                "properties": {
                    "eval_id": {"type": "string", "description": "eval_id of a design of this round that has this structure."},
                    "structure": {"type": "string", "description": "The structure in words: which primitives, where, what for."},
                    "targeted_deficiency": {"type": "string", "enum": D5_DEFICIENCIES},
                    "rationale": {"type": "string", "description": "Why this structure, from which diagnostic or prediction."},
                    "outcome": {"type": "string", "description": "Best score it reached and what changed in the diagnostics."},
                },
            },
        },
        "best_eval_id": {"type": ["string", "null"], "description": "eval_id of the best design of the round."},
        "final_assessment": {"type": "string", "description": "What still limits the best design."},
        "binding_constraint": {"type": ["string", "null"]},
        "proposed_relaxation": {"type": ["string", "null"]},
    },
}


def validate_decision_d6(d, history):
    """Deterministic checks of a D6 decision against the round's own evaluation history
    (a list of dicts with eval_id, ok, dof).  Returns {"verdict", "errors"}."""
    errs = []
    if not isinstance(d, dict):
        return dict(verdict="FAIL", errors=["decision must be a JSON object"])
    for k in DECISION_SCHEMA_D6["required"]:
        if k not in d:
            errs.append("missing field: %s" % k)
    dec = d.get("decision")
    if dec not in ("deliver", "escalate"):
        errs.append("decision must be deliver | escalate")
    for k in ("diagnosis", "final_assessment"):
        if not (isinstance(d.get(k), str) and len(d[k].strip()) >= 20):
            errs.append("%s must be a substantive string (>= 20 chars)" % k)
    ids = {h.get("eval_id") for h in history if h.get("eval_id")}
    props = d.get("proposals")
    if not isinstance(props, list) or not props:
        errs.append("proposals must list at least one structure")
    else:
        seen = set()
        for i, p in enumerate(props):
            if not isinstance(p, dict):
                errs.append("proposal %d: must be an object" % (i + 1))
                continue
            eid = p.get("eval_id")
            if eid not in ids:
                errs.append("proposal %d: eval_id %r is not a design evaluated in this round (./dk status)" % (i + 1, eid))
            elif eid in seen:
                errs.append("proposal %d: eval_id %s is listed twice (one entry per structure)" % (i + 1, eid))
            seen.add(eid)
            if p.get("targeted_deficiency") not in D5_DEFICIENCIES:
                errs.append("proposal %d: targeted_deficiency must be one of %s" % (i + 1, D5_DEFICIENCIES))
            for k in ("structure", "rationale", "outcome"):
                if not (isinstance(p.get(k), str) and len(p[k].strip()) >= 20):
                    errs.append("proposal %d: %s must be a substantive string (>= 20 chars)" % (i + 1, k))
    ok = [h for h in history if h.get("ok") and h.get("dof") is not None]
    if dec == "deliver":
        if not ok:
            errs.append("deliver needs at least one solved design")
        elif d.get("best_eval_id") not in {h["eval_id"] for h in ok if h["dof"] >= max(x["dof"] for x in ok) - 1e-9}:
            errs.append("best_eval_id must be the eval_id of the best solved design of this round (./dk status)")
    if dec == "escalate":
        if not (isinstance(d.get("binding_constraint"), str) and d["binding_constraint"].strip()):
            errs.append("escalate needs binding_constraint")
        if not (isinstance(d.get("proposed_relaxation"), str) and d["proposed_relaxation"].strip()):
            errs.append("escalate needs proposed_relaxation (minimal change + predicted gain)")
    return dict(verdict="FAIL" if errs else "PASS", errors=errs)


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
