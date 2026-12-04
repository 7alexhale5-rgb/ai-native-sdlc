#!/usr/bin/env python3
"""PreToolUse on Bash: kill by process id, never by pattern.

With many sessions on one machine, `pkill -f "test"` ends other sessions' work too. Blocks the
kill-by-name tools, killing every process (pid -1 or 0), and feeding a pattern search into kill.
"""

import os
import re
import shlex
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import allow, block, read_input  # noqa: E402

BY_NAME = re.compile(r"(^|[;&|\s/(`])(pkill|killall)\b")
FED = re.compile(
    r"\bkill\b[^\n;&|]*(\$\(|`)[^)`]*\b(pgrep|pidof|ps|grep|awk|lsof)\b"
    r"|\b(pgrep|pidof)\b[^\n;]*\|\s*(sudo\s+)?xargs\s+(\S*/)?kill\b|\bxargs\s+(\S*/)?kill\b"
)


def kills_all(cmd):
    for seg in re.split(r"\n|;|&&|\|\||\|", cmd):
        try:
            w = shlex.split(seg)
        except ValueError:
            w = seg.split()
        if not w or os.path.basename(w[0]) != "kill":
            continue
        args, pids, i = w[1:], [], 0
        while i < len(args):
            a = args[i]
            if a == "--":
                pids += args[i + 1 :]
                break
            if a in ("-s", "-n"):
                i += 2
                continue
            if a.startswith("-") and not re.fullmatch(r"-\d+", a):
                i += 1
                continue
            if re.fullmatch(r"-\d+", a) and not pids and i + 1 < len(args):
                i += 1  # a signal number such as -9, followed by pids
                continue
            pids.append(a)
            i += 1
        if any(p in ("-1", "0") for p in pids):
            return True
    return False


data = read_input()
cmd = (data.get("tool_input") or {}).get("command") or ""
if BY_NAME.search(cmd) or FED.search(cmd) or kills_all(cmd):
    block(
        "process_kill_guard",
        "this kills processes by name, by a pattern search, or kills everything.",
        "use the pid your own command started (save it with `echo $! > my.pid`) and run `kill <pid>`.",
    )
allow()
