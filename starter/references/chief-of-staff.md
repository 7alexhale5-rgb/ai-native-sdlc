# Running many sessions: master, chiefs, lanes

One session cannot hold a large body of work. Many sessions can, if each has one job and one boss.

## Three layers, one job each

- **Lane.** One session, one specialty (release, a build area, research, records). Does the work. Talks
  only to its chief. Works in its own git worktree.
- **Chief of staff.** One per business or product area. Directs lanes and builds nothing. Keeps the plan,
  the roster, the STATE log and the open-work list. Checks every report against the real system before
  telling the person it is done.
- **Master.** Optional, above the chiefs. Keeps the chiefs seated and the person's cross-business picture
  true. Never messages, steers or checks a lane: a fact for a lane goes to its chief.

## Rules that cost hours to learn

1. **Lanes are separate sessions, not background helpers.** Helpers inside one chat stop when that chat
   closes or hits a limit. Separate sessions survive.
2. **One merger per repo.** Only the release lane merges to main. Everyone else opens a pull request.
3. **A handoff that says "still running" is a claim.** Check each lane by its log's last write time.
4. **Write "merged" or "live" only after the command returns**, with the sha or run id
   (`scripts/check_merge.py`).
5. **Lanes report in five lines or fewer.** The chief's context is the scarce resource. Long output goes
   to files.
6. **Every lane prompt passes `scripts/check_prompt.py` before the lane starts.**
7. **Kill by process id, never by pattern.** With many sessions on one machine, a pattern kill ends other
   lanes' work (the `process_kill_guard` hook enforces this).
8. **Watch the machine.** Read memory and swap before starting sessions, and start them in waves of two.
9. **A stuck lane is fixed or replaced at once**, never left waiting.

## The room

Each chief keeps one folder, copied from `templates/cos-room/` in the starter kit repo (the scripts named
here live in its `scripts/` folder):

- `STATE.md` (from `STATE.template.md`): the append-only log. Every line stamped from the clock.
- `ROSTER.md`: who is seated now. Updated in the same turn as each TAKES line.
- `UNFINISHED-WORK.md`: every open item. Rows owned by the person are their to-do list.
- `resume/<lane>.md`: each lane's prompt, from `LANE-PROMPT.md`, so any lane can be restarted.
- `RESUME-COS.md`: written when the chief nears a limit, so the next chief can take over in one turn.

## Handover at a usage limit

At about 95% of the meter, every lane refreshes its resume file. At 97%, the chief writes `RESUME-COS.md`.
When the account switches, the next chief reads it, checks every claim at the source, restarts the lanes
that are gone from their resume files, and posts TAKES.
