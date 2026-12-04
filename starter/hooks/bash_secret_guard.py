#!/usr/bin/env python3
"""PreToolUse on Bash: a live secret never appears in a shell command.

Commands land in shell history, logs and transcripts. Read secrets from the keychain or env
inside the command (for example `$(security find-generic-password -s my-api -w)` on macOS)
instead of pasting the value.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import allow, block, read_input  # noqa: E402
from secret_patterns import find_secret  # noqa: E402

INLINE_ASSIGN = re.compile(
    r"\b(export\s+)?(?![A-Z0-9_]*_(FILE|PATH|NAME|URL|DIR)=)[A-Z0-9_]*(API_KEY|SECRET|TOKEN|PASSWORD)[A-Z0-9_]*=(['\"]?)([A-Za-z0-9_\-./+=]{16,})\4"
)

data = read_input()
cmd = (data.get("tool_input") or {}).get("command") or ""
name = find_secret(cmd)
if not name:
    m = INLINE_ASSIGN.search(cmd)
    if m and not m.group(5).startswith("$"):
        name = "secret assigned inline"
if name:
    block(
        "bash_secret_guard",
        f"this command contains what looks like a {name}.",
        "read the value from your keychain or env inside the command, never paste it.",
    )
allow()
