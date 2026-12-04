# The proof loop

## What it is

Every piece of work moves through intake, pre-build, build, verify, ship and close, and each step leaves proof behind: a test output, a capture, a commit sha read back. Nothing is done because a command ran; it is done when the result can be read and repeated.

## Evidence from one developer's history

The week the protocol skill, the "cover everything" checklist and the truth-before-claims rule landed, commits went from 411 to 1,286, the biggest one-week jump in the year. Four changes landed that week.

## Start here

`starter/references/development-protocol.md`, `starter/hooks/proof_before_stop.py`, `demo/`.

## How it goes wrong

Treating green tests as proof. The demo's tests all pass and its bug is still there.
