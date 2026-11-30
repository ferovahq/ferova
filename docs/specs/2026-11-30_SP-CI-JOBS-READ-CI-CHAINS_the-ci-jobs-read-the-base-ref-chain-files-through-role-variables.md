---
id: SP-CI-JOBS-READ-CI-CHAINS
title: The review and Coder jobs read the CI user's chains from .github through the role variables
version: 0.2
status: proposed
author: jfaye
created: 2026-11-30
updated: 2026-11-30

owns:
  code: []
  resources: []

depends_on:
  - SP-CI-USER-CHAINS-FILES
provides_to: []

constraints: {}
---

# The CI jobs take their chains from the base ref's CI chain files

## Intent

Slice S2 of SP-CHAINS-PER-USER (the umbrella holds the facts, the full
decisions and the rationale). `auto-review.yml` switches the review job
to `.github/review-chains.env` and the Coder job to the base ref's
`.github/coder-chains.env`, each through its role variable, and
`.github/affected-jobs.toml` lists both files. A PR cannot change the
chain that reviews or fixes it. This slice edits `.github/workflows/`:
it needs the owner's approval.

## Context

- F11: `auto-review.yml` runs `set -a; source chains.env; set +a` before
  starting the job proxy, in the review job and the Coder job. The review
  job's workspace is the base ref; the Coder job's is the PR branch,
  checked out with `fetch-depth: 0`, so the base is reachable by
  `git show`.
- F12: `.github/affected-jobs.toml` lists `chains.env` among the suite's
  trigger prefixes.
- The role variables are inert until S3 (nothing reads them), so S2
  keeps the `source` of the job's own chain file; S3 removes it.

## Decisions

Verbatim from D5 of SP-CHAINS-PER-USER:

- The review job's proxy-start step sets
  `REPOACH_CHAINS_FILE: ${{ github.workspace }}/.github/review-chains.env`
  in its `env:`. The workspace is the base ref (F11), so a PR cannot
  change its reviewers' chain.
- The Coder job's workspace is the PR branch (F11), so the file is read
  from the **base ref**: the proxy-start step runs
  `git show "origin/${BASE_REF}:.github/coder-chains.env" > "$RUNNER_TEMP/coder-chains.env"`
  under `set -e`, with `BASE_REF` set from
  `github.event.pull_request.base.ref || 'develop'` (the expression the
  job's other base-ref steps use), and sets
  `REPOACH_PROXY_CHAIN_ROLE: coder` and
  `REPOACH_CODER_CHAINS_FILE: ${{ runner.temp }}/coder-chains.env`. A PR
  therefore cannot change the chain that fixes it.
- *No fallback.* If the job's file is missing (absent from the base ref,
  `git show` fails), the step fails and the job stops red. The Coder job
  never falls back to `.github/review-chains.env`, to the workspace copy,
  or to a `chains.env`; the review job never falls back to anything
  either.
- Until S3 lands, both steps also run
  `set -a; source "<the job's chain file>"; set +a` before
  `job_proxy.sh start`, so the proxy gets the same chain through the
  environment; the role variables are inert until then. S3 removes both
  `source` steps (owner decision, 2026-11-30).
- From the slice list: `.github/affected-jobs.toml` lists both CI chain
  files.

## Goals

- G1: in CI, the review chain is `.github/review-chains.env` and the
  Coder chain is the base ref's `.github/coder-chains.env`, with no
  fallback.
- G2: no `source chains.env` (the root file) remains in
  `.github/workflows/`. A `source` of the job's own `.github/` chain
  file is expected in S2 and is removed in S3 (AC13 of
  SP-USER-CHAINS-FILE-RESOLVER).

## Non-Goals

- NG1: no change to which ref each job checks out (NG3 of the umbrella).
- NG2: no code change; the resolver and the `coder` proxy are S3.

## Assumptions

- A1: S1 has merged, so base holds both CI chain files.

## Interface

Workflow steps and the `affected-jobs.toml` prefixes only.
`job_proxy.sh` exporting `REPOACH_CODER_LLM_PROXY_BASE_URL` is S3 (D12),
and it lands in the same S3 PR as `require_coder_llm_proxy_base_url`:
the Coder job runs the base ref's scripts, so a PR that switched the
Coder to the new setting without the export would be refused by its own
CI. Until then `job_proxy.sh` exports only
`REPOACH_LLM_PROXY_BASE_URL`, and S2 changes neither.

## Behavior

### Nominal

The review job starts its proxy with `REPOACH_CHAINS_FILE` set to the
workspace copy of `.github/review-chains.env`. The Coder job writes the
base ref's `.github/coder-chains.env` to `$RUNNER_TEMP` and starts its
proxy with the `coder` role on it.

### Edge cases

- A PR that edits `.github/coder-chains.env` does not change the chain
  that fixes it: the job reads the base ref.

### Failure scenarios

- `.github/coder-chains.env` absent from the base ref → `git show` fails,
  the step fails, the job stops red; the review chain is not used.

## Architecture Impact

- Adds dependency: SP-CI-JOBS-READ-CI-CHAINS -> SP-CI-USER-CHAINS-FILES.
- New / changed coupling, cycles, or shared state: none.

## Diagram

N/A: workflow steps.

## Acceptance Criteria

- [ ] AC7b: repository facts, the CI jobs. No `source` of the root
  `chains.env` remains under `.github/workflows/`; a `source` of the job's
  own `.github/` chain file is expected in S2 and removed by S3 (AC13 of
  SP-USER-CHAINS-FILE-RESOLVER). The review job's proxy-start step sets
  `REPOACH_CHAINS_FILE` to `.github/review-chains.env`; the Coder job's
  sets `REPOACH_PROXY_CHAIN_ROLE` to `coder` and
  `REPOACH_CODER_CHAINS_FILE` to a `runner.temp` file produced by
  `git show` of `.github/coder-chains.env` from the base ref, and its
  chain-file references never name `.github/review-chains.env` nor the root
  `chains.env`. The ban is on those two exact paths (the root path or the
  exact basename as a whole path component), not on a substring:
  `coder-chains.env` contains `chains.env` and is the file the Coder job
  uses. `.github/affected-jobs.toml` lists both CI chain files and not
  the root `chains.env` entry.
  `tests/unit/test_chains_per_user_workflow.py`

## Open Questions

None. The owner answered every question on 2026-11-30 (Approval in
SP-CHAINS-PER-USER).
