r"""stop_new_rounds_at.py -- before a known reboot window, stop a queue driver from STARTING new rounds.

At the given time, if the driver (by PID, checked against its command line) is still running, only the
driver process is terminated. Its child (the round in progress) is not touched and finishes on its own;
nothing new starts. Relaunching the driver later skips every finished round.

    python tools\stop_new_rounds_at.py 44760 runs_d4c.py "2026-11-29 01:45" runs\d4.log
"""
import subprocess
import sys
import time
from datetime import datetime

pid, name, when, log = int(sys.argv[1]), sys.argv[2], datetime.strptime(sys.argv[3], "%Y-%m-%d %H:%M"), sys.argv[4]
while datetime.now() < when:
    time.sleep(60)
ps = ("(Get-CimInstance Win32_Process -Filter \"ProcessId=%d\").CommandLine" % pid)
cmd = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout
with open(log, "a", encoding="utf-8") as fh:
    if name in cmd:
        subprocess.run(["taskkill", "/F", "/PID", str(pid)], capture_output=True)     # driver only, no /T
        fh.write("\n######## %s: stopped %s (PID %d) before the Sunday 03:00 update reboot window; "
                 "the round in progress keeps running; relaunch to continue\n" % (time.strftime("%Y-%m-%d %H:%M"), name, pid))
    else:
        fh.write("\n######## %s: %s already finished; nothing to stop\n" % (time.strftime("%Y-%m-%d %H:%M"), name))
