# From 377 to 9,500 commits a month with Claude Code

One developer's commits per month in 2026, every repo, every branch, each commit counted once:

```
Feb      377  #
Mar      444  ##
Apr      794  ###
May      859  ####
Jun      903  ####
Jul    1,510  ######
Aug    2,594  ###########
Sep    3,935  ################
Oct    9,533  ########################################
Nov    9,490  ########################################
```

Counted with `measure/commit_curve.py` over 510 local repo stores and every GitHub repo the account can
reach (151, with all 6,796 pull request branches), authored by the developer's own addresses. Every one
carries an AI co-author line. It is a floor: commits amended, squashed or made in deleted repos are gone,
and session logs show at least 130 of those. An earlier snapshot, taken before branch clean-up, puts
October at 11,405.

Commits are a rough signal. Small commits are part of the method. What matters is that the work shipped,
and the pieces below are how it shipped safely.

## Measure your own curve first (2 minutes)

```bash
python3 measure/commit_curve.py --root ~/code --since 2026-01
```

Add `--email` once for each address you commit as. Nothing leaves your machine.

## The four pieces that moved it most

1. **A safety floor of hooks, then no permission prompts.** Make the dangerous things impossible, then
   stop asking about everything else. ([docs/01](docs/01-safety-floor.md))
2. **Standing approvals and four stops.** Write down what you always say yes to. Only four things wait for
   a person: messages to people, destroying data, their decisions, their password.
   ([docs/02](docs/02-standing-approvals.md))
3. **Proof for every "done".** A sha, a link, a run id or a test result, read back.
   ([docs/03](docs/03-proof-loop.md))
4. **Many sessions at once, one worktree each.** ([docs/04](docs/04-parallel-sessions.md))

All twelve, with the dated evidence and how each goes wrong: [docs/](docs/README.md).

## The first hour

| Minutes  | Do                                                                                                      | See                                                                                   |
| -------- | ------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| 0 to 10  | Run the measure script on your repos.                                                                   | Your own curve.                                                                       |
| 10 to 25 | `./install.sh ~/code/sandbox --apply`, then fix the bug in [demo/](demo/README.md) with the proof loop. | Define fixed, reproduce, fix, replay.                                                 |
| 25 to 40 | `python3 scripts/enable_no_prompts.py --project ~/code/sandbox --apply`                                 | The floor tests run first; then ask Claude for a force-push and watch it get blocked. |
| 40 to 60 | Copy [templates/cos-room/](templates/cos-room/STATE.md), start one chief and two lanes.                 | Lanes post to STATE; `check_merge.py` decides what "merged" means.                    |

## What is in here

| Folder                                                   | What                                                                                             |
| -------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| [starter/](starter/CLAUDE.md)                            | A project `CLAUDE.md`, a settings file (prompts on), six safety hooks, five reference docs       |
| [scripts/](scripts/)                                     | Turn prompts off safely, check a merge, check a STATE log, check a lane prompt, approve one send |
| [templates/cos-room/](templates/cos-room/LANE-PROMPT.md) | The chief of staff room: STATE, roster, open work, lane prompt, handover                         |
| [measure/](measure/commit_curve.py)                      | Your commit curve                                                                                |
| [demo/](demo/README.md)                                  | A tiny app with one planted bug and passing tests                                                |
| [course/](course/README.md)                              | Ten modules and a 30-day capstone                                                                |
| [tests/](tests/test_floor.py)                            | The floor tests: what each hook must block and must allow                                        |

`install.sh` copies into one project's `.claude` folder, never your global config, and never overwrites a
file. Run it without `--apply` first to see what it would do.

## Needs

Python 3.9 or newer, git, and Claude Code. `check_merge.py --pr` also needs the GitHub CLI.

## Licence

Code: MIT ([LICENSE](LICENSE)). Docs and course: CC BY 4.0 ([LICENSE-docs](LICENSE-docs)).
