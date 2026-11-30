---
id: SP-CHAINS-ENV-LEAVES-THE-REPO
title: chains.env leaves the repository and becomes the template that is never read, and the Coder jail refuses it
version: 0.1
status: proposed
author: jfaye
created: 2026-11-30
updated: 2026-11-30

owns:
  code:
    - src/repoach/llm_proxy/config/chains.example.env
  resources: []

depends_on:
  - SP-USER-CHAINS-FILE-RESOLVER
  - SP-CHAINS-SINGLE-SOURCE
  - SP-CODER-CHAINS-GUARD
provides_to: []

constraints: {}
---

# chains.env leaves the repository

## Intent

Slice S4 of SP-CHAINS-PER-USER, the last one (the umbrella holds the
facts F1–F17, the full decisions and the rationale; this spec restates
only what S4 implements). `git mv chains.env
src/repoach/llm_proxy/config/chains.example.env` turns the tracked root
file into the template that shows a user how to compose a chain and is
never read as one. The checkout stops carrying a chain, `/chains.env` is
ignored, the Coder jail refuses the new names, and the docs and
docstrings name the user chains file. After S4, two users with different
chains pull `develop` and see no diff.

## Context

- F10: `.gitignore` ignores `chains.env.bak` and not `chains.env`.
- F13: the Coder jail refuses the exact basename `chains.env` at any
  depth, plus the `.github/` prefix.
- S3 has merged: nothing reads a root `chains.env` any more.

## Decisions

Verbatim from the umbrella:

- D3: the tracked template is `src/repoach/llm_proxy/config/chains.example.env`,
  in the package config directory, next to the proxy's `env.example`. It
  starts as today's `chains.env` values with a header saying it is a
  template, never read at runtime. It is never resolved, read or loaded as
  a chain, and is never a fallback. Its only reader is
  `repoach chains-init`, which may copy it.
- D7 (last two bullets): `/chains.env` is added to `.gitignore`. The
  tracked file leaves the index by `git mv` (history kept). Order
  matters: once a checkout pulls the rename, git deletes an unmodified
  local `chains.env` and a modified one blocks the pull; users must run
  `migrate-config` before pulling S4, which the S3 PR body states.
- D10: `is_path_allowed` also refuses the basenames
  `chains.example.env` and `coder-chains.env`. `chains.env` stays refused.
- From the slice list: the header is rewritten; the PR checks that the
  template and `.github/review-chains.env` carry identical `MODEL_*`
  values at S4's base, and fixes any drift in the CI file within S4; docs
  and docstrings name the user chains file (G7); in the same PR
  SP-CHAINS-SINGLE-SOURCE `owns.code` drops `chains.env`.

## Goals

- G5, G6, G7 of the umbrella; G8 for the pins of AC8b.

## Non-Goals

- NG1: no behavior change of the resolver or the CLI (S3).
- NG2: NG5 of the umbrella: historical specs and plans are not rewritten.

## Assumptions

- A1: S3 has merged, so no code reads the root `chains.env`.

## Interface

`src/repoach/llm_proxy/config/chains.example.env` (tracked, never read as a
chain), `.gitignore` (`/chains.env`), and `is_path_allowed` in
`src/repoach/review/coder_loop.py`.

## Behavior

### Nominal

`chains.env` is no longer tracked; `git check-ignore -q chains.env`
succeeds; the template is in the wheel and the editable install with no
`force-include`; `repoach chains-init` copies it.

### Edge cases

- A checkout with a local, modified `chains.env` blocks the pull until
  the user runs `repoach migrate-config` (S3).

### Failure scenarios

- The template and `.github/review-chains.env` differ at S4's base → the
  CI file is fixed within S4.

## Architecture Impact

- Adds dependency: SP-CHAINS-ENV-LEAVES-THE-REPO ->
  SP-USER-CHAINS-FILE-RESOLVER (ordering), SP-CHAINS-SINGLE-SOURCE
  (drops `chains.env` from its `owns.code`) and SP-CODER-CHAINS-GUARD
  (extends the jail).
- New / changed coupling, cycles, or shared state: none.

## Diagram

N/A: a file move and a jail rule.

## Acceptance Criteria

- [ ] AC7d: repository facts, the checkout. `git ls-files chains.env` is
  empty and `git check-ignore -q chains.env` succeeds. The template is
  tracked, parses with `Chain.parse`, and carries exactly the three
  `MODEL_*` keys, with the same `MODEL_*` values as
  `.github/review-chains.env`.
  `tests/unit/test_chains_per_user_tracking.py`
- [ ] AC8b: re-targeted pins (D9) are green with the stated assertions:
  `tests/unit/test_routing_chain.py`,
  `tests/unit/test_routing_refs.py`,
  `tests/unit/test_review_coder_loop.py`.

## Open Questions

None. The owner answered every question on 2026-11-30 (Approval in
SP-CHAINS-PER-USER).
