"""Shapes of live secrets. Used by secret_write_guard.py and bash_secret_guard.py.

Add your own providers here. Keep the list to shapes with a fixed prefix, so ordinary
text never matches.
"""

import re

TOKEN_SHAPES = [
    ("Anthropic API key", re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}")),
    ("OpenAI project key", re.compile(r"sk-proj-[A-Za-z0-9_-]{20,}")),
    ("AWS access key id", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36}\b")),
    ("GitHub fine-grained token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{40,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("Stripe live key", re.compile(r"\b[sr]k_live_[A-Za-z0-9]{20,}\b")),
    (
        "JSON web token",
        re.compile(r"eyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"),
    ),
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    (
        "password in a database URL",
        re.compile(r"\b(postgres(ql)?|mysql|mongodb(\+srv)?)://[^:\s/]+:([^@\s]{6,})@"),
    ),
]


def find_secret(text):
    """Return the name of the first secret shape in text, or None."""
    for name, rx in TOKEN_SHAPES:
        match = rx.search(text)
        if match and not _placeholder(match.group(0)):
            return name
    return None


def _placeholder(value):
    low = value.lower()
    return any(
        word in low
        for word in ("xxxx", "your", "example", "placeholder", "changeme", "redacted")
    )
