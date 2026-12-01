---
id: SP-CI-USER-CHAINS-FILES
title: The CI user's review chain and Coder chain are tracked under .github, beside the root chains.env
version: "0.8"
status: proposed
author: jfaye
created: 2026-11-30
updated: 2026-12-01

owns:
  code:
    - .github/review-chains.env
    - .github/coder-chains.env
  resources: []

depends_on:
  - SP-CHAINS-SINGLE-SOURCE
provides_to: []

constraints: {}
---

# The CI user's two chains exist at base before anything reads them

## Intent

Amended (0.8, 2026-12-01, review findings): check C1 is cited by name.

Amended (0.7, 2026-12-01, review findings): every cited name is declared.

Amended (0.6, 2026-12-01, review findings): the Interface names the
module and owning spec of every signature.

Amended (0.5, 2026-11-30, review findings): Goals, Non-Goals and
Assumptions are this slice's own.

Amended (0.4, 2026-11-30, review findings): S3 is split into S3a and S3b.

Amended (0.3, 2026-11-30, review findings): the agreement of the three
files is the one-time check C1 of the umbrella's table "One-time checks by
slice", reported in this PR.

Amended (0.2, 2026-11-30, review findings): the decisions below are a
digest of D5, not a verbatim copy; the facts now run to F18.

Slice S1 of SP-CHAINS-PER-USER (the umbrella holds the facts F1–F18, the
decisions D1–D12 and the rationale; this spec restates only what S1
implements). repoach's own CI is one more user, with two chains of its
own: a review chain and a Coder chain, tracked under `.github/`. Both
CI jobs will read them from the **base** ref (S2), so base must hold the
files first. S1 adds them and changes nothing else: no workflow, no code.

## Context

- F1: `chains.env` is tracked at the root, three keys, `MODEL_OPUS`,
  `MODEL_SONNET`, `MODEL_HAIKU`.
- F11: the review job's workspace is the base ref; the Coder job's
  workspace is the PR branch, where the base file is reached through
  `git show`. A PR therefore cannot change the chains that review or fix
  it, provided the files are already at base.
- F13: the Coder jail already refuses the `.github/` prefix, so both
  files are out of the bots' reach.

## Decisions

Digest of D5 of SP-CHAINS-PER-USER (the umbrella's wording is normative):

- *CI review chain.* `.github/review-chains.env` is the chain the CI user
  reviews with. Its initial content is today's `chains.env`, with a
  header saying it is the CI user's review chain and that
  SP-REVIEW-CHAINS-ANTHROPIC-FIRST D1 now applies to it.
- *CI Coder chain.* `.github/coder-chains.env` is the chain the CI user's
  Coder fixes PRs with, the CI counterpart of a user's
  `coder-chains.env`. It is separate from the CI review chain and edited
  on its own. Its initial content is today's `chains.env`, with a header
  saying it is the CI user's Coder chain only.
- From the slice list: from S1 until S4 merges, `chains.env` and
  `.github/review-chains.env` carry the same `MODEL_*` values: a review
  chain change in that window edits both files in the same PR. The Coder
  file is not read until S2; from S2 on it is edited independently and is
  not synced with either.

## Goals

- Both CI chain files are tracked, parse with `Chain.parse` and carry
  exactly the three `MODEL_*` keys, each with its own header.
- At S1's base, `chains.env` and the two new files agree on the `MODEL_*`
  values. This is a one-time check (C1), reported in the S1 PR's
  `## Measured`, not a test: AC7a asserts only tracked, parse and keys,
  because a lasting equality would couple files that diverge from S2.

## Non-Goals

- No workflow, `affected-jobs.toml` or code change (S2 onwards).
- No change to `chains.env` itself (S4 removes it).

## Assumptions

- The three `MODEL_*` keys are the whole chain contract.
- Both CI jobs will read these files from the base ref, so they must merge
  before any job reads them.

## Interface

Two tracked files, `.github/review-chains.env` and
`.github/coder-chains.env`, in the `MODEL_*` format of
SP-CHAINS-SINGLE-SOURCE (`format:capability-chains`). No code change.

Other names this slice cites (signatures as they stand after it):

```python
class Chain(BaseModel):
    @classmethod
    def parse(cls, spec: str) -> Chain: ...
```

Modules and owners:

| Names | Module | Owning spec |
|---|---|---|
| the review chain file | `.github/review-chains.env` | this spec |
| the Coder chain file | `.github/coder-chains.env` | this spec |
| `Chain.parse` | `src/repoach/llm_proxy/routing/chain.py` | unowned |

## Behavior

### Nominal

The two files are added in one PR next to the unchanged `chains.env`.
Nothing reads them yet. The PR compares the `MODEL_*` values of the three
files and reports it (C1).

### Edge cases

- A PR in the S1–S4 window that edits a review chain edits `chains.env`
  and `.github/review-chains.env` together.

### Failure scenarios

- A header or key is malformed → `Chain.parse` fails, the AC is red.
- The `MODEL_*` values of the three files differ at S1's base (C1) → the
  new files are fixed within S1 before it merges.

## Architecture Impact

- Adds dependency: SP-CI-USER-CHAINS-FILES -> SP-CHAINS-SINGLE-SOURCE
  (it reuses `format:capability-chains`).
- New / changed coupling, cycles, or shared state: none.

## Diagram

N/A: two data files.

## Acceptance Criteria

- [ ] AC7a: repository facts, the CI chain files. `.github/review-chains.env`
  and `.github/coder-chains.env` are tracked, parse with `Chain.parse`,
  and carry exactly the three `MODEL_*` keys.
  `tests/unit/test_chains_per_user_ci_files.py`

## Open Questions

None. The owner answered every question on 2026-11-30 (Approval in
SP-CHAINS-PER-USER).
