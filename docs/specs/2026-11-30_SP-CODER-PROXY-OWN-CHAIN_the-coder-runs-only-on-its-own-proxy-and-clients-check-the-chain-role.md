---
id: SP-CODER-PROXY-OWN-CHAIN
title: The Coder runs only on its own coder proxy, and every gateway client checks the proxy's chain role
version: "0.5"
status: proposed
author: jfaye
created: 2026-11-30
updated: 2026-12-01

owns:
  code:
    - deploy/systemd/repoach-llm-proxy-coder.service
  resources: []

depends_on:
  - SP-USER-CHAINS-FILE-RESOLVER
  - SP-CHAINS-INIT-AND-WRITERS
  - SP-UNIVERSAL-INSTALL
  - SP-UNIVERSAL-PROVIDERS
  - SP-DB-PATH-XDG
  - SP-CI-STATUS-CLIENT-CLASSIFY
  - SP-JOB-PROXY-IS-PRIVATE-TO-ITS-JOB
  - SP-STRUCTLOG-CACHE-TEST-FIXTURE
  - SP-PROXY-FIRST-BYTE-DEADLINE
provides_to: []

constraints: {}
---

# The Coder runs only on its own proxy, and no client runs on the other role's chain

## Intent

Amended (0.5, 2026-12-01, review findings): every cited name is declared.

Amended (0.4, 2026-12-01, review findings): the Interface names the
module and owning spec of every signature.

Amended (0.3, 2026-11-30, review findings): scoping sections are this
slice's own, and `/health` has a named role carrier.

Amended (0.2, 2026-11-30, review findings): AC12 names the S2 test it
re-targets.

Slice S3b of SP-CHAINS-PER-USER: the Coder's own proxy (D12). It was part
of slice S3 until S3 was split on 2026-11-30. The umbrella holds the full
decisions and the rationale, and is normative. After S3b the Coder reaches
only a `coder` proxy, through its own gateway URL, and every gateway client
refuses a proxy that serves the other role's chain.

## Context

- S3a (SP-USER-CHAINS-FILE-RESOLVER) has merged: a proxy reads the chains
  file of `$REPOACH_PROXY_CHAIN_ROLE`, `coder` included.
- S2 made `scripts/job_proxy.sh` and its two embedded copies (F18) export
  both gateway URLs for the `coder` role, so base holds the new export
  before S3b's own CI runs.

## Decisions

Digest of D12 and the Coder part of D2; reasons are in the umbrella.

- The Coder builds its gateway client from
  `REPOACH_CODER_LLM_PROXY_BASE_URL` only. Unset, `repoach review fix`
  exits 2; it never uses `REPOACH_LLM_PROXY_BASE_URL`. It loads no chains
  file and imports no resolver.
- The Coder refuses a gateway whose `chain_role` is not `coder`; every
  review-side client (reviewers, planner, refuter, Developer) refuses one
  whose role is not `review`. A `/health` without `chain_role` is refused
  by both checks.
- `job_proxy.sh start` and its embedded copies drop the old export for the
  `coder` role. A branch cut before S3b fails its Coder job until it merges
  `develop`; the PR body says so. Nothing falls back. The embedded copies
  are a workflow edit: it needs the owner's approval.
- `/health` reads the role from `app.state.chain_role`, which
  `AppRuntime.startup` sets once from `proxy_chain_role()`. This is how
  the runtime already hands `/health`'s process state to routes
  (`app.state.provider_registry`, `runtime.py:94`): no request reads the
  environment, so the answer cannot drift from the proxy's start.
- `repoach-llm-proxy-coder.service` is the proxy unit with
  `REPOACH_PROXY_CHAIN_ROLE=coder`, its own port and
  `RestartPreventExitStatus=2`.

Also in S3b: `tests/conftest.py::_hermetic_xdg_dirs` also deletes
`REPOACH_CODER_LLM_PROXY_BASE_URL`; the PR body tells users to run
`repoach chains-init --role coder` (or write `coder-chains.env` by hand)
and start the `coder` proxy before running the Coder locally.

## Goals

- The Coder runs only on its own chain, through a `coder` proxy.
- No gateway client runs on the other role's chain.
- The Coder's refusals name what to set or restart.

## Non-Goals

- No resolver, chains command or `source` removal (S3a, S3d).
- No untracking of `chains.env`, no Coder-jail change (S4).
- No role other than `review` and `coder`: the Developer stays on the
  review proxy.

## Assumptions

- Client and proxy ship from one repository, so a missing `chain_role`
  lasts only until the proxy unit restarts.
- One proxy process serves one role of one user.

## Interface

`src/repoach/agent_engine/adapters.py`, next to `ProxyGatewayClient`:

```python
class GatewayChainRoleError(ValueError): ...

def require_gateway_chain_role(
    base_url: str, api_key: str, expected: Literal["review", "coder"]
) -> None: ...
```

- It sends the authenticated `GET /health` and raises
  `GatewayChainRoleError` when `chain_role` differs from `expected` or is
  absent; the message names the URL, both roles and, when absent, the proxy
  restart. The module imports nothing from `llm_proxy`.
- Callers: `agent_loop._gateway_client` with `"review"`, once per process
  and base URL, only on the gateway route (not `claude_code` or
  `anthropic`); `repoach review fix` with `"coder"` before any LLM call.
  Both exit 2 on the error.

`src/repoach/llm_proxy/api/runtime.py`: `AppRuntime.startup` sets
`self.app.state.chain_role = proxy_chain_role()`, where
`proxy_chain_role() -> Literal["review", "coder"]` is S3a's, in
`llm_proxy/config/settings.py`.

`src/repoach/llm_proxy/api/routes.py`: the authenticated `/health` adds
`chain_role` from `request.app.state.chain_role`.

`src/repoach/core/config.py`: `coder_llm_proxy_base_url`
(`REPOACH_CODER_LLM_PROXY_BASE_URL`, default `None`) and
`require_coder_llm_proxy_base_url(settings) -> str`.

CLI: `repoach review fix` exits 2 without the Coder URL or against a
gateway whose `chain_role` is not `coder`.

Catch sites: no row of the umbrella's table is S3b's. That table lists who
catches `ChainsFileError` and `ChainsUnconfiguredError`, and
`repoach review fix` is not one: it exits 2 on its own errors, the missing
URL and `GatewayChainRoleError`.

Other names this slice cites (signatures as they stand after it):

```python
ChainRole = Literal["review", "coder"]

class ChainsFileError(ValueError): ...
class ChainsUnconfiguredError(RuntimeError): ...
def proxy_chain_role() -> ChainRole: ...
class AppRuntime:
    async def startup(self) -> None: ...
class ProxyGatewayClient: ...
def _gateway_client(timeout_s: float, route) -> ProxyGatewayClient: ...
def _hermetic_xdg_dirs(
    monkeypatch: pytest.MonkeyPatch, tmp_path_factory: pytest.TempPathFactory
) -> None: ...
```

Modules and owners:

| Names | Module | Owning spec |
|---|---|---|
| `ProxyGatewayClient`, `GatewayChainRoleError`, `require_gateway_chain_role` | `src/repoach/agent_engine/adapters.py` | SP-UNIVERSAL-PROVIDERS |
| `_gateway_client` | `src/repoach/agent_engine/agent_loop.py` | SP-UNIVERSAL-PROVIDERS |
| `proxy_chain_role` | `src/repoach/llm_proxy/config/settings.py` | SP-PROXY-FIRST-BYTE-DEADLINE |
| `AppRuntime.startup` | `src/repoach/llm_proxy/api/runtime.py` | unowned |
| `/health` (`health`) | `src/repoach/llm_proxy/api/routes.py` | unowned |
| `coder_llm_proxy_base_url`, `require_coder_llm_proxy_base_url` | `src/repoach/core/config.py` | SP-DB-PATH-XDG |
| the Coder loop | `src/repoach/review/coder_loop.py` | SP-CI-STATUS-CLIENT-CLASSIFY |
| `repoach review fix` | `src/repoach/cli/review_cmds.py` | unowned |
| `job_proxy.sh start` | `scripts/job_proxy.sh` | SP-JOB-PROXY-IS-PRIVATE-TO-ITS-JOB |
| embedded copies | `.github/workflows/auto-review.yml` | unowned |
| `_hermetic_xdg_dirs` | `tests/conftest.py` | SP-STRUCTLOG-CACHE-TEST-FIXTURE |
| the `coder` unit | `deploy/systemd/repoach-llm-proxy-coder.service` | this spec |
| `ChainRole`, `ChainsFileError`, `ChainsUnconfiguredError` | `src/repoach/llm_proxy/config/settings.py` | SP-PROXY-FIRST-BYTE-DEADLINE |

## Behavior

### Nominal

The user's `coder` proxy reads the Coder chains file;
`REPOACH_CODER_LLM_PROXY_BASE_URL` names it and `repoach review fix` runs
on it. The reviewers run on the `review` proxy. The state after the slice is
the S3b row of the umbrella's table "State after each slice".

### Edge cases

- The Coder URL points at a `review` proxy → exit 2 before any LLM call.
- A review-side client points at a `coder` proxy → exit 2.

### Failure scenarios

- A proxy older than this change answers without `chain_role` → both checks
  refuse and name the restart.

## Architecture Impact

- Adds dependency: SP-CODER-PROXY-OWN-CHAIN ->
  SP-PROXY-FIRST-BYTE-DEADLINE (`settings.py`, called),
  SP-USER-CHAINS-FILE-RESOLVER (the role the proxy starts with),
  SP-CHAINS-INIT-AND-WRITERS (ordering: the PR body names `chains-init`), SP-UNIVERSAL-INSTALL (the `core.config.Settings` gateway fields),
  SP-UNIVERSAL-PROVIDERS (`adapters.py`, `agent_loop.py`), SP-DB-PATH-XDG
  (`core/config.py`), SP-CI-STATUS-CLIENT-CLASSIFY
  (`review/coder_loop.py`), SP-JOB-PROXY-IS-PRIVATE-TO-ITS-JOB
  (`job_proxy.sh`) and SP-STRUCTLOG-CACHE-TEST-FIXTURE
  (`tests/conftest.py`).
- New / changed coupling: the Coder loop builds its gateway client from
  `require_coder_llm_proxy_base_url`.

## Diagram

See the umbrella.

## Acceptance Criteria

- [ ] AC7g: repository facts, the Coder URL. `.env.example` declares
  `REPOACH_CODER_LLM_PROXY_BASE_URL`, asserted by the completeness test,
  which S3b extends.
  `tests/unit/test_env_example_completeness.py`
- [ ] AC12: the Coder's own proxy (D12), against a fake gateway at the
  HTTP boundary. `repoach review fix` exits 2 with
  `REPOACH_CODER_LLM_PROXY_BASE_URL` unset, even with
  `REPOACH_LLM_PROXY_BASE_URL` set, and against a gateway whose `/health`
  reports `chain_role: review`. `require_gateway_chain_role` with
  `"review"` (called by `agent_loop._gateway_client`, so a reviewer and
  the Developer) raises against `coder`. All three raise when `/health`
  lacks `chain_role`, and none when the role matches. `job_proxy.sh start`
  with `REPOACH_PROXY_CHAIN_ROLE=coder` exports
  `REPOACH_CODER_LLM_PROXY_BASE_URL` and not `REPOACH_LLM_PROXY_BASE_URL`;
  S3b re-targets the S2 test of that export
  (`tests/unit/test_job_proxy_coder_url_export.py`, AC7f) to the same
  absence.
  `tests/unit/test_coder_chain_role.py`

## Open Questions

None. The owner answered every question on 2026-11-30 (Approval in
SP-CHAINS-PER-USER).
