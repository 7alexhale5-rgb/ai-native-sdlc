#!/usr/bin/env python3
"""Your commit curve in two minutes.

Finds every git repo under a folder, reads every branch, counts each commit once (worktrees and
clones share commits, so it dedupes by sha), keeps only commits you authored, and prints commits
per month and per week, plus how many carry an AI co-author line. Merge commits are left out unless
you pass --include-merges.

    python3 measure/commit_curve.py --root ~/code
    python3 measure/commit_curve.py --root ~/code --email me@example.com --email work@example.com --since 2025-01

With no --email it uses `git config user.email`. Nothing leaves your machine.
Counts are a floor: a branch deleted after a squash merge takes its commits out of `git log --all`.
"""

import argparse
import collections
import datetime
import json
import os
import re
import subprocess
import sys

SEP, END = "\x1f", "\x1e"
AGENT = re.compile(
    r"claude|anthropic|codex|openai|gpt|cursor|copilot|gemini|grok|devin|aider", re.I
)
SKIP_DIRS = {"node_modules", ".venv", "venv", "dist", "build", ".next", "vendor"}


def find_repos(root, max_depth):
    seen, repos = set(), []
    root = os.path.abspath(os.path.expanduser(root))
    for dirpath, dirnames, filenames in os.walk(root):
        depth = dirpath[len(root) :].count(os.sep)
        if ".git" in dirnames or ".git" in filenames:
            r = subprocess.run(
                ["git", "-C", dirpath, "rev-parse", "--git-common-dir"],
                capture_output=True,
                text=True,
            )
            if r.returncode == 0:
                common = os.path.realpath(os.path.join(dirpath, r.stdout.strip()))
                if common not in seen:
                    seen.add(common)
                    repos.append(dirpath)
        dirnames[:] = [
            d
            for d in dirnames
            if d not in SKIP_DIRS and d != ".git" and depth < max_depth
        ]
    return repos


def read_commits(repos):
    fmt = f"%H{SEP}%aI{SEP}%ae{SEP}%P{SEP}%(trailers:key=Co-authored-by,valueonly,separator=;){END}"
    commits = {}
    for repo in repos:
        out = subprocess.run(
            ["git", "-C", repo, "log", "--all", f"--format={fmt}"],
            capture_output=True,
            text=True,
            errors="replace",
        ).stdout
        for rec in out.split(END):
            p = rec.strip("\n").split(SEP)
            if len(p) == 5 and p[0] not in commits:
                commits[p[0]] = {
                    "date": p[1],
                    "email": p[2].lower(),
                    "merge": len(p[3].split()) > 1,
                    "coauthor": p[4],
                }
    return commits


def bar(n, top, width=40):
    return "#" * max(1 if n else 0, round(width * n / top)) if top else ""


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--root", default=".", help="folder that holds your repos")
    ap.add_argument(
        "--email", action="append", help="an address you commit as (repeat for each)"
    )
    ap.add_argument("--since", default="", help="first month to show, YYYY-MM")
    ap.add_argument("--depth", type=int, default=6, help="how deep to look for repos")
    ap.add_argument("--include-merges", action="store_true", help="count merge commits too (left out by default)")
    ap.add_argument("--json", help="also write the tables to this file")
    a = ap.parse_args()
    emails = {e.lower() for e in (a.email or [])}
    if not emails:
        e = (
            subprocess.run(
                ["git", "config", "user.email"], capture_output=True, text=True
            )
            .stdout.strip()
            .lower()
        )
        if not e:
            sys.exit("no --email given and git config user.email is empty")
        emails = {e}
    repos = find_repos(a.root, a.depth)
    mine = {
        h: c
        for h, c in read_commits(repos).items()
        if c["email"] in emails and c["date"][:7] >= a.since and (a.include_merges or not c["merge"])
    }
    month = collections.Counter(c["date"][:7] for c in mine.values())
    agent = collections.Counter(
        c["date"][:7] for c in mine.values() if AGENT.search(c["coauthor"])
    )
    week = collections.Counter()
    for c in mine.values():
        d = datetime.date.fromisoformat(c["date"][:10])
        week[str(d - datetime.timedelta(days=d.weekday()))] += 1
    print(f"{len(repos)} repos, {len(mine)} commits by {', '.join(sorted(emails))}\n")
    top = max(month.values(), default=0)
    print("month    commits  with AI co-author")
    for m in sorted(month):
        print(f"{m}  {month[m]:7d}  {agent[m]:7d}  {bar(month[m], top)}")
    if week:
        w, n = max(week.items(), key=lambda kv: kv[1])
        print(f"\nbusiest week: {n} commits, week of {w}")
    if a.json:
        json.dump(
            {
                "repos": len(repos),
                "monthly": dict(sorted(month.items())),
                "with_ai_coauthor": dict(sorted(agent.items())),
                "weekly": dict(sorted(week.items())),
            },
            open(a.json, "w"),
            indent=1,
        )


if __name__ == "__main__":
    main()
