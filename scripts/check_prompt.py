#!/usr/bin/env python3
"""A lane prompt has every section before the lane starts.

    python3 scripts/check_prompt.py templates/cos-room/resume/<lane>.md

Sections (from templates/cos-room/LANE-PROMPT.md): Goal, Why, Inputs, Verified state, Constraints,
Only a person, Protocol, Done check, Open questions, Report. Each must exist and hold real text.
Exit 0 on pass, 1 on fail with the missing or empty sections named.
"""

import re
import sys

REQUIRED = [
    "Goal",
    "Why",
    "Inputs",
    "Verified state",
    "Constraints",
    "Only a person",
    "Protocol",
    "Done check",
    "Open questions",
    "Report",
]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    text = open(sys.argv[1], encoding="utf-8").read()
    parts = re.split(r"^## +(.+?)\s*$", text, flags=re.M)
    sections = {parts[i].strip(): parts[i + 1] for i in range(1, len(parts) - 1, 2)}
    problems = []
    if "<lane name>" in text.splitlines()[0]:
        problems.append("unfilled: the title still says <lane name>; fill every section")
    for name in REQUIRED:
        body = sections.get(name)
        if body is None:
            problems.append(f"missing: {name}")
        elif len(re.sub(r"[\s<>_.-]|TODO|TBD", "", body)) < 10:
            problems.append(f"empty: {name}")
    if problems:
        print("FAIL\n" + "\n".join(problems))
        sys.exit(1)
    print(f"PASS ({len(REQUIRED)} sections)")


if __name__ == "__main__":
    main()
