# The development protocol: every interval leaves proof

Each piece of work moves through six intervals. An interval is complete when its result is readable,
repeatable and tied to the artifact or commit it claims to prove, not when a command ran.

| Interval    | Do this                                                                                                  | Keep this proof                                         |
| ----------- | -------------------------------------------------------------------------------------------------------- | ------------------------------------------------------- |
| Intake      | Write the goal, who it is for, the done condition, the risk, and one number that shows success.          | A brief with a done condition someone could check.      |
| Pre-build   | Look at the branch, dirty files, recent history, the code you will touch, and which test command to run. | The starting state and the chosen check.                |
| Build slice | Work on its own branch or worktree. One small change at a time. Run a focused check after each.          | The diff and the focused test output.                   |
| Verify      | Run the full suite, review the diff, get a second model to review it, and test the real thing.           | Test output, review result, and the artifact read back. |
| Ship        | Check the exact commit that will merge. Green CI on the current head.                                    | The CI run tied to that sha.                            |
| Close       | Re-check a fresh copy of main after the merge. Update the handoff. Record what is still unknown.         | The fresh-checkout result.                              |

## Pick a lane at intake

| Lane         | When                                                   | Intervals that carry work                                        |
| ------------ | ------------------------------------------------------ | ---------------------------------------------------------------- |
| Small        | a typo, a one-line fix                                 | build, verify (CI on the PR), ship                               |
| Normal       | a feature, a screen                                    | all six, one outside reviewer                                    |
| Irreversible | data migrations, money, auth, anything you cannot undo | all six, and the person names the one step that cannot be undone |

A lane can move up mid-task, never down.

## Two extra proofs that catch most real failures

**Bug fixes: define fixed, then replay.** Before touching code, write what "fixed" looks like as steps a
person can follow. Reproduce the bug through the running app and save the capture. After the fix, replay
the same steps and save that capture too. A bug you cannot reproduce is recorded as unknown, not fixed.

**Risky changes: run it on real cases.** A change to a price, a default, a threshold or a filter that
decides which records count can pass every test and still be wrong on real data. Before merge, run it on
10 to 20 real cases (read only) and count how many change behavior, with the reason for each. Anything a
customer sees or pays gets the owner's yes on that before and after.

## Second-model review

The model that wrote the code should not be its only reviewer. Send the diff to a model from another
family with a brief that asks for correctness, edge cases, security, duplication, and anything added
for a future that may never come. Judge each finding on the real code; fix the true ones test-first;
write one line on why each false one is false. If a reviewer is unavailable, say so. A missing review
is never an approval.
