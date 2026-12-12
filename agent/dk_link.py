r"""dk_link.py -- the agent's ./dk when the solver is on ANOTHER machine.

Same commands and same output as the round's tool (agent/dk5.py or agent/dk6.py): this script only forwards the command through the
file-drop link (agent/link.py) to the worker on the solver machine (agent/link_worker.py), waits,
and prints the worker's answer.  The budget ledger, the cache and every solve stay over there.

Environment (set by the harness in the ./dk wrapper):
    DK_LINK         the link target (a folder, or rclone:<remote>:<path>)
    DK_LINK_ROUND   the round id
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import link as lk                                             # noqa: E402  (stdlib-only sibling module)

COMMANDS = ("status", "check", "try", "sample", "climb", "show", "maps", "predict", "validate")   # the worker checks per brief


def main():
    argv = sys.argv[1:]
    if not argv or argv[0] not in COMMANDS:
        print(json.dumps(dict(ok=False, charged=0, error="usage: ./dk %s ..." % " | ".join(COMMANDS)), indent=1))
        return
    try:
        res = lk.call(lk.Link(os.environ["DK_LINK"]), os.environ["DK_LINK_ROUND"], "dk", dict(argv=argv))
    except (OSError, KeyError) as e:
        res = dict(ok=False, error="link problem, nothing was sent or charged: %s" % e)
    if res.get("ok") and isinstance(res.get("stdout"), str):
        sys.stdout.write(res["stdout"] if res["stdout"].endswith("\n") else res["stdout"] + "\n")
    else:
        print(json.dumps(dict(ok=False, charged=0, error=res.get("error", "no answer from the solver machine")), indent=1))


if __name__ == "__main__":
    main()
