#!/usr/bin/env python3
"""A lane prompt has every section, filled in, before the lane starts.

    python3 scripts/check_prompt.py resume/<lane>.md

Sections (from templates/cos-room/LANE-PROMPT.md): Goal, Why, Inputs, Verified state, Constraints,
Only a person, Protocol, Done check, Open questions, Report. Each must exist, hold real text, and no
longer be the template's sample instructions. A `<placeholder>` left anywhere fails too.
Exit 0 on pass, 1 on fail with the problems named.
"""
import os
import re
import sys

REQUIRED = ["Goal", "Why", "Inputs", "Verified state", "Constraints", "Only a person", "Protocol", "Done check", "Open questions", "Report"]
TEMPLATE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates", "cos-room", "LANE-PROMPT.md")
PLACEHOLDER = re.compile(r"<(lane|lane name|one-line job|n|n\+1|date|time|placeholder)>")


def sections(text):
    parts = re.split(r"^## +(.+?)\s*$", text, flags=re.M)
    return {parts[i].strip(): parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    text = open(sys.argv[1], encoding="utf-8").read()
    got = sections(text)
    sample = {k: norm(v) for k, v in sections(open(TEMPLATE, encoding="utf-8").read()).items()}
    problems = [f"unfilled placeholder: {m.group(0)}" for m in PLACEHOLDER.finditer(text)]
    for name in REQUIRED:
        body = got.get(name)
        if body is None:
            problems.append(f"missing: {name}")
        elif name == "Open questions" and norm(body).rstrip(".").lower() == "none":
            continue
        elif len(re.sub(r"[\s<>_.-]|TODO|TBD", "", body)) < 10:
            problems.append(f"empty: {name}")
        elif norm(body) == sample.get(name):
            problems.append(f"still the template text: {name}")
    if problems:
        print("FAIL\n" + "\n".join(problems))
        sys.exit(1)
    print(f"PASS ({len(REQUIRED)} sections)")


if __name__ == "__main__":
    main()
