# STATE: one append-only log for this room

Copy this file to `STATE.md` in your room.


Every line: `- MM/DD HH:MM TZ <lane>: <WORD> <what happened, with proof>`.
Get the stamp from the clock (`date "+%m/%d %H:%M %Z"`), never from memory.

Status words and the proof each one needs (`scripts/check_state.py` enforces this):

| Word            | Means                          | Proof on the same line                          |
| --------------- | ------------------------------ | ----------------------------------------------- |
| TAKES           | a lane or chief takes a seat   | the brief path                                  |
| READY           | work is ready for review       | branch and head sha                             |
| MERGED          | merged to main                 | the sha, after `scripts/check_merge.py` exits 0 |
| DEPLOYED / LIVE | running in production          | the run id or link, read back                   |
| DONE            | a task is finished             | the proof file or link                          |
| HANDOFF READY   | the lane saved its resume file | the resume path                                 |
| ONLY A PERSON   | waits on one of the four stops | the exact item drafted                          |

Never edit or delete a line. Correct it with a new line that says what it corrects.

- 01/01 09:00 UTC example-lane: TAKES example-lane (brief resume/example-lane.md).
