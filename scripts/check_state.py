#!/usr/bin/env python3
"""Every "done" line in a STATE log carries its proof.

    python3 scripts/check_state.py path/to/STATE.md [--lane NAME] [--since "MM/DD HH:MM"]

A STATE line looks like `- 12/04 09:15 CST lane-name: WORD ...`. A line whose status word is MERGED,
DEPLOYED, LIVE, SHIPPED, APPLIED, DONE or SCHEDULED must name its proof: a commit sha, a link, a
run id, or a proof file. Exit 0 when every such line does, 1 otherwise (and the lines are printed).
"""

import argparse
import re
import sys

LINE = re.compile(r"^- (\d\d/\d\d \d\d:\d\d)\s+\S*\s*([^:]+):\s*(.*)$")
CLAIM = re.compile(r"\b(MERGED|DEPLOYED|LIVE|SHIPPED|APPLIED|DONE|SCHEDULED)\b")
PROOF = re.compile(
    r"(\b[0-9a-f]{7,40}\b|https?://\S+|\brun\s+(id\s+)?\S*\d|\S+\.(md|json|txt|log|png)\b)",
    re.I,
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("state")
    ap.add_argument("--lane")
    ap.add_argument("--since", default="")
    a = ap.parse_args()
    bad, checked = [], 0
    for n, raw in enumerate(open(a.state, encoding="utf-8"), 1):
        m = LINE.match(raw.strip())
        if not m:
            continue
        stamp, lane, text = m.groups()
        if (a.lane and lane.strip() != a.lane) or stamp < a.since:
            continue
        if CLAIM.search(text):
            checked += 1
            if not PROOF.search(text):
                bad.append(f"{n}: {raw.strip()[:160]}")
    if bad:
        print(f"FAIL: {len(bad)} of {checked} status lines name no proof")
        print("\n".join(bad))
        sys.exit(1)
    print(f"PASS ({checked} status lines checked)")


if __name__ == "__main__":
    main()
