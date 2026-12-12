r"""dk5.py -- the design-kit command line for brief D5 (the agent proposes pin structures).

All commands print one JSON object.  The agent chooses STRUCTURE (how many pins, standing or
hanging, roughly where); the numbers are tuned by the harness's hill climb.  Every charged call
goes through the same evaluator and the same hill climb the no-agent arms use
(baselines/varpins.py), so the comparison is at equal solver budget by construction.

  status                                   budget, best design, one line per structure tried
  check    --spec JSON                     build + print audit, no solver call (free)
  try      --spec JSON [--climb N]         1 + N calls: solve this layout, then hill-climb its numbers
  sample   --ends bottom,top,.. --n K      K calls: K random printable layouts of one structure
  climb    --eval-id ID --calls N          N calls: hill-climb the numbers of a design already solved
  show     --eval-id ID                    full output of a design solved in this round (free)
  validate --decision JSON                 check the final decision (free)

The round directory (env DK_ROUND, set by the harness) holds the budget ledger.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import baselines.run_baseline as rb                              # noqa: E402
import baselines.varpins as vp                                   # noqa: E402
from agent.schema import validate_decision_d5                    # noqa: E402
from cavity import solid3d                                       # noqa: E402
from cavity.briefs import brief_volume, print_rules              # noqa: E402
from cavity import evaluate as ev                                # noqa: E402

ROUND = Path(os.environ.get("DK_ROUND", REPO / "runs" / "_adhoc_d5"))
SCALAR = os.environ.get("DK_SCALAR") == "1"     # ablation: the agent sees only the scalar score
MAX_CLIMB = 47
GATE_GB = 0.0                # set by main(): free RAM (GB) to wait for before each charged solve
GATE_WAIT_S = 20 * 60        # ... for at most this long, then solve anyway (the wait is recorded with the call)


def _free_gb():
    import ctypes

    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + \
                   [(n, ctypes.c_ulonglong) for n in ("tp", "ap", "tpf", "apf", "tv", "av", "aev")]
    m = MS(); m.dwLength = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ap / 2**30


def _ledger():
    p = ROUND / "ledger.json"
    if p.exists():
        return json.loads(p.read_text())
    return dict(brief="D5", budget=0, seed=0, n_cmd=0, history=[], xs=[])


def _save(led):
    ROUND.mkdir(parents=True, exist_ok=True)
    (ROUND / "ledger.json").write_text(json.dumps(led, indent=1))


class LedgerSearch(vp.Search):
    """A varpins Search that lives across commands: state comes from the ledger and goes back to
    it after EVERY charged call (a command killed half-way has still paid for what it solved)."""

    def __init__(self, led, by="agent"):
        super().__init__("agent", led["seed"], led["budget"], ROUND.name, ROUND, led["brief"])
        self.led, self.by = led, by
        self.rng = np.random.default_rng([int(led["seed"]), 1000 + int(led["n_cmd"])])
        self.history, self.xs = led["history"], led["xs"]
        self.seen = {json.dumps(h["spec"], sort_keys=True) for h in self.history}
        ys = [h["dof"] or 0.0 for h in self.history]
        if ys:
            i = int(np.argmax(ys))
            self.best = dict(ends=tuple(self.history[i]["ends"]), x=np.array(self.xs[i], float), y=ys[i], res=None)

    def evaluate(self, ends, x, **meta):
        free = waited = None
        if GATE_GB > 0:                     # other runs share this machine: do not start a solve into too little RAM
            t0 = time.time()
            free = _free_gb()
            while free < GATE_GB and time.time() - t0 < GATE_WAIT_S:
                time.sleep(20)
                free = _free_gb()
            free, waited = round(free, 1), round(time.time() - t0)
        y, res = super().evaluate(ends, x, cmd=self.led["n_cmd"], by=self.by, free_gb_at_start=free,
                                  waited_for_ram_s=waited, **meta)
        self.led["used"] = len(self.history)
        _save(self.led)
        return y, res


def _summary(res):
    keep = ("ok", "reason", "eval_id", "spec", "build", "printable", "print_issues", "freq_GHz",
            "score", "diagnostics", "seconds")
    out = {k: res.get(k) for k in keep if k in res}
    if SCALAR:
        out.pop("diagnostics", None); out.pop("freq_GHz", None)
        if isinstance(out.get("score"), dict):
            out["score"] = {k: out["score"].get(k) for k in ("objective", "dof", "n_resolvable") if k in out["score"]}
    return out


def _full(h, brief):
    """Full tool output of a design of this round, from the cache (never a new solve)."""
    key = ev.eval_key(h["spec"], brief)
    p = ev.CACHE_DIR / (key + ".json")
    if p.exists():
        return _summary(json.loads(p.read_text()))
    return dict(ok=h["ok"], reason=h.get("reason"), eval_id=h.get("eval_id"), spec=h["spec"])


def _row(h):
    return dict(call=h["i"], eval_id=h.get("eval_id"), phase=h.get("phase"), n_pins=h["n_pins"], ok=h["ok"],
                objective=None if h["dof"] is None else round(h["dof"], 3),
                reason=None if h["ok"] else str(h.get("reason"))[:160], accepted=h.get("accepted"))


def _budget(led):
    return dict(used=len(led["history"]), total=led["budget"], remaining=led["budget"] - len(led["history"]))


def _refuse(led, n):
    left = led["budget"] - len(led["history"])
    if n > left:
        return dict(ok=False, charged=0, error="budget: this needs %d solver calls, %d remain" % (n, left),
                    budget=_budget(led))
    return None


def _done(led, S, first, extra=None):
    """Close a charged command: ledger, and the standard report of what it did."""
    new = S.history[first:]
    led["n_cmd"] += 1
    _save(led)
    ok = [h for h in new if h["ok"]]
    best = max(ok, key=lambda h: h["dof"]) if ok else None
    allok = [h for h in S.history if h["ok"]]
    rb_ = max(allok, key=lambda h: h["dof"]) if allok else None
    out = dict(ok=True, charged=len(new), budget=_budget(led), calls=[_row(h) for h in new],
               n_failed=sum(1 for h in new if not h["ok"]),
               best_of_this_command=_full(best, led["brief"]) if best else None,
               round_best=dict(eval_id=rb_["eval_id"], objective=round(rb_["dof"], 3), n_pins=rb_["n_pins"],
                               ends=rb_["ends"]) if rb_ else None)
    out.update(extra or {})
    return out


# ------------------------------------------------------------------------------- commands
def cmd_status(a):
    led = _ledger()
    groups = {}
    for h in led["history"]:
        g = groups.setdefault(tuple(h["ends"]), dict(ends=h["ends"], n_pins=h["n_pins"], calls=0, solved=0,
                                                     best_objective=None, best_eval_id=None))
        g["calls"] += 1
        if h["ok"]:
            g["solved"] += 1
            if g["best_objective"] is None or h["dof"] > g["best_objective"]:
                g["best_objective"], g["best_eval_id"] = round(h["dof"], 3), h["eval_id"]
    ok = [h for h in led["history"] if h["ok"]]
    best = max(ok, key=lambda h: h["dof"]) if ok else None
    return dict(brief=led["brief"], budget=_budget(led), structures_tried=list(groups.values()),
                best=dict(eval_id=best["eval_id"], objective=round(best["dof"], 3), spec=best["spec"]) if best else None)


def cmd_check(a):
    led = _ledger()
    try:
        spec = json.loads(a.spec)
        ends, x = vp.from_spec(spec, int((print_rules(led["brief"]) or {}).get("max_posts", 3)))
        spec = vp.to_spec(ends, x)
        prof, posts, info, issues = solid3d.audit(spec, brief_volume(spec, led["brief"]), rules=print_rules(led["brief"]))
    except (ValueError, KeyError, TypeError) as e:
        return dict(ok=False, stage="build", reason=str(e), charged=0)
    return dict(ok=not issues, stage="audit", printable=not issues, print_issues=issues, build=info,
                n_pins=len(posts), spec=spec, charged=0)


def cmd_try(a):
    led = _ledger()
    n = int(a.climb)
    if not 0 <= n <= MAX_CLIMB:
        return dict(ok=False, charged=0, error="--climb must be 0..%d" % MAX_CLIMB)
    chk = cmd_check(a)
    if not chk["ok"]:
        return dict(chk, error="the layout does not build or print; nothing was charged")
    ends, x = vp.from_spec(chk["spec"], 6)
    key = json.dumps(chk["spec"], sort_keys=True)
    old = next((h for h in led["history"] if json.dumps(h["spec"], sort_keys=True) == key), None)
    if old:
        return dict(ok=False, charged=0, error="this exact layout was already solved in this round (call %d, "
                    "eval_id %s): use `climb --eval-id` to tune it further" % (old["i"], old["eval_id"]))
    r = _refuse(led, 1 + n)
    if r:
        return r
    S = LedgerSearch(led)
    first = len(S.history)
    y, _ = S.evaluate(ends, x, phase="propose")
    vp.climb(S, ends, x, y, n)
    return _done(led, S, first, dict(proposed=_row(S.history[first])))


def cmd_sample(a):
    led = _ledger()
    ends = tuple(e.strip() for e in a.ends.split(",") if e.strip())
    k = int(a.n)
    mx = int((print_rules(led["brief"]) or {}).get("max_posts", 3))
    if not (1 <= len(ends) <= mx and all(e in ("bottom", "top") for e in ends)):
        return dict(ok=False, charged=0, error="--ends is 1-%d comma-separated entries of bottom / top" % mx)
    if k < 1:
        return dict(ok=False, charged=0, error="--n must be >= 1")
    r = _refuse(led, k)
    if r:
        return r
    S = LedgerSearch(led)
    first = len(S.history)
    for _ in range(k):
        try:
            e, x = vp.random_design(S, ends=ends)
        except RuntimeError as ex:
            return _done(led, S, first, dict(note=str(ex)))
        S.evaluate(e, x, phase="sample")
    return _done(led, S, first)


def cmd_climb(a):
    led = _ledger()
    n = int(a.calls)
    if n < 1:
        return dict(ok=False, charged=0, error="--calls must be >= 1")
    idx = next((i for i, h in enumerate(led["history"]) if h.get("eval_id") == a.eval_id), None)
    if idx is None:
        return dict(ok=False, charged=0, error="no design with eval_id %r in this round (see ./dk status)" % a.eval_id)
    r = _refuse(led, n)
    if r:
        return r
    S = LedgerSearch(led)
    first = len(S.history)
    h = S.history[idx]
    _, _, _, done = vp.climb(S, tuple(h["ends"]), np.array(S.xs[idx], float), h["dof"] or 0.0, n)
    return _done(led, S, first, dict(started_from=_row(h)) if done == n else
                 dict(started_from=_row(h), note="stopped after %d calls: no printable neighbour left" % done))


def cmd_show(a):
    led = _ledger()
    h = next((h for h in led["history"] if h.get("eval_id") == a.eval_id), None)
    if h is None:
        return dict(ok=False, error="no design with eval_id %r in this round" % a.eval_id)
    return dict(_full(h, led["brief"]), call=h["i"], phase=h.get("phase"), charged=0)


def cmd_validate(a):
    led = _ledger()
    try:
        d = json.loads(a.decision)
    except json.JSONDecodeError as e:
        return dict(verdict="FAIL", errors=["--decision is not valid JSON: %s" % e])
    return validate_decision_d5(d, led["history"], int((print_rules(led["brief"]) or {}).get("max_posts", 3)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status").set_defaults(f=cmd_status)
    p = sub.add_parser("check"); p.add_argument("--spec", required=True); p.set_defaults(f=cmd_check)
    p = sub.add_parser("try"); p.add_argument("--spec", required=True); p.add_argument("--climb", default="0")
    p.set_defaults(f=cmd_try)
    p = sub.add_parser("sample"); p.add_argument("--ends", required=True); p.add_argument("--n", required=True)
    p.set_defaults(f=cmd_sample)
    p = sub.add_parser("climb"); p.add_argument("--eval-id", required=True); p.add_argument("--calls", required=True)
    p.set_defaults(f=cmd_climb)
    p = sub.add_parser("show"); p.add_argument("--eval-id", required=True); p.set_defaults(f=cmd_show)
    p = sub.add_parser("validate"); p.add_argument("--decision", required=True); p.set_defaults(f=cmd_validate)
    a = ap.parse_args()
    global GATE_GB
    GATE_GB = float(os.environ.get("ME295_MIN_FREE_GB", "12"))
    real = sys.stdout
    ROUND.mkdir(parents=True, exist_ok=True)
    with open(ROUND / "dk.log", "a", encoding="utf-8") as fh:       # per-call progress lines go here,
        sys.stdout = fh                                             # the agent gets exactly one JSON object
        try:
            print("== %s" % " ".join(sys.argv[1:])[:300], flush=True)
            out = a.f(a)
        except (ValueError, RuntimeError) as e:
            out = dict(ok=False, charged=0, error=str(e))
        finally:
            sys.stdout = real
    sys.stdout.write(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
