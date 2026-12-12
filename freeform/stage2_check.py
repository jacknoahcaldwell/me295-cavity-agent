r"""stage2_check.py -- does the free-body pipeline give D6's answers on D6 designs?

    python -m freeform.stage2_check [--jobs 3]        -> freeform/results/stage2.md (+ .json)

The best design of several D6 runs (a frustum with rods, plates, bumps, cuts) is rewritten as a free
design (a round two-station tube with the same metal in the same body coordinates) and evaluated by
freeform.evaluate, twice: with D6's mesh settings, and with the free brief's own (coarser curved
faces, a smallest element).  The frequency-jitter draws are seeded with the D6 result's id, so the
objective is compared on the same draws.  The drain / air-trap and wall rules are switched off for
the solve (D6 has no such rules) and their verdict on each design is reported separately.
One child process per evaluation; scratch caches under freeform/results/tmp.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
OUT = HERE / "results"
RUNS = ["D6_fixed3_s2", "D6_fixed3_s0", "D6_predgreedy_s1", "D6_predgreedy_s2", "D6_randgram_s1", "D6_randgram_s2",
        "D6_randgram_s4", "D6_agent_s1", "D6_agent_s2", "D6_agent_s3"]
MESHES = {"D6 mesh": dict(maxh_mm=5.0, curvaturesafety=None, minh_mm=None), "free mesh": None}
MESH_NOTE = {"D6 mesh": " (5 mm, netgen's default curvature, no smallest element: D6's settings)",
             "free mesh": " (the free brief's settings: as D6 plus a smallest element of 1.5 mm)"}
# mesh convergence of the SCORE (--part convergence): label -> mesh settings
LADDER = {"5 mm, curvature 2 (D6)": dict(maxh_mm=5.0, curvaturesafety=None, minh_mm=None),
          "5 mm, curvature 2, smallest element 1.5 mm (free brief)": dict(maxh_mm=5.0, curvaturesafety=None, minh_mm=1.5),
          "5 mm, curvature 1": dict(maxh_mm=5.0, curvaturesafety=1.0, minh_mm=1.5),
          "5 mm, curvature 0.5": dict(maxh_mm=5.0, curvaturesafety=0.5, minh_mm=1.5),
          "4 mm, curvature 2": dict(maxh_mm=4.0, curvaturesafety=None, minh_mm=None),
          "3.2 mm, curvature 2": dict(maxh_mm=3.2, curvaturesafety=None, minh_mm=None),
          "2.6 mm, curvature 2": dict(maxh_mm=2.6, curvaturesafety=None, minh_mm=None)}
LADDER_RUNS = ["D6_fixed3_s2", "D6_randgram_s1", "D6_agent_s1", "D6_predgreedy_s1"]


def case(a):
    from cavity import open3d
    from cavity.briefs import brief_volume, print_rules
    from freeform import design, evaluate as fe, printcheck
    run = a["run"]
    best = json.loads((REPO / "runs" / run / "summary.json").read_text())["best"]
    spec = best["spec"]
    rec = json.loads((REPO / "cache" / "evals" / (best["eval_id"] + ".json")).read_text())
    lay6 = open3d.layout(spec, brief_volume(spec, "D6"), print_rules("D6"), check=False)
    fs = design.from_d6(lay6.prof, spec["metal"])
    out = dict(a, kinds=[m["type"] for m in spec["metal"]], d6=dict(
        freq=rec["freq_GHz"], objective=rec["score"]["objective"], nominal=rec["score"]["objective_nominal"],
        tracked=rec["score"].get("n_trackable_windows"), n_dofs=rec["solver"]["n_dofs"], pair=rec["diagnostics"]["probes"]["pair"],
        solid_mL=round(lay6.solid().mass * 1e6, 3)))
    lay = design.layout(fs, 150.0)
    iss, st = printcheck.check(lay)                                 # the free brief's own verdict
    out["own_rules"] = dict(issues=iss, air_trap_mL=st["air_trap_mL"], undrained_mL=st["undrained_mL"],
                            wall_overhang_mm2=st["wall_overhang_worst_mm2"])
    rules = dict(fe.BRIEF["print_rules"], trap_tol_mL=1e9, wall_start_mm2=1e9, max_start_mm2=1e9, thin_tol_mL=1e9)
    brief = dict(fe.BRIEF, print_rules=rules)
    mesh = LADDER[a["mesh"]] if a["mesh"] in LADDER else MESHES[a["mesh"]]
    if mesh is not None:
        brief = dict(brief, mesh=mesh, max_dofs=1_500_000)
    t = time.time()
    r = fe.evaluate(fs, cache_dir=OUT / "tmp" / ("cache_%s_%s" % (run, "".join(ch if ch.isalnum() else "_" for ch in a["mesh"]))), brief=brief,
                    jitter_key=best["eval_id"])
    out.update(ok=bool(r["ok"]), reason=r.get("reason"), seconds=round(time.time() - t, 1), cached=r.get("cached"))
    if r["ok"]:
        out.update(freq=r["freq_GHz"], objective=r["score"]["objective"], nominal=r["score"]["objective_nominal"],
                   tracked=r["score"].get("n_trackable_windows"), n_dofs=r["solver"]["n_dofs"], pair=r["diagnostics"]["probes"]["pair"],
                   mesh_attempt=r.get("mesh_attempt"), fluid_mL=r["build"]["fluid_mL"],
                   jitter=r["score"].get("jitter"), n_windows=(r["diagnostics"].get("probes") or {}).get("n_windows"),
                   n_dark=(r["diagnostics"].get("probes") or {}).get("n_dark"), n_crowded=(r["diagnostics"].get("probes") or {}).get("n_crowded"))
    print("@@" + json.dumps(out), flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--case", default=None)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--part", default="compare", help="compare | convergence")
    a = ap.parse_args()
    if a.case:
        return case(json.loads(a.case))
    (OUT / "tmp").mkdir(parents=True, exist_ok=True)
    conv = a.part == "convergence"
    todo = [dict(run=r, mesh=m) for m in (LADDER if conv else MESHES) for r in (LADDER_RUNS if conv else RUNS)
            if (REPO / "runs" / r / "summary.json").exists()]
    res, running = [], []
    while todo or running:
        for job in list(running):
            c, p, fh = job
            if p.poll() is None:
                continue
            fh.close(); running.remove(job)
            line = [x for x in Path(fh.name).read_text(encoding="utf-8", errors="replace").splitlines() if x.startswith("@@{")]
            r = json.loads(line[-1][2:]) if line else dict(c, ok=False, kinds=[], d6={}, reason="process ended with exit code %s" % p.returncode)
            res.append(r)
            print("   %-18s %-10s %s" % (r["run"], r["mesh"], "objective %.2f (D6 %.2f) %.0f s" % (r["objective"], r["d6"]["objective"], r["seconds"])
                                         if r.get("ok") else "FAILED: %s" % r.get("reason")), flush=True)
        while todo and len(running) < a.jobs:
            c = todo.pop(0)
            fh = open(OUT / "tmp" / ("s2_%s_%s.out" % (c["run"], "".join(ch if ch.isalnum() else "_" for ch in c["mesh"]))), "w", encoding="utf-8")
            running.append((c, subprocess.Popen([sys.executable, "-m", "freeform.stage2_check", "--case", json.dumps(c)], cwd=REPO,
                                                stdout=fh, stderr=subprocess.DEVNULL, text=True), fh))
        time.sleep(1.0)
    store = OUT / "stage2.json"
    R = json.loads(store.read_text()) if store.exists() else {}
    R = R if isinstance(R, dict) else {}
    R["convergence" if conv else "compare"] = res
    store.write_text(json.dumps(R, indent=1))
    report(R)


def convergence_section(res):
    L = ["## Mesh convergence of the score", "",
         "The same design solved on finer and coarser meshes (same sample points, same jitter draws). `visible lines` = "
         "windows minus dark ones.", ""]
    for run in LADDER_RUNS:
        rows = [r for r in res if r["run"] == run]
        if not rows:
            continue
        ref = next((r for r in rows if r["mesh"].startswith("2.6") and r.get("ok")), None)
        L += ["**%s** (D6 cached: objective %.2f, nominal %.2f, %s tracked)" % (run, rows[0]["d6"].get("objective", float("nan")),
                                                                             rows[0]["d6"].get("nominal", float("nan")), rows[0]["d6"].get("tracked")), "",
              "| mesh | unknowns | frequency difference to the finest, median / worst | tracked | dark | crowded | probe pair as D6 | nominal | objective | time |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for m in LADDER:
            r = next((x for x in rows if x["mesh"] == m), None)
            if r is None:
                continue
            if not r.get("ok"):
                L.append("| %s | FAILED: %s | | | | | | | | |" % (m, str(r.get("reason"))[:90]))
                continue
            e = None
            if ref is not None and len(ref["freq"]) == len(r["freq"]):
                e = np.abs(np.array(r["freq"]) - np.array(ref["freq"])) / np.array(ref["freq"])
            L.append("| %s | %d | %s | %s | %s | %s | %s | %.2f | %.2f | %.0f s |" % (
                m, r["n_dofs"], "%.4f %% / %.4f %%" % (100 * np.median(e), 100 * e.max()) if e is not None else "-", r["tracked"],
                r.get("n_dark"), r.get("n_crowded"), "yes" if r["pair"] == r["d6"].get("pair") else "no", r["nominal"], r["objective"], r["seconds"]))
        L.append("")
    return L


def report(R):
    res = R.get("compare") or []
    L = ["# freeform stage 2: the free-body pipeline on D6 designs", "",
         "Each design is the best of a D6 run, rewritten as a round two-station tube with the same metal. `D6` columns are "
         "the cached D6 result. Objective = jitter-mean score on the SAME 16 draws as the D6 result; nominal = score without "
         "jitter. Frequencies are compared mode by mode.", ""]
    for m in MESHES:
        rows = [r for r in res if r["mesh"] == m]
        L += ["## %s%s" % (m, MESH_NOTE[m]), "",
              "| design | metal | unknowns D6 / free | frequency difference median / worst | tracked lines D6 / free | same probe pair | "
              "nominal D6 / free | objective D6 / free | time |", "|---|---|---|---|---|---|---|---|---|"]
        dn, do = [], []
        for r in rows:
            d = r["d6"]
            if not r.get("ok"):
                L.append("| %s | %s | FAILED: %s | | | | | | |" % (r["run"], ", ".join(r.get("kinds", [])), r.get("reason")))
                continue
            n = min(len(r["freq"]), len(d["freq"]))
            e = np.abs(np.array(r["freq"][:n]) - np.array(d["freq"][:n])) / np.array(d["freq"][:n])
            dn.append(r["nominal"] - d["nominal"]); do.append(r["objective"] - d["objective"])
            L.append("| %s | %s | %d / %d | %.4f %% / %.4f %%%s | %s / %s | %s | %.2f / %.2f | %.2f / %.2f | %.0f s |" % (
                r["run"], ", ".join("%d %s" % (r["kinds"].count(k), k) for k in ("rod", "plate", "cut", "bump") if r["kinds"].count(k)),
                d["n_dofs"], r["n_dofs"], 100 * np.median(e), 100 * e.max(), "" if len(r["freq"]) == len(d["freq"]) else
                " (%d vs %d modes)" % (len(d["freq"]), len(r["freq"])), d["tracked"], r["tracked"], "yes" if r["pair"] == d["pair"] else "no",
                d["nominal"], r["nominal"], d["objective"], r["objective"], r["seconds"]))
        if dn:
            L += ["", "Free minus D6 over %d designs: nominal %+.2f mean (%.2f mean absolute), objective %+.2f mean (%.2f mean absolute)."
                  % (len(dn), np.mean(dn), np.mean(np.abs(dn)), np.mean(do), np.mean(np.abs(do))), ""]
    L += ["## What the free brief's own print rules say about these D6 designs", "",
          "| design | air trapped | not draining | wall overhang | verdict |", "|---|---|---|---|---|"]
    seen = set()
    for r in res:
        if r["run"] in seen or "own_rules" not in r:
            continue
        seen.add(r["run"])
        o = r["own_rules"]
        L.append("| %s | %.2f mL | %.2f mL | %.0f mm2 | %s |" % (r["run"], o["air_trap_mL"], o["undrained_mL"], o["wall_overhang_mm2"],
                                                               "passes" if not o["issues"] else "; ".join(i.split(":")[0][:70] for i in o["issues"])))
    if R.get("convergence"):
        L += [""] + convergence_section(R["convergence"])
    (OUT / "stage2.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote %s" % (OUT / "stage2.md"))


if __name__ == "__main__":
    main()
