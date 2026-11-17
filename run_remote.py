r"""run_remote.py -- the D3 family comparison on any machine (Windows, macOS, Linux).

Which way of breaking symmetry localizes best?  Brief D2 (150 mL, 2 probes, % of the fluid
localizable in 3D), same optimizer and 20 solver calls per run, three families:
    loft3     3 elliptical sections, offset and rotated (15 numbers)
    harmonic  cylinder with a low-order harmonic wall perturbation (15 numbers)
    posts3    symmetric frustum + 3 off-axis posts (14 numbers)

    python run_remote.py --plan            # show what would run (nothing is solved)
    python run_remote.py                   # run it (auto-picks how many solves run at once)
    python run_remote.py --jobs 3 --hours 20

Order: smoke test of each new family -> Bayesian optimization seeds 0-2 -> random search seeds
0-2 -> Bayesian optimization seeds 3-4.  Finished runs are skipped, so re-running resumes after
a crash, reboot or Ctrl-C.  Progress: runs/remote.log (one line per step) and runs/logs/<step>.log.
Report (refreshed after every step): results/D3_family_compare.md, D3_family_curves.png,
D3_family_gallery.png.  When done: python pack_results.py  ->  a zip to bring back.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parent
RUNS = REPO / "runs"
LOGS = RUNS / "logs"
LOG = RUNS / "remote.log"
PY = sys.executable
B = "D2"
GB_PER_SOLVE = 3.0          # peak RAM of one 3D solve at 150 mL (MAX_DOFS_3D cap), with margin
FAMILIES = ("harmonic", "posts3", "loft3")

SMOKE = {
    "harmonic": {"family": "harmonic", "params": {"r0": 24, "taper": 0.05, "bulge": -0.1, "m1": [0.1, 0, 0, 0.05],
                                                  "m2": [0.08, -0.05, 0.03, 0], "m3": [0, 0.04, 0, 0]}},
    "posts3": {"family": "frustum", "params": {"r_bot": 26, "r_top": 22}, "features3d": [
        {"type": "offaxis_post", "end": "bottom", "r_frac": 0.6, "angle_deg": 20, "post_r": 3, "post_len": 30},
        {"type": "offaxis_post", "end": "bottom", "r_frac": 0.3, "angle_deg": 150, "post_r": 4, "post_len": 20},
        {"type": "offaxis_post", "end": "top", "r_frac": 0.5, "angle_deg": 260, "post_r": 3.5, "post_len": 40}]},
}


# ------------------------------------------------------------------ machine
def total_free_gb():
    """(total, available) RAM in GB; (None, None) if unknown."""
    try:
        import psutil
        v = psutil.virtual_memory()
        return v.total / 2**30, v.available / 2**30
    except ImportError:
        pass
    if os.name == "nt":
        import ctypes

        class MS(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + \
                       [(n, ctypes.c_ulonglong) for n in ("tp", "ap", "tpf", "apf", "tv", "av", "aev")]
        m = MS(); m.dwLength = ctypes.sizeof(MS)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.tp / 2**30, m.ap / 2**30
    if Path("/proc/meminfo").exists():
        d = {l.split(":")[0]: int(l.split()[1]) for l in Path("/proc/meminfo").read_text().splitlines() if l.split()[1:]}
        return d["MemTotal"] / 2**20, d.get("MemAvailable", d["MemFree"]) / 2**20
    if sys.platform == "darwin":
        try:
            tot = int(subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True).stdout) / 2**30
            vm = subprocess.run(["vm_stat"], capture_output=True, text=True).stdout
            page = 16384 if "16384" in vm.splitlines()[0] else 4096
            pages = {l.split(":")[0]: int(l.split(":")[1].strip().rstrip(".")) for l in vm.splitlines()[1:] if ":" in l}
            free = (pages.get("Pages free", 0) + pages.get("Pages inactive", 0) + pages.get("Pages purgeable", 0)) * page
            return tot, free / 2**30
        except Exception:
            pass
    return None, None


def keep_awake():
    """Stop the machine from sleeping while this runs (the display may still turn off)."""
    if os.name == "nt":
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)   # CONTINUOUS | SYSTEM_REQUIRED
        return "Windows: sleep blocked while this runs"
    if sys.platform == "darwin":
        subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])
        return "macOS: caffeinate -i while this runs"
    return "Linux: not handled; disable suspend yourself (e.g. systemd-inhibit python run_remote.py)"


def log(msg):
    line = "%s  %s" % (time.strftime("%m-%d %H:%M:%S"), msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


# ------------------------------------------------------------------ plan
def steps(families, bo_seeds_first, random_seeds, bo_seeds_later, label=""):
    """label ("" or e.g. "cap400k") keeps a variant set apart: runs/D2cap400k_bo_posts3_s0."""
    out = []
    for mode, seeds in (("bo", bo_seeds_first), ("random", random_seeds), ("bo", bo_seeds_later)):
        for s in seeds:
            for fam in families:
                out.append(dict(name="%s_%s_s%d%s" % (mode, fam, s, "_" + label if label else ""),
                                done=RUNS / ("%s%s_%s_%s_s%d" % (B, label, mode, fam, s)) / "summary.json",
                                args=["-m", "baselines.run_baseline", "--arm", mode, "--brief", B, "--family", fam,
                                      "--seeds", str(s)] + (["--label", label] if label else [])))
    return out


def seeds(txt):
    return [int(x) for x in txt.split(",") if x.strip()] if txt else []


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jobs", type=int, default=0, help="solves at once (default: from cores and RAM)")
    ap.add_argument("--hours", type=float, default=24.0, help="stop starting new runs after this long")
    ap.add_argument("--families", default=",".join(FAMILIES))
    ap.add_argument("--bo-seeds", default="0,1,2")
    ap.add_argument("--random-seeds", default="0,1,2")
    ap.add_argument("--more-bo-seeds", default="3,4")
    ap.add_argument("--no-smoke", action="store_true")
    ap.add_argument("--plan", action="store_true", help="print the plan and exit")
    ap.add_argument("--max-dofs", type=int, default=0,
                    help="raise the mesh-size cap (default 260000 unknowns, sized for 7.7 GB RAM). Runs a "
                         "SEPARATE, labelled set (runs/D2cap<N>k_...) with its own cache folder; the main "
                         "set is not touched. Pass --gb-per-solve and --jobs to match.")
    ap.add_argument("--gb-per-solve", type=float, default=GB_PER_SOLVE,
                    help="peak RAM of one solve, GB: a new run starts only with this much free")
    ap.add_argument("--timeout-min", type=float, default=0.0, help="kill a solve after this long (default 20)")
    a = ap.parse_args()

    RUNS.mkdir(exist_ok=True); LOGS.mkdir(exist_ok=True)
    cores = os.cpu_count() or 2
    tot, free = total_free_gb()
    jobs = a.jobs or max(1, min(cores // 2, int(((tot or 8) - 2) // a.gb_per_solve)))
    threads = max(1, cores // jobs)
    fams = [f for f in a.families.split(",") if f]
    label = "cap%dk" % (a.max_dofs // 1000) if a.max_dofs else ""
    todo = steps(fams, seeds(a.bo_seeds), seeds(a.random_seeds), seeds(a.more_bo_seeds), label)
    pending = [s for s in todo if not s["done"].exists()]
    if label:
        print("RAISED MESH CAP: %d unknowns (default 260000). Separate set '%s', %.1f GB assumed per solve."
              % (a.max_dofs, label, a.gb_per_solve))
    print("machine: %d cores, %s GB RAM -> %d solve(s) at once, %d threads each" %
          (cores, "%.0f" % tot if tot else "?", jobs, threads))
    print("%d runs planned, %d already done, %d to go (each ~20 solves; ~10-60 min per run per job)"
          % (len(todo), len(todo) - len(pending), len(pending)))
    for s in todo:
        print("   %-24s %s" % (s["name"], "done" if s["done"].exists() else "to run"))
    if a.plan:
        return

    log("######## run_remote.py start: %d jobs x %d threads, %d runs to go%s; %s"
        % (jobs, threads, len(pending), " [mesh cap %d, set %s]" % (a.max_dofs, label) if label else "", keep_awake()))
    deadline = datetime.now() + timedelta(hours=a.hours)
    env = dict(os.environ, ME295_THREADS=str(threads), OMP_NUM_THREADS=str(threads),
               OPENBLAS_NUM_THREADS=str(threads), MKL_NUM_THREADS=str(threads), PYTHONIOENCODING="utf-8")
    if a.max_dofs:
        env["ME295_MAX_DOFS_3D"] = str(a.max_dofs)
    if a.timeout_min:
        env["ME295_EVAL_TIMEOUT_MIN"] = str(a.timeout_min)

    # smoke test: one hand-made design of each new family must solve, or that family is skipped
    if not a.no_smoke:
        sys.path.insert(0, str(REPO))
        os.environ.update({k: env[k] for k in ("ME295_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")})
        from baselines.run_baseline import evaluate_isolated
        from cavity.forecast import objective
        for fam, spec in SMOKE.items():
            if fam not in fams:
                continue
            t = time.time()
            res = evaluate_isolated(spec, B, RUNS / "smoke_evals.jsonl", "smoke_" + fam)
            log("smoke test %s: ok=%s objective=%s %s(%.1f min)" % (
                fam, res.get("ok"), "%.1f" % objective(res["score"]) if res.get("ok") else "-",
                "" if res.get("ok") else "reason=%s " % res.get("reason"), (time.time() - t) / 60))
            if not res.get("ok"):
                log("   %s SKIPPED: its smoke-test design did not solve (see runs/smoke_evals.jsonl)" % fam)
                pending = [s for s in pending if "_%s_" % fam not in s["name"]]

    running, attempts = [], {}
    while pending or running:
        for job in list(running):                                    # reap finished jobs
            p, s, t0, fh = job
            if p.poll() is None:
                continue
            fh.close(); running.remove(job)
            ok = s["done"].exists()
            log("%-24s END rc=%d %.1f min%s" % (s["name"], p.returncode, (time.time() - t0) / 60, "" if ok else "  (no summary)"))
            if not ok and attempts[s["name"]] < 2:
                pending.insert(0, s)                                 # one retry
            subprocess.run([PY, "-m", "analysis.family_compare"], cwd=REPO, env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        can_start = pending and len(running) < jobs and datetime.now() < deadline
        if can_start and running:
            _, free = total_free_gb()
            can_start = free is None or free >= a.gb_per_solve
        if can_start:
            s = pending.pop(0)
            attempts[s["name"]] = attempts.get(s["name"], 0) + 1
            fh = open(LOGS / (s["name"] + ".log"), "a", encoding="utf-8")
            fh.write("\n==== START %s attempt %d\n" % (time.strftime("%m-%d %H:%M:%S"), attempts[s["name"]])); fh.flush()
            p = subprocess.Popen([PY, "-u"] + s["args"], cwd=REPO, env=env, stdout=fh, stderr=subprocess.STDOUT)
            running.append((p, s, time.time(), fh))
            log("%-24s START (attempt %d, %d running)" % (s["name"], attempts[s["name"]], len(running)))
            time.sleep(20)                                           # let it allocate before the next RAM check
            continue
        if pending and not running and datetime.now() >= deadline:
            log("deadline reached; %d runs not started" % len(pending))
            break
        time.sleep(15)
    subprocess.run([PY, "-m", "analysis.family_compare"], cwd=REPO, env=env, stdout=subprocess.DEVNULL)
    log("######## run_remote.py finished. Report: results/D3_family_compare.md   Bring back: python pack_results.py")


if __name__ == "__main__":
    main()
