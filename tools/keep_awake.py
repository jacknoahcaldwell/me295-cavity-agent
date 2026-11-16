r"""keep_awake.py PID -- keep Windows from sleeping while process PID runs.

The WorkSpace went to sleep on 2026-11-15 18:55-21:05 in the middle of phase 2 (System log,
Kernel-Power 42). SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED) blocks idle sleep
without admin rights. It does not stop a forced reboot or a hypervisor-level stop.
"""
import ctypes, sys, time

ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
k = ctypes.windll.kernel32


def alive(pid):
    h = k.OpenProcess(0x1000, False, pid)
    if not h:
        return False
    code = ctypes.c_ulong(); k.GetExitCodeProcess(h, ctypes.byref(code)); k.CloseHandle(h)
    return code.value == 259


pid = int(sys.argv[1])
k.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
while alive(pid):
    time.sleep(60)
k.SetThreadExecutionState(ES_CONTINUOUS)
