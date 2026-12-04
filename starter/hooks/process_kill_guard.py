#!/usr/bin/env python3
"""PreToolUse on Bash: kill by process id, never by pattern.

With many sessions on one machine, `pkill -f "test"` ends other sessions' work too.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import allow, block, read_input  # noqa: E402

PATTERN_KILL = re.compile(
    r"(^|[;&|\s/])(pkill|killall)\b|(^|[;&|\s/])kill\s+(-\w+\s+)?-1\b"
)

data = read_input()
cmd = (data.get("tool_input") or {}).get("command") or ""
if PATTERN_KILL.search(cmd):
    block(
        "process_kill_guard",
        "this kills processes by name or kills everything.",
        "find the pid you started (`pgrep -fl <name>`, then check it) and run `kill <pid>`.",
    )
allow()
