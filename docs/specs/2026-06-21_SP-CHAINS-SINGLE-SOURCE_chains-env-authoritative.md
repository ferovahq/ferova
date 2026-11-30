---
id: SP-CHAINS-SINGLE-SOURCE
title: Make chains.env the authoritative single source for capability chains
version: "0.8"
status: approved
author: agent
created: 2026-06-21
updated: 2026-12-01

owns:
  code: [chains.env]                       # the canonical capability-chain file (non-importable; import tier never fires)
  resources: [format:capability-chains]    # the MODEL_* chain contract both the proxy and the CI shell consume

depends_on: []                             # the contract depends on no governed component
provides_to: []                            # AUTO-maintained

constraints: {}
---

# SP-CHAINS-SINGLE-SOURCE — make chains.env the authoritative single source for capability chains

## Amended (0.8, 2026-12-01) by SP-CHAINS-PER-USER

Versions 0.2 (2026-11-29) to 0.7 were earlier wordings of this note,
replaced by this one before any merge; 0.8 is the first amended version
on `develop`.

Pending: the design of SP-CHAINS-PER-USER is approved (owner decisions,
2026-11-30); the umbrella and its seven slice specs are `proposed` until
each slice is implemented, and no code has changed yet. NG3 will be
superseded in behaviour when S3a lands (SP-USER-CHAINS-FILE-RESOLVER) and
in the repository when S4 lands (SP-CHAINS-ENV-LEAVES-THE-REPO). Slice by
slice:

- S1 adds the chains of the CI user, which is one more user, to the
  repository: its review chain `.github/review-chains.env` and its Coder
  chain `.github/coder-chains.env`.
- From S3a the chains are per user: each user owns a review chain and a
  separate Coder chain, each in a user chains file outside any checkout
  (`$REPOACH_CHAINS_FILE`, else `$XDG_CONFIG_HOME/repoach/chains.env`;
  `$REPOACH_CODER_CHAINS_FILE`, else
  `$XDG_CONFIG_HOME/repoach/coder-chains.env`), written by hand. A missing
  chains file is refused, with no fallback of any kind.
- S3d adds `repoach chains-init`, which composes those files, and the
  tracked template it copies, never read as a chain
  (`src/repoach/llm_proxy/config/chains.example.env`).
- The root `chains.env` stays tracked until S4. From then the repository
  tracks no chain of its own beyond the template and the CI user's two
  files.

What applies between the slices is the umbrella's table "State after each
slice", which this note does not restate. In short:

- Until S3a merges, the body below applies as written to the root
  `chains.env`, except that from S2 the CI jobs `source` their own
  `.github/` chain file instead of it, and that value wins as an
  `os.environ` value (A2).
- At S3a, G1 and G3 (the chains file is read last and beats `.env`) move
  to the resolved user chains file of the proxy's role: the resolver
  stops reading the root `chains.env` then, while the file is still
  tracked.
- At S4, only `owns.code` changes: it drops `chains.env`.
- G2 (bare `MODEL_*` keys only) is unchanged at every slice, for both
  chains, and `format:capability-chains` stays owned here.

Two of the seven slices of SP-CHAINS-PER-USER touch this spec. Slice S3a
(SP-USER-CHAINS-FILE-RESOLVER, AC8a) moves G1 and G3 as above and
re-targets `tests/unit/test_chains_single_source.py` as its D9 states.
Slice S4 (SP-CHAINS-ENV-LEAVES-THE-REPO) untracks
`chains.env` and, in the same PR, drops it from `owns.code`; its other
changes (the Coder jail, the `test_routing_*` pins, the docs) do not touch
this spec.

## Intent
End the `chains.env` ↔ `.env` drift on the four capability chains
(`MODEL_OPUS` / `MODEL_SONNET` / `MODEL_HAIKU` / `MODEL_CODER`) by making
`chains.env` authoritative: a per-machine `.env` can no longer silently
shadow the canonical tracked file. Editing `chains.env` always takes
effect; drift becomes mechanically impossible.

## Context
The chains are defined under two key names: `chains.env` (tracked,
canonical, also `source`-d by the CI workflow) uses bare `MODEL_*`, while a
local `.env` historically duplicated them as `FEROVA_MODEL_*`. The proxy's
`Settings` (`llm_proxy/config/settings.py`) read both via a dual alias
`AliasChoices(FEROVA_MODEL_*, MODEL_*)` AND with `.env` ordered after
`chains.env` in `env_file`. On both axes the `.env` `FEROVA_MODEL_*` value
WON — so editing the canonical `chains.env` had no live effect while a
stale `.env` carried the slot. The proxy is the only consumer; the main app
(`core/config.py`) has no `MODEL_*` fields. `.env` is gitignored, so a CI
gate cannot see it — the drift is purely local; the only enforcement points
are the proxy's own config resolution.

## Goals
- G1: `chains.env` is read LAST in the proxy `env_file` order, so its
  `MODEL_*` win over any value a `.env` defines for the same key.
- G2: The four chain fields read ONLY the bare `MODEL_*` key; the
  `FEROVA_MODEL_*` alias is dropped (a stale `.env` `FEROVA_MODEL_*` is dead).
- G3: With both files present, the resolved chain equals `chains.env`'s
  value regardless of `.env`.
- G4: `env.example` and the `chains.env` header reflect the new authority
  (no `FEROVA_MODEL_*` chain keys; chains live in `chains.env` only).

## Non-Goals
- NG1: Does NOT add a CI gate (impossible — `.env` is gitignored / unseen
  by CI).
- NG2: Does NOT change any other `FEROVA_*` alias — only the four chains.
- NG3: Does NOT preserve a per-machine `.env` override of the chains
  (operator's call): a machine-specific chain is made by editing
  `chains.env`, the canonical file. *To be superseded by SP-CHAINS-PER-USER
  (approved, 2026-11-30) from its S3a on: the chains will then be per
  user, in the user chains files.*
- NG4: Does NOT touch `core/config.py` (no `MODEL_*` fields there).

## Assumptions
- A1: `chains.env` defines ONLY the four `MODEL_*` keys, so ordering it
  last changes precedence for nothing else.
- A2: An explicit process env var (`os.environ`, e.g. CI's `source
  chains.env`) still wins over every `env_file` — standard
  pydantic-settings precedence; CI sources `chains.env` so the value
  matches.

## Interface
`llm_proxy/config/settings.py`:
- `_env_files()` — returns the dotenv paths with `Path("chains.env")` LAST.
- `Settings.model_opus / model_sonnet / model_haiku / model_coder` —
  `validation_alias=AliasChoices("MODEL_OPUS")` (bare key only), each.
- `_LEGACY_TO_FEROVA_ALIAS` — no longer maps the four `MODEL_*` keys.

`chains.env` (owned): the four `MODEL_*` lines; header documents that it is
authoritative and `.env` cannot shadow it.

## Behavior

### Nominal
The proxy resolves each chain from `chains.env`. A `.env` carrying
`FEROVA_MODEL_*` (now an unread key) or bare `MODEL_*` (overridden by the
last-read `chains.env`) does not change the resolved chain.

### Edge cases
- `chains.env` absent (a deployment without it) → the field falls back to a
  bare `MODEL_*` process env var, else its default `None`.
- `MODEL_*` set in `os.environ` (CI `source chains.env`, or a deliberate
  deployment override) → wins, standard precedence; in CI the value is
  `chains.env`'s own.

### Failure scenarios
- A malformed chain value (no `provider/` prefix) → the existing
  `validate_model_format` validator raises `ValueError` at construction
  (unchanged).

## Architecture Impact
- Promotes `chains.env` into the governed graph as the owner of the
  `format:capability-chains` contract.
- `depends_on: []` — the contract needs no governed component.
- New / changed coupling, cycles, or shared state: none. `settings.py` and
  `.github/workflows/auto-review.yml` remain frontier consumers of the
  contract.

## Diagram
```mermaid
flowchart TD
    A[chains.env MODEL_*] -->|read last, wins| C[proxy Settings]
    B[.env FEROVA_MODEL_*] -->|alias dropped: dead| C
    A -->|source chains.env| D[CI workflow]
```

## Acceptance Criteria
- [ ] AC1: `_env_files()` returns `Path("chains.env")` as the last element.
- [ ] AC2: setting `FEROVA_MODEL_OPUS` no longer populates `model_opus`;
  setting `MODEL_OPUS` does; `_LEGACY_TO_FEROVA_ALIAS` has no `MODEL_*` key.
- [ ] AC3: a test with a temp `chains.env` and a temp `.env` defining a
  different chain resolves the field to `chains.env`'s value.
- [ ] AC4: `env.example` lists no `FEROVA_MODEL_*` chain key and the
  `chains.env` header states it is authoritative.
- [ ] AC5: the chain-resolution suites (routing table parity, health
  breaker, probe seed, chain health) pass with their fixtures using the
  bare `MODEL_*` key.

## Open Questions
- None.
</content>
