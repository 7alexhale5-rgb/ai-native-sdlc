# From 589 to 11,480 commits a month with Claude Code

<p align="center">
  <img src="assets/hero.svg" width="100%" alt="Commits per month in 2026, merges left out: Feb 589, Mar 451, Apr 961, May 1,270, Jun 973, Jul 2,494, Aug 3,241, Sep 5,965, Oct 11,480, Nov 10,305. A starter kit and course for running Claude Code at high volume, safely.">
</p>

One developer's commits per month in 2026, every repo, every branch, each commit counted once, merge
commits left out.

Counted on the author's machine: over 500 local repos plus a history-only copy of every GitHub repo
the account can reach (with every pull request branch fetched), authored by the developer's own
addresses or by Claude. Most carry an AI co-author line (83% in November). It is a floor: commits amended,
squashed away or made in deleted repos are gone. The public `measure/commit_curve.py` counts the repos in
one folder the same way; to include GitHub-only work, clone or fetch those repos into the folder first.

Commits are a rough signal. Small commits are part of the method. What matters is that the work shipped,
and the pieces below are how it shipped safely.

## Measure your own curve first (2 minutes)

```bash
python3 measure/commit_curve.py --root ~/code --since 2026-01
```

Add `--email` once for each address you commit as. Nothing leaves your machine.

## The four pieces that moved it most

<p align="center">
  <img src="assets/floor.svg" width="100%" alt="The safety floor: safe commands pass; git push --force origin main and a recursive delete of the home folder are blocked with exit 2. Make the dangerous things impossible. Then stop asking about everything else. Seven hooks guard it.">
</p>

1. **A safety floor of hooks, then no permission prompts.** Make the dangerous things impossible, then
   stop asking about everything else. ([docs/01](docs/01-safety-floor.md))
2. **Standing approvals and four stops.** Write down what you always say yes to. Only four things wait for
   a person: messages to people, destroying data, their decisions, their password.
   ([docs/02](docs/02-standing-approvals.md))

<p align="center">
  <img src="assets/loop.svg" width="100%" alt="The proof loop: Intake, Pre-build, Build, Verify, Ship, Close. Ship is only done when proof is read back: a commit sha, a run id or a test result. The four stops, the only things that wait for a person: a message to a person, destroying data, their decisions, their password.">
</p>

3. **Proof for every "done".** A sha, a link, a run id or a test result, read back.
   ([docs/03](docs/03-proof-loop.md))
4. **Many sessions at once, one worktree each.** ([docs/04](docs/04-parallel-sessions.md))

All twelve, with the dated evidence and how each goes wrong: [docs/](docs/README.md).

## The first hour

| Minutes  | Do                                                                                                      | See                                                                                   |
| -------- | ------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| 0 to 10  | Run the measure script on your repos.                                                                   | Your own curve.                                                                       |
| 10 to 25 | `./install.sh ~/code/sandbox --apply`, copy [demo/](demo/README.md) into the sandbox, then fix its bug with the proof loop. | Define fixed, reproduce, fix, replay.                                                 |
| 25 to 40 | `python3 scripts/enable_no_prompts.py --project ~/code/sandbox --apply`                                 | The floor tests run first; then ask Claude for a force-push and watch it get blocked. |
| 40 to 60 | Copy [templates/cos-room/](templates/cos-room/STATE.template.md), start one chief and two lanes.                 | Lanes post to STATE; `check_merge.py` decides what "merged" means.                    |

## What is in here

| Folder                                                   | What                                                                                             |
| -------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| [starter/](starter/CLAUDE.md)                            | A project `CLAUDE.md`, a settings file (prompts on), seven safety hooks, five reference docs       |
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
