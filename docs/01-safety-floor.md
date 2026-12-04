# A safety floor of hooks, then no prompts

## What it is

Hooks are small scripts Claude Code runs before a tool call. A hook that exits 2 stops the call and tells Claude why. Write hooks for the few things that must never happen (destroying data, secrets in files or commands, messages to people, killing other sessions' processes), test each one against real cases, and only then turn permission prompts off.

## Evidence from one developer's history

In the author's history the biggest one-week jump came the week the floor list was written (one day) and prompts went off (the next day): 2,337 commits against 1,045 the week before. Other changes landed that same week, so this is timing, not proof of cause.

## Start here

`starter/hooks/`, `tests/test_floor.py`, `scripts/enable_no_prompts.py`. Prompts stay on until the floor tests pass.

## How it goes wrong

Turning prompts off with no floor. Writing a hook with no test, then finding it blocks nothing.
