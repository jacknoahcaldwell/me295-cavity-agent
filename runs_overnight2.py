r"""Second overnight pipeline: waits for the first to finish, then the structural no-agent arms
(multi-family BO, random family switch) on the baselines that have agent rounds."""
import subprocess, sys, time
from pathlib import Path
REPO = Path(__file__).resolve().parent
PY = sys.executable
LOG1 = REPO / "runs" / "overnight.log"
LOG = REPO / "runs" / "overnight2.log"
while "==== plots (final)  END" not in LOG1.read_text(encoding="utf-8", errors="replace"):
    time.sleep(60)

def step(name, args):
    t = time.time()
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write("\n==== %s  START %s\n" % (name, time.strftime("%H:%M:%S"))); fh.flush()
        rc = subprocess.run([PY, "-u", "-m"] + args, cwd=REPO, stdout=fh, stderr=subprocess.STDOUT).returncode
        fh.write("==== %s  END rc=%d  %.1f min\n" % (name, rc, (time.time() - t) / 60)); fh.flush()

for s in (0, 1, 2):
    for arm in ("multi", "switch"):
        step("%s on BO s%d" % (arm, s), ["baselines.structural_arms", "--arm", arm,
                                         "--baseline", "D0_bo_frustum_s%d" % s, "--extra", "12"])
step("plots (final 2)", ["analysis.plot_runs"])
