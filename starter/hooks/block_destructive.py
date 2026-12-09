#!/usr/bin/env python3
"""PreToolUse on Bash: commands that destroy work or data need a person.

Blocks every forced push (including --force-with-lease) and remote branch deletes, hard reset, git
clean, forced branch deletes, renames, copies and resets, forced git rm and worktree remove, reflog
expiry and pruning, discarding uncommitted work (checkout --, checkout ., checkout -f or -B, switch
-f or -C, restore), recursive deletes outside temp or build folders, `find -delete` and `-exec rm`,
SQL that drops, empties or deletes every row, and database resets (dropdb, prisma migrate reset,
prisma db push that drops data, supabase db reset of a linked or remote database, redis FLUSHALL,
mongo drops). Every piece of the command is checked: lines, `;`, `&&`, `&`, `||`, pipes, subshells,
`$( )`, backticks, heredoc text a shell may run, wrappers such as sudo, timeout and nice, and the command inside
`bash -c`, `sh -c` and `eval`. Git's shortened long options count (--har is --hard).

It reads the command text only. It cannot see inside a script, an interpreter (python -c), text
piped into a shell, ssh, or a variable, so it is a floor against accidents, not a sandbox.
Destroying data is one of the four stops: a person names it first.
"""

import os
import re
import shlex
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _lib import allow, block, read_input  # noqa: E402

SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "fish", "su"}
DURATION = re.compile(r"^\d+(\.\d+)?[smhd]?$")
GIT_EXITS = {"--version", "--help", "-v", "-h"}
TAKES_ARG = {"flock", "chroot"}
READS_SCRIPT = SHELLS | {"eval", "source", "."}
DATA_CLIENTS = [
    (("redis-cli",), re.compile(r"\bFLUSH(ALL|DB)\b", re.I), "flushing redis destroys data."),
    (
        ("mongosh", "mongo"),
        re.compile(r"dropDatabase|\.drop\s*\("),
        "dropping a mongo database or collection destroys data.",
    ),
]
SHELL_WORD = re.compile(r"(^|[\s;&|(`\"'/])(sh|bash|zsh|dash|ksh|fish|eval|source)(?=[\s;&|)`\"']|$)")
REDIRECT = re.compile(r"^\d*(&>>?|>>?|<<?|<>|>&|<&|>\|)")
REDIR_OP = re.compile(r"^\d*(&>>?|>>?|<<?|<>|>&|<&|>\|)$")
HEREDOC = re.compile(r"<<(-?)[ \t]*(?:'([^'\n]*)'|\"([^\"\n]*)\"|\\?([\w.-]+))")
NAIVE = re.compile(r"\n|;|&|\||\$\(|`|\(|\)|\{|\}")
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
    "gtimeout",
    "caffeinate",
    "arch",
    "setsid",
    "flock",
    "chroot",
    "npx",
    "bunx",
    "watch",
}
RUNNERS = {"npm": {"exec", "x"}, "pnpm": {"exec", "dlx", "x"}, "yarn": {"run", "exec", "dlx"}}
PKG_REMOVE = {"rm", "remove", "uninstall", "un"}
SQL_CLIENT = re.compile(
    r"\b(psql|pgcli|usql|sqlcmd|mysql|mariadb|sqlite3|duckdb|clickhouse-client|cockroach\s+sql"
    r"|supabase\s+db|wrangler\s+d1|turso\s+db)\b"
)
SQL_RULES = [
    (
        "drop or truncate",
        re.compile(
            r"\b(DROP\s+(TABLE|DATABASE|SCHEMA)|TRUNCATE\s+(TABLE\s+)?[\w\"`\\]"
            r"|ALTER\s+TABLE\s+(IF\s+EXISTS\s+)?(ONLY\s+)?\S+\s+DROP\b)",
            re.I,
        ),
    ),
    ("delete every row", lambda sql: delete_all(sql)),
]


def delete_all(sql):
    """A DELETE with no WHERE, or a WHERE that is always true, empties the table."""
    for m in re.finditer(r"\bDELETE\s+FROM\s+", sql, re.I):
        stmt = sql[m.end() :].split(";", 1)[0]
        where = re.search(r"\bWHERE\b(.*)", stmt, re.I | re.S)
        # Empty each 'string' so an OR after it still counts, then stop at the shell's closing quote.
        pred = re.sub(r"'(?:[^']|'')*'", " str ", where.group(1)) if where else ""
        if not where or always_true(re.split(r"--|/\*|[\"']", pred)[0]):
            return True
    return False


def top_split(text, word):
    """Split at AND or OR outside parentheses."""
    parts, depth, last = [], 0, 0
    for m in re.finditer(r"[()]|\b%s\b" % word, text, re.I):
        if m.group() == "(":
            depth += 1
        elif m.group() == ")":
            depth -= 1
        elif depth == 0:
            parts.append(text[last : m.start()])
            last = m.end()
    return parts + [text[last:]]


def wrapped(pred):
    """The first ( closes at the very end, so (a) AND (b) is not one group."""
    depth = 0
    for k, c in enumerate(pred):
        depth += (c == "(") - (c == ")")
        if depth == 0:
            return k == len(pred) - 1 and k > 0
    return False


def always_true(pred):
    """1=1 or true, alone, inside parentheses, ORed with anything, or ANDed only with more of the same."""
    pred = pred.strip()
    while wrapped(pred):
        pred = pred[1:-1].strip()
    if re.fullmatch(r"1\s*=\s*1|true", pred, re.I):
        return True
    # SQL binds AND tighter than OR, so split at OR first: 1=1 OR a AND b is always true.
    ors = top_split(pred, "OR")
    if len(ors) > 1:
        return any(always_true(p) for p in ors)
    ands = top_split(pred, "AND")
    return len(ands) > 1 and all(always_true(p) for p in ands)


GIT_RULES = [
    (
        "force-push",
        lambda a: (
            a[:1] == ["push"]
            and any(
                x in ("-f", "-d")
                or opt(x, "--mirror", "--prune", "--delete", "--force")
                or x.startswith("--force")
                or (x.startswith("-") and not x.startswith("--") and "f" in x)
                or (x.startswith("+") and len(x) > 1)
                or (x.startswith(":") and len(x) > 1)
                for x in a[1:]
            )
        ),
    ),
    ("hard reset", lambda a: a[:1] == ["reset"] and any(opt(x, "--hard") for x in a)),
    (
        "git clean",
        lambda a: (
            a[:1] == ["clean"]
            and not any(
                opt(x, "-n", "--dry-run")
                or (x.startswith("-") and not x.startswith("--") and "n" in x)
                for x in a
            )
            and any(
                opt(x, "--force")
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
                opt(x, "--force")
                or (x.startswith("-") and not x.startswith("--") and any(c in x for c in "fDMC"))
                for x in a[1:]
            )
        ),
    ),
    (
        "forced git rm",
        lambda a: (
            a[:1] == ["rm"]
            and any(
                opt(x, "--force") or (x.startswith("-") and not x.startswith("--") and "f" in x)
                for x in a[1:]
            )
        ),
    ),
    (
        "forced worktree remove",
        lambda a: a[:1] == ["worktree"]
        and sub(a[1:2], "remove")
        and any(opt(x, "-f", "--force") for x in a[2:]),
    ),
    (
        "reflog expiry or prune",
        lambda a: (
            a[:1] == ["reflog"]
            and (sub(a[1:2], "expire") or sub(a[1:2], "delete"))
            and not any(opt(x, "-n", "--dry-run") for x in a[2:])
        )
        or (a[:1] == ["gc"] and any(opt(x, "--prune") and not x.endswith("=never") for x in a[1:])),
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
                    opt(x, "--force", "--discard-changes", "--force-create")
                    or (x.startswith("-") and not x.startswith("--") and any(c in x for c in "fBC"))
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


def line_rest(cmd, i):
    """The rest of the line from position i, joined across backslash-newlines."""
    end, slashes = i, 0
    while end < len(cmd) and not (cmd[end] == "\n" and slashes % 2 == 0):
        slashes = slashes + 1 if cmd[end] == "\\" else 0
        end += 1
    return cmd[i:end]


ANSI_C = re.compile(r"\\(x[0-9a-fA-F]{1,2}|u[0-9a-fA-F]{1,4}|U[0-9a-fA-F]{1,8}|[0-7]{1,3}|.)", re.S)
ANSI_C_CHARS = {"n": "\n", "t": "\t", "r": "\r", "a": "\a", "b": "\b", "f": "\f", "v": "\v", "e": "\x1b", "E": "\x1b"}


def ansi_c(body):
    r"""What bash makes of $'...': \x73, \163, \u73 and \U73 are all s, \' is '."""

    def one(m):
        e = m.group(1)
        if e[0] in "xuU" and len(e) > 1:
            return chr(min(int(e[1:], 16), 0x10FFFF))
        if e[0] in "01234567":
            return chr(int(e, 8) & 0xFF)
        return ANSI_C_CHARS.get(e, e if e in "\\'\"?" else "\\" + e)

    return ANSI_C.sub(one, body)


def dquote(text):
    """text as one double-quoted shell word."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def reads_script(text):
    r"""A shell, eval or source is the command here. $'bash', $"bash", $'bas'h and $'ba\x73h'
    are all bash; shlex alone would read them as $bash. A ( or { group around it changes nothing."""
    # Keep a decoded ' or " inside the word: $'ba\'sh' is the command ba'sh, not bash.
    text = re.sub(r"\$'((?:[^'\\]|\\.)*)'", lambda m: dquote(ansi_c(m.group(1))), text)
    w = [x.strip("(){};&") for x in words_of(re.sub(r"\$(?=\")", "", text))]
    w = [x for x in w if x]
    return any(os.path.basename(w[k]) in READS_SCRIPT for k in starts(w, skip=leader))


def segments(cmd):
    """Split at lines, `;`, `&`, `|`, `( )` and `{ }`, but not inside quotes, comments or after a
    backslash. `$( )` and backticks run even inside double quotes, so they always start a new piece.
    Each level counts open `case` words, because a case pattern ends in a `)` that closes nothing.
    Heredoc bodies are split line by line with no quote rules, so an apostrophe there hides nothing."""
    out, cur, quote, stack, cases, pending, i, bare = [], [], None, [], 0, [], 0, []
    while i < len(cmd):
        c = cmd[i]
        cut = True
        if quote is None and c not in "'\"":
            bare.append(c)
        doc = quote is None and cmd[i - 1 : i] != "<" and not cmd.startswith("<<<", i)
        doc = doc and HEREDOC.match(cmd, i)
        if c == "\\" and quote != "'":
            if cmd[i + 1 : i + 2] != "\n":
                cur.append(cmd[i : i + 2])
            i += 2
            continue
        if quote in ("'", "$"):
            quote = None if c == "'" else quote
            cut = False
        elif quote is None and cmd.startswith("$'", i):
            quote = "$"
            cur.append("$'")
            i += 2
            continue
        elif quote is None and c == "#" and (i == 0 or cmd[i - 1] in " \t\n;&|()"):
            j = cmd.find("\n", i)
            i = len(cmd) if j < 0 else j
            continue
        elif doc:
            rest = line_rest(cmd, i)
            # The command before << reads the body, and so does any command piped to after it.
            script = any(reads_script(x) for x in ["".join(cur)] + re.split(r"\|&?", rest)[1:])
            # A shell on the heredoc's own line (| bash, bash -c "$(cat <<EOF") may run the body.
            # Text outside quotes counts across joined lines. On the heredoc's own physical line a
            # quoted string is an argument, unless the line has $( ) or a backtick, since
            # $(echo 'bash') still runs bash. A quoted name as the reader is found just above.
            here = cmd[cmd.rfind("\n", 0, i) + 1 : i]
            if "$(" not in here and "`" not in here:
                here = re.sub(r"\$'(?:[^'\\]|\\.)*'|'[^']*'|\$?\"(?:[^\"\\]|\\.)*\"", "''", here)
            near = "".join(bare) + " " + here + rest
            script = script or bool(SHELL_WORD.search(near))
            quoted = doc.group(4) is None or "\\" in doc.group(0)
            mode = "script" if script else "quoted" if quoted else "text"
            end = next(g for g in doc.groups()[1:] if g is not None)
            pending.append((doc.group(1) == "-", end, mode))
            cur.append(doc.group(0))
            i = doc.end()
            continue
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
        elif quote is None and c in "{}" and not (
            (i == 0 or cmd[i - 1] in " \t\n;&|()") and cmd[i + 1 : i + 2] in ("", " ", "\t", "\n", ";")
        ):
            cut = False
            cur.append(c)
            i += 1
            continue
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
        if not cut:
            cur.append(c)
            i += 1
            continue
        out.append("".join(cur))
        cur = []
        if c == "\n" and pending:
            for dash, end, mode in pending:
                body = []
                while i < len(cmd):
                    j = cmd.find("\n", i + 1)
                    j = len(cmd) if j < 0 else j
                    line, i = cmd[i + 1 : j], j
                    if (line.lstrip("\t") if dash else line) == end:
                        break
                    body.append(line)
                # A shell runs the body as a script. Any other reader gets text: a quoted body is
                # only data, an unquoted one still runs its $( ) and backticks.
                for line in "\n".join(body).replace("\\\n", "").split("\n"):
                    if mode == "script" or (mode == "text" and ("$(" in line or "`" in line)):
                        out.extend(NAIVE.split(line))
            pending = []
        if c == "\n":
            bare = []  # an unquoted line break, after any heredoc bodies it started
        i += 1
    out.append("".join(cur))
    return out


def opt(x, *names):
    """x is one of these options, or a long one cut short: git takes --har for --hard and --f for
    --force when that is the only match."""
    x = x.split("=", 1)[0]
    return any(x == n or (n.startswith("--") and len(x) > 2 and n.startswith(x)) for n in names)


def positional(args):
    """Words that are not options or an option's value. None means the program reads stdin."""
    return [
        x
        for i, x in enumerate(args)
        if not x.startswith("-")
        and not REDIRECT.match(x)
        and not (i and (args[i - 1].startswith("-") or REDIR_OP.match(args[i - 1])))
    ]


def sub(words, name):
    """The first word is this subcommand, or a short form of it (git takes rem for remove)."""
    return bool(words) and len(words[0]) > 1 and name.startswith(words[0])


def has(w, *seq):
    """The words hold this run of words in order, past any global options before it."""
    n = len(seq)
    return any(tuple(w[i : i + n]) == seq for i in range(len(w)))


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
    out, operand = [], False
    for i, x in enumerate(w):
        prev = w[i - 1] if i else ""
        value = bool(prev.startswith("-") and "=" not in prev or REDIR_OP.match(prev))
        if x in stop and not value:
            break
        if os.path.basename(x) in TAKES_ARG:
            operand = True
        if x.startswith("-") or REDIRECT.match(x) or skip(x):
            continue
        out.append(i)
        if operand:
            operand = value
        elif not value:
            break
    return out


def safe_target(t, cwd):
    """True only when the normalized path stays inside a temp folder or is a build folder in the cwd."""
    expanded = os.path.expandvars(os.path.expanduser(t))
    if any(ch in expanded for ch in "$*{"):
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
    elif name in RUNNERS:
        # npm runs another program only through exec or x; pnpm and yarn also run a bin by name.
        runs = w[1:2] and w[1] in RUNNERS[name]
        rest = w[2:] if runs else w[1:] if name != "npm" else []
        rest = rest[1:] if rest[:1] == ["--"] else rest
        # Without exec, "pnpm rm -r lodash" removes a package from every workspace, not files.
        if rest and (runs or rest[0] not in PKG_REMOVE):
            return check_line(rest, cwd)
    elif name == "eval":
        return check(" ".join(w[1:]), cwd)
    elif name == "rm" and recursive(w[1:]):
        targets = [a for a in w[1:] if not a.startswith("-")]
        if not targets or not all(safe_target(t, cwd) for t in targets):
            return "recursive delete outside a temp or build folder."
    elif name == "find":
        if "-delete" in w:
            return "find with delete removes files in bulk."
        for i, x in enumerate(w):
            if x in ("-exec", "-execdir", "-ok", "-okdir"):
                run = w[i + 1 :]
                run = run[: next((j for j, y in enumerate(run) if y in (";", "+")), len(run))]
                if run and os.path.basename(run[0]) == "rm":
                    return "find with delete removes files in bulk."
                reason = check_line(run, cwd)
                if reason:
                    return reason
    elif (
        name == "dropdb"
        or (name == "mysqladmin" and "drop" in w)
        or (name == "supabase" and has(w, "db", "reset") and any(opt(x, "--linked", "--db-url") for x in w))
        or (name == "prisma" and has(w, "migrate", "reset") and any(opt(x, "-f", "--force") for x in w))
        or (name == "prisma" and has(w, "db", "push") and any(opt(x, "--force-reset", "--accept-data-loss") for x in w))
    ):
        return "dropping or resetting a database destroys data."
    return None


def check_line(w, cwd):
    for k, x in enumerate(w):
        if os.path.basename(x) == "flock":
            for text in shell_strings(w[k:]):
                reason = check(text, cwd)
                if reason:
                    return reason
    for i in starts(w, skip=leader):
        reason = check_words(w[i:], cwd)
        if reason:
            return reason
    return None


def check(cmd, cwd):
    for seg in segments(cmd):
        reason = check_line(words_of(seg), cwd)
        if reason:
            return reason
    for name, rx, why in DATA_CLIENTS:
        for seg in segments(cmd):
            w = words_of(seg)
            for i in starts(w, skip=leader):
                if os.path.basename(w[i]) not in name:
                    continue
                args = positional(w[i + 1 :])
                # redis takes the command as a whole word after options of its own (--csv, --cluster
                # call HOST), so any whole FLUSHALL word counts; mongo runs its --eval text.
                if name == ("redis-cli",):
                    own = any(rx.fullmatch(x) for x in w[i + 1 :])
                else:
                    own = rx.search(" ".join(w[i + 1 :]))
                if own or (not args and rx.search(cmd)):
                    return why
    if SQL_CLIENT.search(cmd):
        for rule, rx in SQL_RULES:
            if rx(cmd) if callable(rx) else rx.search(cmd):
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
