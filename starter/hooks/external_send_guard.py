#!/usr/bin/env python3
"""PreToolUse on every tool: agents draft, a person sends.

A message to a person (email, chat, text, calendar invite) is one of the four stops. This hook blocks
any tool call that looks like one, unless the person approved that exact message with
`scripts/approve_send.py` at their own terminal. The ticket names a hash of the exact tool input, so
changing one byte fails closed; it works once and expires in 15 minutes.

Honest limit: an agent with a shell on the same machine could still write a ticket file. This hook
blocks every tool call that names the ticket folder, which stops mistakes and casual workarounds, not
a determined attacker. For anything that matters, the person sends it themselves.
"""

import hashlib
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import allow, block, read_input  # noqa: E402

TICKETS = os.path.join(os.path.expanduser("~"), ".config", "claude-send-tickets")
SERVICE = re.compile(
    r"(mail|gmail|outlook|slack|teams|imessage|message|sms|twilio|discord|telegram|whatsapp|calendar|gcal|linkedin|twitter|tweet|bluesky|mastodon|sendgrid|resend|postmark|mailgun)",
    re.I,
)
ACTION = re.compile(
    r"(send|reply|forward|post|publish|invite|create_event|update_event|respond|rsvp|schedule|tweet|dm|comment)", re.I
)
READ_ONLY = re.compile(
    r"^(get|list|search|read|fetch|find|count)_|(^|_)(create|update|save)_draft$", re.I
)
BASH_SEND = re.compile(
    r"(\bsendmail\b|\bmail\s+-s\b|\bmutt\b|hooks\.slack\.com|slack\.com/api/(chat\.post|chat\.schedule|files\.upload)|"
    r"gmail\.googleapis\.com/.*/send|graph\.microsoft\.com/.*/(sendMail|reply|forward)|api\.telegram\.org/bot|"
    r"api\.twilio\.com|discord(app)?\.com/api/webhooks|api\.sendgrid\.com|api\.resend\.com|api\.postmarkapp\.com|"
    r"api\.mailgun\.net|osascript[^\n]*(Messages|Mail)\b[^\n]*send|\bsmtplib\b|\bmsmtp\b|\bswaks\b|\bmailx\b)",
    re.I,
)


def digest(tool_name, tool_input):
    raw = json.dumps(
        {"tool": tool_name, "input": tool_input}, sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(raw.encode()).hexdigest()


def use_ticket(h):
    path = os.path.join(TICKETS, h + ".json")
    claimed = path + f".used-{os.getpid()}"
    try:
        os.rename(path, claimed)  # atomic: only one call can claim a ticket
    except OSError:
        return False
    try:
        ticket = json.load(open(claimed))
        return time.time() < float(ticket.get("expires", 0))
    except Exception:
        return False
    finally:
        try:
            os.remove(claimed)
        except OSError:
            pass


data = read_input()
tool = data.get("tool_name") or ""
tool_input = data.get("tool_input") or {}
if "claude-send-tickets" in json.dumps(tool_input):
    block(
        "external_send_guard",
        "this tool call touches the send-approval tickets.",
        "only scripts/approve_send.py, run by the person at their terminal, writes tickets.",
    )
is_send = False
if tool == "Bash":
    is_send = bool(BASH_SEND.search(tool_input.get("command") or ""))
elif tool.startswith(
    "mcp__"
):  # connector tools; built-in tools such as SendMessage talk to other agents, not people
    short = tool.split("__")[-1]
    is_send = bool(
        SERVICE.search(tool) and ACTION.search(short) and not READ_ONLY.search(short)
    )
if is_send and not use_ticket(digest(tool, tool_input)):
    block(
        "external_send_guard",
        "this sends a message to a person, and no approval ticket matches it.",
        "save it as a draft and show the person the exact recipients and text. They send it, or run scripts/approve_send.py at their own terminal for this exact call.",
    )
allow()
