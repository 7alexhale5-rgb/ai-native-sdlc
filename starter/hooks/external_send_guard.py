#!/usr/bin/env python3
"""PreToolUse on every tool: agents draft, a person sends.

A message to a person (email, chat, text, calendar invite) is one of the four stops. This hook
blocks any tool call that looks like one, unless the person approved that exact message with
`scripts/approve_send.py`, which needs them at a real terminal. The ticket names a hash of the
exact tool input, so changing one byte after approval fails closed. One use, 15 minutes.
"""

import hashlib
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import allow, block, read_input  # noqa: E402

SERVICE = re.compile(
    r"(mail|gmail|outlook|slack|teams|imessage|message|sms|twilio|discord|telegram|whatsapp|calendar|linkedin)",
    re.I,
)
ACTION = re.compile(
    r"(send|reply|forward|post|publish|invite|create_event|update_event|schedule)", re.I
)
DRAFT = re.compile(r"(draft|search|list|read|get|fetch)", re.I)
BASH_SEND = re.compile(
    r"(\bsendmail\b|\bmail\s+-s\b|hooks\.slack\.com|api\.twilio\.com|discord(app)?\.com/api/webhooks)",
    re.I,
)
TICKETS = os.path.join(
    os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd()), ".claude", "send-tickets"
)


def digest(tool_name, tool_input):
    raw = json.dumps(
        {"tool": tool_name, "input": tool_input}, sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(raw.encode()).hexdigest()


def use_ticket(h):
    path = os.path.join(TICKETS, h + ".json")
    try:
        ticket = json.load(open(path))
    except Exception:
        return False
    os.remove(path)  # single use, even when expired
    return time.time() < ticket.get("expires", 0)


data = read_input()
tool = data.get("tool_name") or ""
tool_input = data.get("tool_input") or {}
is_send = False
if tool == "Bash":
    is_send = bool(BASH_SEND.search(tool_input.get("command") or ""))
elif tool.startswith(
    "mcp__"
):  # connector tools; built-in tools such as SendMessage talk to other agents, not people
    short = tool.split("__")[-1]
    is_send = bool(
        SERVICE.search(tool) and ACTION.search(short) and not DRAFT.search(short)
    )
if is_send and not use_ticket(digest(tool, tool_input)):
    block(
        "external_send_guard",
        "this sends a message to a person, and no approval ticket matches it.",
        "save it as a draft and show the person the exact recipients and text. They send it, or run scripts/approve_send.py at their own terminal for this exact call.",
    )
allow()
