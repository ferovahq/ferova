---
id: SP-PROXY-REPORTS-CHAIN-ROLE
title: The proxy reports its chain role on /health, and a coder proxy unit ships
version: "0.1"
status: proposed
author: jfaye
created: 2026-12-01
updated: 2026-12-01

owns:
  code:
    - deploy/systemd/repoach-llm-proxy-coder.service
  resources: []

depends_on:
  - SP-USER-CHAINS-FILE-RESOLVER
  - SP-CHAINS-INIT-AND-WRITERS
  - SP-PROXY-FIRST-BYTE-DEADLINE
provides_to: []

constraints: {}
---

# The proxy says which chain it serves

## Intent

Slice S3e of SP-CHAINS-PER-USER: the proxy side of D12, split from slice
S3b on 2026-12-01 to keep both under the budget. It lands before S3b and
is inert: no client reads the new field yet. The umbrella holds the full
decisions and the rationale, and is normative.

## Context

- S3a (SP-USER-CHAINS-FILE-RESOLVER) has merged: a proxy reads the chains
  file of `$REPOACH_PROXY_CHAIN_ROLE`, `coder` included.

## Decisions

Digest of the proxy part of D2 and D12; reasons are in the umbrella.

- The authenticated `/health` answer carries `chain_role`, the role the
  proxy started with.
- `/health` reads it from `app.state.chain_role`, which
  `AppRuntime.startup` sets once from `proxy_chain_role()`. This is how
  the runtime already hands `/health`'s process state to routes
  (`app.state.provider_registry`, `runtime.py:94`): no request reads the
  environment, so the answer cannot drift from the proxy's start.
- `repoach-llm-proxy-coder.service` is the proxy unit with
  `REPOACH_PROXY_CHAIN_ROLE=coder`, its own port and
  `RestartPreventExitStatus=2`, so a missing chains file (D2) does not
  loop.

## Goals

- A client can tell which role's chain a proxy serves.
- A user can run a `coder` proxy beside the `review` one.

## Non-Goals

- No client check, no `core.config` setting and no Coder change (S3b).
- No workflow or `job_proxy.sh` change (S3b).
- No role other than `review` and `coder`.

## Assumptions

- One proxy process serves one role of one user.
- The existing proxy unit is the template of the `coder` unit.

## Interface

`src/repoach/llm_proxy/api/runtime.py`: `AppRuntime.startup` sets
`self.app.state.chain_role = proxy_chain_role()`.

`src/repoach/llm_proxy/api/routes.py`: the authenticated `/health` adds
`chain_role` from `request.app.state.chain_role`.

```python
ChainRole = Literal["review", "coder"]

def proxy_chain_role() -> ChainRole: ...
class AppRuntime:
    async def startup(self) -> None: ...
```

Modules and owners:

| Names | Module | Owning spec |
|---|---|---|
| `ChainRole`, `proxy_chain_role` | `src/repoach/llm_proxy/config/settings.py` | SP-PROXY-FIRST-BYTE-DEADLINE |
| `AppRuntime.startup` | `src/repoach/llm_proxy/api/runtime.py` | unowned |
| `/health` (`health`) | `src/repoach/llm_proxy/api/routes.py` | unowned |
| the `coder` unit | `deploy/systemd/repoach-llm-proxy-coder.service` | this spec |

## Behavior

### Nominal

A proxy started with the `coder` role answers `chain_role: coder`; one
started with the role unset or `review` answers `chain_role: review`. The
state after the slice is the S3e row of the umbrella's table "State after
each slice".

### Edge cases

- The environment changes after start → the answer does not change.

### Failure scenarios

- An invalid role stops the proxy at start (S3a), so `/health` never
  reports one.

## Architecture Impact

- Adds dependency: SP-PROXY-REPORTS-CHAIN-ROLE ->
  SP-PROXY-FIRST-BYTE-DEADLINE (`settings.py`, called),
  SP-USER-CHAINS-FILE-RESOLVER (the role the proxy starts with) and
  SP-CHAINS-INIT-AND-WRITERS (ordering).
- New / changed coupling, cycles, or shared state: none.

## Diagram

See the umbrella.

## Acceptance Criteria

- [ ] AC12c: the proxy side (D12). The authenticated `/health` of a
  started app reports `chain_role` equal to the role it started with, for
  `coder` and for the unset role (`review`), and keeps it after the
  variable changes. The `coder` unit sets
  `REPOACH_PROXY_CHAIN_ROLE=coder`, a port different from the `review`
  unit's and `RestartPreventExitStatus=2`.
  `tests/unit/test_proxy_health_chain_role.py`

## Open Questions

None. The owner answered every question on 2026-11-30 (Approval in
SP-CHAINS-PER-USER).
