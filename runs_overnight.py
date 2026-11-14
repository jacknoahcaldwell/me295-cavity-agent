r"""Overnight pipeline (2026-11-13): baselines, agent rounds with equal-budget controls, figures.
Runs sequentially (2 vCPU machine).  Progress: runs/overnight.log."""
import subprocess, sys, time, json
from pathlib import Path
REPO = Path(__file__).resolve().parent
PY = sys.executable
LOG = REPO / "runs" / "overnight.log"

def step(name, args):
    t = time.time()
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write("\n==== %s  START %s\n" % (name, time.strftime("%H:%M:%S"))); fh.flush()
        rc = subprocess.run([PY, "-u", "-m"] + args, cwd=REPO, stdout=fh, stderr=subprocess.STDOUT).returncode
        fh.write("==== %s  END rc=%d  %.1f min\n" % (name, rc, (time.time() - t) / 60)); fh.flush()
    return rc

(REPO / "runs").mkdir(exist_ok=True)
step("BO s0", ["baselines.run_baseline", "--arm", "bo", "--seeds", "0"])
step("agent round r1 (on BO s0)", ["agent.run_round", "--baseline", "D0_bo_frustum_s0", "--extra", "12", "--tag", "r1"])
step("plots (after r1)", ["analysis.plot_runs"])
for s in (1, 2):
    step("BO s%d" % s, ["baselines.run_baseline", "--arm", "bo", "--seeds", str(s)])
step("agent round r2 (on BO s1)", ["agent.run_round", "--baseline", "D0_bo_frustum_s1", "--extra", "12", "--tag", "r2"])
for s in (0, 1, 2):
    step("random s%d" % s, ["baselines.run_baseline", "--arm", "random", "--seeds", str(s)])
step("agent round r3 (on BO s2)", ["agent.run_round", "--baseline", "D0_bo_frustum_s2", "--extra", "12", "--tag", "r3"])
for s in (3, 4):
    step("BO s%d" % s, ["baselines.run_baseline", "--arm", "bo", "--seeds", str(s)])
for s in (3, 4):
    step("random s%d" % s, ["baselines.run_baseline", "--arm", "random", "--seeds", str(s)])
step("plots (final)", ["analysis.plot_runs"])
