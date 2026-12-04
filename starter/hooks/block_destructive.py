#!/usr/bin/env python3
"""PreToolUse on Bash: commands that destroy work or data need a person.

Blocks force-push, hard reset, git clean, forced branch deletes, recursive deletes outside temp or
build folders, and SQL that drops, empties or deletes every row. Destroying data is one of the four
stops: a person names it first.
"""

import os
import re
import shlex
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import allow, block, read_input  # noqa: E402

GIT = r"\bgit\b[^\n;&|]*"
RULES = [
    (
        "force-push",
        re.compile(
            GIT
            + r"\bpush\b[^\n;&|]*(\s--force(?!-with-lease)\b|\s-[a-zA-Z]*f\b|\s\+\S)"
        ),
    ),
    ("hard reset", re.compile(GIT + r"\breset\b[^\n;&|]*--hard\b")),
    ("git clean", re.compile(GIT + r"\bclean\b[^\n;&|]*(\s-[a-zA-Z]*f|\s--force\b)")),
    (
        "branch force delete",
        re.compile(
            GIT
            + r"\bbranch\b[^\n;&|]*(\s-D\b|\s--delete\s+--force\b|\s--force\s+--delete\b)"
        ),
    ),
    (
        "drop or truncate",
        re.compile(
            r"\b(DROP\s+(TABLE|DATABASE|SCHEMA)|TRUNCATE\s+(TABLE\s+)?\w)", re.I
        ),
    ),
    (
        "delete every row",
        re.compile(
            r"\bDELETE\s+FROM\s+[\w.\"]+\s*(;|$|\"|'|WHERE\s+(1\s*=\s*1|true)\b)", re.I
        ),
    ),
]
SAFE_ROOTS = ("/tmp", "/private/tmp", "/var/folders")
SAFE_NAMES = {
    "node_modules",
    "dist",
    "build",
    ".next",
    "__pycache__",
    ".pytest_cache",
    "coverage",
}


def is_recursive_force(args):
    rec = force = False
    for a in args:
        if a in ("--recursive",):
            rec = True
        elif a == "--force":
            force = True
        elif a.startswith("-") and not a.startswith("--"):
            rec |= "r" in a or "R" in a
            force |= "f" in a
    return rec and force


def safe_target(t, cwd):
    """True only when the normalized path stays inside a temp folder or is a build folder in the cwd."""
    expanded = os.path.expandvars(os.path.expanduser(t))
    if "$" in expanded or "*" in expanded:
        return False
    path = os.path.normpath(os.path.join(cwd, expanded))
    if (
        any(path == r or path.startswith(r + "/") for r in SAFE_ROOTS)
        and path not in SAFE_ROOTS
    ):
        return True
    return (
        os.path.dirname(path) == os.path.normpath(cwd)
        and os.path.basename(path) in SAFE_NAMES
    )


def rm_commands(cmd):
    for part in re.split(r"[;&|]+", cmd):
        try:
            words = shlex.split(part)
        except ValueError:
            words = part.split()
        while words and ("=" in words[0] or words[0] in ("sudo", "command", "env")):
            words = words[1:]
        if words and os.path.basename(words[0]) == "rm":
            yield words[1:]


data = read_input()
cmd = (data.get("tool_input") or {}).get("command") or ""
cwd = data.get("cwd") or os.getcwd()
for name, rx in RULES:
    if rx.search(cmd):
        block(
            "block_destructive",
            f"{name} destroys work or data.",
            "ask the person to name this exact action, or find a reversible way (a new branch, a backup, a soft delete).",
        )
for args in rm_commands(cmd):
    if is_recursive_force(args):
        targets = [a for a in args if not a.startswith("-")]
        if not targets or not all(safe_target(t, cwd) for t in targets):
            block(
                "block_destructive",
                "recursive delete outside a temp or build folder.",
                "move it to the trash or a dated archive folder, or ask the person to name the delete.",
            )
allow()
