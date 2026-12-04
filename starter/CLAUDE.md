# Working rules for this project

## Operating principle

Outsource the typing, not the understanding. Keep this file short: every line must change what Claude
does on every turn. Rules that only matter for one kind of task live in `references/` and are linked here.

## The four stops

Only four things wait for a person. Everything else runs to the end without asking:

1. A message to a person (email, chat, text, calendar invite). Agents draft; the person sends.
2. Destroying data: dropping tables, deleting records, force-pushing, deleting files with no second copy.
3. The person's decisions: price, taste, scope, and who gets a link. Scope includes approving a plan
   before work on it starts. Once a plan is approved, it runs to the end.
4. A password or a 2FA code.

The hooks in `.claude/hooks/` enforce stops 1 and 2 at the tool level, so they hold even with permission
prompts off. See `.claude/references/standing-approvals.md` for what is approved ahead of time.

## Proof before "done"

Never say done, fixed, merged or live without the proof on the same line: a commit sha, a link, a run id,
or a test result read back. If something is not verified, say so plainly. `scripts/check_merge.py` (in the starter kit repo) decides "merged"; a message saying so does not.

## Truth before claims

Every statement is one of three: verified this session (name the source), reported by a person (say who),
or inferred (say so, or cut it). A document is a claim about the system; the running system wins.

## How work flows

Small slices, each on its own branch or worktree, each with a check after it. The loop is in
`.claude/references/development-protocol.md`: intake, build, verify, ship, close.

## Plain words

Short sentences and common words when reporting to the person. Name the real things.
