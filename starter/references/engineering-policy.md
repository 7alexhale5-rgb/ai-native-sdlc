# Engineering policy

Every change should leave the system smaller, clearer, easier to check, easier to run, or easier for the
next agent to understand. If a change does none of those, do not make it.

## Principles

- **Don't repeat yourself**, but remove duplication before adding abstraction.
- **Keep it simple.** Boring code that matches the project beats clever code that needs explaining.
- **You aren't going to need it.** No speculative layers, unused options, or future-proofing.
- **Clear boundaries.** Data access, business rules, UI and orchestration do not blur together.
- **Simple is not easy.** Do the hard work of cutting stale docs, dead code and misleading names.
- **Compound.** Each slice should make the next one cheaper, safer, or more obvious.

## Rules

1. Read the project's instructions and patterns before editing.
2. Keep each change self-contained. Separate refactors from behavior changes.
3. Prefer deletion and directness over new machinery.
4. Keep diffs surgical: every changed line traces to the request.
5. Add an abstraction only when it deletes more complexity than it adds and has two real users.
6. When deleting something, delete its docs, tests and references too.
7. Make cost, failures and agent behavior visible when they affect operations.

## Agent instructions are code

CLAUDE.md files, skills, hooks and memories follow the same rules as source code.

- **One home per rule.** A rule lives in one file; everything else points to it. Copies drift.
- **Deterministic rules become hooks.** When a hook enforces a rule, keep the hook and cut the prose.
- **Mistakes become rules, rules become checks.** When something goes wrong twice, write the rule. When
  the rule can be checked by a script, make it a hook with a test from the real case.
