r"""decision.py -- what the exploring agent hands back, and the deterministic check of it.

The exploration has no opponent and no target score.  Its result is a GALLERY: up to six
structurally different concepts the agent tried, each tied to a design that was really solved in
this round, with what the solver said about it.
"""
from __future__ import annotations

DECISION_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["decision", "summary", "concepts", "best_eval_id", "lessons"],
    "properties": {
        "decision": {"type": "string", "enum": ["deliver"]},
        "summary": {"type": "string", "description": "What was explored and what came of it, with numbers from the tool."},
        "concepts": {
            "type": "array", "minItems": 1, "maxItems": 6,
            "items": {
                "type": "object", "additionalProperties": False,
                "required": ["eval_id", "name", "idea", "evidence"],
                "properties": {
                    "eval_id": {"type": "string", "description": "The best solved design of this concept (from this round)."},
                    "name": {"type": "string", "description": "A short name for the concept."},
                    "idea": {"type": "string", "description": "The physical idea: what the shape is meant to do to the modes."},
                    "evidence": {"type": "string", "description": "What the tool returned for it: objective, tracked lines, twins, blind regions."},
                },
            },
        },
        "best_eval_id": {"type": "string", "description": "The round's best design (./dk status)."},
        "lessons": {"type": "string", "description": "What worked, what did not, and what you would try next."},
    },
}


def _text(v, n=20):
    return isinstance(v, str) and len(v.strip()) >= n


def validate(d, history):
    """{"verdict": "PASS" | "FAIL", "errors": [...]}: the decision against the round's history."""
    errs = []
    if not isinstance(d, dict):
        return dict(verdict="FAIL", errors=["the decision is not a JSON object"])
    solved = {h["eval_id"]: h for h in history if h.get("dof") is not None and h.get("eval_id")}
    if d.get("decision") != "deliver":
        errs.append("decision must be \"deliver\"")
    for k in ("summary", "lessons"):
        if not _text(d.get(k), 40):
            errs.append("%s must be a substantive string (>= 40 chars)" % k)
    cs = d.get("concepts")
    if not isinstance(cs, list) or not 1 <= len(cs) <= 6:
        errs.append("concepts must be a list of 1 to 6 entries")
        cs = []
    seen = set()
    for i, c in enumerate(cs, 1):
        if not isinstance(c, dict):
            errs.append("concept %d is not an object" % i)
            continue
        e = c.get("eval_id")
        if e not in solved:
            errs.append("concept %d: eval_id %r is not a solved design of this round" % (i, e))
        elif e in seen:
            errs.append("concept %d: eval_id %s is listed twice" % (i, e))
        seen.add(e)
        if not _text(c.get("name"), 3):
            errs.append("concept %d: name is missing" % i)
        for k in ("idea", "evidence"):
            if not _text(c.get(k)):
                errs.append("concept %d: %s must be a substantive string (>= 20 chars)" % (i, k))
    structures = {solved[c["eval_id"]].get("structure") for c in cs if isinstance(c, dict) and c.get("eval_id") in solved}
    if len(cs) > 1 and len(structures) < len([c for c in cs if isinstance(c, dict) and c.get("eval_id") in solved]):
        errs.append("two concepts have the same structure (%d structures for %d concepts): a concept is a different "
                    "structure, not a re-tuned copy" % (len(structures), len(cs)))
    bodies = {(solved[c["eval_id"]].get("structure") or "").split(" + ")[0] for c in cs if isinstance(c, dict) and c.get("eval_id") in solved}
    n_ok = len([c for c in cs if isinstance(c, dict) and c.get("eval_id") in solved])
    if n_ok > 1 and len(bodies) < (n_ok + 1) // 2:
        errs.append("the %d concepts have only %d different bodies (the part of the structure before the '+'); at least %d must "
                    "differ: this exploration is about the body as much as about the metal" % (n_ok, len(bodies), (n_ok + 1) // 2))
    if solved:
        best = max(solved.values(), key=lambda h: h["dof"])
        if d.get("best_eval_id") != best["eval_id"]:
            errs.append("best_eval_id must be the round's best design, %s (objective %.3f)" % (best["eval_id"], best["dof"]))
    else:
        errs.append("no design of this round was solved")
    return dict(verdict="PASS" if not errs else "FAIL", errors=errs)
