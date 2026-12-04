"""Shared helpers for the floor hooks.

Claude Code runs a hook with a JSON object on stdin. A PreToolUse hook blocks a tool call by
exiting 2; whatever it writes to stderr is shown to Claude as the reason. Exit 0 allows.
Every hook here fails open on its own bugs (a broken guard must not stop all work), but
never fails open on a match.
"""

import json
import sys


def read_input():
    try:
        return json.load(sys.stdin)
    except Exception:
        sys.exit(0)


def block(rule, reason, fix):
    sys.stderr.write(f"BLOCKED by {rule}: {reason}\nWhat to do instead: {fix}\n")
    sys.exit(2)


def allow():
    sys.exit(0)


def written_text(tool_input):
    """All text a Write, Edit or MultiEdit call would put in a file."""
    parts = []
    for key in ("content", "new_string"):
        value = tool_input.get(key)
        if isinstance(value, str):
            parts.append(value)
    for edit in tool_input.get("edits") or []:
        if isinstance(edit, dict) and isinstance(edit.get("new_string"), str):
            parts.append(edit["new_string"])
    return "\n".join(parts)
