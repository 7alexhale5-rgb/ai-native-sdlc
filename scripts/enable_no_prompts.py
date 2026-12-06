#!/usr/bin/env python3
"""Turn off permission prompts for one project, but only on top of the safety floor.

    python3 scripts/enable_no_prompts.py --project ~/code/my-app          # dry run: shows what it would do
    python3 scripts/enable_no_prompts.py --project ~/code/my-app --apply

Steps, in order. It stops at the first failure and changes nothing:
1. Checks every floor hook file is present in <project>/.claude/hooks/.
2. Runs the floor tests against those project copies (the hooks Claude will run). Any failure: refuse.
3. Backs up <project>/.claude/settings.json, then adds any missing floor hook entries to it (shared).
4. Sets permissions.defaultMode to bypassPermissions in <project>/.claude/settings.local.json, your
   personal file. If git would track it, the script adds it to .git/info/exclude (local to your clone),
   so teammates keep their prompts until they choose.

It refuses your home folder and ~/.claude: this is for one project, never your global config.

To undo: delete the defaultMode line from settings.local.json, or set it to "default".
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
    "floor_guard.py",
]


def merge_hooks(current, template):
    """Add every template (matcher, command) pair the current settings lack. Never removes anything."""
    hooks = current.setdefault("hooks", {})
    added = []
    for event, groups in template["hooks"].items():
        have = {(g.get("matcher"), h.get("command")) for g in hooks.get(event, []) for h in g.get("hooks", [])}
        for group in groups:
            missing = [h for h in group["hooks"] if (group.get("matcher"), h["command"]) not in have]
            if missing:
                hooks.setdefault(event, []).append({**group, "hooks": missing})
                added += [h["command"].split("/")[-1].rstrip('"') for h in missing]
    return added


def load(path):
    if not os.path.exists(path):
        return {}
    try:
        return json.load(open(path))
    except json.JSONDecodeError as e:
        sys.exit(f"refused: {path} is not valid JSON ({e}). Fix it by hand first.")


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


LOCAL_REL = ".claude/settings.local.json"


def refuse_if_tracked(project):
    """Git keeps tracking a committed file even when it is ignored, so a tracked one must be untracked first."""
    tracked = subprocess.run(
        ["git", "-C", project, "ls-files", "--error-unmatch", "--", LOCAL_REL], capture_output=True
    )
    if tracked.returncode == 0:
        sys.exit(
            f"refused: {LOCAL_REL} is tracked by git, so teammates would inherit no-prompt mode. "
            f"Untrack it first: git rm --cached {LOCAL_REL}"
        )


def keep_out_of_git(project):
    """Make sure git will never pick up settings.local.json, so no teammate inherits no-prompt mode."""
    rel = LOCAL_REL
    inside = subprocess.run(["git", "-C", project, "rev-parse", "--git-dir"], capture_output=True, text=True)
    if inside.returncode != 0:
        return
    if subprocess.run(["git", "-C", project, "check-ignore", "-q", rel]).returncode == 0:
        return
    git_dir = inside.stdout.strip()
    if not os.path.isabs(git_dir):
        git_dir = os.path.join(project, git_dir)
    exclude = os.path.join(git_dir, "info", "exclude")
    os.makedirs(os.path.dirname(exclude), exist_ok=True)
    with open(exclude, "a") as f:
        f.write("\n" + rel + "\n")
    if subprocess.run(["git", "-C", project, "check-ignore", "-q", rel]).returncode != 0:
        sys.exit(f"refused: could not make git ignore {rel}. Add it to .gitignore by hand first.")
    print("kept out of git:", rel, "added to", exclude)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    project = os.path.realpath(os.path.expanduser(a.project))
    home = os.path.realpath(os.path.expanduser("~"))
    if project == home or project == os.path.join(home, ".claude") or project.startswith(
        os.path.join(home, ".claude") + os.sep
    ):
        sys.exit(f"refused: {project} is your home folder or global config. Point --project at one project.")
    hook_dir = os.path.join(project, ".claude", "hooks")
    refuse_if_tracked(project)
    missing = [h for h in FLOOR if not os.path.exists(os.path.join(hook_dir, h))]
    if missing:
        sys.exit(f"refused: floor hooks missing from {hook_dir}: {', '.join(missing)}. Run install.sh first.")
    t = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", os.path.join(ROOT, "tests"), "-p", "test_floor.py"],
        capture_output=True, text=True, cwd=ROOT, env={**os.environ, "FLOOR_HOOKS_DIR": hook_dir},
    )
    if t.returncode != 0:
        sys.exit("refused: the floor tests failed against " + hook_dir + "\n" + t.stderr[-1500:])
    print("floor tests: pass, against", hook_dir)
    path = os.path.join(project, ".claude", "settings.json")
    local_path = os.path.join(project, ".claude", "settings.local.json")
    shared, local = load(path), load(local_path)
    added = merge_hooks(shared, json.load(open(TEMPLATE)))
    local.setdefault("permissions", {})["defaultMode"] = "bypassPermissions"
    print("hook entries to add to settings.json:", ", ".join(added) or "none")
    print("prompts off in:", local_path)
    if not a.apply:
        print("dry run: nothing changed. Add --apply to write.")
        return
    if added:
        if os.path.exists(path):
            backup = f"{path}.bak-{time.strftime('%Y%m%d-%H%M%S')}"
            shutil.copy2(path, backup)
            print("backup:", backup)
        write(path, shared)
    keep_out_of_git(project)
    write(local_path, local)
    print("no-prompt mode: on for", project)


if __name__ == "__main__":
    main()
