#!/usr/bin/env python3
"""PreToolUse on Write|Edit|MultiEdit: a live secret never goes into a file.

Deleting a leaked secret later does not undo the leak: files get synced, cached and committed.
Secrets live in your OS keychain or your platform's env store. A leaked one must be rotated.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import allow, block, read_input, written_text  # noqa: E402
from secret_patterns import find_secret  # noqa: E402

data = read_input()
text = written_text(data.get("tool_input") or {})
name = find_secret(text) if text else None
if name:
    block(
        "secret_write_guard",
        f"this write contains what looks like a {name}.",
        "keep the value in your keychain or env store and read it at run time. If it was real, rotate it.",
    )
allow()
