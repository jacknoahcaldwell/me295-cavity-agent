r"""ramgate.py -- start a solve only when the machine has the RAM for it, with other solves counted.

Several agent rounds can solve on one machine at the same time (agent/link_worker.py serves each
round in its own thread).  A solve takes its memory minutes after it starts, so "free RAM now" says
nothing about a solve that started a moment ago.  Every solve therefore leaves a small file in
runs/_solving/ while it runs, and a new solve waits until

    free RAM  -  RESERVE_GB x (other solves started less than RAMP_S ago, or held)  >=  need_gb

After RAMP_S a running solve is taken to have reached its size, which free RAM then shows.
The check and the registration happen under one lock file, so two solves cannot both take the
last room.  A wait longer than wait_s ends with the solve starting anyway (the wait is recorded
with the call).  stdlib only.
"""
from __future__ import annotations

import ctypes
import json
import os
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SLOTS = REPO / "runs" / "_solving"
RESERVE_GB = float(os.environ.get("ME295_SOLVE_GB", "7"))       # what a starting solve is assumed to need (the
#                               sparsecholesky factorisation peaks at 6 GB at 390k unknowns; 16 with the old one)
RAMP_S = 300.0               # a solve older than this shows its memory in the free-RAM figure
HOLD_S = 2 * 3600.0          # a held reservation (a multi-solve step) lapses after this, whatever happens
LOCK_STALE_S = 60.0


def free_gb():
    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + \
                   [(n, ctypes.c_ulonglong) for n in ("tp", "ap", "tpf", "apf", "tv", "av", "aev")]
    m = MS(); m.dwLength = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ap / 2**30


class _Lock:
    """One process at a time between the check and the registration (a lock file; a lock left by a
    killed process is taken over after LOCK_STALE_S)."""

    def __enter__(self):
        SLOTS.mkdir(parents=True, exist_ok=True)
        self.p = SLOTS / "gate.lock"
        while True:
            try:
                os.close(os.open(self.p, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
                return self
            except (FileExistsError, PermissionError):
                try:
                    if time.time() - self.p.stat().st_mtime > LOCK_STALE_S:
                        self.p.unlink()
                        continue
                except OSError:
                    pass
                time.sleep(0.2)

    def __exit__(self, *exc):
        try:
            self.p.unlink()
        except OSError:
            pass


def reserved_gb(now=None, mine=None):
    """RAM that other registered solves have not taken yet."""
    now = time.time() if now is None else now
    n = 0
    for f in SLOTS.glob("*.json"):
        if mine is not None and f == mine:
            continue
        try:
            d = json.loads(f.read_text())
            until = float(d["until"])
        except (OSError, ValueError, KeyError, TypeError):
            continue
        if now < until:
            n += 1
        elif now - until > 86400:
            try:
                f.unlink()                                   # a day-old leftover
            except OSError:
                pass
    return n * RESERVE_GB


def acquire(tag, need_gb, wait_s, hold=False, poll_s=15.0, free=free_gb):
    """Wait for room, then register.  Returns (free GB at the start, seconds waited, slot file).
    hold=True keeps the reservation until release() (for a step of several solves in a row)."""
    t0 = time.time()
    slot = SLOTS / ("%s_%d_%d.json" % (tag, os.getpid(), int(t0 * 1000) % 10**9))
    while True:
        with _Lock():
            f = free()
            late = time.time() - t0 >= wait_s
            if f - reserved_gb() >= need_gb or late:
                now = time.time()
                slot.write_text(json.dumps(dict(tag=tag, pid=os.getpid(), t=now,
                                                until=now + (HOLD_S if hold else RAMP_S))))
                return round(f, 1), round(now - t0), slot
        time.sleep(poll_s)


def release(slot):
    try:
        if slot is not None:
            Path(slot).unlink()
    except OSError:
        pass
