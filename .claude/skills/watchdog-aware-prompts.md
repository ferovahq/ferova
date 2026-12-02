---
name: watchdog-aware-prompts
description: Split sonnet work into 2-3 commits with COMMIT-after-each discipline to survive the 600s watchdog timeout.
---

# watchdog-aware-prompts

The Agent tool has a watchdog that may kill long-running sub-agents
around the 600-second mark; a sub-agent killed before its only commit
loses all its work. The remediation is the "split-and-commit"
discipline.

## Pattern in the prompt

Every sonnet brief should specify:

```
DISCIPLINE
----------
- N commits expected (typically 2-3), Conventional Commits headers
  (types: feat fix perf refactor docs test build ci chore style revert):
  1. "feat(scope): ..."
  2. "feat(scope): ..."
  3. "test(scope): ..."
- After EACH commit, run pytest -k <scope>; commit only if green.
- Watchdog deadline: 8-12 minutes per commit.
- If stuck: commit what is done as "chore(scope): checkpoint <step>"
  and report what's missing.
```

Never a `wip` type: `.githooks/commit-msg` refuses any header whose type
is not in the list above. No step counters (`1/3`) or sprint codes in
the header either.

## Why this works

- The smallest unit-of-progress is a single commit. If the watchdog
  kills the sonnet between commit 2 and 3, you still have commits
  1+2 on the worktree branch — recoverable.
- The checkpoint fallback ensures even partial work is preserved.
- Tests-after-each-commit enforce that each step is independently
  green; you can resume from any commit.

## Anti-patterns

- "Implement the whole feature, run tests at the end, commit once":
  stall mid-implementation → 0 commits → all work in transcript only.
- "Implement A, B, C in any order, commit when ready": no
  intermediate checkpoint → same risk.
