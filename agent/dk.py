r"""dk.py -- the design-kit command line the agent uses (every number comes from here).

All commands print one JSON object.  The agent never computes a frequency or a score.

  check     --spec JSON                 build + print audit, NO solver call (free)
  evaluate  --spec JSON                 one solver call: modes, score, diagnostics (charged 1)
  optimize  --template JSON --bounds JSON --budget N [--seed S]
                                        Bayesian optimization over a parameterised family
                                        (charged N; the same optimizer the baselines use)
  status                                budget used / remaining, best design so far
  validate  --decision JSON             schema + consistency check of a decision (free)

The round directory (env DK_ROUND, set by the harness) holds the budget ledger.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from cavity import solid3d, template as tpl                   # noqa: E402
from cavity.evaluate import evaluate                          # noqa: E402
from cavity.forecast import objective                         # noqa: E402
from agent.schema import validate_decision                    # noqa: E402

ROUND = Path(os.environ.get("DK_ROUND", REPO / "runs" / "_adhoc"))
LEDGER = ROUND / "ledger.json"


def _ledger():
    if LEDGER.exists():
        return json.loads(LEDGER.read_text())
    return dict(brief="D0", budget=0, used=0, evals=[])


def _save(led):
    ROUND.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(json.dumps(led, indent=1))


def _parse(s, what):
    try:
        return json.loads(s)
    except json.JSONDecodeError as e:
        _out(dict(ok=False, error="%s is not valid JSON: %s" % (what, e)))
        sys.exit(0)


def _out(obj):
    print(json.dumps(obj, indent=1))


def _brief_volume(led, spec):
    from cavity.briefs import brief_volume
    return brief_volume(spec, led["brief"])           # raises ValueError on a conflict


def cmd_check(a):
    led = _ledger()
    spec = _parse(a.spec, "--spec")
    try:
        vol = _brief_volume(led, spec)
        if not isinstance(vol, (int, float)):
            raise ValueError("spec needs a numeric volume_mL")
        from cavity.briefs import print_rules
        prof, posts, info, issues = solid3d.audit(spec, float(vol), rules=print_rules(led["brief"]))
    except (ValueError, KeyError, TypeError) as e:
        return _out(dict(ok=False, stage="build", reason=str(e), charged=0))
    _out(dict(ok=not issues, stage="audit", printable=not issues, print_issues=issues, build=info,
              n_offaxis_posts=len(posts),
              profile=(None if hasattr(prof, "sections") else [[round(float(r), 3), round(float(y), 3)] for r, y in prof]),
              charged=0))


def _charge(led, n):
    if led["used"] + n > led["budget"]:
        _out(dict(ok=False, error="budget exceeded: used %d of %d, request %d"
                  % (led["used"], led["budget"], n)))
        sys.exit(0)


SCALAR = os.environ.get("DK_SCALAR") == "1"     # ablation: the agent sees only the scalar score


def _brief_summary(res):
    keep = ("ok", "reason", "eval_id", "spec", "build", "printable", "print_issues", "freq_GHz",
            "score", "diagnostics", "seconds", "cached")
    out = {k: res.get(k) for k in keep if k in res}
    if SCALAR:
        out.pop("diagnostics", None); out.pop("freq_GHz", None)
        if isinstance(out.get("score"), dict):
            out["score"] = {k: out["score"].get(k) for k in ("objective", "dof", "n_resolvable")
                            if k in out["score"]}
    return out


def cmd_evaluate(a):
    led = _ledger()
    spec = _parse(a.spec, "--spec")
    _charge(led, 1)
    res = evaluate(spec, led["brief"], log_path=ROUND / "evals.jsonl", run_tag=ROUND.name)
    if res.get("solver_called") or res.get("cached"):
        led["used"] += 1
    led["evals"].append(dict(eval_id=res.get("eval_id"), spec=spec, ok=res.get("ok"),
                             dof=objective(res.get("score")) if res.get("ok") else None,
                             n_resolvable=(res.get("score") or {}).get("n_resolvable"), via="evaluate"))
    _save(led)
    out = _brief_summary(res)
    out["budget"] = dict(used=led["used"], total=led["budget"])
    _out(out)


def cmd_optimize(a):
    from baselines.run_baseline import optimize
    led = _ledger()
    template, bounds = _parse(a.template, "--template"), _parse(a.bounds, "--bounds")
    probs = tpl.check(template, bounds)
    if probs:
        return _out(dict(ok=False, error="; ".join(probs), charged=0))
    try:                                             # a volume knob the brief does not allow
        from cavity.briefs import brief_volume
        brief_volume(tpl.instantiate(template, bounds, [0.5] * len(tpl.free_names(template))), led["brief"])
    except ValueError as e:
        return _out(dict(ok=False, error=str(e), charged=0))
    n = int(a.budget)
    if n < 1:
        return _out(dict(ok=False, error="budget must be >= 1", charged=0))
    _charge(led, n)
    try:
        s = optimize(template, bounds, led["brief"], n, int(a.seed), mode="bo", n_init=min(6, n),
                     run_id="%s_opt%d" % (ROUND.name, len(led.get("optimizations", []))),
                     out_dir=ROUND / ("opt%d" % len(led.get("optimizations", []))), verbose=False)
    except (ValueError, RuntimeError) as e:
        return _out(dict(ok=False, error=str(e), charged=0))
    led["used"] += len(s["history"])
    led.setdefault("optimizations", []).append(dict(template=template, bounds=bounds, budget=n,
                                                   best_dof=s["best_dof"], best=s["best"]))
    for h in s["history"]:
        led["evals"].append(dict(eval_id=h["eval_id"], spec=h["spec"], ok=h["ok"], dof=h["dof"],
                                 n_resolvable=h["n_resolvable"], via="optimize"))
    _save(led)
    best = evaluate(s["best"]["spec"], led["brief"])            # cached: free, gives diagnostics
    _out(dict(ok=True, charged=len(s["history"]), budget=dict(used=led["used"], total=led["budget"]),
              best_so_far=[round(v, 3) for v in s["best_so_far"]],
              n_failed=sum(1 for h in s["history"] if not h["ok"]),
              best=_brief_summary(best)))


def cmd_status(a):
    led = _ledger()
    ok = [e for e in led["evals"] if e.get("ok")]
    best = max(ok, key=lambda e: e["dof"] or 0) if ok else None
    _out(dict(brief=led["brief"], budget=dict(used=led["used"], total=led["budget"],
                                               remaining=led["budget"] - led["used"]),
              n_evals=len(led["evals"]), best=best))


def cmd_validate(a):
    _out(validate_decision(_parse(a.decision, "--decision"), _ledger().get("base_template")))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.add_argument("--spec", required=True); p.set_defaults(f=cmd_check)
    p = sub.add_parser("evaluate"); p.add_argument("--spec", required=True); p.set_defaults(f=cmd_evaluate)
    p = sub.add_parser("optimize"); p.add_argument("--template", required=True)
    p.add_argument("--bounds", required=True); p.add_argument("--budget", required=True)
    p.add_argument("--seed", default="0"); p.set_defaults(f=cmd_optimize)
    p = sub.add_parser("status"); p.set_defaults(f=cmd_status)
    p = sub.add_parser("validate"); p.add_argument("--decision", required=True); p.set_defaults(f=cmd_validate)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
