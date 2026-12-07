#!/usr/bin/env python3
"""PreToolUse on Bash: commands that destroy work or data need a person.

Blocks every forced push (including --force-with-lease) and remote branch deletes, hard reset, git
clean, forced branch deletes, discarding uncommitted work (checkout --, checkout -f, switch -f, restore), recursive deletes outside temp or build folders, `find -delete`, and SQL that drops,
empties or deletes every row. Every piece of the command is checked: lines, `;`, `&&`, `||`, pipes,
subshells, `$( )` and backticks. Destroying data is one of the four stops: a person names it first.
"""

import os
import re
import shlex
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import allow, block, read_input  # noqa: E402

SPLIT = re.compile(r"\n|;|&&|\|\||\||\$\(|`|\(|\)|\{|\}")
LEADERS = {
    "if",
    "then",
    "else",
    "elif",
    "do",
    "while",
    "until",
    "!",
    "time",
    "sudo",
    "env",
    "command",
    "exec",
    "nohup",
    "xargs",
    "builtin",
    "nice",
}
SQL_CLIENT = re.compile(
    r"\b(psql|mysql|mariadb|sqlite3|duckdb|clickhouse-client|cockroach\s+sql|supabase\s+db)\b"
)
SQL_RULES = [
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
GIT_RULES = [
    (
        "force-push",
        lambda a: (
            a[:1] == ["push"]
            and any(
                x in ("-f", "--mirror", "--prune", "--delete", "-d")
                or x.startswith("--force")
                or (x.startswith("-") and not x.startswith("--") and "f" in x)
                or (x.startswith("+") and len(x) > 1)
                or (x.startswith(":") and len(x) > 1)
                for x in a[1:]
            )
        ),
    ),
    ("hard reset", lambda a: a[:1] == ["reset"] and "--hard" in a),
    (
        "git clean",
        lambda a: (
            a[:1] == ["clean"]
            and not any(
                x in ("-n", "--dry-run")
                or (x.startswith("-") and not x.startswith("--") and "n" in x)
                for x in a
            )
            and any(
                x == "--force"
                or (x.startswith("-") and not x.startswith("--") and "f" in x)
                for x in a
            )
        ),
    ),
    (
        "branch force delete",
        lambda a: (
            a[:1] == ["branch"]
            and (
                "-D" in a
                or ("--delete" in a and "--force" in a)
                or any(
                    x.startswith("-")
                    and not x.startswith("--")
                    and "d" in x.lower()
                    and "f" in x
                    for x in a
                )
            )
        ),
    ),
    (
        "discard uncommitted work",
        lambda a: (
            (a[:1] == ["checkout"] and "--" in a and len(a) > a.index("--") + 1)
            or (
                a[:1] in (["checkout"], ["switch"])
                and any(
                    x in ("--force", "--discard-changes")
                    or (x.startswith("-") and not x.startswith("--") and "f" in x)
                    for x in a[1:]
                )
            )
            or (
                a[:1] == ["restore"]
                and ("--staged" not in a and "-S" not in a or "--worktree" in a or "-W" in a)
                and any(
                    not x.startswith("-") or x.startswith("--pathspec-from-file")
                    for x in a[1:]
                )
            )
            or (a[:1] == ["stash"] and len(a) > 1 and a[1] in ("clear", "drop"))
        ),
    ),
]
GIT_SUBCOMMANDS = {"push", "reset", "clean", "branch", "checkout", "switch", "restore", "stash"}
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


def words_of(segment):
    try:
        w = shlex.split(segment, comments=True)
    except ValueError:
        w = segment.split()
    while w and (w[0] in LEADERS or re.match(r"^\w+=", w[0]) or w[0].startswith("-")):
        w = w[1:]
    return w


def safe_target(t, cwd):
    """True only when the normalized path stays inside a temp folder or is a build folder in the cwd."""
    expanded = os.path.expandvars(os.path.expanduser(t))
    if "$" in expanded or "*" in expanded:
        return False
    path = os.path.normpath(os.path.join(cwd, expanded))
    if any(path.startswith(r + "/") for r in SAFE_ROOTS):
        return True
    return (
        os.path.dirname(path) == os.path.normpath(cwd)
        and os.path.basename(path) in SAFE_NAMES
    )


def recursive(args):
    return any(
        a in ("-r", "-R", "--recursive")
        or (a.startswith("-") and not a.startswith("--") and ("r" in a or "R" in a))
        for a in args
    )


def check(cmd, cwd):
    for seg in SPLIT.split(cmd):
        w = words_of(seg)
        if not w:
            continue
        name = os.path.basename(w[0])
        if name == "git":
            # Global options can take a value and can be abbreviated (git --git-di x push), so do not
            # try to parse them: test every place the subcommand could start, up to the first word
            # that is not an option or an option's value.
            args = w[1:]
            starts = []
            for i, x in enumerate(args):
                if x in GIT_SUBCOMMANDS:
                    starts.append(i)
                    break
                if not x.startswith("-") and not (i and args[i - 1].startswith("-")):
                    starts.append(i)
                    break
            for i in starts:
                for rule, test in GIT_RULES:
                    if test(args[i:]):
                        return f"{rule} destroys work or data."
        elif name == "rm" and recursive(w[1:]):
            targets = [a for a in w[1:] if not a.startswith("-")]
            if not targets or not all(safe_target(t, cwd) for t in targets):
                return "recursive delete outside a temp or build folder."
        elif name == "find" and (
            "-delete" in w
            or any(
                x == "-exec" and i + 1 < len(w) and os.path.basename(w[i + 1]) == "rm"
                for i, x in enumerate(w)
            )
        ):
            return "find with delete removes files in bulk."
    if SQL_CLIENT.search(cmd):
        for rule, rx in SQL_RULES:
            if rx.search(cmd):
                return f"{rule} destroys data."
    return None


if __name__ == "__main__":
    data = read_input()
    reason = check(
        (data.get("tool_input") or {}).get("command") or "",
        data.get("cwd") or os.getcwd(),
    )
    if reason:
        block(
            "block_destructive",
            reason,
            "ask the person to name this exact action, or find a reversible way (a new branch, a backup, a soft delete, the trash).",
        )
    allow()
