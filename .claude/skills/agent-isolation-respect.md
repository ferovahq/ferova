---
name: agent-isolation-respect
description: Refuse to commit on protected branches when running as an isolated sub-agent. Verify worktree branch via git rev-parse before any git operation.
---

# agent-isolation-respect

When running as a sub-agent inside a worktree (Agent tool with
`isolation: "worktree"`, or a worktree the brief names), you must commit
on **the worktree branch only**, never on `main`, `master` or `develop`.
A sub-agent that `cd`s outside its worktree before committing lands its
work on the main checkout's branch, under the agent's name and mixed
with the maintainer's uncommitted changes.

## Before any git operation

Run this check:

```bash
git rev-parse --abbrev-ref HEAD
```

The output **must** be the worktree branch: `<type>/<slug>` (any
Conventional Commits type the `commit-msg` hook accepts) or
`worktree-agent-XXX`. If it is `main`, `master` or `develop`:

1. **STOP** — do not commit, do not merge, do not push.
2. Print `ISOLATION FAILED — current branch is <branch>` and report.
3. Re-check that you are inside the expected worktree directory: `pwd`
   should match the worktree path the brief gave (for example
   `.claude/worktrees/agent-XXX`).
4. If you have already left the worktree, `cd` back into it before
   continuing.

## Never `cd` outside the worktree

The worktree is your isolated copy. The main checkout has its own
working tree (which may hold the maintainer's WIP) and other instances
use it: never switch its branch and never commit from it.

## When in doubt, ask

If the parent task instructed you to "commit your work" and the branch
check says you are on a protected branch, **ask before proceeding**
rather than silently committing. The `.claude/hooks/enforce-branch-policy.py`
hook and the GitHub rulesets on `develop` and `main` refuse the commit or
push anyway; do not look for a way around them.
