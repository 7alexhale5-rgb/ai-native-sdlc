# Your config is code

## What it is

Put your Claude configuration (instructions, hooks, skills, references) under git and change it by pull request, with tests for the hooks. Then you can see what changed, when, and roll it back.

## Evidence from one developer's history

Over 1,100 commits went into the author's config repo in five months. The week it went under git, commits rose from 615 to 808, but git started on the last day of that week, so treat this one as weak.

## Start here

Run `git init` in your config folder and commit what you have today.

## How it goes wrong

Editing live config with no history, then not knowing which change broke things.
