r"""dk.py -- the agent's tool for the free exploration brief (./dk in its workspace).

    ./dk status                                   budget, best design, one line per structure tried
    ./dk check --spec '<design>'                  FREE: build + print check, with reasons and locations
    ./dk try --spec '<design>' --climb N          1 + N calls: solve the design, then hill-climb its numbers
    ./dk climb --eval-id <id> --calls N           N calls: hill-climb a design already solved
    ./dk show --eval-id <id>                      FREE: full output of a design of this round
    ./dk validate --decision '<decision JSON>'    FREE: checks the final decision
  try / climb take  --free 'body.terms,metal[0]'  to move only those numbers (names as `check` lists them)

Every command prints exactly one JSON object.  State lives in the round's ledger
(<round>/ledger.json, saved after every evaluation), so a command that is cut off loses nothing
that was solved.  The evaluator, the charging rule and the hill climb are freeform/search.py.
No model, no network; the round folder comes from DK_ROUND.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from freeform import decision as decision_mod                    # noqa: E402
from freeform import search, spec as spec_mod                    # noqa: E402

ROUND = Path(os.environ.get("DK_ROUND", HERE / "runs" / "_adhoc"))
MAX_CLIMB = 60
FREE_TIMEOUT_S = 300
REAL = sys.stdout


def dumps(obj):
    """JSON with one line per top-level key (and per row of the long lists): short enough to read."""
    if not isinstance(obj, dict):
        return json.dumps(obj, default=str)
    lines = []
    for k, v in obj.items():
        if isinstance(v, list) and v and all(isinstance(x, dict) for x in v):
            lines.append(' %s: [\n  %s]' % (json.dumps(k), ",\n  ".join(json.dumps(x, default=str) for x in v)))
        elif isinstance(v, dict) and len(json.dumps(v, default=str)) > 400:
            lines.append(' %s: {\n  %s}' % (json.dumps(k), ",\n  ".join("%s: %s" % (json.dumps(a), json.dumps(b, default=str)) for a, b in v.items())))
        else:
            lines.append(" %s: %s" % (json.dumps(k), json.dumps(v, default=str)))
    return "{\n" + ",\n".join(lines) + "\n}"


def watchdog(seconds, what):
    def fire():
        REAL.write(dumps(dict(ok=False, charged=0, error="%s did not answer in %d s and was ended; nothing was charged" % (what, seconds))) + "\n")
        REAL.flush()
        os._exit(0)
    t = threading.Timer(seconds, fire)
    t.daemon = True
    t.start()
    return t


def _ledger():
    p = ROUND / "ledger.json"
    if not p.exists():
        raise RuntimeError("no round at %s (DK_ROUND)" % ROUND)
    return json.loads(p.read_text())


def _save(led):
    tmp = ROUND / "ledger.json.part"
    tmp.write_text(json.dumps(led, indent=1))
    tmp.replace(ROUND / "ledger.json")


class LedgerSearch(search.Search):
    """A Search that lives in the round's ledger."""

    def __init__(self, led, by="agent"):
        super().__init__(ROUND.name, ROUND, led["budget"], led["seed"], cache=led.get("cache"))
        self.led, self.by = led, by
        self.rng = __import__("numpy").random.default_rng([int(led["seed"]), 1000 + int(led["n_cmd"])])
        self.history = led["history"]
        self.seen = {json.dumps(h["spec"], sort_keys=True) for h in self.history}
        self.charged = sum(1 for h in self.history if h["charged"])
        self.free_fails = sum(1 for h in self.history if not h["charged"])
        ys = [h["dof"] or 0.0 for h in self.history]
        if ys:
            i = max(range(len(ys)), key=lambda k: ys[k])
            fam = search.Family(self.history[i]["spec"])
            self.best = dict(fam=fam, x=fam.x0, y=ys[i], res=None)

    def evaluate(self, fam, x, **meta):
        out = super().evaluate(fam, x, cmd=self.led["n_cmd"], by=self.by, **meta)
        self.led.update(used=self.charged, free_fails=self.free_fails)
        _save(self.led)
        return out


def _cached(eval_id, led):
    from freeform import evaluate as fe
    p = Path(led.get("cache") or fe.CACHE_DIR) / ("%s.json" % eval_id)
    return json.loads(p.read_text()) if p.exists() else None


def _summary(res):
    keep = ("ok", "reason", "failed_stage", "eval_id", "build", "printable", "print_issues", "print_check", "freq_GHz", "score",
            "diagnostics", "solver", "seconds")
    return {k: res.get(k) for k in keep if res.get(k) is not None or k in ("ok", "eval_id")}


def _row(h):
    return dict(call=h["call"], charged=h["charged"], phase=h.get("phase"), eval_id=h.get("eval_id"), ok=h["ok"], objective=h["dof"],
                nominal=h.get("nominal"), tracked_lines=h.get("n_trackable"), kept=h.get("accepted"), unknowns=h.get("n_dofs"),
                seconds=h.get("seconds"), reason=h.get("reason"))


def _budget(led):
    from freeform import evaluate as fe
    used = sum(1 for h in led["history"] if h["charged"])
    ff = sum(1 for h in led["history"] if not h["charged"])
    return dict(total=led["budget"], used=used, remaining=led["budget"] - used,
                uncharged_failures=dict(used=ff, left=max(0, int(fe.BRIEF["free_fails"]) - ff)))


def _round_best(led):
    H = [h for h in led["history"] if h["dof"] is not None]
    if not H:
        return None
    b = max(H, key=lambda h: h["dof"])
    return dict(eval_id=b["eval_id"], objective=b["dof"], nominal=b.get("nominal"), structure=b.get("structure"), call=b["call"])


def _find(led, eval_id):
    for h in led["history"]:
        if h.get("eval_id") == eval_id and h["dof"] is not None:
            return h
    raise ValueError("no solved design with eval_id %r in this round (see ./dk status)" % (eval_id,))


def _free(a):
    return [x for x in (getattr(a, "free", None) or "").split(",") if x.strip()] or None


def _spec(a):
    try:
        s = json.loads(a.spec)
    except (TypeError, ValueError) as e:
        raise ValueError("--spec is not JSON: %s" % e)
    return search.canonical(s)                                    # range-checked, rounded


def cmd_status(a):
    led = _ledger()
    st = {}
    for h in led["history"]:
        s = st.setdefault(h.get("structure"), dict(structure=h.get("structure"), calls=0, uncharged_failures=0, solved=0,
                                                   best_objective=None, best_eval_id=None))
        s["calls"] += int(h["charged"]); s["uncharged_failures"] += int(not h["charged"])
        if h["dof"] is not None:
            s["solved"] += 1
            if s["best_objective"] is None or h["dof"] > s["best_objective"]:
                s["best_objective"], s["best_eval_id"] = h["dof"], h["eval_id"]
    return dict(ok=True, charged=0, budget=_budget(led), best=_round_best(led), structures_tried=list(st.values()),
                last_calls=[_row(h) for h in led["history"][-8:]])


def cmd_check(a):
    spec = _spec(a)
    fam = search.Family(spec, free=_free(a))
    ok, issues, stats, info = search.printable(spec)
    return dict(ok=ok, charged=0, printable=ok, print_issues=issues, print_check=stats, build=info, structure=fam.structure,
                numbers=dict(count=fam.n, moved_by_a_climb=[n for n, f in zip(fam.names, fam.free) if f][:80]))


def _climb_out(S, led, rows0, extra):
    rows = led["history"][rows0:]
    solved = [h for h in rows if h["dof"] is not None]
    best = max(solved, key=lambda h: h["dof"]) if solved else None
    res = _cached(best["eval_id"], led) if best else None
    return dict(ok=bool(solved), charged=sum(1 for h in rows if h["charged"]), calls=[_row(h) for h in rows],
                best_of_this_command=_summary(res) if res else None, round_best=_round_best(led), budget=_budget(led), **extra)


def cmd_try(a):
    led = _ledger()
    spec = _spec(a)
    n = int(a.climb or 0)
    if not 0 <= n <= MAX_CLIMB:
        raise ValueError("--climb is 0..%d" % MAX_CLIMB)
    b = _budget(led)
    if 1 + n > b["remaining"]:
        raise ValueError("this needs %d calls and %d are left" % (1 + n, b["remaining"]))
    fam = search.Family(spec, free=_free(a))
    ok, issues, stats, info = search.printable(spec)
    if not ok:
        return dict(ok=False, charged=0, error="the design does not pass the print check; nothing was solved or charged",
                    print_issues=issues, print_check=stats, build=info, budget=b)
    S = LedgerSearch(led)
    rows0 = len(led["history"])
    y, res, paid = S.evaluate(fam, fam.x0, phase="propose")
    note = None
    if res.get("ok") and n:
        search.climb(S, fam, fam.x0, y, n)
    elif n:
        note = "the proposed design failed, so the hill climb was not started and its %d calls are kept" % n
    led["n_cmd"] += 1
    _save(led)
    return _climb_out(S, led, rows0, dict(proposed=_row(led["history"][rows0]), note=note))


def cmd_climb(a):
    led = _ledger()
    h = _find(led, a.eval_id)
    n = int(a.calls)
    b = _budget(led)
    if not 1 <= n <= MAX_CLIMB:
        raise ValueError("--calls is 1..%d" % MAX_CLIMB)
    if n > b["remaining"]:
        raise ValueError("this needs %d calls and %d are left" % (n, b["remaining"]))
    fam = search.Family(h["spec"], free=_free(a))
    S = LedgerSearch(led)
    rows0 = len(led["history"])
    search.climb(S, fam, fam.x0, h["dof"], n)
    led["n_cmd"] += 1
    _save(led)
    return _climb_out(S, led, rows0, dict(started_from=dict(eval_id=h["eval_id"], objective=h["dof"])))


def cmd_show(a):
    led = _ledger()
    h = _find(led, a.eval_id)
    res = _cached(h["eval_id"], led)
    if res is None:
        raise ValueError("the result of %s is not in the cache" % a.eval_id)
    out = dict(_summary(res), charged=0, design_as_written=h["spec"], structure=h.get("structure"))
    return dict(ok=out.pop("ok"), **out)


def cmd_validate(a):
    led = _ledger()
    try:
        d = json.loads(a.decision)
    except (TypeError, ValueError) as e:
        raise ValueError("--decision is not JSON: %s" % e)
    return dict(ok=True, charged=0, **decision_mod.validate(d, led["history"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    p = sub.add_parser("check"); p.add_argument("--spec", required=True); p.add_argument("--free", default=None)
    p = sub.add_parser("try"); p.add_argument("--spec", required=True); p.add_argument("--climb", type=int, default=0)
    p.add_argument("--free", default=None)
    p = sub.add_parser("climb"); p.add_argument("--eval-id", required=True); p.add_argument("--calls", type=int, required=True)
    p.add_argument("--free", default=None)
    p = sub.add_parser("show"); p.add_argument("--eval-id", required=True)
    p = sub.add_parser("validate"); p.add_argument("--decision", required=True)
    a = ap.parse_args()
    free_cmd = a.cmd in ("status", "check", "show", "validate")
    if free_cmd:
        watchdog(FREE_TIMEOUT_S, "./dk " + a.cmd)
    ROUND.mkdir(parents=True, exist_ok=True)
    log = open(ROUND / "dk.log", "a", encoding="utf-8")
    log.write("== %s  %s\n" % (time.strftime("%m-%d %H:%M:%S"), " ".join(sys.argv[1:])[:4000])); log.flush()
    sys.stdout = log                                              # progress lines go to the log; one JSON object to the caller
    try:
        out = globals()["cmd_" + a.cmd](a)
        if free_cmd:
            try:
                led = _ledger()
                led.setdefault("free_cmds", {})[a.cmd] = led["free_cmds"].get(a.cmd, 0) + 1
                _save(led)
            except RuntimeError:
                pass
    except (ValueError, RuntimeError) as e:
        out = dict(ok=False, charged=0, error=str(e))
    REAL.write(dumps(out) + "\n")
    REAL.flush()


if __name__ == "__main__":
    main()
