"""Shapes of live secrets. Used by secret_write_guard.py and bash_secret_guard.py.

Each pattern names the secret part as the group `s`. The placeholder check looks only at that part,
so "your" in a user name or host never hides a real password. Add your own providers here; keep to
shapes with a fixed prefix so ordinary text never matches.
"""

import re

TOKEN_SHAPES = [
    ("Anthropic API key", re.compile(r"(?P<s>sk-ant-[A-Za-z0-9_-]{20,})")),
    ("OpenAI project key", re.compile(r"(?P<s>sk-proj-[A-Za-z0-9_-]{20,})")),
    ("AWS access key id", re.compile(r"\b(?P<s>AKIA[0-9A-Z]{16})\b")),
    ("GitHub token", re.compile(r"\b(?P<s>gh[pousr]_[A-Za-z0-9]{36})\b")),
    (
        "GitHub fine-grained token",
        re.compile(r"\b(?P<s>github_pat_[A-Za-z0-9_]{40,})\b"),
    ),
    ("Google API key", re.compile(r"\b(?P<s>AIza[0-9A-Za-z_-]{35})\b")),
    ("Slack token", re.compile(r"\b(?P<s>xox[baprs]-[A-Za-z0-9-]{10,})\b")),
    ("Stripe live key", re.compile(r"\b(?P<s>[sr]k_live_[A-Za-z0-9]{20,})\b")),
    (
        "JSON web token",
        re.compile(
            r"(?P<s>eyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,})"
        ),
    ),
    ("private key block", re.compile(r"(?P<s>-----BEGIN [A-Z ]*PRIVATE KEY-----)")),
    (
        "password in a database URL",
        re.compile(
            r"\b(postgres(ql)?|mysql|mongodb(\+srv)?)://(?P<u>[^:\s/]+):(?P<s>[^@\s]{6,})@(?P<h>[^:/\s]+)"
        ),
    ),
]
DUMMY = re.compile(
    r"^(x{4,}|\*{4,}|<[^>]+>|\$\{?[A-Z_]+\}?|(your|example|placeholder|changeme|redacted)[-_a-z]*|[a-z]{0,8}[-_]?(ant[-_])?x{6,}|.*your[-_]?(key|token|password|secret)[-_]?here.*)$",
    re.I,
)


LOCAL_HOSTS = {"localhost", "127.0.0.1", "0.0.0.0", "db", "postgres", "mysql"}
LOCAL_DEFAULTS = {"postgres", "password", "root", "example", "secret", "mysql"}


def _local_default(match):
    """A well-known default password on a local host, as in docker-compose files and .env.example."""
    groups = match.groupdict()
    if "h" not in groups:
        return False
    return groups["h"].lower() in LOCAL_HOSTS and (groups["s"].lower() in LOCAL_DEFAULTS or groups["s"] == groups["u"])


def find_secret(text):
    """Return the name of the first real secret shape in text, or None."""
    for name, rx in TOKEN_SHAPES:
        for match in rx.finditer(text):
            if DUMMY.match(match.group("s")) or _local_default(match):
                continue
            return name
    return None
