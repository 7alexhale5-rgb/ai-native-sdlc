#!/usr/bin/env python3
"""Stop hook: "done" needs proof in the same message.

If the last reply says work is done, fixed, merged, deployed or live, it must also show proof:
a commit sha, a link, a run id, or a test result. Otherwise Claude is sent back once to add it
or to say plainly what is not verified. Never blocks twice in a row (no loops).
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import read_input  # noqa: E402

CLAIM = re.compile(
    r"\b(it'?s |is |are |now |all )?(done|fixed|merged|deployed|shipped|live|passing|complete[d]?)\b",
    re.I,
)
PROOF = re.compile(
    r"(\b[0-9a-f]{7,40}\b|https?://\S+|\brun\s*(id)?\s*[#:]?\s*\w*\d|\b\d+\s+(passed|tests?\s+pass)|exit\s*(code\s*)?0\b|not verified|unverified|could not verify)",
    re.I,
)


def last_assistant_text(path):
    text = ""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    rec = json.loads(line)
                except Exception:
                    continue
                msg = rec.get("message") or {}
                if rec.get("type") == "assistant" or msg.get("role") == "assistant":
                    content = msg.get("content")
                    if isinstance(content, str):
                        text = content
                    elif isinstance(content, list):
                        parts = [
                            c.get("text", "")
                            for c in content
                            if isinstance(c, dict) and c.get("type") == "text"
                        ]
                        if parts:
                            text = "\n".join(parts)
    except OSError:
        return ""
    return text


data = read_input()
if data.get("stop_hook_active"):
    sys.exit(0)
text = data.get("last_assistant_message") or last_assistant_text(
    data.get("transcript_path") or ""
)
if CLAIM.search(text) and not PROOF.search(text):
    print(
        json.dumps(
            {
                "decision": "block",
                "reason": "You said the work is done, but the message shows no proof. Add the commit sha, link, run id or test result, or say plainly what is not verified.",
            }
        )
    )
sys.exit(0)
