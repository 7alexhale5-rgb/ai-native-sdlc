# RESUME: chief <n+1> takes over from chief <n> (<date> <time>)

Written by the outgoing chief when it nears a usage limit or its context fills up. The next chief reads it,
then checks every claim in it at the source. This file is a claim, not the truth.

## Seat

- Room: path to this folder
- Outgoing chief: session id, last STATE stamp

## Lanes

| Lane | Resume file | Last STATE line | Alive? (checked how) |
| ---- | ----------- | --------------- | -------------------- |

## Open items waiting on the person

Rows from UNFINISHED-WORK.md whose owner is the person.

## First moves for the next chief

1. Read STATE from the last TAKES line on.
2. Check each lane is alive by its log's last write time, not by this file.
3. Restart any lane that is gone, from its resume file, after `scripts/check_prompt.py` passes.
4. Post TAKES in STATE.

## Standardize next

| What keeps happening | Evidence (dates, lines) | Proposed rule or check |
| -------------------- | ----------------------- | ---------------------- |
