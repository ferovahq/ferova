---
id: SP-CHAINS-ENV-LEAVES-THE-REPO
title: chains.env leaves the repository, the Coder jail refuses the new chain file names, and the docs name the user chains file
version: "0.19"
status: proposed
author: jfaye
created: 2026-11-30
updated: 2026-12-01

owns:
  code: []
  resources: []

depends_on:
  - SP-USER-CHAINS-FILE-RESOLVER
  - SP-PROXY-REPORTS-CHAIN-ROLE
  - SP-CODER-PROXY-OWN-CHAIN
  - SP-LEGACY-CHAINS-MIGRATION
  - SP-CHAINS-INIT-AND-WRITERS
  - SP-CHAINS-SINGLE-SOURCE
  - SP-CI-USER-CHAINS-FILES
  - SP-CODER-CHAINS-GUARD
  - SP-UNIVERSAL-GATES
  - SP-CI-STATUS-CLIENT-CLASSIFY
  - SP-AFFECTED-JOBS-TABLE
  - SP-PROXY-FIRST-BYTE-DEADLINE
  - SP-UNIVERSAL-PROVIDERS
  - SP-DB-PATH-XDG
  - SP-MFC-GENERATE
  - SP-MFC-REGEN
  - SP-BUDGET-RETRY-FIXES
  - SP-SCRUB-PERSONAL-DATA-AT-HEAD
  - SP-OPEN-THREADS-BLOCK-THE-MERGE
  - SP-CHAINPILOT-APPLY-WRITE
  - SP-CHAINPILOT-AUDIT-LOG
  - SP-CHAINPILOT-LOOP
  - SP-CHAINPILOT-PLAN
  - SP-CHAINPILOT-CHAIN-REWRITE
provides_to: []

constraints: {}
---

# chains.env leaves the repository

## Intent

Amended (0.19, 2026-12-01, review findings): `depends_on` names the owner
of the CI chain files, and S3e.

Amended (0.18, 2026-12-01, owner mandate): S3e is among the slices S4
follows.

Amended (0.17, 2026-12-01, review findings): every cited name is declared.

Amended (0.16, 2026-12-01, review findings): the slices S4 follows are
listed one by one.

Amended (0.15, 2026-12-01, review findings): the Interface names the
module and owning spec of every signature.

Amended (0.14, 2026-11-30, review findings): scoping sections are this
slice's own, S4 follows S3d too, and the jail signature is stated.

Amended (0.13, 2026-11-30, review findings): S4 follows S3c, and AC7d names
the S2 assertion it re-targets.

Amended (0.12, 2026-11-30, review findings): the Decisions digest D9, which
AC8b cites.

Amended (0.11, 2026-11-30, review findings): S3 is split into S3a and S3b;
S4 follows S3b.

Amended (0.10, 2026-11-30, review findings): AC8b states its assertions.

Amended (0.9, 2026-11-30, review findings): adds the five SP-CHAINPILOT
owners that 0.8 missed.

Amended (0.8, 2026-11-30, review findings): `depends_on` names the owner of
every owned file S4 edits (Architecture Impact).

Amended (0.7, 2026-11-30, review findings): the state S4 starts from and
leaves is the S3b and S4 rows of the umbrella's table "State after each
slice".

Slice S4 of SP-CHAINS-PER-USER, the last one (the umbrella holds the
facts F1–F18, the full decisions and the rationale; this spec restates
only what S4 implements). `git rm chains.env` removes the tracked root
file: the template that shows a user how to compose a chain already
exists since S3d (`src/repoach/llm_proxy/config/chains.example.env`,
never read as a chain), and nothing reads `chains.env` any more. The
checkout stops carrying a chain, `/chains.env` is ignored, the Coder jail
refuses the new names, the root `chains.env` entry leaves
`.github/affected-jobs.toml`, and the docs and docstrings name the user
chains file. After S4, two users with different chains pull `develop` and see
no diff.

## Context

- F10: `.gitignore` ignores `chains.env.bak` and not `chains.env`.
- F12: `.github/affected-jobs.toml` lists `chains.env` among the suite's
  trigger prefixes; S2 kept the entry, since root-file tests were still
  pinned.
- F13: the Coder jail refuses the exact basename `chains.env` at any
  depth, plus the `.github/` prefix.
- S3a, S3d, S3e, S3b and S3c have merged (table "State after each slice"):
  nothing reads a root
  `chains.env` any more, the
  template `chains.example.env` is tracked and packaged, and the CI jobs
  no longer `source` any chain file.

## Decisions

Digest of the umbrella decisions this slice implements (the umbrella's
wording is normative):

- D3: the template, created by S3d, stays as it is. S4 does not touch it,
  apart from the one-time check below.
- D7 (last two bullets): `/chains.env` is added to `.gitignore`. The
  tracked file leaves the index by `git rm`. Order matters: once a
  checkout pulls the removal, git deletes an unmodified local
  `chains.env` and a modified one blocks the pull; users must run
  `migrate-config` before pulling S4, which the S3c PR body states. After
  `migrate-config` the pull succeeds (S3c, AC6b).
- D9 (the S4 rows): the `test_routing_*` and Coder-jail pins are
  re-targeted, none weakened (AC8b).
- D10: `is_path_allowed` also refuses the basenames
  `chains.example.env` and `coder-chains.env`. `chains.env` stays refused.
- From the slice list: `.github/affected-jobs.toml` drops the root
  `chains.env` entry (F12). A one-time verification step in the S4 PR, not a
  test (check C3 of the umbrella): at S4's base the PR compares the
  `MODEL_*` values of the template and of `.github/review-chains.env`,
  reports the comparison in its `## Measured`, and fixes any drift in the CI
  file within S4. No test
  asserts that equality afterwards, because it would force every later CI
  chain change into the shipped template and couple two independent
  files. Docs and docstrings name the user chains file (G7); in the same
  PR SP-CHAINS-SINGLE-SOURCE `owns.code` drops `chains.env`.

## Goals

- `chains.env` is untracked and ignored, so two users with different chains
  pull `develop` and see no diff.
- The docs and docstrings name the user chains file.
- The Coder jail refuses the new chain file names, and the pins of AC8b are
  re-targeted, none weakened.

## Non-Goals

- No behavior change of the resolver or the CLI (S3a, S3d, S3e, S3b, S3c).
- No move of a checkout copy (S3c).
- No rewrite of historical specs and plans.

## Assumptions

- S3a, S3d, S3e, S3b and S3c have merged, so no code reads the root
  `chains.env`.
- Users ran `repoach migrate-config` before pulling.

## Interface

`chains.env` (removed from the index), `.gitignore` (`/chains.env`),
`.github/affected-jobs.toml` (the root `chains.env` entry),
`is_path_allowed(path: str, config: GatesConfig | None = None) -> bool`
in `src/repoach/review/coder_loop.py`, the `test_routing_*`
pins of AC8b, the front matter of SP-CHAINS-SINGLE-SOURCE (`owns.code`
drops `chains.env`), and the docs and docstrings that name `chains.env`
(G7):

- under `src/repoach/`: `review/{chain_apply,chain_plan,chain_loop,chain_rewrite,audit_log,coder_loop}.py`,
  `llm_proxy/routing/{chain_regen,chain_generate,chain,refs}.py`,
  `llm_proxy/providers/thinking_audit.py`,
  `llm_proxy/api/{model_router,services,runtime}.py`,
  `llm_proxy/config/{settings.py,env.example}`,
  `agent_engine/{adapters,agent_loop}.py`, `core/config.py`, `cli/main.py`;
- `.env.example` and
  `deploy/systemd/{repoach-llm-proxy.service,repoach-chainpilot.service,README.md}`;
- `README.md`, `CLAUDE.md`, `docs/getting_started.md`,
  `docs/llm_proxy_functional_overview.md`, `docs/merge_gate.md`,
  `docs/{chain_autopilot,chain_resilience,model_first_chains}_architecture.md`
  and rows 7, 108 and 111 of `docs/tech_debt.md`.

The template `src/repoach/llm_proxy/config/chains.example.env` belongs to
S3d.

Other names this slice cites (signatures as they stand after it):

```python
class GatesConfig: ...
def is_path_allowed(path: str, config: GatesConfig | None = None) -> bool: ...
```

Modules and owners:

| Names | Module | Owning spec |
|---|---|---|
| `is_path_allowed` | `src/repoach/review/coder_loop.py` | SP-CI-STATUS-CLIENT-CLASSIFY |
| `GatesConfig` | `src/repoach/gates/config.py` | SP-UNIVERSAL-GATES |
| the root chain file | `chains.env` | SP-CHAINS-SINGLE-SOURCE |
| the CI review chain | `.github/review-chains.env` | SP-CI-USER-CHAINS-FILES |
| the CI Coder chain | `.github/coder-chains.env` | SP-CI-USER-CHAINS-FILES |
| the suite trigger entry | `.github/affected-jobs.toml` | SP-AFFECTED-JOBS-TABLE |
| the ignore rule | `.gitignore` | unowned |

## Behavior

### Nominal

`chains.env` is no longer tracked; `git check-ignore -q chains.env`
succeeds; the template (S3d) is still tracked and `repoach chains-init`
still copies it.

### Edge cases

- A checkout with a local, modified `chains.env` blocks the pull until
  the user runs `repoach migrate-config` (S3c).

### Failure scenarios

- The template and `.github/review-chains.env` differ at S4's base (the
  one-time verification) → the CI file is fixed within S4.

## Architecture Impact

- Adds dependency: SP-CHAINS-ENV-LEAVES-THE-REPO ->
  SP-USER-CHAINS-FILE-RESOLVER (ordering), SP-CHAINS-INIT-AND-WRITERS
  (the template it owns),
  SP-PROXY-REPORTS-CHAIN-ROLE (ordering),
  SP-CODER-PROXY-OWN-CHAIN (ordering), SP-LEGACY-CHAINS-MIGRATION
  (ordering, and the migration users run before pulling S4),
  SP-CHAINS-SINGLE-SOURCE (drops `chains.env` from its `owns.code`) and
  SP-CODER-CHAINS-GUARD (extends the jail).
- Adds dependency: SP-UNIVERSAL-GATES (`GatesConfig`, in the jail
  signature).
- Adds dependency: SP-CI-USER-CHAINS-FILES (the CI chain files: the C3
  fix edits the review one, AC8b reads both).
- Adds dependency, owners of the other owned files S4 edits:
  SP-CI-STATUS-CLIENT-CLASSIFY (`review/coder_loop.py`),
  SP-AFFECTED-JOBS-TABLE (`.github/affected-jobs.toml`), and for the G7
  docs and docstrings SP-PROXY-FIRST-BYTE-DEADLINE (`settings.py`),
  SP-UNIVERSAL-PROVIDERS (`adapters.py`, `agent_loop.py`),
  SP-DB-PATH-XDG (`core/config.py`), SP-MFC-GENERATE
  (`chain_generate.py`), SP-MFC-REGEN (`chain_regen.py`),
  SP-BUDGET-RETRY-FIXES (`api/services.py`),
  SP-SCRUB-PERSONAL-DATA-AT-HEAD (`deploy/systemd/`),
  SP-OPEN-THREADS-BLOCK-THE-MERGE (`docs/merge_gate.md`),
  SP-CHAINPILOT-APPLY-WRITE (`review/chain_apply.py`),
  SP-CHAINPILOT-AUDIT-LOG (`review/audit_log.py`), SP-CHAINPILOT-LOOP
  (`review/chain_loop.py`), SP-CHAINPILOT-PLAN (`review/chain_plan.py`)
  and SP-CHAINPILOT-CHAIN-REWRITE (`review/chain_rewrite.py`).
- New / changed coupling, cycles, or shared state: none.

## Diagram

N/A: a file move and a jail rule.

## Acceptance Criteria

- [ ] AC7d: repository facts, the checkout. `git ls-files chains.env` is
  empty, `git check-ignore -q chains.env` succeeds, the template is
  still tracked, and `.github/affected-jobs.toml` has no root `chains.env`
  entry. S4 re-targets the root-entry assertion of S2's
  `tests/unit/test_chains_per_user_workflow.py` (AC7b) to that absence.
  The test does not compare the template with any other
  chain file; that comparison is the one-time verification of the
  Decisions, reported in the PR.
  `tests/unit/test_chains_per_user_tracking.py`
- [ ] AC8b: the re-targeted pins are green, none weakened (D9).
  `tests/unit/test_routing_chain.py` and
  `tests/unit/test_routing_refs.py` are parametrised over the three
  tracked chain-format files (the template,
  `.github/review-chains.env`, `.github/coder-chains.env`), with the same
  round-trip assertions on each.
  `tests/unit/test_review_coder_loop.py` keeps its `chains.env` cases
  (`chains.env`, `a/b/chains.env` refused) and adds the refusal of
  `chains.example.env`, `coder-chains.env`, `a/b/coder-chains.env`,
  `.github/review-chains.env` and `.github/coder-chains.env` (D10).

## Open Questions

None. The owner answered every question on 2026-11-30 (Approval in
SP-CHAINS-PER-USER).
