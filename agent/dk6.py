r"""dk6.py -- the design-kit command line for brief D6 (open primitive vocabulary).

All commands print one JSON object.  The agent chooses the DESIGN: the base and up to 8 metal
primitives (rod, plate, cut, bump: cavity/open3d.py).  Every charged call goes through the same
evaluator, the same charging rule and the same hill climb as the no-agent arms
(baselines/openarms.py), so the comparison is at equal solver budget by construction.

  status                                     budget, best design, one line per structure tried
  check    --spec JSON                       print check with reasons, no solver call (free)
  try      --spec JSON [--climb N]           1 + N calls: solve this design, then hill-climb its numbers
           [--free SEL,..] [--tie A=B,C=D]
  sample   --kinds rod,rod,bump --n K        K calls: K random printable designs of those primitives
  climb    --eval-id ID --calls N            N calls: hill-climb a design already solved
           [--free SEL,..] [--tie A=B,C=D]
  show     --eval-id ID                      full output of a design of this round (free)
  maps     --eval-id ID                      per mode: where it lives, where metal moves it most (free)
  predict  --eval-id ID --add JSON           first-order estimate for one primitive, or a list of up
                                             to 16, added to a solved design (free)
  validate --decision JSON                   check the final decision (free)

Which numbers a hill climb may move (default: all of them):
    --free base,metal[0],metal[2].a,metal[1].ra,params.r_top      only these move
    --tie  'metal[0].a.phi=metal[0].b.phi,metal[1].ra=metal[1].rb'  numbers that move by the same amount
A selector is `base`, `params.<name>`, `metal[i]`, `metal[i].<field>` or, for a body-frame
coordinate, `metal[i].<field>.t|rho|phi`.

Ablations (env DK_VARIANT, set by the harness): `score` = scores only (no diagnostics, maps or
predictor); `nopred` = diagnostics and maps of where modes live, no predictor.

The round directory (env DK_ROUND, set by the harness) holds the budget ledger.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import threading
import time
from collections import Counter
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import baselines.openarms as oa                                  # noqa: E402
from agent.schema import validate_decision_d6                    # noqa: E402
from agent import ramgate                                        # noqa: E402
from cavity import evaluate as ev                                # noqa: E402
from cavity import open3d, predict                               # noqa: E402
from cavity.briefs import BRIEFS, brief_volume, print_rules      # noqa: E402

ROUND = Path(os.environ.get("DK_ROUND", REPO / "runs" / "_adhoc_d6"))
VARIANT = os.environ.get("DK_VARIANT", "full")       # full | score | nopred
MAX_CLIMB = 47
MAX_PREDICT = 16
GATE_GB = 0.0                # set by main(): free RAM (GB) to wait for before each charged solve, with the
#                              solves other rounds have just started counted (agent/ramgate.py)
GATE_WAIT_S = 60 * 60        # ... for at most this long, then solve anyway (the wait is recorded with the call)
FREE_TIMEOUT_S = 300         # a free command that has not answered by then is ended (a hung geometry kernel)
REAL = sys.stdout            # where the one JSON object goes; main() points sys.stdout at dk.log
COORD = {"t": 0, "rho": 1, "phi": 2}
BASES = {"frustum": ("r_bot", "r_top"), "wall": ("knots",)}
PRIM_KEYS = {"rod": ("a", "b", "ra", "rb"), "plate": ("a", "b", "width", "thick", "roll_deg"),
             "cut": ("end", "t", "tilt_deg", "toward_deg"), "bump": ("c", "r")}


# ------------------------------------------------------------------------ small helpers --
def dumps(obj, width=230):
    """JSON with one line per small object: a table of 30 windows is 30 lines, not 300."""
    def go(o, ind):
        flat = json.dumps(o, default=str)
        if len(flat) + ind <= width or not isinstance(o, (dict, list)) or not o:
            return flat
        pad = " " * (ind + 1)
        if isinstance(o, dict):
            return "{\n" + ",\n".join("%s%s: %s" % (pad, json.dumps(str(k)), go(v, ind + 1)) for k, v in o.items()) + "\n" + " " * ind + "}"
        return "[\n" + ",\n".join(pad + go(v, ind + 1) for v in o) + "\n" + " " * ind + "]"
    return go(obj, 0)


class watchdog:
    """End the process with an error answer if the block does not finish in time (free commands
    only: nothing is charged, and a hung geometry kernel cannot be interrupted any other way)."""

    def __init__(self, seconds, what):
        self.timer = threading.Timer(seconds, self._fire, args=(seconds, what))
        self.timer.daemon = True

    @staticmethod
    def _fire(seconds, what):
        REAL.write(dumps(dict(ok=False, charged=0, error="%s did not return in %d s (the geometry kernel can hang on a "
                                                        "degenerate body); nothing was charged. Change the design "
                                                        "slightly and try again." % (what, seconds))) + "\n")
        REAL.flush()
        os._exit(0)

    def __enter__(self):
        self.timer.start()

    def __exit__(self, *exc):
        self.timer.cancel()
        return False


def _ledger():
    p = ROUND / "ledger.json"
    if p.exists():
        return json.loads(p.read_text())
    return dict(brief="D6", budget=0, seed=0, variant=VARIANT, n_cmd=0, used=0, free_fails=0, history=[], free_cmds={})


def _save(led):
    ROUND.mkdir(parents=True, exist_ok=True)
    tmp = ROUND / "ledger.json.part"
    tmp.write_text(json.dumps(led, indent=1))
    os.replace(tmp, ROUND / "ledger.json")


def _key(spec):
    return json.dumps(spec, sort_keys=True)


def structure(spec):
    """What counts as the STRUCTURE of an open design: the base family and how many of each primitive."""
    c = Counter(m["type"] for m in spec.get("metal", []))
    return "%s + %s" % (spec["family"], ", ".join("%d %s" % (c[k], k) for k in open3d.TYPES if c[k]) or "no metal")


# ----------------------------------------------------------------- specs and their numbers --
def _number(v, lim, wrap, name):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not np.isfinite(v):
        raise ValueError("%s must be a number" % name)
    v = float(v)
    if wrap:
        return round(lim[0] + (v - lim[0]) % (lim[1] - lim[0]), 4)
    if not lim[0] - 1e-9 <= v <= lim[1] + 1e-9:
        raise ValueError("%s = %g is outside %g..%g" % (name, v, lim[0], lim[1]))
    return round(min(max(v, lim[0]), lim[1]), 4)


def canonical_primitive(ft, name="primitive"):
    """A primitive with every number checked against its range, angles wrapped, 4 decimals."""
    if not isinstance(ft, dict) or ft.get("type") not in open3d.TYPES:
        raise ValueError("%s: type must be one of %s" % (name, ", ".join(open3d.TYPES)))
    kind = ft["type"]
    extra = sorted(set(ft) - set(PRIM_KEYS[kind]) - {"type"})
    if extra:
        raise ValueError("%s (%s): unknown field %s; a %s has %s" % (name, kind, extra[0], kind, ", ".join(PRIM_KEYS[kind])))
    out = {"type": kind}
    if kind == "cut":
        if ft.get("end") not in ("bottom", "top"):
            raise ValueError("%s (cut): end must be \"bottom\" or \"top\"" % name)
        out["end"] = ft["end"]
    ft = dict(ft)
    if kind == "plate":
        ft.setdefault("roll_deg", 0.0)
    if kind == "cut":
        ft.setdefault("toward_deg", 0.0)
    for where, lim, wrap in oa.SLOTS[kind]:
        k = where[0]
        if k not in ft:
            raise ValueError("%s (%s): %s is missing" % (name, kind, k))
        if len(where) == 2:
            c = ft[k]
            if not (isinstance(c, list) and len(c) == 3):
                raise ValueError("%s (%s): %s must be [t, rho, phi_deg]" % (name, kind, k))
            out.setdefault(k, [None, None, None])[where[1]] = _number(c[where[1]], lim, wrap, "%s.%s.%s" % (name, k, "t rho phi".split()[where[1]]))
        else:
            out[k] = _number(ft[k], lim, wrap, "%s.%s" % (name, k))
    return out


def canonical(spec, max_prims=open3d.MAX_PRIMS):
    """A design as the tool stores it.  Raises ValueError with the reason for anything malformed."""
    if not isinstance(spec, dict):
        raise ValueError("a design is a JSON object: {\"family\": ..., \"params\": {...}, \"metal\": [...]}")
    extra = sorted(set(spec) - {"family", "params", "metal"})
    if extra:
        raise ValueError("unknown field %r: a design has family, params and metal (the fluid volume is fixed by the brief)" % extra[0])
    fam, p = spec.get("family"), spec.get("params")
    if fam not in BASES or not isinstance(p, dict) or sorted(p) != sorted(BASES[fam]):
        raise ValueError("the base is {\"family\": \"frustum\", \"params\": {\"r_bot\": .., \"r_top\": ..}} or "
                         "{\"family\": \"wall\", \"params\": {\"knots\": [r0, r1, ..]}} (2 to 8 knots)")
    if fam == "wall":
        k = p["knots"]
        if not (isinstance(k, list) and 2 <= len(k) <= 8):
            raise ValueError("wall: knots is a list of 2 to 8 wall radii")
        params = {"knots": [_number(v, oa.R_BODY, False, "knots[%d]" % i) for i, v in enumerate(k)]}
    else:
        params = {k: _number(p[k], oa.R_BODY, False, k) for k in BASES[fam]}
    metal = spec.get("metal", [])
    if not isinstance(metal, list) or len(metal) > max_prims:
        raise ValueError("metal is a list of at most %d primitives" % max_prims)
    out = {"family": fam, "params": params, "metal": [canonical_primitive(m, "metal[%d]" % i) for i, m in enumerate(metal)]}
    for end in ("bottom", "top"):
        if sum(1 for m in out["metal"] if m["type"] == "cut" and m["end"] == end) > 1:
            raise ValueError("at most one cut per end")
    return out


def select(slots, sel):
    """Indices of the numbers a selector names."""
    sel = sel.strip()
    if sel == "all":
        return list(range(len(slots)))
    if sel == "base":
        want = ("params",)
    else:
        m = re.fullmatch(r"params\.(\w+)(?:\[(\d+)\])?", sel)
        if m:
            want = ("params", m.group(1)) + ((int(m.group(2)),) if m.group(2) else ())
        else:
            m = re.fullmatch(r"metal\[(\d+)\](?:\.(\w+))?(?:\.(t|rho|phi))?", sel)
            if not m or (m.group(3) and not m.group(2)):
                raise ValueError("bad selector %r: use base, params.<name>, metal[i], metal[i].<field> or "
                                 "metal[i].<field>.t|rho|phi" % sel)
            want = ("metal", int(m.group(1))) + ((m.group(2),) if m.group(2) else ()) + ((COORD[m.group(3)],) if m.group(3) else ())
    idx = [i for i, s in enumerate(slots) if s[0][:len(want)] == want]
    if not idx:
        raise ValueError("selector %r names no number of this design" % sel)
    return idx


def slot_name(where):
    """A number's name, in the form `select` reads."""
    if where[0] == "params":
        return "params.%s%s" % (where[1], "[%d]" % where[2] if len(where) > 2 else "")
    return "metal[%d].%s%s" % (where[1], where[2], "." + "t rho phi".split()[where[3]] if len(where) > 3 else "")


class Part:
    """An open design in which only SOME numbers move, and tied numbers move by the same amount.
    Same interface as openarms.Free (n, wrap, kinds, x0, spec); spec(x0) is the design itself."""

    def __init__(self, spec, free=None, ties=None):
        self.full = F = oa.Free(spec)
        tied, groups = set(), []
        for tie in ties or []:
            members = []
            for s in tie:
                one = select(F.slots, s)
                if len(one) != 1:
                    raise ValueError("a tie lists single numbers; %r names %d" % (s, len(one)))
                members += one
            if len(members) < 2 or len(set(members)) < len(members) or tied & set(members):
                raise ValueError("a tie needs two or more different numbers, each in one tie only")
            if len({F.slots[i][2] for i in members}) != 1:
                raise ValueError("a tie cannot mix azimuth angles with other numbers")
            tied |= set(members)
            groups.append(members)
        idx = sorted({i for s in (free or ["all"]) for i in select(F.slots, s)})
        self.groups = [[i] for i in idx if i not in tied] + groups
        self.n = len(self.groups)
        self.wrap = np.array([F.slots[g[0]][2] for g in self.groups], bool)
        self.kinds = F.kinds
        self.x0 = np.array([F.x0[g[0]] for g in self.groups])
        self.moving = [" = ".join(slot_name(F.slots[i][0]) for i in g) for g in self.groups]

    def spec(self, x):
        u = self.full.x0.copy()
        for xg, x0g, g in zip(np.asarray(x, float), self.x0, self.groups):
            for i in g:
                v = self.full.x0[i] + (xg - x0g)
                u[i] = v % 1.0 if self.full.slots[i][2] else min(max(v, 0.0), 1.0)
        return self.full.spec(u)


def _part(spec, a):
    free = [s for s in (getattr(a, "free", None) or "").split(",") if s.strip()] or None
    ties = [[s for s in grp.split("=") if s.strip()] for grp in (getattr(a, "tie", None) or "").split(",") if grp.strip()] or None
    return Part(spec, free, ties)


# ------------------------------------------------------------------------- the round's search --
class LedgerSearch(oa.Search):
    """An openarms Search that lives across commands: state comes from the ledger and goes back to
    it after EVERY evaluation (a command killed half-way has still paid for what it solved)."""

    def __init__(self, led, by="agent"):
        super().__init__("agent", led["seed"], led["budget"], ROUND.name, ROUND, led["brief"])
        self.led, self.by = led, by
        self.rng = np.random.default_rng([int(led["seed"]), 1000 + int(led["n_cmd"])])
        self.history = led["history"]
        self.seen = {_key(h["spec"]) for h in self.history}
        self.charged = sum(1 for h in self.history if h["charged"])
        self.free_fails = sum(1 for h in self.history if not h["charged"])
        ys = [h["dof"] or 0.0 for h in self.history]
        if ys:
            i = int(np.argmax(ys))
            fam = oa.Free(self.history[i]["spec"])
            self.best = dict(fam=fam, x=fam.x0, y=ys[i], res=None)

    def evaluate(self, fam, x, **meta):
        free = waited = slot = None
        if GATE_GB > 0:                     # other runs share this machine: do not start a solve into too little RAM
            free, waited, slot = ramgate.acquire(ROUND.name, GATE_GB, GATE_WAIT_S)
        try:
            out = super().evaluate(fam, x, cmd=self.led["n_cmd"], by=self.by, free_gb_at_start=free,
                                   waited_for_ram_s=waited, **meta)
        finally:
            ramgate.release(slot)
        self.history[-1]["structure"] = structure(self.history[-1]["spec"])
        self.led.update(used=self.charged, free_fails=self.free_fails)
        _save(self.led)
        return out


def _summary(res):
    keep = ("ok", "reason", "failed_stage", "eval_id", "spec", "build", "printable", "print_issues", "freq_GHz",
            "score", "diagnostics", "seconds")
    out = {k: res.get(k) for k in keep if res.get(k) is not None or k in ("ok", "eval_id")}
    if VARIANT == "score":
        out.pop("diagnostics", None); out.pop("freq_GHz", None)
        if isinstance(out.get("score"), dict):
            out["score"] = {k: out["score"].get(k) for k in ("objective", "objective_nominal") if k in out["score"]}
    return out


def _full(h, brief):
    """Full tool output of a design of this round, from the cache (never a new solve)."""
    p = ev.CACHE_DIR / (ev.eval_key(h["spec"], brief) + ".json")
    if p.exists():
        return _summary(json.loads(p.read_text()))
    return dict(ok=h["ok"], reason=h.get("reason"), eval_id=h.get("eval_id"), spec=h["spec"])


def _row(h):
    return dict(call=h["call"], charged=h["charged"], eval_id=h.get("eval_id"), phase=h.get("phase"),
                structure=h.get("structure") or structure(h["spec"]), ok=h["ok"],
                objective=None if h["dof"] is None else round(h["dof"], 3),
                nominal=h.get("nominal"), reason=None if h["ok"] else str(h.get("reason"))[:160], accepted=h.get("accepted"))


def _budget(led):
    used = sum(1 for h in led["history"] if h["charged"])
    free = sum(1 for h in led["history"] if not h["charged"])
    cap = int(BRIEFS[led["brief"]].get("free_fails", 0))
    return dict(used=used, total=led["budget"], remaining=led["budget"] - used,
                uncharged_failures=dict(used=free, left=max(cap - free, 0)))


def _refuse(led, n):
    left = _budget(led)["remaining"]
    if n > left:
        return dict(ok=False, charged=0, error="budget: this needs %d solver calls, %d remain" % (n, left),
                    budget=_budget(led))
    return None


def _round_best(history):
    ok = [h for h in history if h["ok"]]
    b = max(ok, key=lambda h: h["dof"]) if ok else None
    return dict(eval_id=b["eval_id"], objective=round(b["dof"], 3), nominal=b.get("nominal"),
                structure=b.get("structure") or structure(b["spec"])) if b else None


def _done(led, S, first, extra=None):
    """Close a charged command: ledger, and the standard report of what it did."""
    new = S.history[first:]
    led["n_cmd"] += 1
    _save(led)
    ok = [h for h in new if h["ok"]]
    best = max(ok, key=lambda h: h["dof"]) if ok else None
    out = dict(ok=True, charged=sum(1 for h in new if h["charged"]), budget=_budget(led), calls=[_row(h) for h in new],
               n_failed=sum(1 for h in new if not h["ok"]),
               best_of_this_command=_full(best, led["brief"]) if best else None,
               round_best=_round_best(S.history))
    out.update(extra or {})
    return out


def _find(led, eval_id):
    return next((h for h in led["history"] if h.get("eval_id") and h.get("eval_id") == eval_id), None)


def _checked(led, text):
    """--spec text -> (canonical spec, Layout).  Raises ValueError for anything that does not build."""
    try:
        raw = json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError("--spec is not valid JSON: %s" % e)
    rules = print_rules(led["brief"]) or {}
    spec = canonical(raw, int(rules.get("max_prims", open3d.MAX_PRIMS)))
    try:
        with watchdog(FREE_TIMEOUT_S, "the print check"):
            return spec, open3d.layout(spec, brief_volume(spec, led["brief"]), rules)
    except (ValueError, KeyError, TypeError):
        raise
    except Exception as e:                           # the geometry kernel refused the body
        raise ValueError("the body could not be built (%s): change the design slightly" % str(e)[:160])


# ------------------------------------------------------------------------------- commands --
def cmd_status(a):
    led = _ledger()
    groups = {}
    for h in led["history"]:
        s = h.get("structure") or structure(h["spec"])
        g = groups.setdefault(s, dict(structure=s, calls=0, uncharged_failures=0, solved=0, best_objective=None,
                                      best_eval_id=None))
        g["calls" if h["charged"] else "uncharged_failures"] += 1
        if h["ok"]:
            g["solved"] += 1
            if g["best_objective"] is None or h["dof"] > g["best_objective"]:
                g["best_objective"], g["best_eval_id"] = round(h["dof"], 3), h["eval_id"]
    ok = [h for h in led["history"] if h["ok"]]
    best = max(ok, key=lambda h: h["dof"]) if ok else None
    return dict(brief=led["brief"], budget=_budget(led), structures_tried=list(groups.values()),
                best=dict(eval_id=best["eval_id"], objective=round(best["dof"], 3), nominal=best.get("nominal"),
                          spec=best["spec"]) if best else None)


def cmd_check(a):
    led = _ledger()
    try:
        spec, lay = _checked(led, a.spec)
    except (ValueError, KeyError, TypeError) as e:
        return dict(ok=False, stage="build", reason=str(e), charged=0)
    return dict(ok=not lay.issues, stage="print check", printable=not lay.issues, print_issues=lay.issues,
                build=lay.info, print_check=lay.stats, structure=structure(spec), spec=spec, charged=0)


def cmd_try(a):
    led = _ledger()
    n = int(a.climb)
    if not 0 <= n <= MAX_CLIMB:
        return dict(ok=False, charged=0, error="--climb must be 0..%d" % MAX_CLIMB)
    chk = cmd_check(a)
    if not chk["ok"]:
        return dict(chk, error="the design does not build or print; nothing was charged")
    spec = chk["spec"]
    old = next((h for h in led["history"] if _key(h["spec"]) == _key(spec)), None)
    if old:
        return dict(ok=False, charged=0, error="this exact design was already evaluated in this round (eval_id %s): use "
                    "`climb --eval-id` to tune it further" % old.get("eval_id"))
    fam = _part(spec, a)
    r = _refuse(led, 1 + n)
    if r:
        return r
    S = LedgerSearch(led)
    first = len(S.history)
    y, res, _ = S.evaluate(fam, fam.x0, phase="propose")
    extra = dict(proposed=_row(S.history[first]))
    if not res.get("ok"):
        extra["note"] = "the proposed design did not solve, so the hill climb was not started: %d calls kept" % n
    elif n:
        done = oa.climb(S, fam, fam.x0, y, n)[3]
        extra["numbers_moving"] = fam.moving
        if done < n:
            extra["note"] = "the climb stopped after %d calls: no printable neighbour left" % done
    return _done(led, S, first, extra)


def _draw_kind(rng, kind, metal, tries=400):
    for _ in range(tries):
        p = oa.draw_primitive(rng, metal)
        if p["type"] == kind:
            return p
    raise RuntimeError("no %s could be drawn (at most one cut per end)" % kind)


def random_of_kinds(S, kinds, per_prim=40, restarts=40):
    """A printable random design with exactly these primitives, grown one at a time as the random
    grammar of the no-agent arm grows its designs (baselines/openarms.py)."""
    for _ in range(restarts):
        spec = {"family": "frustum", "params": {"r_bot": oa._u(S.rng, *oa.R_BODY), "r_top": oa._u(S.rng, *oa.R_BODY)}, "metal": []}
        if not S.printable(spec):
            continue
        for kind in kinds:
            for _ in range(per_prim):
                cand = dict(spec, metal=spec["metal"] + [_draw_kind(S.rng, kind, spec["metal"])])
                if S.printable(cand):
                    spec = cand
                    break
            else:
                break
        if len(spec["metal"]) == len(kinds):
            fam = oa.Free(spec)
            if S.fresh(fam, fam.x0):
                return fam, fam.x0
    raise RuntimeError("no printable design with these primitives in %d restarts" % restarts)


def cmd_sample(a):
    led = _ledger()
    kinds = [k.strip() for k in a.kinds.split(",") if k.strip()]
    mx = int((print_rules(led["brief"]) or {}).get("max_prims", open3d.MAX_PRIMS))
    if not (1 <= len(kinds) <= mx and all(k in open3d.TYPES for k in kinds) and kinds.count("cut") <= 2):
        return dict(ok=False, charged=0, error="--kinds is 1-%d comma-separated entries of %s (at most two cuts)"
                    % (mx, " / ".join(open3d.TYPES)))
    k = int(a.n)
    if k < 1:
        return dict(ok=False, charged=0, error="--n must be >= 1")
    r = _refuse(led, k)
    if r:
        return r
    S = LedgerSearch(led)
    first = len(S.history)
    target = S.charged + k
    while S.charged < target:
        try:
            fam, x = random_of_kinds(S, kinds)
        except RuntimeError as ex:
            return _done(led, S, first, dict(note=str(ex)))
        S.evaluate(fam, x, phase="sample")
    return _done(led, S, first)


def cmd_climb(a):
    led = _ledger()
    n = int(a.calls)
    if n < 1:
        return dict(ok=False, charged=0, error="--calls must be >= 1")
    h = _find(led, a.eval_id)
    if h is None:
        return dict(ok=False, charged=0, error="no design with eval_id %r in this round (see ./dk status)" % a.eval_id)
    fam = _part(h["spec"], a)
    r = _refuse(led, n)
    if r:
        return r
    S = LedgerSearch(led)
    first = len(S.history)
    done = oa.climb(S, fam, fam.x0, h["dof"] or 0.0, n)[3]
    extra = dict(started_from=_row(h), numbers_moving=fam.moving)
    if done < n:
        extra["note"] = "stopped after %d calls: no printable neighbour left" % done
    return _done(led, S, first, extra)


def cmd_show(a):
    led = _ledger()
    h = _find(led, a.eval_id)
    if h is None:
        return dict(ok=False, error="no design with eval_id %r in this round" % a.eval_id)
    return dict(_full(h, led["brief"]), call=h["call"], phase=h.get("phase"), charged=0)


def _fields(led, eval_id, what):
    if VARIANT == "score" or (VARIANT == "nopred" and what == "predict"):
        raise ValueError("`%s` is not available in this round" % what)
    h = _find(led, eval_id)
    if h is None:
        raise ValueError("no design with eval_id %r in this round" % eval_id)
    if not h["ok"]:
        raise ValueError("%s did not solve: there are no fields to read" % eval_id)
    return h, predict.load(eval_id, ev.CACHE_DIR)


def cmd_maps(a):
    led = _ledger()
    try:
        h, F = _fields(led, a.eval_id, "maps")
    except ValueError as e:
        return dict(ok=False, charged=0, error=str(e))
    out = predict.mode_maps(F)
    if VARIANT == "nopred":
        for m in out["modes"]:
            m.pop("lowers_most", None); m.pop("raises_most", None)
    else:
        out["how_to_read"] = ("lowers_most / raises_most: the cells where a little metal would move that mode most, in MHz "
                              "per mL of metal by plain first-order perturbation (real shifts of wall bumps are about 2.5 "
                              "times larger)")
    return dict(out, ok=True, charged=0)


def cmd_predict(a):
    led = _ledger()
    try:
        h, F = _fields(led, a.eval_id, "predict")
        add = json.loads(a.add)
    except json.JSONDecodeError as e:
        return dict(ok=False, charged=0, error="--add is not valid JSON: %s" % e)
    except ValueError as e:
        return dict(ok=False, charged=0, error=str(e))
    many = isinstance(add, list)
    cands = add if many else [add]
    if not 1 <= len(cands) <= MAX_PREDICT:
        return dict(ok=False, charged=0, error="--add is one primitive or a list of 1-%d primitives" % MAX_PREDICT)
    try:
        cands = [canonical_primitive(c, "add[%d]" % i) for i, c in enumerate(cands)]
    except ValueError as e:
        return dict(ok=False, charged=0, error=str(e))
    rules = print_rules(led["brief"]) or {}
    full = len(h["spec"]["metal"]) >= int(rules.get("max_prims", open3d.MAX_PRIMS))
    with watchdog(FREE_TIMEOUT_S, "the prediction"):
        base, gains = predict.rank_additions(a.eval_id, cands, ev.CACHE_DIR)
        rows = []
        for i, (c, g) in enumerate(zip(cands, gains)):
            p = predict.predict(F, c)
            row = dict(i=i, add=c, predicted_objective_change=g, isolated_lines="%d -> %d" % (p["isolated_lines"], p["isolated_lines_pred"]),
                       twin_pairs="%d -> %d" % (p["twin_pairs"], p["twin_pairs_pred"]), metal_in_fluid_mL=p["metal_in_fluid_mL"],
                       largest_shifts=[dict(f_GHz=m["f_GHz"], shift_MHz=m["shift_MHz"])
                                       for m in sorted(p["modes"], key=lambda m: -abs(m["shift_MHz"]))[:4]],
                       notes=p["notes"][1:])
            if full:
                row.update(printable=False, print_issues=["the design already has the maximum number of primitives"])
            else:
                try:
                    spec = dict(h["spec"], metal=h["spec"]["metal"] + [c])
                    iss = open3d.layout(spec, brief_volume(spec, led["brief"]), rules).issues
                except Exception as e:
                    iss = ["could not be built: %s" % str(e)[:120]]
                row.update(printable=not iss, print_issues=iss)
            if not many:
                row["modes"] = p["modes"]
            rows.append(row)
    return dict(ok=True, charged=0, eval_id=a.eval_id, objective_now=h["dof"],
                what_this_is=("first-order estimate from the solved design's fields. predicted_objective_change = the "
                              "objective recomputed with the predicted frequencies and the UNCHANGED field patterns and "
                              "probe pair. It is a mean over 3 jitter draws, relative to the same 3-draw value of the solved "
                              "design (%s), which differs from the 16-draw objective. It sees lines that separate or crowd, "
                              "not the new sensitivity patterns. Use it to rank options, then solve." % base),
                candidates=rows)


def cmd_validate(a):
    led = _ledger()
    try:
        d = json.loads(a.decision)
    except json.JSONDecodeError as e:
        return dict(verdict="FAIL", errors=["--decision is not valid JSON: %s" % e])
    return validate_decision_d6(d, led["history"])


FREE_CMDS = ("status", "check", "show", "maps", "predict", "validate")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status").set_defaults(f=cmd_status)
    p = sub.add_parser("check"); p.add_argument("--spec", required=True); p.set_defaults(f=cmd_check)
    p = sub.add_parser("try"); p.add_argument("--spec", required=True); p.add_argument("--climb", default="0")
    p.add_argument("--free", default=None); p.add_argument("--tie", default=None); p.set_defaults(f=cmd_try)
    p = sub.add_parser("sample"); p.add_argument("--kinds", required=True); p.add_argument("--n", required=True)
    p.set_defaults(f=cmd_sample)
    p = sub.add_parser("climb"); p.add_argument("--eval-id", required=True); p.add_argument("--calls", required=True)
    p.add_argument("--free", default=None); p.add_argument("--tie", default=None); p.set_defaults(f=cmd_climb)
    p = sub.add_parser("show"); p.add_argument("--eval-id", required=True); p.set_defaults(f=cmd_show)
    p = sub.add_parser("maps"); p.add_argument("--eval-id", required=True); p.set_defaults(f=cmd_maps)
    p = sub.add_parser("predict"); p.add_argument("--eval-id", required=True); p.add_argument("--add", required=True)
    p.set_defaults(f=cmd_predict)
    p = sub.add_parser("validate"); p.add_argument("--decision", required=True); p.set_defaults(f=cmd_validate)
    a = ap.parse_args()
    global GATE_GB
    GATE_GB = float(os.environ.get("ME295_MIN_FREE_GB", "12"))
    ROUND.mkdir(parents=True, exist_ok=True)
    with open(ROUND / "dk.log", "a", encoding="utf-8") as fh:       # per-call progress lines go here,
        sys.stdout = fh                                             # the agent gets exactly one JSON object
        try:
            print("== %s  %s" % (time.strftime("%m-%d %H:%M:%S"), " ".join(sys.argv[1:])[:300]), flush=True)
            out = a.f(a)
            if a.cmd in FREE_CMDS and (ROUND / "ledger.json").exists():      # which free tools the agent used
                led = _ledger()
                led.setdefault("free_cmds", {})[a.cmd] = led.setdefault("free_cmds", {}).get(a.cmd, 0) + 1
                _save(led)
        except (ValueError, RuntimeError) as e:
            out = dict(ok=False, charged=0, error=str(e))
        finally:
            sys.stdout = REAL
    REAL.write(dumps(out) + "\n")


if __name__ == "__main__":
    main()
