#!/usr/bin/env python3
"""Every status line in a STATE log carries the proof its word needs.

    python3 scripts/check_state.py path/to/STATE.md [--lane NAME] [--since "YYYY-MM-DD HH:MM"]

A STATE line looks like `- 12/04 09:15 CST lane-name: WORD ...`. Lines carry no year, so each is read as
the most recent past date with that month and day. The proof each word needs (see STATE.template.md):

    MERGED            a commit sha (7 to 40 hex, with at least one letter a-f) or a pull request link
    DEPLOYED / LIVE   a run id ("run <id>") or a link
    SHIPPED / APPLIED a sha, a run id or a link
    DONE / SCHEDULED  a link, a sha, a run id, or a proof file path that is not the STATE log itself

Exit 0 when every such line has its proof, 1 otherwise (the lines are printed).
"""

import argparse
import datetime
import re
import sys

LINE = re.compile(r"^- (\d\d)/(\d\d) (\d\d):(\d\d) [A-Z]{2,5} ([^:\s][^:]*):\s*(.*)$")
WORD = re.compile(r"\b(MERGED|DEPLOYED|LIVE|SHIPPED|APPLIED|DONE|SCHEDULED)\b")
SHA = re.compile(r"\b(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b")
LINK = re.compile(r"https?://\S+")
RUN = re.compile(r"\brun\s+(id\s+)?[\w-]*\d[\w-]*", re.I)
FILE = re.compile(r"(?<![\w.])[\w./~-]+\.(md|json|txt|log|png|jpg|html|csv)\b")
NEEDS = {
    "MERGED": (SHA, LINK),
    "DEPLOYED": (RUN, LINK),
    "LIVE": (RUN, LINK),
    "SHIPPED": (SHA, RUN, LINK),
    "APPLIED": (SHA, RUN, LINK),
    "DONE": (LINK, SHA, RUN, FILE),
    "SCHEDULED": (LINK, SHA, RUN, FILE),
}


def stamp(mm, dd, hh, mi, now):
    d = datetime.datetime(now.year, int(mm), int(dd), int(hh), int(mi))
    return d.replace(year=now.year - 1) if d > now + datetime.timedelta(days=1) else d


def has_proof(word, text, state_name):
    for rx in NEEDS[word]:
        for m in rx.finditer(text):
            if rx is FILE and m.group(0).split("/")[-1] == state_name:
                continue
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("state")
    ap.add_argument("--lane")
    ap.add_argument("--since", help="YYYY-MM-DD HH:MM")
    a = ap.parse_args()
    now = datetime.datetime.now()
    since = datetime.datetime.strptime(a.since, "%Y-%m-%d %H:%M") if a.since else None
    state_name = a.state.split("/")[-1]
    bad, checked, lane_lines = [], 0, 0
    for n, raw in enumerate(open(a.state, encoding="utf-8"), 1):
        line = raw.strip()
        m = LINE.match(line)
        if not m:
            if line.startswith(("-", "*")) and WORD.search(line):
                bad.append(f"{n}: status word on a line not in the `- MM/DD HH:MM TZ lane: ...` form: {line[:120]}")
            continue
        mm, dd, hh, mi, lane, text = m.groups()
        if a.lane and lane.strip() != a.lane:
            continue
        lane_lines += 1
        try:
            when = stamp(mm, dd, hh, mi, now)
        except ValueError:
            bad.append(f"{n}: not a real date: {line[:120]}")
            continue
        if since and when < since:
            continue
        for w in set(WORD.findall(text)):
            checked += 1
            if not has_proof(w, text, state_name):
                bad.append(f"{n}: {w} needs proof: {line[:150]}")
    if a.lane and lane_lines == 0:
        bad.append(f"no lines for lane {a.lane!r}: check the name")
    if bad:
        print(f"FAIL: {len(bad)} of {checked} status claims name no proof")
        print("\n".join(bad))
        sys.exit(1)
    print(f"PASS ({checked} status claims checked)")


if __name__ == "__main__":
    main()
