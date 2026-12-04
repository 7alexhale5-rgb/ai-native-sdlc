#!/usr/bin/env python3
"""Believe "merged" only when git agrees.

    python3 scripts/check_merge.py --repo ~/code/my-app --sha 3f9c2ab            # is this commit on main?
    python3 scripts/check_merge.py --repo ~/code/my-app --pr 42                  # is PR 42 merged? (needs gh)

Fetches first; if the fetch fails it says so and exits 2, because a stale local copy can be wrong.
A commit is merged when it is reachable from origin/<branch>. A pull request is merged when GitHub
says MERGED and its merge commit (squash or merge) is on origin/<branch>; a rebase merge has no merge
commit, so GitHub's MERGED state is the proof there. Exit 0 = merged, 1 = not merged, 2 = could not check.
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
    f = git(a.repo, "fetch", "-q", "origin", a.branch)
    if f.returncode != 0:
        print("COULD NOT CHECK: fetch from origin failed:", f.stderr.strip()[:200])
        sys.exit(2)
    sha = a.sha
    if a.pr:
        r = subprocess.run(
            ["gh", "pr", "view", str(a.pr), "--json", "state,mergeCommit,mergedAt"],
            capture_output=True,
            text=True,
            cwd=a.repo,
        )
        if r.returncode != 0:
            print(
                "COULD NOT CHECK: cannot read the pull request:", r.stderr.strip()[:200]
            )
            sys.exit(2)
        pr = json.loads(r.stdout)
        if pr["state"] != "MERGED":
            print(f"NOT MERGED: PR {a.pr} is {pr['state']}")
            sys.exit(1)
        if not pr.get("mergeCommit"):
            print(
                f"MERGED: PR {a.pr} at {pr.get('mergedAt')} (rebase merge, no merge commit; GitHub state is the proof)"
            )
            sys.exit(0)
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
