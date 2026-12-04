# Course: ten modules and a capstone

Each module is one sitting. Each ends with a thing you can show, not a quiz.

| # | Module | Do | You end with | Read |
| --- | --- | --- | --- | --- |
| 1 | Measure your baseline | Run `measure/commit_curve.py` on your own repos. Save the output. | Your monthly table, saved with today's date. | [README.md](../docs/README.md) |
| 2 | Your config is code | Put your Claude config folder under git. Commit what you have. | A first commit in your config repo. | [06-config-is-code.md](../docs/06-config-is-code.md) |
| 3 | The safety floor | Install the starter into a sandbox project. Run the floor tests. Read each hook's header. | All floor tests passing. | [01-safety-floor.md](../docs/01-safety-floor.md) |
| 4 | Standing approvals and the four stops | Fill in the approvals template in your own words. Then turn prompts off with `enable_no_prompts.py`. | Your approvals file and a settings file with prompts off. | [02-standing-approvals.md](../docs/02-standing-approvals.md) |
| 5 | The proof loop | Fix the demo bug: define fixed, reproduce, fix, replay, second review. | before.txt, after.txt, a new test, a commit sha. | [03-proof-loop.md](../docs/03-proof-loop.md) |
| 6 | Small slices in worktrees | Do one real task as three small slices, each on its own worktree and pull request. | Three merged pull requests, each with its check. | [04-parallel-sessions.md](../docs/04-parallel-sessions.md) |
| 7 | Parallel sessions and the chief of staff | Copy the room template. Start one chief and two lanes. Each lane posts to STATE. | A STATE log where every MERGED line passes `check_state.py`. | [10-chief-of-staff.md](../docs/10-chief-of-staff.md) |
| 8 | Model lanes and meters | Sort a week of your tasks into the four lanes. Move the mechanical ones to the small model. | A lane table for your own work. | [08-model-lanes.md](../docs/08-model-lanes.md) |
| 9 | Truth before claims | For one day, mark every status you report as verified, reported or inferred. | A log where every "done" names its proof. | [CLAUDE.md](../starter/CLAUDE.md) |
| 10 | Compounding | Pick a mistake that happened twice. Write the rule, then a hook with a test from the real case. | One new hook with must-block and must-allow tests. | [12-mistakes-become-hooks.md](../docs/12-mistakes-become-hooks.md) |

## Capstone: re-run your curve after 30 days

Run `measure/commit_curve.py` again with the same options. Put the two tables side by side. Write one paragraph: which pieces you adopted, which week anything jumped, and what else changed that week. Commits are a rough signal: small commits on purpose are part of the method. Pair them with something you shipped.

