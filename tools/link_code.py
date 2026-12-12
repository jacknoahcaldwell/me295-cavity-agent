r"""link_code.py -- move uncommitted code between the two machines through the shared link folder.

    python tools\link_code.py push --link <link folder>      here: package what differs from the last commit
    python <link folder>\code\link_code.py pull              there: run from inside the me295-d4 folder

push packages every modified or new code file (agent, analysis, baselines, cavity, tests, tools and
the top-level scripts; never runs/, results/ or cache/) into <link folder>/code/d4_code.zip, with a
manifest and a copy of this script, so the other machine needs nothing but Python to pull.
pull unpacks over the working copy.  A file that already exists there with different content is
first copied to _link_backup/<time>/, so nothing is lost; git on that side still shows every change.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import socket
import subprocess
import sys
import time
import zipfile
from pathlib import Path

DIRS = ("agent/", "analysis/", "baselines/", "cavity/", "tests/", "tools/")
SKIP = ("tools/stop_new_rounds_at.py",)        # exists untracked on both machines already


def sha(b):
    return hashlib.sha256(b).hexdigest()


def push(repo, link):
    out = subprocess.run(["git", "ls-files", "-m", "-o", "--exclude-standard"], cwd=repo, capture_output=True, text=True,
                         check=True).stdout.splitlines()
    files = sorted({f for f in out if (f.startswith(DIRS) or ("/" not in f and f.endswith(".py"))) and f not in SKIP
                    and (repo / f).is_file()})
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True, check=True).stdout.strip()
    code = Path(link) / "code"
    code.mkdir(parents=True, exist_ok=True)
    tmp = code / "d4_code.zip.part"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(repo / f, f)
    tmp.replace(code / "d4_code.zip")
    man = dict(base_commit=head, host=socket.gethostname(), time=time.strftime("%Y-%m-%d %H:%M:%S"),
               files={f: sha((repo / f).read_bytes()) for f in files})
    (code / "manifest.json").write_text(json.dumps(man, indent=1))
    shutil.copyfile(Path(__file__), code / "link_code.py")
    print("%d files packaged on top of commit %s -> %s" % (len(files), head[:7], code / "d4_code.zip"))
    for f in files:
        print("   " + f)


def pull(repo, code):
    if not (repo / "cavity" / "evaluate.py").exists():
        sys.exit("run this from inside the me295-d4 folder (cavity\\evaluate.py not found in %s)" % repo)
    man = json.loads((code / "manifest.json").read_text())
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True).stdout.strip()
    print("package from %s, %s, made on top of commit %s" % (man["host"], man["time"], man["base_commit"][:7]))
    if head and head != man["base_commit"]:
        print("NOTE: this copy is at commit %s, not %s. The files are unpacked anyway; check `git diff` afterwards."
              % (head[:7], man["base_commit"][:7]))
    backup = repo / "_link_backup" / time.strftime("%Y%m%d_%H%M%S")
    new = changed = same = 0
    with zipfile.ZipFile(code / "d4_code.zip") as z:
        for f in z.namelist():
            data = z.read(f)
            if sha(data) != man["files"].get(f):
                sys.exit("%s does not match the manifest: the package is still syncing, try again in a minute" % f)
            p = repo / f
            if p.exists():
                if sha(p.read_bytes()) == sha(data):
                    same += 1
                    continue
                (backup / f).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(p, backup / f)
                changed += 1
            else:
                new += 1
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
    print("%d new files, %d replaced%s, %d already identical" % (
        new, changed, " (previous versions kept in %s)" % backup if changed else "", same))
    print("check:  ..\\.venv-me295\\Scripts\\python -m pytest -q tests")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["push", "pull"])
    ap.add_argument("--link", default=None, help="push: the shared link folder")
    a = ap.parse_args()
    if a.what == "push":
        if not a.link:
            ap.error("push needs --link")
        push(Path(__file__).resolve().parents[1], a.link)
    else:
        pull(Path.cwd(), Path(__file__).resolve().parent)


if __name__ == "__main__":
    main()
