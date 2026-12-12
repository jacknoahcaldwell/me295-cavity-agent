r"""dropped_prims.py -- brief D6: which solved designs lost a primitive in the geometry kernel.

    python -m analysis.dropped_prims            -> results/D6_dropped.md, results/D6_dropped.json

Found 2026-12-03: the OCC boolean that removes a primitive from the fluid can silently do nothing
(mostly a bump, a sphere that straddles the wall).  The design is then meshed and solved WITHOUT
that primitive, while its spec, the print check and the sample points still carry it.  The score
is that of a real cavity (the design minus the primitive, at the brief's volume), but the spec
overstates it, and print-tolerance copies (where the primitive usually comes back) are copies of
a different cavity.  This script rebuilds every solved design's solid (geometry only, no solve,
about a minute) and compares, per primitive, the fluid it should remove (1 mm grid) with what the
boolean removed.  Read-only for runs/.
"""
from __future__ import annotations

import glob
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

REPO = Path.cwd()
sys.path.insert(0, str(REPO))


def check(job):
    rid, i, call, phase, eval_id, spec, nudge, dof = job
    import numpy as np
    from cavity import open3d, geometry
    from cavity.briefs import BRIEFS, brief_volume, print_rules
    from cavity.fem import build_revolved_solid
    out = dict(rid=rid, i=i, call=call, phase=phase, eval_id=eval_id, dof=dof, nudge=nudge, prims=[])
    try:
        lay = open3d.layout(spec, brief_volume(spec, "D6"), print_rules("D6"), nudge=nudge, check=False)
        base = build_revolved_solid(lay.prof)
        frame = open3d.Frame(lay.prof)
        pts, dV = geometry.sample_grid(lay.prof, pitch=1.0, clearance=0.0)
        taken = np.zeros(len(pts), bool)
        solid = base
        for k, pg in enumerate(lay.prims):
            m = open3d.inside([pg], pts)
            expected = float((m & ~taken).sum() * dV)              # mm3 of fluid this primitive should remove
            taken |= m
            new = solid - open3d._occ(pg, base, frame)
            removed = (solid.mass - new.mass) * 1e9
            solid = new
            out["prims"].append(dict(k=k, kind=pg["kind"], expected=round(expected, 1), removed=round(removed, 1),
                                     ft=spec["metal"][k]))
        out["fluid_mL"] = round(solid.mass * 1e6, 3)
    except Exception as e:                                         # noqa: BLE001
        out["error"] = repr(e)[:200]
    return out


def jobs(only_bumps):
    J = []
    for f in sorted(glob.glob("runs/D6_*/summary.json") + glob.glob("runs/D6_agent*/ledger.json")):
        rid = f.replace("\\", "/").split("/")[1]
        if f.endswith("summary.json") and (REPO / "runs" / rid / "ledger.json").exists():
            continue                                               # agent rounds: the ledger has everything
        nud = {}
        ev = REPO / "runs" / rid / "evals.jsonl"
        if ev.exists():
            for line in ev.read_text(encoding="utf-8").splitlines():
                try:
                    r = json.loads(line)
                    nud[r.get("eval_id")] = int(r.get("mesh_nudge") or 0)
                except ValueError:
                    pass
        for h in json.loads(Path(f).read_text())["history"]:
            if h.get("dof") is None:
                continue
            spec = h["spec"]
            if only_bumps and not any(m.get("type") == "bump" for m in spec.get("metal", [])):
                continue
            J.append((rid, h["i"], h.get("call"), h.get("phase"), h.get("eval_id"), spec, nud.get(h.get("eval_id"), 0), h["dof"]))
    return J


if __name__ == "__main__":
    (REPO / "results").mkdir(exist_ok=True)
    out = REPO / "results" / "D6_dropped.json"
    J = jobs(False)
    print("%d solved designs to check" % len(J), flush=True)
    t0 = time.time()
    res = []
    with mp.Pool(12, maxtasksperchild=40) as pool:
        pend = [(j, pool.apply_async(check, (j,))) for j in J]
        for n, (j, a) in enumerate(pend):
            try:
                res.append(a.get(timeout=600))
            except mp.TimeoutError:
                res.append(dict(rid=j[0], i=j[1], call=j[2], eval_id=j[4], error="timeout"))
            if n % 50 == 49:
                print("%d done, %.0f s" % (n + 1, time.time() - t0), flush=True)
                out.write_text(json.dumps(res))
    out.write_text(json.dumps(res))
    bad = [r for r in res if any(p["expected"] > 15 and p["removed"] < 0.2 * p["expected"] for p in r.get("prims", []))]
    print("checked %d, errors %d, designs with a dropped primitive: %d  (%.0f s)" % (
        len(res), sum(1 for r in res if r.get("error")), len(bad), time.time() - t0), flush=True)

    def dropped(r):
        return [p for p in r.get("prims", []) if p["expected"] > 15 and p["removed"] < 0.2 * p["expected"]]
    best = {}
    for f in glob.glob("runs/D6_*/summary.json"):
        j = json.loads(Path(f).read_text())
        best[j["run_id"]] = (j.get("best") or {}).get("eval_id")
    for f in glob.glob("runs/D6_agent*/ledger.json"):
        h = [x for x in json.loads(Path(f).read_text())["history"] if x["dof"] is not None]
        if h:
            best[f.replace("\\", "/").split("/")[1]] = max(h, key=lambda x: x["dof"])["eval_id"]
    n_k = {k: sum(1 for r in res for p in r.get("prims", []) if p["kind"] == k) for k in ("rod", "plate", "cut", "bump")}
    d_k = {k: sum(1 for r in res for p in dropped(r) if p["kind"] == k) for k in n_k}
    L = ["# D6: primitives the geometry kernel dropped", "",
         "A dropped primitive is in the design's spec but not in the solved cavity (see `analysis/dropped_prims.py`). "
         "%d of %d solved designs have one. Per primitive type, dropped of solved: %s." % (
             len(bad), len(res), ", ".join("%s %d of %d" % (k, d_k[k], n_k[k]) for k in n_k)), "",
         "| run | solved designs | with a dropped primitive | its best design affected | calls |", "|---|---|---|---|---|"]
    for rid in sorted({r["rid"] for r in res}):
        mine = [r for r in res if r["rid"] == rid]
        b = [r for r in mine if dropped(r)]
        L.append("| %s | %d | %d | %s | %s |" % (rid, len(mine), len(b), "YES" if any(r["eval_id"] == best.get(rid) for r in b)
                                              else "no", ", ".join("%s (%s %d)" % (r["call"], dropped(r)[0]["kind"], dropped(r)[0]["k"])
                                                                   for r in b) or "-"))
    (REPO / "results" / "D6_dropped.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote results/D6_dropped.md")
