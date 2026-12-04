#!/usr/bin/env python3
"""Believe "merged" only when git agrees.

    python3 scripts/check_merge.py --repo ~/code/my-app --sha 3f9c2ab            # is this commit on main?
    python3 scripts/check_merge.py --repo ~/code/my-app --pr 42                  # is PR 42 merged? (needs gh)

Fetches first, then checks the commit is reachable from origin/<branch>. For a pull request it asks
GitHub for the merge commit and checks that too. Exit 0 = merged, 1 = not merged, 2 = could not check.
"""

import argparse
import json
import subprocess
import sys


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--branch", default="main")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--sha")
    g.add_argument("--pr", type=int)
    a = ap.parse_args()
    if git(a.repo, "fetch", "-q", "origin", a.branch).returncode != 0:
        print("could not fetch origin; checking the local copy only")
    sha = a.sha
    if a.pr:
        r = subprocess.run(
            ["gh", "pr", "view", str(a.pr), "--json", "state,mergeCommit"],
            capture_output=True,
            text=True,
            cwd=a.repo,
        )
        if r.returncode != 0:
            print("could not read the pull request:", r.stderr.strip())
            sys.exit(2)
        pr = json.loads(r.stdout)
        if pr["state"] != "MERGED" or not pr.get("mergeCommit"):
            print(f"NOT MERGED: PR {a.pr} is {pr['state']}")
            sys.exit(1)
        sha = pr["mergeCommit"]["oid"]
    if git(a.repo, "cat-file", "-e", f"{sha}^{{commit}}").returncode != 0:
        print(f"NOT MERGED: {sha} is not a commit in this repo")
        sys.exit(1)
    if (
        git(a.repo, "merge-base", "--is-ancestor", sha, f"origin/{a.branch}").returncode
        == 0
    ):
        print(f"MERGED: {sha[:12]} is on origin/{a.branch}")
        sys.exit(0)
    print(f"NOT MERGED: {sha[:12]} is not on origin/{a.branch}")
    sys.exit(1)


if __name__ == "__main__":
    main()
