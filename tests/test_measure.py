"""The commit curve counts every commit once, with or without an AI co-author line.

Regression: an early version split each record on a control character that Python's str.strip() treats
as whitespace, so every commit with an empty trailer field was dropped and the "AI share" read 100%.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "measure", "commit_curve.py")
ENV = {
    **os.environ,
    "GIT_AUTHOR_DATE": "2026-03-04T10:00:00",
    "GIT_COMMITTER_DATE": "2026-03-04T10:00:00",
}


def git(repo, *args, email="dev@example.com"):
    subprocess.run(
        ["git", "-C", repo, "-c", f"user.email={email}", "-c", "user.name=Dev", *args],
        check=True,
        capture_output=True,
        env=ENV,
    )


class CommitCurve(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.repo = os.path.join(self.root, "app")
        os.makedirs(self.repo)
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "commit", "-q", "--allow-empty", "-m", "plain commit")
        git(
            self.repo,
            "commit",
            "-q",
            "--allow-empty",
            "-m",
            "agent commit\n\nCo-authored-by: Claude <noreply@anthropic.com>",
        )
        git(
            self.repo,
            "commit",
            "-q",
            "--allow-empty",
            "-m",
            "someone else",
            email="other@example.com",
        )
        git(
            self.repo,
            "worktree",
            "add",
            "-q",
            os.path.join(self.root, "app-wt"),
            "-b",
            "side",
        )
        git(
            os.path.join(self.root, "app-wt"),
            "commit",
            "-q",
            "--allow-empty",
            "-m",
            "on a side branch",
        )
        git(self.repo, "merge", "-q", "--no-ff", "-m", "merge side", "side")
        self.out = os.path.join(self.root, "out.json")

    def run_curve(self, *extra):
        p = subprocess.run(
            [
                sys.executable,
                SCRIPT,
                "--root",
                self.root,
                "--email",
                "dev@example.com",
                "--json",
                self.out,
                *extra,
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.load(open(self.out))

    def test_counts_commits_without_a_trailer(self):
        r = self.run_curve()
        self.assertEqual(
            r["monthly"].get("2026-03"),
            3,
            "plain, agent and side-branch commits by this address",
        )
        self.assertEqual(r["with_ai_coauthor"].get("2026-03"), 1)

    def test_worktree_and_repo_count_once(self):
        r = self.run_curve()
        self.assertEqual(r["repos"], 1, "a worktree shares its repo's commits")

    def test_merges_left_out_unless_asked(self):
        self.assertEqual(self.run_curve()["monthly"].get("2026-03"), 3)
        self.assertEqual(
            self.run_curve("--include-merges")["monthly"].get("2026-03"), 4
        )


if __name__ == "__main__":
    unittest.main()
