# Many sessions at once, one worktree each

## What it is

One session cannot hold a large body of work. Give each stream its own session and its own git worktree, so sessions never edit the same checkout.

## Evidence from one developer's history

Worktrees made per month went 3, 7, 33, 70, 119 from July to November, and sessions started went 215, 419, 736, 3,041 from August to November. This is a trend, not one week.

## Start here

`git worktree add ../<repo>-worktrees/<lane> -b <lane>/<slice> origin/main` and `starter/references/chief-of-staff.md`.

## How it goes wrong

Two sessions in one folder. One switches branches and the other's work vanishes.
