r"""link.py -- running a free-exploration round with the model on one machine and the solver on another.

It reuses the project's file-drop link (agent/link.py, agent/link_worker.py) WITHOUT editing it: the
worker's tables are set, in this process only, to the free brief's round names, tool, runner and
folders.  So this worker serves ONLY free rounds (F1_free_s<n>), and the D6 worker must not run on
the same link folder at the same time (it would answer a free round's requests with "bad round
name" first).

    solver machine (from me295-d4):
        python -m freeform.link worker --link C:\...\me295_link [--threads 16]
        python -m freeform.link push   --link C:\...\me295_link        the freeform code for the other machine
    model machine (from me295-d4), after the push has synced:
        python <link folder>\gofree.py --seed 0 --budget 120

`push` writes code/free_code.zip, code/free_manifest.json and gofree.py into the link folder.
gofree.py unpacks the package into me295-d4/freeform there and starts freeform.run_agent --link.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import socket
import sys
import time
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
ROUND_RE = re.compile(r"F1_free_s\d+(_b\d+)?")
COMMANDS = ("status", "check", "try", "climb", "show", "validate")
PACKAGE = ["__init__.py", "decision.py", "design.py", "dk.py", "evaluate.py", "gallery.py", "link.py", "post.py", "printcheck.py", "run_agent.py",
           "search.py", "solve.py", "spec.py", "tube.py", "README.md", "workspace/CLAUDE.md", "workspace/.claude/skills/design-kit/SKILL.md"]

GOFREE = r'''r"""Start a free-exploration round from the model's machine.  Run from inside the me295-d4 folder:

    ..\.venv-me295\Scripts\python <this folder>\gofree.py --seed 0 --budget 120

Unpacks the freeform package next to the project code, then runs freeform.run_agent with this folder
as the link.  The solver machine must be running `python -m freeform.link worker --link <its copy of
this folder>` (and NOT the D6 link worker)."""
import hashlib
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

link = Path(__file__).resolve().parent
if not Path("cavity/evaluate.py").exists():
    sys.exit("run this from inside the me295-d4 folder")
man = json.loads((link / "code" / "free_manifest.json").read_text())
with zipfile.ZipFile(link / "code" / "free_code.zip") as z:
    for f in z.namelist():
        data = z.read(f)
        if hashlib.sha256(data).hexdigest() != man["files"].get(f):
            sys.exit("%s does not match the manifest: the package is still syncing, try again in a minute" % f)
    for f in z.namelist():
        p = Path("freeform") / f
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(z.read(f))
print("freeform package of %s unpacked (%d files)" % (man["time"], len(man["files"])))
env = dict(os.environ)
env.setdefault("ME295_AGENT_WS", r"D:\Users\jcaldwel\me295_agent_ws")
env.setdefault("ME295_LINK_STALE_S", str(150 * 60))
sys.exit(subprocess.run([sys.executable, "-m", "freeform.run_agent", "--link", str(link)] + sys.argv[1:], env=env).returncode)
'''


def push(link):
    code = Path(link) / "code"
    code.mkdir(parents=True, exist_ok=True)
    tmp = code / "free_code.zip.part"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in PACKAGE:
            z.write(HERE / f, f)
    tmp.replace(code / "free_code.zip")
    man = dict(host=socket.gethostname(), time=time.strftime("%Y-%m-%d %H:%M:%S"),
               files={f: hashlib.sha256((HERE / f).read_bytes()).hexdigest() for f in PACKAGE})
    (code / "free_manifest.json").write_text(json.dumps(man, indent=1))
    (Path(link) / "gofree.py").write_text(GOFREE, encoding="utf-8")
    print("%d files packaged -> %s; launcher: %s" % (len(PACKAGE), code / "free_code.zip", Path(link) / "gofree.py"))


def wait_until_alone(link, fresh_s=150.0, say=print, sleep=time.sleep):
    """Two workers on one link folder would both answer: the D6 worker refuses a free round's
    requests as "bad round name" before this one sees them.  So wait until no other worker's
    heartbeat is fresh.  Returns the seconds waited."""
    import agent.link as lk
    t0, told = time.time(), 0.0
    while True:
        age = lk.heartbeat_age(link)
        if age is None or age > fresh_s:
            return time.time() - t0
        if time.time() - told >= 30.0:
            say("another link worker is alive on this folder (its heartbeat is %.0f s old). Stop it (Ctrl+C in its "
                "window); this one starts by itself %d s after the last heartbeat." % (age, fresh_s))
            told = time.time()
        sleep(5.0)


def worker(link, threads=0, poll=5.0, once=False, force=False, rounds=3):
    """The project's link worker, pointed at the free brief for this process."""
    import agent.link as lk
    import agent.link_worker as lw
    if not force and not once:
        wait_until_alone(lk.Link(link))
    lw.ROUND_RE = ROUND_RE
    lw.BRIEFS = {"F1": dict(tool=str(HERE / "dk.py"), commands=COMMANDS, runner="freeform.run_agent",
                            post="freeform.gallery", report="freeform.gallery")}
    lw.REPO = HERE                                            # round folders: freeform/runs/<round>
    lw.LOG = HERE / "runs" / "link_worker.log"
    os.environ["PYTHONPATH"] = str(REPO) + os.pathsep + os.environ.get("PYTHONPATH", "")
    n = str(threads or max(2, (os.cpu_count() or 2) // max(1, int(rounds))))
    os.environ.update(ME295_THREADS=n, OMP_NUM_THREADS=n, OPENBLAS_NUM_THREADS=n, MKL_NUM_THREADS=n)
    lw.serve(lk.Link(link), poll_s=poll, once=once, rounds=max(1, int(rounds)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["worker", "push"])
    ap.add_argument("--link", required=True, help="the shared link folder")
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--poll", type=float, default=5.0)
    ap.add_argument("--force", action="store_true", help="worker: do not wait for another worker's heartbeat to go stale")
    ap.add_argument("--rounds", type=int, default=3, help="worker: free rounds served at the same time (a free solve needs 1-2 GB)")
    a = ap.parse_args()
    if a.what == "push":
        return push(a.link)
    worker(a.link, a.threads, a.poll, force=a.force, rounds=a.rounds)


if __name__ == "__main__":
    main()
