r"""finalists.py -- the free designs side by side: what the rounds delivered and what the finishing
climbs made of them, ranked by their print-tolerance copies.

    python -m freeform.finalists            -> freeform/results/finalists.md
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"


def rows():
    out = []
    for p in sorted(RUNS.glob("F1_*/ledger.json")):
        d = p.parent
        led = json.loads(p.read_text())
        rb = json.loads((d / "robust.json").read_text()) if (d / "robust.json").exists() else {}
        H = [h for h in led["history"] if h.get("dof") is not None]
        if not H:
            continue
        best = max(H, key=lambda h: h["dof"])
        for eid, t in (rb.get("designs") or {best["eval_id"]: {}}).items():
            h = next((x for x in H if x["eval_id"] == eid), None)
            if h is None:
                continue
            cs = [c["objective"] for c in t.get("copies", [])]
            out.append(dict(run=d.name, kind="finishing climb" if d.name.startswith("F1_finish") else "round", eval_id=eid, objective=h["dof"],
                            nominal=h.get("nominal"), tracked=h.get("n_trackable"), structure=h.get("structure"), call=h.get("call"),
                            calls=sum(1 for x in led["history"] if x["charged"]), kept=sum(1 for x in led["history"] if x.get("accepted")),
                            source=led.get("source"), mean=t.get("mean"), low=t.get("min"), sd=t.get("sd"),
                            n_ok=sum(1 for c in cs if c is not None), n_fail=sum(1 for c in cs if c is None)))
    return out


def main():
    R = rows()
    f = lambda v: "-" if v is None else "%.1f" % v                         # noqa: E731
    R.sort(key=lambda r: -(r["mean"] if r["mean"] is not None else -1.0))
    L = ["# Free designs: finalists", "",
         "Every design that has print-tolerance copies (dimensions moved by about 0.15 mm), ranked by the mean of its solved "
         "copies. Unconstrained exploration; localization performance is model-only.", "",
         "| rank | from | design | objective | nominal | copies solved (failed) | copies mean | sd | lowest | structure | calls of the run | what moved |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(R, 1):
        src = r["source"] or {}
        L.append("| %d | %s | %s | %s | %s | %d (%d) | %s | %s | %s | %s | %d | %s |" % (
            i, r["run"], r["eval_id"][:8], f(r["objective"]), f(r["nominal"]), r["n_ok"], r["n_fail"], f(r["mean"]), f(r["sd"]), f(r["low"]),
            r["structure"], r["calls"], ("climb of %s from %.1f, moving %s, %d steps kept" % (src.get("eval_id", "")[:8], src.get("objective", 0.0),
                                                                                         src.get("free"), r["kept"])) if src else
            ("random designs + climb, no agent" if "_rand_" in r["run"] else "the agent's round")))
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "finalists.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote freeform/results/finalists.md (%d designs)" % len(R))


if __name__ == "__main__":
    main()
