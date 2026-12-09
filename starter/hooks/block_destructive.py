#!/usr/bin/env python3
"""PreToolUse on Bash: commands that destroy work or data need a person.

Blocks every forced push (including --force-with-lease) and remote branch deletes, hard reset, git
clean, forced branch deletes, renames, copies and resets, discarding uncommitted work (checkout --,
checkout ., checkout -f, switch -f, restore), recursive deletes outside temp or build folders,
`find -delete`, and SQL that drops, empties or deletes every row. Every piece of the command is
checked: lines, `;`, `&&`, `&`, `||`, pipes, subshells, `$( )`, backticks, wrappers such as sudo,
timeout and nice, and the command inside `bash -c`, `sh -c` and `eval`. Destroying data is one of
the four stops: a person names it first.
"""

import os
import re
import shlex
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import allow, block, read_input  # noqa: E402

SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "fish"}
DURATION = re.compile(r"^\d+(\.\d+)?[smhd]?$")
GIT_EXITS = {"--version", "--help", "-v", "-h"}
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
    "timeout",
    "doas",
    "ionice",
    "stdbuf",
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
        "forced branch delete, rename, copy or reset",
        lambda a: (
            a[:1] == ["branch"]
            and any(
                x == "--force"
                or (x.startswith("-") and not x.startswith("--") and any(c in x for c in "fDMC"))
                for x in a[1:]
            )
        ),
    ),
    (
        "discard uncommitted work",
        lambda a: (
            (a[:1] == ["checkout"] and "--" in a and len(a) > a.index("--") + 1)
            or (
                a[:1] == ["checkout"]
                and any(x == "." or x.startswith(("./", ":/")) for x in a[1:])
            )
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


def segments(cmd):
    """Split at lines, `;`, `&`, `|`, `( )` and `{ }`, but not inside quotes or after a backslash.
    `$( )` and backticks run even inside double quotes, so they always start a new piece. Each level
    counts open `case` words, because a case pattern ends in a `)` that closes nothing."""
    out, cur, quote, stack, cases, i = [], [], None, [], 0, 0
    while i < len(cmd):
        c = cmd[i]
        cut = True
        if c == "\\" and quote != "'":
            cur.append(cmd[i : i + 2])
            i += 2
            continue
        if quote == "'":
            quote = None if c == "'" else quote
            cut = False
        elif cmd.startswith("$(", i):
            stack.append((quote, ")", cases))
            quote, cases, i = None, 0, i + 1
        elif c == "`" and stack and stack[-1][1] == "`" and quote is None:
            quote, _, cases = stack.pop()
        elif c == "`":
            stack.append((quote, "`", cases))
            quote, cases = None, 0
        elif c == "(" and quote is None:
            stack.append((None, ")", cases))
            cases = 0
        elif c == ")" and quote is None and cases:
            pass
        elif c == ")" and quote is None and stack and stack[-1][1] == ")":
            quote, _, cases = stack.pop()
        elif quote is None and c in "\n;&|(){}":
            pass
        else:
            if quote is None and c in "'\"":
                quote = c
            elif quote == '"' and c == '"':
                quote = None
            elif quote is None and (i == 0 or cmd[i - 1] in " \t\n;&|(){}`"):
                word = re.match(r"(case|esac)(?=[\s;&|()]|$)", cmd[i:])
                if word:
                    cases = max(0, cases + (1 if word.group(1) == "case" else -1))
            cut = False
        if cut:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(c)
        i += 1
    out.append("".join(cur))
    return out


def shell_strings(w):
    """The command strings a shell runs: every --command= value and the word after each -c or
    --command, past the values of other options. Later plain words are $0 and arguments, not commands."""
    out, flag, pending = [], None, False
    for i, x in enumerate(w[1:], 1):
        if x.startswith("--command="):
            out.append(x.split("=", 1)[1])
            flag = i if flag is None else flag
        elif x == "--command" or (x.startswith("-") and not x.startswith("--") and "c" in x):
            flag, pending = i, True
        elif not x.startswith("-") and pending:
            out.append(x)
            pending = w[i - 1].startswith("-") and i - 1 != flag
    return out if flag is not None else []


def words_of(segment):
    try:
        return shlex.split(segment, comments=True)
    except ValueError:
        return segment.split()


def leader(x):
    return os.path.basename(x) in LEADERS or re.match(r"^\w+=", x) or DURATION.match(x)


def starts(w, skip=lambda x: False, stop=()):
    """Every place a command could start. Options can take a value, and a value can look like a
    command (sudo -u rm rm -rf x, git --namespace reset branch -D x), so do not parse options: skip
    them, and go past a word only while it could be the value of the option before it."""
    out = []
    for i, x in enumerate(w):
        value = i > 0 and w[i - 1].startswith("-") and "=" not in w[i - 1]
        if x in stop and not value:
            break
        if x.startswith("-") or skip(x):
            continue
        out.append(i)
        if not value:
            break
    return out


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


def check_words(w, cwd):
    name = os.path.basename(w[0])
    if name == "git":
        # Global options can also be abbreviated (git --git-di x push); --version and --help end git.
        args = w[1:]
        for i in starts(args, stop=GIT_EXITS):
            for rule, test in GIT_RULES:
                if test(args[i:]):
                    return f"{rule} destroys work or data."
    elif name in SHELLS:
        for x in shell_strings(w):
            reason = check(x, cwd)
            if reason:
                return reason
    elif name == "eval":
        return check(" ".join(w[1:]), cwd)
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
    return None


def check(cmd, cwd):
    for seg in segments(cmd):
        w = words_of(seg)
        for i in starts(w, skip=leader):
            reason = check_words(w[i:], cwd)
            if reason:
                return reason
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
