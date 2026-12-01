---
id: SP-CI-JOBS-READ-CI-CHAINS
title: The review and Coder jobs read the CI user's chains from .github through the role variables
version: "0.10"
status: proposed
author: jfaye
created: 2026-11-30
updated: 2026-12-01

owns:
  code: []
  resources: []

depends_on:
  - SP-CI-USER-CHAINS-FILES
  - SP-JOB-PROXY-IS-PRIVATE-TO-ITS-JOB
  - SP-AFFECTED-JOBS-TABLE
provides_to: []

constraints: {}
---

# The CI jobs take their chains from the base ref's CI chain files

## Intent

Amended (0.10, 2026-12-01, owner mandate): AC7b reads the Coder job's
`coder` proxy step, since S3b adds a second proxy step.

Amended (0.9, 2026-12-01, review findings): the Interface names the
module and owning spec of every signature.

Amended (0.8, 2026-11-30, review findings): Goals, Non-Goals and
Assumptions are this slice's own.

Amended (0.7, 2026-11-30, review findings): AC7b names what its test asserts
and which later slice re-targets it.

Amended (0.6, 2026-11-30, review findings): S3 is split into S3a (resolver,
`source` removal) and S3b (Coder proxy); references follow.

Amended (0.5, 2026-11-30, review findings): `depends_on` adds the owner of
`.github/affected-jobs.toml`.

Amended (0.4, 2026-11-30, review findings): what the proxy reads before and
after S2 is the S1 and S2 rows of the umbrella's table "State after each
slice".

Amended (0.3, 2026-11-30, review findings): the Coder URL export of
`job_proxy.sh` is split between S2 and S3b (transition below), and the root
`chains.env` entry of `affected-jobs.toml` stays until S4.

Slice S2 of SP-CHAINS-PER-USER (the umbrella holds the facts, the full
decisions and the rationale). `auto-review.yml` switches the review job
to `.github/review-chains.env` and the Coder job to the base ref's
`.github/coder-chains.env`, each through its role variable,
`.github/affected-jobs.toml` lists both files, and `scripts/job_proxy.sh`
gains one transitional export. A PR cannot change the chain that reviews
or fixes it. This slice edits `.github/workflows/`: it needs the owner's
approval.

## Context

- F11: `auto-review.yml` runs `set -a; source chains.env; set +a` before
  starting the job proxy, in the review job and the Coder job. The review
  job's workspace is the base ref; the Coder job's is the PR branch,
  checked out with `fetch-depth: 0`, so the base is reachable by
  `git show`.
- F12: `.github/affected-jobs.toml` lists `chains.env` among the suite's
  trigger prefixes.
- F18: both jobs run `job_proxy.sh` from a copy embedded in
  `auto-review.yml`, byte-identical to `scripts/job_proxy.sh`; a run uses
  the workflow file of its event (the merged PR's for `pull_request`, the
  default branch's for comment and review events).
- The role variables are inert until S3a (nothing reads them; table "State
  after each slice"), so S2
  keeps the `source` of the job's own chain file; S3a removes it.

## Decisions

Digest of D5 and D12 of SP-CHAINS-PER-USER (the umbrella's wording is
normative):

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
- Until S3a lands, both steps also run
  `set -a; source "<the job's chain file>"; set +a` before
  `job_proxy.sh start`, so the proxy gets the same chain through the
  environment; the role variables are inert until then. S3a removes both
  `source` steps (owner decision, 2026-11-30).
- From the slice list: `.github/affected-jobs.toml` lists both CI chain
  files and keeps its root `chains.env` entry. The suite's root-file tests
  are re-targeted only in S4 (AC8b), which drops the entry (AC7d), so a
  PR that edits only `chains.env` still runs the suite until then.
- Transition of the Coder URL (D12). `scripts/job_proxy.sh start` and its
  two embedded copies (F18) export `REPOACH_CODER_LLM_PROXY_BASE_URL`
  beside `REPOACH_LLM_PROXY_BASE_URL`, with the same URL, when
  `REPOACH_PROXY_CHAIN_ROLE=coder`; the review role is unchanged. Nothing
  reads the new variable until S3b, so S2 is inert, and base already exports
  it when S3b's own CI runs, whichever workflow file that run uses. S3b
  consumes it and drops the old export for the `coder` role. A branch cut
  before S3b fails its Coder job loudly until it merges `develop`; the S3b PR
  body says so. Nothing falls back.

## Goals

- In CI, the review chain is `.github/review-chains.env` and the Coder
  chain is the base ref's `.github/coder-chains.env`, with no fallback.
- No `source` of the root `chains.env` remains in `.github/workflows/`. A
  `source` of the job's own `.github/` chain file is expected in S2 and is
  removed in S3a (AC13 of SP-USER-CHAINS-FILE-RESOLVER).
- Base exports the Coder URL variable before S3b consumes it.

## Non-Goals

- No change to which ref each job checks out.
- No Python change; the resolver is S3a and the `coder` proxy S3b.
  `job_proxy.sh` changes only by the transitional export.

## Assumptions

- S1 has merged, so base holds both CI chain files.
- The owner approves the workflow edit.

## Interface

Workflow steps, the `affected-jobs.toml` prefixes, and `job_proxy.sh`
with its two embedded copies: for the `coder` role it exports
`REPOACH_CODER_LLM_PROXY_BASE_URL` and `REPOACH_LLM_PROXY_BASE_URL`. The
Coder client setting that reads the new variable is S3b's (D12).

Modules and owners:

| Names | Module | Owning spec |
|---|---|---|
| `job_proxy.sh start` | `scripts/job_proxy.sh` | SP-JOB-PROXY-IS-PRIVATE-TO-ITS-JOB |
| workflow steps and embedded copies | `.github/workflows/auto-review.yml` | unowned |
| suite trigger prefixes | `.github/affected-jobs.toml` | SP-AFFECTED-JOBS-TABLE |

## Behavior

### Nominal

The review job starts its proxy with `REPOACH_CHAINS_FILE` set to the
workspace copy of `.github/review-chains.env`. The Coder job writes the
base ref's `.github/coder-chains.env` to `$RUNNER_TEMP` and starts its
proxy with the `coder` role on it.

### Edge cases

- A PR that edits `.github/coder-chains.env` does not change the chain
  that fixes it: the job reads the base ref.
- A PR that edits only the root `chains.env` still triggers the suite.

### Failure scenarios

- `.github/coder-chains.env` absent from the base ref → `git show` fails,
  the step fails, the job stops red; the review chain is not used.

## Architecture Impact

- Adds dependency: SP-CI-JOBS-READ-CI-CHAINS -> SP-CI-USER-CHAINS-FILES
  (ordering), SP-JOB-PROXY-IS-PRIVATE-TO-ITS-JOB (it owns
  `scripts/job_proxy.sh`) and SP-AFFECTED-JOBS-TABLE (it owns
  `.github/affected-jobs.toml`).
- New / changed coupling, cycles, or shared state: none.

## Diagram

N/A: workflow steps.

## Acceptance Criteria

- [ ] AC7b: repository facts, the CI jobs. No `source` of the root
  `chains.env` remains under `.github/workflows/`. The test asserts only
  that ban and nothing about a `source` of the job's own `.github/` chain
  file, so S3a leaves it untouched (AC13 of SP-USER-CHAINS-FILE-RESOLVER
  has its own test). The review job's proxy-start step sets
  `REPOACH_CHAINS_FILE` to `.github/review-chains.env`; the Coder job's
  step "Start LLM proxy sidecar", the only one of that job the test
  reads (S3b adds a review proxy step naming the review chain, AC12b of
  SP-CODER-PROXY-OWN-CHAIN), sets `REPOACH_PROXY_CHAIN_ROLE` to `coder` and
  `REPOACH_CODER_CHAINS_FILE` to a `runner.temp` file produced by
  `git show` of `.github/coder-chains.env` from the base ref, and its
  chain-file references never name `.github/review-chains.env` nor the root
  `chains.env`. The ban is on those two exact paths (the root path or the
  exact basename as a whole path component), not on a substring:
  `coder-chains.env` contains `chains.env` and is the file the Coder job
  uses. `.github/affected-jobs.toml` lists both CI chain files and the
  root `chains.env` entry; S4 re-targets the root-entry assertion to its
  absence (AC7d of SP-CHAINS-ENV-LEAVES-THE-REPO).
  `tests/unit/test_chains_per_user_workflow.py`
- [ ] AC7f: the transitional export (D12). `job_proxy.sh start` with
  `REPOACH_PROXY_CHAIN_ROLE=coder` exports `REPOACH_CODER_LLM_PROXY_BASE_URL`
  and `REPOACH_LLM_PROXY_BASE_URL`, one URL; with the role unset or
  `review` only the second. The two embedded copies stay byte-identical
  to the script (`tests/unit/test_job_proxy_workflow_wiring.py` green).
  S3b re-targets the coder-role assertion to the absence of the second
  (AC12 of SP-CODER-PROXY-OWN-CHAIN).
  `tests/unit/test_job_proxy_coder_url_export.py`

## Open Questions

None. The owner answered every question on 2026-11-30 (Approval in
SP-CHAINS-PER-USER).
