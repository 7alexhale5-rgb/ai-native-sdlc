# Chiefs of staff: sessions that direct sessions

## What it is

With many lanes, add a chief of staff per business or product: a session that builds nothing, starts and restarts lanes, keeps one STATE log, and checks every report against the real system. Add a master above the chiefs only if you run several businesses.

## Evidence from one developer's history

When the author added this layer, sessions rose from 736 to 3,041 in a month while commits held near 10,000 a month through several session handovers. It kept the pace; it did not raise it.

## Start here

`starter/references/chief-of-staff.md`, `templates/cos-room/`, `scripts/check_prompt.py`, `scripts/check_state.py`, `scripts/check_merge.py`.

## How it goes wrong

A chief that also builds. Its context fills up and it loses track of the lanes.
