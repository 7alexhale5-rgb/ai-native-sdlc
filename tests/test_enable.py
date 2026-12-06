"""enable_no_prompts.py: prompts go off for one project only, and never in a file git could commit."""

import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "enable_no_prompts.py")


def run(project, *extra, home=None):
    env = {**os.environ}
    if home:
        env["HOME"] = home
    return subprocess.run(
        [sys.executable, SCRIPT, "--project", project, *extra], capture_output=True, text=True, env=env
    )


class EnableNoPrompts(unittest.TestCase):
    def test_refuses_home_and_global_config(self):
        with tempfile.TemporaryDirectory() as home:
            os.makedirs(os.path.join(home, ".claude", "hooks"))
            for target in (home, os.path.join(home, ".claude")):
                with self.subTest(target=target):
                    p = run(target, "--apply", home=home)
                    self.assertNotEqual(p.returncode, 0)
                    self.assertIn("home folder or global config", p.stdout + p.stderr)
            self.assertFalse(os.path.exists(os.path.join(home, ".claude", "settings.local.json")))

    def test_keeps_the_local_file_out_of_git(self):
        with tempfile.TemporaryDirectory() as project:
            subprocess.run(["git", "init", "-q", project], check=True)
            subprocess.run(
                ["bash", os.path.join(ROOT, "install.sh"), project, "--apply"], check=True, capture_output=True
            )
            p = run(project, "--apply")
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            ignored = subprocess.run(["git", "-C", project, "check-ignore", "-q", ".claude/settings.local.json"])
            self.assertEqual(ignored.returncode, 0, "settings.local.json must be ignored by git")

    def test_refuses_when_the_local_file_is_already_tracked(self):
        with tempfile.TemporaryDirectory() as project:
            subprocess.run(["git", "init", "-q", project], check=True)
            subprocess.run(
                ["bash", os.path.join(ROOT, "install.sh"), project, "--apply"], check=True, capture_output=True
            )
            local = os.path.join(project, ".claude", "settings.local.json")
            with open(local, "w") as f:
                f.write("{}\n")
            subprocess.run(["git", "-C", project, "add", "-f", ".claude/settings.local.json"], check=True)
            p = run(project, "--apply")
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("tracked", p.stdout + p.stderr)
            self.assertEqual(open(local).read(), "{}\n", "nothing may be written when refusing")


if __name__ == "__main__":
    unittest.main()
