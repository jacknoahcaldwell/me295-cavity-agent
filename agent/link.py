r"""link.py -- a file-drop link between the machine the agent runs on and the machine that solves.

Why: the agent (the `claude` command) runs on one computer, the D5 solver needs the other (11 GB
per solve).  Nothing listens on either machine: both sides only read and write small files in one
shared folder, so there is no remote login and no tunnel.

    req/<round>/<id>.json      a request, written by the agent side
    res/<round>/<id>.started   the worker has begun it
    res/<round>/<id>.json      the response, written by the worker
    req/<round>/<id>.cancel    the agent side gave up before the worker started
    worker.json                the worker's heartbeat (every minute)
    rounds/<round>/...         files the agent side hands over (the transcript)

The shared folder is a `target`:
    a plain path                 a folder both machines see (a synced folder, a network share, or
                                 a local folder for testing)
    rclone:<remote>:<path>       any storage rclone can reach (Google Drive, Dropbox, ...); every
                                 read and write is one rclone command, no sync client involved.
                                 rclone.exe is found on PATH or through ME295_RCLONE.

Standard library only: the agent-side tool (agent/dk_link.py) imports nothing else.
"""
from __future__ import annotations

import json
import os
import secrets
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

HEARTBEAT_S = 60
STALE_S = 20 * 60          # no heartbeat for this long = the worker is not running


class Link:
    def __init__(self, target):
        self.target = str(target)
        self.rclone = self.target.startswith("rclone:")
        if self.rclone:
            self.remote = self.target[len("rclone:"):].rstrip("/")
            self.exe = os.environ.get("ME295_RCLONE") or shutil.which("rclone") or "rclone"
        else:
            self.root = Path(self.target)

    # ------------------------------------------------------------------ rclone plumbing
    def _rc(self, args, **kw):
        return subprocess.run([self.exe] + args + ["--retries", "5", "--low-level-retries", "10", "--contimeout", "30s",
                                                   "--timeout", "120s", "-q"], capture_output=True, text=True,
                              encoding="utf-8", errors="replace", **kw)

    # ------------------------------------------------------------------------ file ops
    def put(self, rel, text):
        """Write a whole file; a reader never sees half of it."""
        if self.rclone:
            with tempfile.TemporaryDirectory() as d:
                p = Path(d) / Path(rel).name
                p.write_text(text, encoding="utf-8")
                r = self._rc(["copyto", str(p), "%s/%s" % (self.remote, rel)])
            if r.returncode != 0:
                raise OSError("rclone copyto failed (%d): %s" % (r.returncode, r.stderr.strip()[:300]))
            return
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(p.name + ".tmp%s" % secrets.token_hex(3))
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, p)

    def put_file(self, rel, path):
        self.put(rel, Path(path).read_text(encoding="utf-8", errors="replace"))

    def get(self, rel):
        """The file's text, or None if it is not there (yet)."""
        if self.rclone:
            r = self._rc(["cat", "%s/%s" % (self.remote, rel)])
            if r.returncode in (3, 4):                       # directory / file not found
                return None
            if r.returncode != 0:
                raise OSError("rclone cat failed (%d): %s" % (r.returncode, r.stderr.strip()[:300]))
            return r.stdout
        p = self.root / rel
        try:
            return p.read_text(encoding="utf-8")
        except (FileNotFoundError, PermissionError):
            return None

    def ls(self, rel):
        """Every file under rel, as posix paths relative to rel."""
        if self.rclone:
            r = self._rc(["lsf", "-R", "--files-only", "%s/%s" % (self.remote, rel)])
            if r.returncode in (3, 4):
                return []
            if r.returncode != 0:
                raise OSError("rclone lsf failed (%d): %s" % (r.returncode, r.stderr.strip()[:300]))
            return [x.strip() for x in r.stdout.splitlines() if x.strip()]
        base = self.root / rel
        if not base.exists():
            return []
        return [p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file() and ".tmp" not in p.name]

    def get_json(self, rel):
        t = self.get(rel)
        if not t:
            return None
        try:
            return json.loads(t)
        except json.JSONDecodeError:                         # caught mid-write by a sync client: read it again later
            return None


def ping(target, wait_s=180):
    """Link check from the agent side: is the worker alive, and how long does a round trip take?"""
    link = Link(target)
    age = heartbeat_age(link)
    print("worker heartbeat: %s" % ("none found (is the worker running?)" if age is None else "%.0f s ago" % age))
    t0 = time.time()
    r = call(link, "D5_agent_s0", "ping", timeout_s=wait_s)
    if r.get("ok"):
        print("answer from %s after %.0f s: the link works" % (r.get("host"), time.time() - t0))
    else:
        print("no answer within %d s: %s" % (wait_s, r.get("error")))
    return bool(r.get("ok"))


def heartbeat_age(link, now=None):
    """Seconds since the worker last said it was alive (None if it never has)."""
    hb = link.get_json("worker.json")
    if not hb or "t" not in hb:
        return None
    return (now or time.time()) - float(hb["t"])


def wait_for_worker(link, fresh_s=3 * HEARTBEAT_S, poll_s=30.0, say=print, every_s=600.0):
    """Block until the worker's heartbeat is fresh; returns the seconds waited.  A network outage
    on either machine (2026-12-01: the solver machine's Wi-Fi was down for 11.7 h) then only
    pauses the campaign instead of using up the attempts of every round that is left."""
    t0, told = time.time(), None
    while True:
        try:
            age = heartbeat_age(link)
        except OSError:
            age = None
        if age is not None and age < fresh_s:
            if told is not None:
                say("the solver machine is back after %.0f min" % ((time.time() - t0) / 60))
            return time.time() - t0
        if told is None or time.time() - told > every_s:
            told = time.time()
            say("waiting for the solver machine (last heartbeat %s)"
                % ("never" if age is None else "%.0f min ago" % (age / 60)))
        time.sleep(poll_s)


def call(link, rid, op, payload=None, poll_s=5.0, stale_s=None, timeout_s=None, on_wait=None):
    """Send one request and wait for its response (a dict with at least "ok").

    Waits as long as the worker is alive or has started the request (a hill climb takes hours).
    If the worker has not started it and its heartbeat is older than stale_s, the request is
    cancelled and an error comes back, so nothing is solved later behind the caller's back.
    stale_s defaults to STALE_S, or to the environment's ME295_LINK_STALE_S (the campaign launcher
    sets a few hours, so that an outage in the middle of a round is waited out)."""
    if stale_s is None:
        stale_s = float(os.environ.get("ME295_LINK_STALE_S") or STALE_S)
    if not (isinstance(rid, str) and rid and all(c.isalnum() or c == "_" for c in rid)):
        raise ValueError("bad round name %r" % (rid,))            # it becomes a folder name on both sides
    name = "%013d_%s" % (int(time.time() * 1000), secrets.token_hex(4))
    link.put("req/%s/%s.json" % (rid, name), json.dumps(dict(id=name, round=rid, op=op, payload=payload or {},
                                                             t=time.time())))
    t0, n = time.time(), 0
    while True:
        res = link.get_json("res/%s/%s.json" % (rid, name))
        if res is not None:
            return res
        n += 1
        if on_wait:
            on_wait(time.time() - t0)
        if n % 12 == 0 or (timeout_s and time.time() - t0 > timeout_s):
            started = link.get("res/%s/%s.started" % (rid, name)) is not None
            age = heartbeat_age(link)
            dead = age is None or age > stale_s
            if not started and (dead and time.time() - t0 > stale_s or (timeout_s and time.time() - t0 > timeout_s)):
                link.put("req/%s/%s.cancel" % (rid, name), "cancelled")
                time.sleep(2 * poll_s)                       # it may have been picked up just now
                res = link.get_json("res/%s/%s.json" % (rid, name))
                if res is not None:
                    return res
                if link.get("res/%s/%s.started" % (rid, name)) is None:
                    return dict(ok=False, error="the solver machine is not answering (last heartbeat %s). Nothing was "
                                "charged for this command. Wait a few minutes and send it again."
                                % ("never" if age is None else "%d min ago" % (age // 60)))
        time.sleep(poll_s)


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        sys.exit("usage: python agent/link.py TARGET      (checks the link from the agent's machine)")
    sys.exit(0 if ping(sys.argv[1]) else 1)
