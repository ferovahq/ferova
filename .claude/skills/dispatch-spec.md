---
name: dispatch-spec
description: Pattern for dispatching a spec to a sonnet sub-agent — governed spec in docs/specs/ + structured brief + worktree isolation.
---

# dispatch-spec

Pattern that yields reliable sub-agent output on a repoach spec.

## 1. The spec lives in `docs/specs/`

Each worksite has a governed spec, `docs/specs/<YYYY-MM-DD>_<SP-ID>_<slug>.md`,
written from `docs/specs/_TEMPLATE.md`: `id` (the SP-ID), `status`
(`draft` / `reviewed` / `approved`), `owns`, `depends_on`, facts with
verified `file:line`, and acceptance criteria that name real test
selectors. Open decisions stay in the spec. Dispatch only an approved
spec.

## 2. Brief the sonnet self-contained

The sonnet has no prior context. Include in the prompt:

- **One sentence project context** (repoach, autonomous software factory,
  CLAUDE.md conventions).
- **ISOLATION CHECK** — call out the worktree branch verification (see
  the `agent-isolation-respect` skill).
- **SPEC block** — the spec id + 3-5 sentences of context.
- **GOAL** — single sentence.
- **PLAN** — numbered list of file reads + edits + tests.
- **DISCIPLINE** — N expected commits with specific Conventional
  Commits headers; per-step pytest invocation; watchdog deadline (8-12
  min per step) with a `chore(scope): checkpoint <step>` commit
  fallback if stuck (see `watchdog-aware-prompts`).
- **CONSTRAINTS** — explicit list of files NOT to touch (especially
  user WIP, `.github/workflows/*`, `prompts/review/*`, `.env*`).
- **DELIVERABLE** — N commits + branch name + ≤200 word report ending
  in success conditions C1…Cn checkable from outside.

## 3. Worktree isolation

Use `Agent` tool with `isolation: "worktree"`. Verify after the agent
completes that the commits land on the worktree branch (not `develop`
or `main`) by checking `git worktree list` and `git log <branch>`.

## 4. Land it

After a sonnet completes, the orchestrator reviews the commits and has
a fresh context re-run every success condition. Then push the worktree
branch and open a PR against `develop`; it merges through
`scripts/safe_merge.sh <PR>` once the gate passes. Never cherry-pick or
merge into `develop` locally: the rulesets accept pull requests only.

## 5. Cleanup

Once merged: `git worktree remove` + `git branch -d` the worktree
branch.
