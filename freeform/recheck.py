r"""recheck.py -- a second look at the final candidates: fresh tolerance copies and a finer mesh.

    python -m freeform.recheck [--copies 20] [--jobs 4] [--mesh 4.0,3.5,3.5c3] [--mesh-jobs 2] [--targets RUN:EVALID,...]
    python -m freeform.recheck --report            # only rewrite results/recheck.md from what is solved

Why.  finalists.md ranks about fifty designs by the mean of 6 to 10 tolerance copies each, and the
design at the top of such a list is there partly by luck: its mean is biased upward.  New copies,
drawn with another seed after the choice was made, are an unbiased estimate (post.py's draws,
+-0.15 mm on every dimension, same solver and score).  The finer mesh re-solves the exact design
with smaller elements and the SAME frequency-jitter draws, so that the difference is the mesh alone.
A mesh level is the largest element in mm, optionally with netgen's curvature setting after a "c"
("3.5c3": 3.5 mm and curvaturesafety 3; the brief is 5 mm and netgen's default, 2).  On these
bodies the curvature setting is what sets the element size near the metal: 5 -> 3.5 mm alone adds
about 10 % unknowns.

Evaluation only: nothing here is fed back to a search or an agent.  Copies go to the shared
evaluation cache like every other tolerance copy; finer-mesh solves go to a cache of their own
(freeform/cache/recheck_mesh), because they are not the brief's settings.  Solved items are cached,
so an interrupted run picks up where it stopped.
Writes freeform/results/recheck/{copies,mesh}.json and freeform/results/recheck.md.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from . import evaluate as fe, post, spec as spec_mod

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
RUNS = HERE / "runs"
OUT = HERE / "results" / "recheck"
MESH_CACHE = HERE / "cache" / "recheck_mesh"
SEED = 9001                      # not a seed any run used (runs: 0..6)
MESH_TIMEOUT_S = 90 * 60
TARGETS = ["F1_finish_s1_d7f67221_all_c250:09303342",
           "F1_finish_finish_s0_afb9f1c8_body_c250_54d2777f_metal_c250:0af31a5e",
           "F1_rand_s3:c7f66c19",
           "F1_finish_finish_s3_885224e4_metal_c250_9ee119a5_body_c250:34b9062e"]
_lock = threading.Lock()


def say(msg):
    line = "%s  %s" % (time.strftime("%m-%d %H:%M:%S"), msg)
    with _lock:
        print(line, flush=True)
        OUT.mkdir(parents=True, exist_ok=True)
        with open(OUT / "recheck.log", "a", encoding="utf-8") as fh:
            fh.write(line + "\n")


def _dump(path, obj):
    with _lock:
        tmp = Path(str(path) + ".part")
        tmp.write_text(json.dumps(obj, indent=1, default=str))
        tmp.replace(path)


def find_row(target):
    run, eid = target.split(":")
    led = json.loads((RUNS / run / "ledger.json").read_text())
    for h in led["history"]:
        if str(h.get("eval_id", "")).startswith(eid) and h.get("dof") is not None:
            return run, h
    raise SystemExit("no solved design %s in %s" % (eid, run))


def earlier_copies(eval_id):
    """Every tolerance copy of this exact design that a run already solved (any run's robust.json)."""
    seen, ys, failed = set(), [], 0
    for p in sorted(RUNS.glob("*/robust.json")):
        d = (json.loads(p.read_text()).get("designs") or {}).get(eval_id)
        for c in (d or {}).get("copies", []):
            tag = c.get("eval_id") or "%s#%s" % (p.parent.name, c.get("k"))
            if tag in seen:
                continue
            seen.add(tag)
            if c.get("objective") is None:
                failed += 1
            else:
                ys.append(float(c["objective"]))
    return ys, failed


# ------------------------------------------------------------------------ fresh copies --
def fresh_copies(targets, k, jobs):
    out = json.loads((OUT / "copies.json").read_text()) if (OUT / "copies.json").exists() else {}
    with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
        for t in targets:
            run, row = find_row(t)
            say("copies  %s: %d fresh copies of %s (%.1f)" % (run, k, row["eval_id"][:8], row["dof"]))
            r = post._copies(row, k, SEED, post.TOL_MM, OUT / "copies_evals.jsonl", "recheck", None, pool)
            r.update(run=run, eval_id=row["eval_id"], seed=SEED, tol_mm=post.TOL_MM)
            out[t] = r
            _dump(OUT / "copies.json", out)
            say("copies  %s: %s" % (row["eval_id"][:8], [round(c["objective"], 1) if c["objective"] is not None else "failed" for c in r["copies"]]))
    return out


# -------------------------------------------------------------------------- finer mesh --
def _mesh_child(arg):
    a = json.loads(arg)
    spec = spec_mod.expand(a["spec"])
    key0 = fe.eval_key(spec, fe.BRIEF)
    mesh = dict(fe.BRIEF["mesh"], maxh_mm=float(a["maxh"]))
    if a.get("curv"):
        mesh["curvaturesafety"] = float(a["curv"])
    brief = dict(fe.BRIEF, mesh=mesh)
    r = fe.evaluate(spec, log_path=Path(a["log"]), run_tag="recheck_mesh", cache_dir=Path(a["cache"]), brief=brief, jitter_key=key0)
    r["key0"] = key0
    print("@@RESULT@@" + json.dumps(r, default=str), flush=True)


def _level(label):
    """'3.5' -> (3.5, None); '3.5c3' -> (3.5, 3.0)."""
    h, _, c = str(label).partition("c")
    return float(h), (float(c) if c else None)


def _mesh_one(row, label):
    maxh, curv = _level(label)
    arg = json.dumps(dict(spec=row["spec"], maxh=maxh, curv=curv, log=str(OUT / "mesh_evals.jsonl"), cache=str(MESH_CACHE)))
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.Popen([sys.executable, "-c", "import sys; from freeform.recheck import _mesh_child; _mesh_child(sys.argv[1])", arg],
                         cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env=env)
    try:
        out, _ = p.communicate(timeout=MESH_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
        return dict(ok=False, reason="timed out after %d min" % (MESH_TIMEOUT_S // 60))
    for line in reversed(out.splitlines()):
        if line.startswith("@@RESULT@@"):
            return json.loads(line[len("@@RESULT@@"):])
    return dict(ok=False, reason="solver process crashed (exit %d)" % p.returncode)


def _brief_row(res, label):
    sc = res.get("score") or {}
    maxh, curv = _level(label)
    return dict(maxh_mm=maxh, curvaturesafety=curv, ok=bool(res.get("ok")), reason=res.get("reason"), failed_stage=res.get("failed_stage"),
                objective=sc.get("objective") if res.get("ok") else None, nominal=sc.get("objective_nominal"),
                tracked=sc.get("n_trackable_windows"), n_dofs=(res.get("solver") or {}).get("n_dofs"),
                freq_GHz=res.get("freq_GHz"), seconds=res.get("seconds"))


def mesh_check(targets, maxhs, jobs):
    out = json.loads((OUT / "mesh.json").read_text()) if (OUT / "mesh.json").exists() else {}
    work = []
    for t in targets:
        run, row = find_row(t)
        base = fe.CACHE_DIR / (row["eval_id"] + ".json")
        ent = out.setdefault(t, dict(run=run, eval_id=row["eval_id"], levels={}))
        if base.exists():
            ent["levels"]["%g" % fe.BRIEF["mesh"]["maxh_mm"]] = _brief_row(json.loads(base.read_text()), fe.BRIEF["mesh"]["maxh_mm"])
        work += [(t, row, h) for h in maxhs if not (ent["levels"].get(h) or {}).get("ok")]
    _dump(OUT / "mesh.json", out)

    def one(item):
        t, row, h = item
        say("mesh    %s at %s: start" % (row["eval_id"][:8], h))
        res = _mesh_one(row, h)
        if res.get("key0") and res["key0"] != row["eval_id"]:
            res = dict(ok=False, reason="not the same design: %s != %s" % (res["key0"], row["eval_id"]))
        b = _brief_row(res, h)
        with _lock:
            out[t]["levels"][h] = b
        _dump(OUT / "mesh.json", out)
        say("mesh    %s at %s: %s" % (row["eval_id"][:8], h, "%.1f (%s unknowns)" % (b["objective"], b["n_dofs"]) if b["ok"] else "FAILED: %s" % b["reason"]))
    with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
        list(pool.map(one, work))
    return out


# ------------------------------------------------------------------------------ report --
def _stats(ys):
    if not ys:
        return "-", "-", "-", "-"
    sd = float(np.std(ys, ddof=1)) if len(ys) > 1 else float("nan")
    return "%.1f" % np.mean(ys), "%.1f" % sd, "%.1f" % (sd / np.sqrt(len(ys))), "%.1f" % np.min(ys)


def report():
    cp = json.loads((OUT / "copies.json").read_text()) if (OUT / "copies.json").exists() else {}
    ms = json.loads((OUT / "mesh.json").read_text()) if (OUT / "mesh.json").exists() else {}
    L = ["# Final candidates: fresh tolerance copies and a finer mesh", "",
         "Written by freeform/recheck.py.  The ranking in finalists.md picks the best of about fifty copy means, so the "
         "winner's mean is biased upward.  The fresh copies were drawn after the choice (seed %d, about %.2f mm on every "
         "dimension) and are the unbiased number.  se = sd / sqrt(n).  Localization performance is model-only." % (SEED, post.TOL_MM), "",
         "## Tolerance copies", "",
         "| design | from | objective | earlier copies: solved (failed) | mean | lowest | fresh copies: solved (failed) | mean | sd | se | lowest | all copies: n | mean | se |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for t, r in cp.items():
        old, old_failed = earlier_copies(r["eval_id"])
        new = [float(c["objective"]) for c in r["copies"] if c["objective"] is not None]
        m0, _, _, lo0 = _stats(old)
        m1, sd1, se1, lo1 = _stats(new)
        ma, _, sea, _ = _stats(old + new)
        L.append("| %s | %s | %.1f | %d (%d) | %s | %s | %d (%d) | %s | %s | %s | %s | %d | %s | %s |" % (
            r["eval_id"][:8], r["run"], r["objective"], len(old), old_failed, m0, lo0, len(new), len(r["copies"]) - len(new),
            m1, sd1, se1, lo1, len(old) + len(new), ma, sea))
    L += ["", "## Finer mesh (the exact design, same jitter draws)", "",
          "The brief solves with elements up to %g mm.  Frequency shift: largest relative change of an in-band mode against the %g mm solve "
          "(modes matched in order; '-' if the number of in-band modes differs)." % (fe.BRIEF["mesh"]["maxh_mm"], fe.BRIEF["mesh"]["maxh_mm"]), "",
          "| design | from | largest element (mm), curvature setting | unknowns | objective | change | no-jitter score | modes in band | largest frequency shift |",
          "|---|---|---|---|---|---|---|---|---|"]
    for t, e in ms.items():
        lv = e["levels"]
        base = lv.get("%g" % fe.BRIEF["mesh"]["maxh_mm"])
        for key in sorted(lv, key=lambda k: (not lv[k]["ok"], lv[k].get("n_dofs") or 0)):
            b = lv[key]
            if not b["ok"]:
                L.append("| %s | %s | %s | - | failed: %s | - | - | - | - |" % (e["eval_id"][:8], e["run"], key, (b.get("reason") or "")[:80]))
                continue
            ch, sh = "-", "-"
            if base and base["ok"] and b is not base:
                ch = "%+.1f" % (b["objective"] - base["objective"])
                f0, f1 = base.get("freq_GHz") or [], b.get("freq_GHz") or []
                if f0 and len(f0) == len(f1):
                    sh = "%.2f %%" % (100.0 * float(np.max(np.abs(np.array(f1) - np.array(f0)) / np.array(f0))))
            L.append("| %s | %s | %s | %s | %.1f | %s | %s | %d | %s |" % (
                e["eval_id"][:8], e["run"], key, b["n_dofs"], b["objective"], ch,
                "%.1f" % b["nominal"] if b.get("nominal") is not None else "-", len(b.get("freq_GHz") or []), sh))
    (HERE / "results" / "recheck.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--targets", default=",".join(TARGETS), help="RUN:EVALID,... (the first 8 characters of the design id)")
    ap.add_argument("--copies", type=int, default=20)
    ap.add_argument("--jobs", type=int, default=4, help="copies solved at the same time")
    ap.add_argument("--mesh", default="4.0,3.5", help="mesh levels to re-solve at: largest element in mm, with 'c<n>' for the curvature setting ('' for none)")
    ap.add_argument("--mesh-jobs", type=int, default=2)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    if a.report:
        print(report())
        return
    OUT.mkdir(parents=True, exist_ok=True)
    n = str(a.threads)
    os.environ.update(ME295_THREADS=n, OMP_NUM_THREADS=n, OPENBLAS_NUM_THREADS=n, MKL_NUM_THREADS=n)
    targets = [t for t in a.targets.split(",") if t]
    maxhs = ["%g" % _level(v)[0] + ("c%g" % _level(v)[1] if _level(v)[1] else "") for v in a.mesh.split(",") if v]
    say("######## recheck start: %d designs, %d fresh copies each (%d at once), mesh %s (%d at once)" % (len(targets), a.copies, a.jobs, maxhs, a.mesh_jobs))
    th = threading.Thread(target=mesh_check, args=(targets, maxhs, a.mesh_jobs)) if maxhs else None
    if th:
        th.start()
    if a.copies > 0:
        fresh_copies(targets, a.copies, a.jobs)
    if th:
        th.join()
    report()
    say("######## recheck finished. Report: freeform/results/recheck.md")


if __name__ == "__main__":
    main()
