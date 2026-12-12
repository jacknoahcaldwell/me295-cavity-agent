r"""stage1_check.py -- go / no-go for the free-tube body (geometry, mesh, solve; no scoring yet).

    python -m freeform.stage1_check                 all parts -> freeform/results/stage1.md (+ .json)
    python -m freeform.stage1_check --part accuracy
    python -m freeform.stage1_check --jobs 4 --n-random 36

Parts
  consistency  the D6 frustum built as a round tube must give the frequencies of the D6 revolved body
  accuracy     frequencies against the mesher's curvature setting, for a round and a wavy tube
  random       random tubes of three wildness levels: does each build, mesh and solve?  (one process each)
  wild         the bent, lobed test shape that did not build in the first probe
Every solve is a child process (a mesher crash or a hang kills only the child).  No scoring, no
cache, nothing written outside freeform/.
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
CURV = [None, 1.0, 0.5, 0.25]            # None = netgen's default (2)
REF = dict(maxh=3.0, curv=None)          # the reference mesh of the accuracy part
TIMEOUT_S = 420
MIN_CURV_MM = 4.0                        # a wall crease sharper than this is refused before any geometry is built


# ------------------------------------------------------------------------ one case (child) --
def wavy_spec():
    from freeform import tube
    return tube.from_function(70.0, 9, 16, lambda th, t: 26 * (1 + 0.12 * np.cos(3 * (th - 2 * t)) + 0.06 * np.cos(2 * np.pi * 3 * t)),
                              lambda t: (6 * np.sin(np.pi * t), 4 * (t - 0.5)))


def wild_spec():
    """The first probe's 'wild' shape: S-bend, ports 12 mm apart, three harmonics, axial ripple."""
    from freeform import tube
    return tube.from_function(80.0, 12, 16,
                              lambda th, t: 27 * (1 + 0.14 * np.cos(2 * (th - 3 * t)) + 0.06 * np.cos(5 * th + 4 * t) + 0.08 * np.sin(2 * np.pi * 3 * t + th)),
                              lambda t: (9 * np.sin(2 * np.pi * t), 12 * (t - 0.5)))


def case(a):
    """Build, mesh and solve one body; print one JSON line."""
    from cavity import design, fem
    from freeform import solve, tube
    out = dict(a, ok=False, stage="spec")
    t0 = time.time()
    try:
        tb = None
        if a["body"] == "d6_frustum":
            prof, _ = design.build({"family": "frustum", "params": {"r_bot": 30, "r_top": 24}}, 150.0)
            out["stage"] = "solid"
            solid = fem.build_revolved_solid(prof)
        else:
            if a["body"] == "round":
                prof, _ = design.build({"family": "frustum", "params": {"r_bot": 30, "r_top": 24}}, 150.0)
                spec = dict(kind="tube", height_mm=float(prof[4][1] - prof[3][1]), stations=[dict(c=[0, 0], r=30.0), dict(c=[0, 0], r=24.0)])
                tb = tube.Tube(spec)
            elif a["body"] == "wavy":
                spec, tb = tube.to_volume(wavy_spec(), 150.0)
            elif a["body"] == "wild":
                spec, tb = tube.to_volume(wild_spec(), 150.0)
            else:                                                  # "random"
                spec, tb = tube.random_tube(np.random.default_rng(int(a["seed"])), float(a["level"]))
            out.update(n_stations=len(spec["stations"]), n_theta=tb.n_theta, height_mm=round(tb.H, 1),
                       r_min=round(float(tb.R.min()), 1), r_max=round(float(tb.R.max()), 1),
                       wander_mm=round(float(np.hypot(*(tb.C - tb.C[0]).T).max()), 1), volume_mL=round(tb.volume_mL(), 3))
            sharp = tb.sharpest()
            out["sharpest_mm"] = round(sharp[0], 2)
            if a.get("rule") and sharp[0] < MIN_CURV_MM:
                out.update(stage="refused", error="wall crease of %.1f mm radius at t = %.2f, %.0f deg (limit %g mm)"
                           % (sharp[0], sharp[1], sharp[2], MIN_CURV_MM), total_s=round(time.time() - t0, 1))
                print("@@" + json.dumps(out), flush=True)
                return
        mesh = None
        first = int(a.get("attempt0", 0))
        for att in range(first, first + 1 + int(a.get("retries", 0))):   # a mesher failure: sample the sections differently
            try:
                out["stage"] = "solid"
                t1 = time.time()
                solid = tb.solid(attempt=att) if tb is not None else solid
                out.update(solid_s=round(time.time() - t1, 1), solid_mL=round(solid.mass * 1e6, 3), faces=len(solid.faces))
                out["stage"] = "mesh"
                t1 = time.time()
                mesh = solve.mesh_solid(solid, maxh_mm=a.get("maxh", 5.0), curvaturesafety=a.get("curv"), minh_mm=a.get("minh"))
                out.update(mesh_s=round(time.time() - t1, 1), n_tets=int(mesh.ne), attempts=att + 1)
                break
            except Exception as e:                                 # noqa: BLE001
                out.setdefault("mesh_errors", []).append(repr(e)[:80])
                if tb is None or att == first + int(a.get("retries", 0)):
                    raise
        if tb is not None:
            mean, worst = tb.deviation(solve.boundary_points(mesh))
            out.update(dev_mean_mm=round(mean, 4), dev_max_mm=round(worst, 3))
        out["stage"] = "solve"
        r = solve.eigenfrequencies(mesh, threads=a.get("threads", 4), max_dofs=1_200_000)
        out.update(ok=True, stage="done", n_dofs=r["n_dofs"], solve_s=r["seconds"], resid=r["eigen_residual_max"],
                   freq=[round(float(f), 6) for f in r["freq_GHz"]])
    except Exception as e:                                         # noqa: BLE001
        out["error"] = repr(e)[:300]
    out["total_s"] = round(time.time() - t0, 1)
    try:
        import ctypes
        from ctypes import wintypes

        class PMC(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [(n, ctypes.c_size_t) for n in (
                "PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage", "QuotaPagedPoolUsage",
                "QuotaPeakNonPagedPoolUsage", "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]
        pmc = PMC(); pmc.cb = ctypes.sizeof(PMC)
        ctypes.windll.kernel32.GetCurrentProcess.restype = wintypes.HANDLE
        ctypes.windll.psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
        if ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.windll.kernel32.GetCurrentProcess(), ctypes.byref(pmc), pmc.cb):
            out["peak_gb"] = round(pmc.PeakWorkingSetSize / 2**30, 2)
    except Exception:                                              # noqa: BLE001
        pass
    print("@@" + json.dumps(out), flush=True)


# ------------------------------------------------------------------------------ the driver --
def run_all(cases, jobs):
    """Run cases in child processes, `jobs` at a time.  Returns results in order."""
    res, running, todo = [None] * len(cases), [], list(enumerate(cases))
    while todo or running:
        for job in list(running):
            i, p, t0, fh = job
            if p.poll() is None and time.time() - t0 < TIMEOUT_S:
                continue
            if p.poll() is None:
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
                fh.close()
                res[i] = dict(cases[i], ok=False, stage="timeout", error="no answer in %d s (killed)" % TIMEOUT_S)
            else:
                fh.close()
                out = Path(fh.name).read_text(encoding="utf-8", errors="replace")
                line = [x for x in out.splitlines() if x.startswith("@@")]
                res[i] = json.loads(line[-1][2:]) if line else dict(cases[i], ok=False, stage="crash",
                                                                    error="process ended with exit code %s" % p.returncode)
            running.remove(job)
            if res[i]["stage"] in ("crash", "timeout") and cases[i].get("retries") and cases[i].get("crashes", 0) < 2:
                # the mesher took the process down (or hung): once more, starting from the next sampling
                cases[i] = dict(cases[i], attempt0=cases[i].get("attempt0", 0) + 1, crashes=cases[i].get("crashes", 0) + 1)
                todo.insert(0, (i, cases[i]))
                continue
            r = res[i]
            print("   %-10s %-28s %s" % (r["body"], json.dumps({k: r[k] for k in ("seed", "level", "curv", "maxh") if k in r}),
                                         "ok %6d unknowns %5.1f s" % (r["n_dofs"], r["total_s"]) if r["ok"] else "FAILED at %s: %s" % (r["stage"], r.get("error"))), flush=True)
        while todo and len(running) < jobs:
            i, a = todo.pop(0)
            (OUT / "tmp").mkdir(parents=True, exist_ok=True)
            fh = open(OUT / "tmp" / ("case_%03d.out" % i), "w", encoding="utf-8")      # a file, not a pipe: the mesher can be chatty
            p = subprocess.Popen([sys.executable, "-m", "freeform.stage1_check", "--case", json.dumps(a)], cwd=REPO,
                                 stdout=fh, stderr=subprocess.DEVNULL, text=True)
            running.append((i, p, time.time(), fh))
        time.sleep(1.0)
    return res


def compare(f, ref):
    """(modes compared, median, max) of |f - ref| / ref over the modes both have, in order."""
    n = min(len(f), len(ref))
    d = np.abs(np.array(f[:n]) - np.array(ref[:n])) / np.array(ref[:n])
    return n, float(np.median(d)), float(d.max())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--case", default=None, help="(internal) one case as JSON")
    ap.add_argument("--part", default="consistency,accuracy,random,wild")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--n-random", type=int, default=36)
    ap.add_argument("--random-curv", type=float, default=0.5)
    ap.add_argument("--minh", type=float, default=1.5, help="smallest element (mm) in the 'guarded' random pass")
    ap.add_argument("--rule", action="store_true", help="guarded pass: also refuse wall creases sharper than MIN_CURV_MM")
    a = ap.parse_args()
    if a.case:
        return case(json.loads(a.case))
    OUT.mkdir(exist_ok=True)
    parts = [x for x in a.part.split(",") if x]
    store = OUT / "stage1.json"
    R = json.loads(store.read_text()) if store.exists() else {}
    if "consistency" in parts or "accuracy" in parts:
        cases = [dict(body=b, maxh=REF["maxh"], curv=REF["curv"]) for b in ("d6_frustum", "round", "wavy")]
        cases += [dict(body=b, maxh=5.0, curv=c) for b in ("d6_frustum", "round", "wavy") for c in CURV]
        print("consistency + accuracy: %d solves" % len(cases), flush=True)
        R["accuracy"] = run_all(cases, a.jobs)
        store.write_text(json.dumps(R, indent=1))
    if "random" in parts:
        cases = [dict(body="random", seed=s, level=[0.1, 0.2, 0.3][s % 3], maxh=5.0, curv=a.random_curv) for s in range(a.n_random)]
        print("random tubes: %d" % len(cases), flush=True)
        R["random"] = run_all(cases, a.jobs)
        store.write_text(json.dumps(R, indent=1))
    if "guarded" in parts:
        cases = [dict(body="random", seed=s, level=[0.1, 0.2, 0.3][s % 3], maxh=5.0, curv=a.random_curv, minh=a.minh, retries=4,
                      rule=bool(a.rule)) for s in range(a.n_random)]
        print("random tubes with the guards: %d" % len(cases), flush=True)
        R["guarded_rule" if a.rule else "guarded"] = run_all(cases, a.jobs)
        store.write_text(json.dumps(R, indent=1))
    if "accuracy_minh" in parts:
        R["accuracy_minh"] = run_all([dict(body="wavy", maxh=5.0, curv=c, minh=a.minh) for c in (1.0, 0.5)]
                                     + [dict(body="wild", maxh=3.0, curv=None)] + [dict(body="wild", maxh=5.0, curv=c, minh=a.minh) for c in (1.0, 0.5)], a.jobs)
        store.write_text(json.dumps(R, indent=1))
    if "wild" in parts:
        R["wild"] = run_all([dict(body="wild", maxh=5.0, curv=c) for c in (None, 0.5)], a.jobs)
        store.write_text(json.dumps(R, indent=1))
    report(R)


def guarded_section(G, with_rule):
    if not G:
        return []
    ok = [r for r in G if r["ok"]]
    ref = [r for r in G if r["stage"] == "refused"]
    bad = [r for r in G if not r["ok"] and r["stage"] != "refused"]
    L = ["## Random tubes with the guards" + (" and the crease rule" if with_rule else ""), "",
         "The same %d tubes with up to five samplings of the sections after a mesher failure (a crashed or hung mesher "
         "process is started again from the next sampling) and a smallest element of %s mm%s. "
         "**%d solved, %d refused by the crease rule, %d failed.**" % (
             len(G), G[0].get("minh"), "; a wall crease sharper than %g mm is refused before any geometry is built" % MIN_CURV_MM
             if with_rule else "", len(ok), len(ref), len(bad)), "",
         "| level | tubes | solved | refused | failed | needed another sampling | unknowns median (max) | total time median (max) | peak RAM max |",
         "|---|---|---|---|---|---|---|---|---|"]
    for lv in sorted({r["level"] for r in G}):
        q = [r for r in G if r["level"] == lv]
        o = [r for r in q if r["ok"]]
        L.append("| %g | %d | %d | %d | %d | %d | %s | %s | %s GB |" % (
            lv, len(q), len(o), sum(1 for r in q if r["stage"] == "refused"), sum(1 for r in q if not r["ok"] and r["stage"] != "refused"),
            sum(1 for r in o if r.get("attempts", 1) > 1),
            "%d (%d)" % (np.median([r["n_dofs"] for r in o]), max(r["n_dofs"] for r in o)) if o else "-",
            "%.0f s (%.0f s)" % (np.median([r["total_s"] for r in o]), max(r["total_s"] for r in o)) if o else "-",
            max([r.get("peak_gb", 0) for r in o] or [0])))
    if ref:
        L += ["", "Refused:", ""] + ["- seed %s, level %g: %s" % (r.get("seed"), r.get("level"), r.get("error")) for r in ref]
    if bad:
        L += ["", "Failures:", ""] + ["- seed %s, level %g: at %s, %s" % (r.get("seed"), r.get("level"), r["stage"], r.get("error")) for r in bad]
    return L + [""]


def report(R):
    L = ["# freeform stage 1: can a free-tube body be built, meshed and solved?", "",
         "Geometry and frequencies only (no scoring). Bodies hold 150 mL. `curvature` is netgen's curvaturesafety "
         "(default 2); max element size 5 mm unless stated; order-2 elements on curved tetrahedra.", ""]
    A = R.get("accuracy") or []

    def get(body, maxh, curv):
        for r in A:
            if r["body"] == body and r.get("maxh") == maxh and r.get("curv") == curv:
                return r
    if A:
        d6, rt = get("d6_frustum", 5.0, None), get("round", 5.0, None)
        L += ["## Consistency: the D6 frustum as a round tube", ""]
        if d6 and rt and d6["ok"] and rt["ok"]:
            n, med, mx = compare(rt["freq"], d6["freq"])
            L += ["Same mesh settings as D6. Revolved body: %d modes, %d unknowns. Round tube (lofted): %d modes, %d unknowns, "
                  "wall within %.4f mm of the analytic shape. Frequencies differ by %.4f %% (median) and %.4f %% (worst) over %d modes."
                  % (len(d6["freq"]), d6["n_dofs"], len(rt["freq"]), rt["n_dofs"], rt.get("dev_max_mm", float("nan")), 100 * med, 100 * mx, n), ""]
        else:
            L += ["NOT AVAILABLE: %s / %s" % ((d6 or {}).get("error"), (rt or {}).get("error")), ""]
        L += ["## Accuracy against the mesher's curvature setting", "",
              "Reference: the same body at max element size %g mm, default curvature." % REF["maxh"], "",
              "| body | curvature | unknowns | modes | median error | worst error | wall deviation (max) | build + mesh | solve | peak RAM |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for b in ("d6_frustum", "round", "wavy"):
            ref = get(b, REF["maxh"], REF["curv"])
            rows = [(("reference %g mm" % REF["maxh"]), ref)] + [("default (2)" if c is None else "%g" % c, get(b, 5.0, c)) for c in CURV]
            for label, r in rows:
                if not r:
                    continue
                if not r["ok"]:
                    L.append("| %s | %s | FAILED at %s: %s | | | | | | | |" % (b, label, r["stage"], r.get("error")))
                    continue
                n, med, mx = compare(r["freq"], ref["freq"]) if ref and ref["ok"] else (0, float("nan"), float("nan"))
                L.append("| %s | %s | %d | %d | %.3f %% | %.3f %% | %s | %.1f s | %.1f s | %s GB |" % (
                    b, label, r["n_dofs"], len(r["freq"]), 100 * med, 100 * mx,
                    "%.3f mm" % r["dev_max_mm"] if "dev_max_mm" in r else "-", r["solid_s"] + r["mesh_s"], r["solve_s"], r.get("peak_gb", "-")))
        L.append("")
    Q = R.get("random") or []
    if Q:
        ok = [r for r in Q if r["ok"]]
        L += ["## Random tubes", "",
              "%d random tubes (wall relief and centreline wander of 10 / 20 / 30 %% of the mean radius), curvature %s: "
              "**%d built, meshed and solved**, %d failed." % (len(Q), Q[0].get("curv"), len(ok), len(Q) - len(ok)), "",
              "| level | tubes | solved | unknowns median (max) | total time median (max) | wall deviation median (max) | volume error max | peak RAM max |",
              "|---|---|---|---|---|---|---|---|"]
        for lv in sorted({r["level"] for r in Q}):
            q = [r for r in Q if r["level"] == lv]
            o = [r for r in q if r["ok"]]
            if o:
                L.append("| %g | %d | %d | %d (%d) | %.0f s (%.0f s) | %.3f mm (%.3f mm) | %.2f %% | %s GB |" % (
                    lv, len(q), len(o), np.median([r["n_dofs"] for r in o]), max(r["n_dofs"] for r in o),
                    np.median([r["total_s"] for r in o]), max(r["total_s"] for r in o),
                    np.median([r["dev_max_mm"] for r in o]), max(r["dev_max_mm"] for r in o),
                    100 * max(abs(r["solid_mL"] - r["volume_mL"]) / r["volume_mL"] for r in o), max(r.get("peak_gb", 0) for r in o)))
            else:
                L.append("| %g | %d | 0 | | | | | |" % (lv, len(q)))
        bad = [r for r in Q if not r["ok"]]
        if bad:
            L += ["", "Failures:", ""] + ["- seed %s, level %g: at %s, %s" % (r.get("seed"), r.get("level"), r["stage"], r.get("error")) for r in bad]
        L.append("")
    for key in ("guarded", "guarded_rule"):
        L += guarded_section(R.get(key) or [], key == "guarded_rule")
    AM = R.get("accuracy_minh") or []
    if AM:
        wref = next((r for r in AM if r["body"] == "wild" and r.get("maxh") == 3.0 and r["ok"]), None)
        aref = next((r for r in (R.get("accuracy") or []) if r["body"] == "wavy" and r.get("maxh") == REF["maxh"] and r["ok"]), None)
        L += ["## Accuracy with the smallest-element guard", "",
              "| body | curvature | smallest element | unknowns | median error | worst error |", "|---|---|---|---|---|---|"]
        for r in AM:
            if not r["ok"] or r.get("maxh") == 3.0:
                continue
            ref_ = wref if r["body"] == "wild" else aref
            n, med, mx = compare(r["freq"], ref_["freq"]) if ref_ else (0, float("nan"), float("nan"))
            L.append("| %s | %g | %s mm | %d | %.3f %% | %.3f %% |" % (r["body"], r["curv"], r.get("minh"), r["n_dofs"], 100 * med, 100 * mx))
        L.append("")
    W = R.get("wild") or []
    if W:
        L += ["## The wild test shape", ""]
        for r in W:
            L.append("- curvature %s: %s" % ("default" if r.get("curv") is None else r["curv"],
                                             "built, meshed and solved: %d unknowns, %d modes, %.0f s, wall within %.3f mm" % (
                                                 r["n_dofs"], len(r["freq"]), r["total_s"], r["dev_max_mm"]) if r["ok"]
                                             else "FAILED at %s: %s" % (r["stage"], r.get("error"))))
        L.append("")
    (OUT / "stage1.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote %s" % (OUT / "stage1.md"))


if __name__ == "__main__":
    main()
