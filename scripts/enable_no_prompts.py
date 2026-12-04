#!/usr/bin/env python3
"""Turn off permission prompts for one project, but only on top of the safety floor.

    python3 scripts/enable_no_prompts.py --project ~/code/my-app          # dry run: shows what it would do
    python3 scripts/enable_no_prompts.py --project ~/code/my-app --apply

Steps, in order. It stops at the first failure and changes nothing:
1. Checks every floor hook file is present in <project>/.claude/hooks/.
2. Runs the floor tests against those project copies (the hooks Claude will run). Any failure: refuse.
3. Backs up <project>/.claude/settings.json to settings.json.bak-<time>.
4. Adds any missing floor hook entries, then sets permissions.defaultMode to bypassPermissions.

To undo: copy the backup back, or set defaultMode to "default".
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "starter", "settings.json")
FLOOR = [
    "block_destructive.py",
    "bash_secret_guard.py",
    "process_kill_guard.py",
    "secret_write_guard.py",
    "external_send_guard.py",
    "proof_before_stop.py",
]


def merge_hooks(current, template):
    """Add every template hook entry that the current settings lack. Never removes anything."""
    hooks = current.setdefault("hooks", {})
    added = []
    for event, groups in template["hooks"].items():
        have = {h["command"] for g in hooks.get(event, []) for h in g.get("hooks", [])}
        for group in groups:
            missing = [h for h in group["hooks"] if h["command"] not in have]
            if missing:
                hooks.setdefault(event, []).append({**group, "hooks": missing})
                added += [h["command"].split("/")[-1].rstrip('"') for h in missing]
    return added


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    project = os.path.abspath(os.path.expanduser(a.project))
    hook_dir = os.path.join(project, ".claude", "hooks")
    missing = [h for h in FLOOR if not os.path.exists(os.path.join(hook_dir, h))]
    if missing:
        sys.exit(f"refused: floor hooks missing from {hook_dir}: {', '.join(missing)}. Run install.sh first.")
    # Test the hooks Claude will actually run (the project's copies), not the templates.
    t = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", os.path.join(ROOT, "tests"), "-p", "test_floor.py"],
                       capture_output=True, text=True, cwd=ROOT, env={**os.environ, "FLOOR_HOOKS_DIR": hook_dir})
    if t.returncode != 0:
        sys.exit("refused: the floor tests failed against " + hook_dir + "\n" + t.stderr[-1500:])
    print("floor tests: pass, against", hook_dir)
    print("floor hooks: present")
    path = os.path.join(project, ".claude", "settings.json")
    current = json.load(open(path)) if os.path.exists(path) else {}
    added = merge_hooks(current, json.load(open(TEMPLATE)))
    current.setdefault("permissions", {})["defaultMode"] = "bypassPermissions"
    print("hook entries to add:", ", ".join(added) or "none")
    if not a.apply:
        print("dry run: nothing changed. Add --apply to write.")
        return
    if os.path.exists(path):
        backup = f"{path}.bak-{time.strftime('%Y%m%d-%H%M%S')}"
        shutil.copy2(path, backup)
        print("backup:", backup)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(current, f, indent=2)
        f.write("\n")
    print("no-prompt mode: on for", project)


if __name__ == "__main__":
    main()
