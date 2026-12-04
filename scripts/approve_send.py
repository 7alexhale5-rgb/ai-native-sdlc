#!/usr/bin/env python3
"""A person approves one exact message for an agent to send.

Run it yourself, at your own terminal, after reading the exact draft:

    python3 scripts/approve_send.py --tool <tool name> --input '<exact tool input JSON>'

It shows what will be sent and asks you to type the 4-letter code it prints. With no terminal
(an agent running it) it refuses. The ticket matches only that exact tool input, works once,
and expires in 15 minutes.
"""

import argparse
import hashlib
import json
import os
import secrets
import sys
import time


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tool", required=True)
    ap.add_argument("--input", required=True, help="the exact tool input, as JSON")
    a = ap.parse_args()
    try:
        tty = open("/dev/tty", "r+")
    except OSError:
        sys.exit("refused: no terminal. A person must run this at their own terminal.")
    try:
        tool_input = json.loads(a.input)
    except json.JSONDecodeError as e:
        sys.exit(f"--input is not valid JSON: {e}")
    tty.write(json.dumps({"tool": a.tool, "input": tool_input}, indent=2) + "\n")
    code = "".join(secrets.choice("ABCDEFGHJKMNPQRSTUVWXYZ") for _ in range(4))
    tty.write(f"Type {code} to approve sending exactly this: ")
    tty.flush()
    answer = tty.readline().strip()
    tty.close()
    if answer != code:
        sys.exit("not approved")
    raw = json.dumps(
        {"tool": a.tool, "input": tool_input}, sort_keys=True, separators=(",", ":")
    )
    h = hashlib.sha256(raw.encode()).hexdigest()
    folder = os.path.join(os.path.expanduser("~"), ".config", "claude-send-tickets")
    os.makedirs(folder, mode=0o700, exist_ok=True)
    with open(os.path.join(folder, h + ".json"), "w") as f:
        json.dump({"expires": time.time() + 900, "tool": a.tool}, f)
    print(f"approved once, for 15 minutes: {h[:12]}")


if __name__ == "__main__":
    main()
