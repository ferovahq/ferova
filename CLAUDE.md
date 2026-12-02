# Notes for Claude / AI agents working on this repo

This file holds what is specific to repoach and the conventions its
hooks and CI enforce. The maintainer's agent-behaviour rules shared
across projects (reply style, end of session, verification method,
`/dream` consolidation) live in `~/.claude/CLAUDE.md`; outside
contributors can ignore that pointer. Budget: 20 000 bytes.

## Project context

Repoach — an autonomous, self-evolving software factory. You plug it
into a repository and it ships changes through a multi-agent review
pipeline that verifies its own work before merging, and it improves
its own infrastructure as it goes.

The operational core is the **PR review factory** (`src/repoach/review/`)
— the system that builds the system. New capabilities are designed with
the maintainer and land PR by PR through the factory.

## Language & style

- **English everywhere** — code, comments, docstrings, log messages,
specs (`docs/specs/*.md`), prompts, tests, CLI help, PR descriptions,
commit messages. (Operator-facing conversational surfaces, when they
exist, are bilingual FR/EN — reply in the operator's language.)
- **Docstrings: Google style (Napoleon-compatible).**
- Strict type hints everywhere.
- Pydantic models for all data crossing module boundaries.
- No secrets in code — everything via `.env`. All env vars use the
  `REPOACH_*` prefix.

## Golden rule — zero inline comments, zero `# noqa`

(SP-NO-INLINE-COMMENTS-GATE) anywhere in `src/`, `tests/`, `scripts/`.
Substantive *why* belongs in module / class / function docstrings;
well-named identifiers carry the *what*. Per-line lint suppression is
forbidden — exceptions live in `pyproject.toml` only. Enforced at three
layers:

- **Pre-commit** — `.githooks/pre-commit` (activate once with
  `git config core.hooksPath .githooks`).
- **CI** — dedicated lint step in `.github/workflows/ci.yml` plus
  `tests/unit/test_no_inline_comments_gate.py` inside the pytest run.
- **Local one-shot** — `python scripts/lint_no_inline_comments.py`
  (add `--summary` for a single line). Same for
  `scripts/lint_no_silent_except.py` (SP-LINT-LOG-CATCH-ALL).

## Stack

- Python 3.11+ (CI runs 3.11 and 3.13) in a project virtualenv:
  `python -m venv .venv && source .venv/bin/activate`, then
  `pip install -e ".[dev]"`.
- Pydantic v2 + pydantic-settings for models and config.
- SQLAlchemy + SQLite for storage.
- Typer for the CLI, FastAPI/uvicorn for the llm_proxy sidecar.
- LLM proxy with chain failover (see `chains.env`): every tier leads
  with Claude via the direct Anthropic API, then NIM, OpenRouter,
  DeepSeek and Kimi refs. The `claude_code` provider still exists but
  is out of the chains since #321.
- Keep `pyproject.toml` minimal — add deps with the code that uses them.

## Conventions

- Logging via `structlog` (JSON in prod, console in dev); the
  `llm_proxy` subtree uses `loguru`.
- Tests: `pytest` (+ `hypothesis` for future stat models).
- Lint/format: `ruff` (config in `pyproject.toml`).

## Layout

```
src/repoach/
  agent_engine/    # provider-agnostic AgentLoop (runs the review bots)
  ci_entry/        # repoach ci review: advisory review from any CI (GitLab CI, GitHub Actions)
  cli/             # Typer CLI (review factory only)
  core/            # config, logging
  forge/           # Forge protocol: GitHub (gh) + GitLab (glab) behind one interface
  gates/           # repoach.toml gate knobs, per-language verifiers, project lint/test/gate commands
  lint/            # no-inline-comments + no-silent-except gates
  llm/             # capability tiers (opus/sonnet/haiku)
  llm_proxy/       # chain-failover LLM proxy sidecar (code default :8082; deployed :8084)
  review/          # PR review factory (the system that builds the system)
prompts/review/    # versioned reviewer/coder/developer prompts (semver)
scripts/           # ci_local.sh, safe_merge.sh, lint gates
tests/unit/        # unit suite, required green in CI
tests/integration/ # integration suite, also run by the CI test job
```

## Branch convention

- `main` — protected, only updated by manual `develop → main` merges
  by the user.
- `develop` — protected, integration branch. PRs from feature
  branches target `develop`. The review-bot team can auto-merge
  into `develop` once verdict is APPROVE and CI is green; bots
  must NEVER auto-merge into `main`.
- Work branches are `<type>/<slug>`, `<type>` being any commit type
  the `commit-msg` hook accepts (`feat fix perf refactor docs test
  build ci chore style revert`), and open a PR against `develop`.

## Review-bot team

- Module: `src/repoach/review/` — 4 reviewers (Architect /
  Sentinel / Tester / Scribe) + Coder owner + **Developer** (SP-DEV),
  all via `agent_engine/agent_loop.py` over the local proxy. The
  chains start with Claude on the direct Anthropic API (#321, key
  `REPOACH_ANTHROPIC_API_KEY`), so a review spends metered Anthropic
  credit before it fails over to the other providers.
- Workflow: `.github/workflows/auto-review.yml` runs on
  `pull_request {opened,synchronize,reopened,ready_for_review}`
  against `develop`.
- CLI: `repoach review pr <N>` (run team), `repoach
  review report <N>` (fetch sticky archive comment),
  `repoach review fix <N>` (one Coder iteration),
  `repoach review merge <N>` (squash-merge gate),
  `repoach plan <spec-id>` (Planner agent → `docs/plans/<id>.md`;
  `--explore-via {proxy,claude_cli}` picks the exploration backend —
  proxy chain vs one read-only `claude -p` session on the Max quota),
  `repoach develop <spec-id>` (plan-driven Developer session
  from a spec: Planner → plan → step-by-step execution, one commit
  per step; also reachable as `repoach review develop`).
- Persistence: `pr_reviews` + `pr_coder_responses` + `pr_merges`
  tables (SQLite, `REPOACH_DB_PATH`).
- Push notification: when `CLAUDE_CODE_ROUTINE_ID` +
  `CLAUDE_CODE_ROUTINE_TOKEN` repo secrets are set, the
  orchestrator fires a routine that spawns a fresh Claude Code
  session pre-loaded with the TeamOutcome JSON.

## Autonomous spec workflow (SP-DEV)

```
docs/specs/<id>.md      ← human writes specification
        │
        │  repoach develop <id>
        ▼
Developer → push branch → PR(develop)
        │
        ▼
Architect / Sentinel / Tester / Scribe  → verdict + comments
        │
   if REQUEST_CHANGES
        ▼
Coder → ruff + pytest matrix gate → push → re-review (≤3)
        │
   if APPROVE + CI green
        ▼
auto_merge → develop  (then human merges develop → main)
```

- Spec convention: `docs/specs/<date>_<SP-ID>_<slug>.md`.
- Branch convention: `feat/sp-<id>-impl` (auto-generated);
  `detect_spec_from_branch` parses the id back out.
- Capacity limit: specs above ~500 LOC across ≥3 new files exceed
  the autonomous Developer — hand-implement those.
- Path whitelist applies to every fix the bots emit: never
  `.github/workflows/*`, `prompts/review/*`, `.env*`, no traversal.

## Useful commands

```bash
pip install -e ".[dev]"
pytest tests/unit
python -P -m ruff check src tests && python -P -m ruff format --check src tests
python scripts/lint_no_inline_comments.py --summary
python scripts/lint_no_silent_except.py --summary
repoach --help
```

## Local CI mirror (GitHub Actions budget conservation)

Run the CI gates locally before pushing:

```bash
scripts/ci_local.sh           # full parity with .github/workflows/ci.yml
scripts/ci_local.sh --fast    # lint-only (ruff + format + no-inline-comments)
scripts/ci_local.sh --tests   # pytest-only
scripts/ci_local.sh --integration # run integration tests
scripts/ci_local.sh --affected [<base>] # only what the diff from <base> affects
```

`--affected` prints `repoach ci affected select --base <base>` (default
`repoach ci affected base`, `origin/<[repoach].integration_branch>`), then
runs the gate (arch check, the CONTRIBUTING and attribution lints,
`[gate].pytest`), the lint, pytest and smoke blocks when `test` is
selected, and the `--wheel` block when a wheel job is; that block refuses
by name when `build`, `twine` or `pipx` is missing. In GitHub Actions the
`gate` job of `ci.yml` runs the same selection, and a job it does not
select concludes `success` as a named no-op
(SP-CI-JOBS-NO-OP-WHEN-NOT-AFFECTED, `docs/merge_gate.md`).
The path-to-job table is `.github/affected-jobs.toml`
(SP-AFFECTED-JOBS-TABLE). `repoach ci affected harvest --merged 30`
rewrites its corpus (`tests/fixtures/affected_jobs/pr_runs.json`) from
the forge and names each failed job the table would have skipped;
`repoach ci affected replay` judges the corpus and
`tests/fixtures/affected_jobs/misses.tsv`, and `record` adds a row to the
latter (SP-AFFECTED-JOBS-MISSES-ARE-TEST-CASES, procedure in
`docs/merge_gate.md`).

Pair with `repoach review pr <N>` to run the review-bot team
locally too.

## Branch protection

Server-side, GitHub rulesets (`gh api repos/repoachhq/repoach/rulesets`):

- `develop` — pull requests only, no force-push, no deletion, review
  threads resolved, squash or merge commits, required checks `gate`,
  `Test suite (Python 3.11)` and `Test suite (Python 3.13)`.
- `main` — pull requests only, merge commits only, no force-push, no
  deletion, review threads resolved.

Client-side, one-time bootstrap on a fresh clone:

```bash
git config core.hooksPath .githooks
```

- **`.githooks/pre-commit`** — on staged `.py`: ruff check, ruff
  format --check, no-inline-comments, no-silent-except,
  no-duplicate-test-basenames and `repoach arch check --staged` (edge
  honesty); on staged `.sh`: `shellcheck -S warning` when installed.
  `scripts/` is linted by ruff only here, on staged files; CI and
  `ci_local.sh` run ruff on `src tests`.
- **`.githooks/commit-msg`** — strips AI attribution trailers and
  footers from the message, then refuses a non-Conventional header or
  one over 72 characters (SP-CONVENTIONS-GATE G9).
- **`.githooks/pre-push`** — refuses any direct push to `develop` or
  `main`, then runs `scripts/ci_local.sh --fast`. Do not bypass it
  with `--no-verify`; fix the cause.

Use **`scripts/safe_merge.sh <PR>`** instead of `gh pr merge`. It
enforces: base = `develop`, full local CI, `repoach review pr`, the
**pure evidence-first merge gate** (`repoach review gate <N>` —
re-verifies the findings ledger at head: CI green, zero blocking
findings surviving re-verification, complete review, spec coverage;
SP-VERDICT-FLIP 10a replaced the forgeable archive 4/4-APPROVE check),
then `gh pr merge --squash --delete-branch`. A refused gate prints its
reasons and blocks the merge (emergency override prompt only). Flags:
`--skip-tests` (lint-only CI), `--skip-review` (no review-bot run —
bypasses the gate) — never use them unless the operator explicitly asks.
