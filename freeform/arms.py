r"""arms.py -- the free brief, agent rounds against the no-agent arm, seed by seed.

    python -m freeform.arms            -> freeform/results/arms.md

Reads freeform/runs/F1_free_s<n> (agent rounds, freeform/run_agent.py), F1_rand_s<n> (random
designs + hill climb, freeform/randarm.py) and the finishing climbs F1_finish_* that start from
either.  Only runs with the full budget (120 charged calls) are compared.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
MARKS = (10, 24, 48, 72, 120)
ARMS = (("free", "agent"), ("rand", "random + climb"))


def _f(v, fmt="%.1f"):
    return "-" if v is None else fmt % v


def load(d):
    led = json.loads((d / "ledger.json").read_text())
    H = led["history"]
    paid = [h for h in H if h.get("charged")]
    solved = [h for h in H if h.get("dof") is not None]
    if not solved:
        return None
    best = max(solved, key=lambda h: h["dof"])
    sofar, cur = [], 0.0
    for h in paid:
        cur = max(cur, h.get("dof") or 0.0)
        sofar.append(cur)
    rb = json.loads((d / "robust.json").read_text()) if (d / "robust.json").exists() else {}
    t = (rb.get("designs") or {}).get(best["eval_id"]) or {}
    cs = [c["objective"] for c in t.get("copies", [])]
    return dict(run=d.name, budget=led.get("budget"), used=len(paid), best=best["dof"], nominal=best.get("nominal"),
                structure=best.get("structure"), eval_id=best["eval_id"], sofar=sofar,
                failed=sum(1 for h in paid if not h.get("ok")), uncharged=led.get("free_fails", 0),
                n_structures=len({h.get("structure") for h in H}), kept=sum(1 for h in H if h.get("accepted")),
                mean=t.get("mean"), low=t.get("min"), n_ok=sum(1 for c in cs if c is not None), n_fail=sum(1 for c in cs if c is None),
                finished=(d / "summary.json").exists() or (d / "round_summary.json").exists(), source=led.get("source"))


def rounds():
    out = {}
    for d in sorted(RUNS.glob("F1_*")):
        m = re.fullmatch(r"F1_(free|rand)_s(\d+)", d.name)
        if not m or not (d / "ledger.json").exists():
            continue
        r = load(d)
        if r:
            out[(m.group(1), int(m.group(2)))] = r
    return out


def climbs():
    out = []
    for d in sorted(RUNS.glob("F1_finish_*")):
        if not (d / "ledger.json").exists() or not (d / "summary.json").exists():
            continue
        r = load(d)
        if r and r["source"]:
            out.append(r)
    return out


def main():
    R = rounds()
    L = ["# Free brief: agent rounds against the no-agent arm", "",
         "Same design space, evaluator, objective, charging rule and hill climb; 120 charged solver calls a run, starting "
         "from nothing. **agent**: the model proposes structures and decides what to climb. **random + climb**: 40 random "
         "printable designs (each with its own random structure), then a climb of every number of the best one "
         "(freeform/randarm.py). The objective is the percent of the fluid where a small heptane blob can be located, under "
         "frequency jitter; copies are re-solves of the run's best design with every dimension moved by about 0.15 mm. "
         "One solve carries about +-5. Localization performance is model-only.", ""]
    L += ["## Per run", "",
          "| arm | seed | best | nominal | best so far at call %s | copies solved (failed) | copies mean | lowest | "
          "structures tried | failed solves (charged / not) | best design |" % " / ".join(str(m) for m in MARKS),
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, name in ARMS:
        for (arm, sd), r in sorted(R.items()):
            if arm != key:
                continue
            marks = " / ".join(_f(r["sofar"][m - 1]) if len(r["sofar"]) >= m else "-" for m in MARKS)
            L.append("| %s | %d | %s | %s | %s | %d (%d) | %s | %s | %d | %d / %d | %s%s |" % (
                name, sd, _f(r["best"]), _f(r["nominal"]), marks, r["n_ok"], r["n_fail"], _f(r["mean"]), _f(r["low"]),
                r["n_structures"], r["failed"], r["uncharged"], r["structure"], "" if r["finished"] else " (RUNNING: %d calls)" % r["used"]))
    done = {k: r for k, r in R.items() if r["finished"]}
    L += ["", "## Per arm (finished runs)", "",
          "| arm | runs | best: mean | median | range | best so far at call 48: mean | copies mean: mean over runs | runs with copies |",
          "|---|---|---|---|---|---|---|---|"]
    for key, name in ARMS:
        rs = [r for (arm, _), r in sorted(done.items()) if arm == key]
        if not rs:
            L.append("| %s | 0 | - | - | - | - | - | - |" % name)
            continue
        b = [r["best"] for r in rs]
        at48 = [r["sofar"][47] for r in rs if len(r["sofar"]) >= 48]
        cm = [r["mean"] for r in rs if r["mean"] is not None]
        L.append("| %s | %d | %.1f | %.1f | %.1f-%.1f | %s | %s | %d |" % (
            name, len(rs), np.mean(b), np.median(b), min(b), max(b), _f(np.mean(at48) if at48 else None),
            _f(np.mean(cm) if cm else None), len(cm)))
    pairs = sorted(sd for (arm, sd) in done if arm == "free" and ("rand", sd) in done)
    L += ["", "## Paired by seed (agent minus random + climb)", ""]
    if pairs:
        db = [done[("free", s)]["best"] - done[("rand", s)]["best"] for s in pairs]
        L.append("- best design as searched: %s; mean %+.1f, agent ahead in %d of %d" % (
            ", ".join("s%d %+.1f" % (s, v) for s, v in zip(pairs, db)), np.mean(db), sum(v > 0 for v in db), len(db)))
        pc = [s for s in pairs if done[("free", s)]["mean"] is not None and done[("rand", s)]["mean"] is not None]
        if pc:
            dc = [done[("free", s)]["mean"] - done[("rand", s)]["mean"] for s in pc]
            L.append("- copies of the best design: %s; mean %+.1f, agent ahead in %d of %d" % (
                ", ".join("s%d %+.1f" % (s, v) for s, v in zip(pc, dc)), np.mean(dc), sum(v > 0 for v in dc), len(dc)))
        L.append("")
        L.append("The seed only pairs runs for bookkeeping: the two arms share nothing but the number.")
    else:
        L.append("No seed has a finished run of both arms yet.")
    C = climbs()
    if C:
        L += ["", "## After a finishing climb (250 calls from a run's design; same climb for both arms)", "",
              "| from | arm | what moved | start | after the climb | steps kept | copies solved (failed) | copies mean | lowest | design |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for r in sorted(C, key=lambda r: (r["source"].get("run", ""), r["run"])):
            src = r["source"]
            arm = "random + climb" if "_rand_" in src.get("run", "") or "_rand_" in r["run"] else "agent"
            fr = src.get("free")
            L.append("| %s | %s | %s | %s | %s | %d | %d (%d) | %s | %s | %s |" % (
                src.get("run"), arm, fr if isinstance(fr, str) else "+".join(fr or ["all"]), _f(src.get("objective")), _f(r["best"]),
                r["kept"], r["n_ok"], r["n_fail"], _f(r["mean"]), _f(r["low"]), r["structure"]))
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "arms.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote freeform/results/arms.md (%d runs, %d climbs)" % (len(R), len(C)))


if __name__ == "__main__":
    main()
