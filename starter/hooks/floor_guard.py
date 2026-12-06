#!/usr/bin/env python3
"""PreToolUse on Bash, Write, Edit and MultiEdit: the floor cannot switch itself off.

With prompts off, nothing else stops an agent from editing a hook, moving the hooks folder, or rewriting
the settings that wire them. This hook blocks any write-like tool call that names `.claude/hooks` or a
`.claude/settings` file. Reading them (with the Read tool, or cat, grep, diff and similar) stays allowed;
a read that redirects (`>`), pipes into tee or xargs, substitutes (`$( )`) or uses --output is blocked.
A person changes the floor by hand, or runs install.sh and enable_no_prompts.py themselves.
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import allow, block, read_input  # noqa: E402

FLOOR_PATH = re.compile(r"\.claude/(hooks\b|settings(\.local)?\.json\b)")
READ_ONLY = re.compile(
    r"^\s*(cat|less|head|tail|grep|rg|ls|diff|wc|file|stat|git\s+(diff|log|show|status))\b"
)
TO_NULL = re.compile(r"\d*>>?\s*/dev/null")
WRITES = re.compile(r">|\$\(|`|<\(|--output|\btee\b|\bxargs\b")


def only_reads(cmd):
    """True when every piece of the command is a read-only tool and nothing writes or substitutes."""
    if WRITES.search(TO_NULL.sub("", cmd)):
        return False
    return all(READ_ONLY.match(part) for part in re.split(r"&&|\|\||;|\||\n", cmd) if part.strip())

data = read_input()
tool = data.get("tool_name") or ""
inp = data.get("tool_input") or {}
if tool in ("Write", "Edit", "MultiEdit"):
    if FLOOR_PATH.search(inp.get("file_path") or ""):
        block(
            "floor_guard",
            "this edits a safety hook or the settings that wire them.",
            "ask the person to change the floor by hand.",
        )
elif tool == "Bash":
    cmd = inp.get("command") or ""
    if FLOOR_PATH.search(cmd) and not only_reads(cmd):
        block(
            "floor_guard",
            "this command touches the safety hooks or their settings.",
            "read them with the Read tool; ask the person to change them.",
        )
allow()
