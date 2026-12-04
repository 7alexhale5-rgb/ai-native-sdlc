# <lane name>: <one-line job> (chief <n>, <date> <time>)

Copy this file to `resume/<lane>.md`, fill every section, then run
`python3 scripts/check_prompt.py resume/<lane>.md`. A lane starts only on PASS.

## Goal

What is true when this lane is finished, in one or two sentences. Name the decision it serves.

## Why

The person's own words that started this work, with the date. Not a summary of them.

## Inputs

Exact paths and links to read first, in order. Say which ones are claims (handoffs, old notes) and
which are the real thing (the repo, the live system).

## Verified state

What the chief checked at the source this session, each fact with how it was checked.
Anything not checked this session is labelled "carried forward, unverified".

## Constraints

Rules for this lane, each with its reason. Example: make your own worktree for code; in the chief's
room only read files and append to STATE; never switch branches there.

## Only a person

The four stops: a message to a person, destroying data, a decision on price, taste, scope or who gets
a link, and a password or 2FA. Draft the exact item in STATE; never do it.
List here anything in this lane that already waits on the person.

## Protocol

The steps or skills this lane runs (plan, build, verify, ship, close), and what proof each step
leaves behind.

## Done check

Checkable conditions, each with the command that proves it. "Tests pass" is not enough on its own:
name the artifact and how it is read back.

## Open questions

Questions with the default this lane takes if nobody answers.

## Report

Five lines or fewer to the chief, in STATE, each starting with the time stamp. Long output goes to
files. Before ending a turn, run `python3 scripts/check_state.py STATE.md --lane <lane>` and get exit 0.
