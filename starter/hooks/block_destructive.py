#!/usr/bin/env python3
"""PreToolUse on Bash: commands that destroy work or data need a person.

Blocks force-push, hard reset, git clean, recursive deletes outside temp folders, and SQL that
drops or empties tables. Destroying data is one of the four stops: a person names it first.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import allow, block, read_input  # noqa: E402

RULES = [
    (
        "force-push",
        re.compile(
            r"\bgit\b[^\n;&|]*\bpush\b[^\n;&|]*(\s--force(?!-with-lease)\b|\s-f\b|\s\+\S)"
        ),
    ),
    ("hard reset", re.compile(r"\bgit\b[^\n;&|]*\breset\b[^\n;&|]*--hard\b")),
    ("git clean", re.compile(r"\bgit\b[^\n;&|]*\bclean\b[^\n;&|]*\s-[a-zA-Z]*f")),
    ("branch force delete", re.compile(r"\bgit\b[^\n;&|]*\bbranch\b[^\n;&|]*\s-D\b")),
    (
        "drop or truncate",
        re.compile(
            r"\b(DROP\s+(TABLE|DATABASE|SCHEMA)|TRUNCATE\s+(TABLE\s+)?\w)", re.I
        ),
    ),
    ("delete without where", re.compile(r"\bDELETE\s+FROM\s+\w+\s*(;|$|\"|')", re.I)),
]
RM_RF = re.compile(
    r"\brm\s+(-[a-zA-Z]*[rR][a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*[rR]|-[rR]\s+-f|-f\s+-[rR])[a-zA-Z]*\s+(.+)"
)
SAFE_RM_TARGET = re.compile(
    r"^(/tmp/|/private/tmp/|\$TMPDIR|(\./)?(node_modules|dist|build|\.next|__pycache__|\.pytest_cache|coverage)\b)"
)

data = read_input()
cmd = (data.get("tool_input") or {}).get("command") or ""
for name, rx in RULES:
    if rx.search(cmd):
        block(
            "block_destructive",
            f"{name} destroys work or data.",
            "ask the person to name this exact action, or find a reversible way (a new branch, a backup, a soft delete).",
        )
m = RM_RF.search(cmd)
if m:
    targets = m.group(2).split()
    if not all(SAFE_RM_TARGET.match(t) for t in targets if not t.startswith("-")):
        block(
            "block_destructive",
            "recursive delete outside a temp or build folder.",
            "move it to the trash or a dated archive folder, or ask the person to name the delete.",
        )
allow()
