---
id: SP-CODER-PROXY-OWN-CHAIN
title: The Coder runs only on its own coder proxy, and every gateway client checks the proxy's chain role
version: "0.7"
status: proposed
author: jfaye
created: 2026-11-30
updated: 2026-12-01

owns:
  code: []
  resources: []

depends_on:
  - SP-USER-CHAINS-FILE-RESOLVER
  - SP-CHAINS-INIT-AND-WRITERS
  - SP-PROXY-REPORTS-CHAIN-ROLE
  - SP-CI-USER-CHAINS-FILES
  - SP-CI-JOBS-READ-CI-CHAINS
  - SP-UNIVERSAL-INSTALL
  - SP-UNIVERSAL-PROVIDERS
  - SP-DB-PATH-XDG
  - SP-RETRY-BACKOFF-DEDUP
  - SP-DEDUP-CLASSIFICATION-CONSTANTS
  - SP-REFUTER-JUDGES-WHAT-IT-CAN
  - SP-JOB-PROXY-IS-PRIVATE-TO-ITS-JOB
  - SP-STRUCTLOG-CACHE-TEST-FIXTURE
  - SP-PROXY-FIRST-BYTE-DEADLINE
provides_to: []

constraints: {}
---

# The Coder runs only on its own proxy, and no client runs on the other role's chain

## Intent

Amended (0.7, 2026-12-01, review findings): the client role is an inline
literal; AC12b pins the workflow guard.

Slice S3b of SP-CHAINS-PER-USER: the Coder's own proxy (D12), client side.
The umbrella holds the full decisions and the rationale, and is normative.

## Context

- S3e (SP-PROXY-REPORTS-CHAIN-ROLE) has merged: `/health` reports
  `chain_role` and the `coder` unit ships.
- S2 made `job_proxy.sh` and its copies (F18) export both gateway URLs
  for the `coder` role.
- `review fix` also runs a review-side client after its push, the judge
  `make_refuter_judge`, called by `reverify_resolution_for_pr`; the
  `auto_fix` job then runs `review pr`, and starts one proxy.

## Decisions

Digest of D12 and the Coder part of D2 and D5; reasons are in the
umbrella.

- The Coder builds its gateway client from
  `REPOACH_CODER_LLM_PROXY_BASE_URL` only. Unset, `repoach review fix`
  exits 2; it never uses `REPOACH_LLM_PROXY_BASE_URL`. It loads no chains
  file and imports no resolver.
- Behaviour change: the Coder ignores a direct `[provider].kind`
  (SP-UNIVERSAL-PROVIDERS ran `review fix` on it) and always needs a
  `coder` proxy.
- The Coder refuses a gateway whose `chain_role` is not `coder`; every
  review-side client (reviewers, planner, refuter, Developer) refuses one
  whose role is not `review`. A `/health` without `chain_role` is refused
  by both checks.
- The judge of `review fix` stays review-side: review gateway, never the
  `coder` proxy.
- So the `auto_fix` job also starts a `review` proxy, which the judge and
  the in-run `review pr` use and the review chain pays.
- `job_proxy.sh start` and its embedded copies drop the old export for the
  `coder` role. A branch cut before S3b fails its Coder job until it merges
  `develop`. Nothing falls back.
- Both workflow edits need the owner's approval.

Also in S3b: `tests/conftest.py::_hermetic_xdg_dirs` also deletes
`REPOACH_CODER_LLM_PROXY_BASE_URL`. The PR body states the behaviour
change, tells users to run `repoach chains-init --role coder` (or write
`coder-chains.env` by hand) and start the `coder` proxy before the Coder,
keeping the `review` gateway for the judge, and tells older branches to
merge `develop`.

## Goals

- The Coder runs only on its own chain, through a `coder` proxy.
- No gateway client runs on the other role's chain.
- `review fix` keeps judging, on the review chain.

## Non-Goals

- No `/health` or systemd change (S3e).
- No resolver, chains command or `source` removal (S3a, S3d).
- No untracking of `chains.env`, no Coder-jail change (S4).
- No role other than `review` and `coder`: the Developer stays on the
  review proxy.
- No change to what `review fix` re-verifies or counts.

## Assumptions

- Client and proxy ship from one repository, so a missing `chain_role`
  lasts only until the proxy restarts.
- S1 has merged: base holds both CI chain files.

## Interface

`src/repoach/agent_engine/adapters.py`, next to `ProxyGatewayClient`:

```python
class GatewayChainRoleError(ValueError): ...

def require_gateway_chain_role(
    base_url: str, api_key: str, expected: Literal["review", "coder"]
) -> None: ...
```

It sends the authenticated `GET /health` and raises
`GatewayChainRoleError` when `chain_role` differs from `expected` or is
absent; the message names the URL, both roles and, when absent, the proxy
restart. The module imports nothing from `llm_proxy`.

The client (`agent_loop.py`; the other keywords of `AgentLoop` are
unchanged):

```python
class AgentLoop:
    def __init__(
        self, *, chain_role: Literal["review", "coder"] = "review"
    ) -> None: ...
def _gateway_client(
    timeout_s: float, route, chain_role: Literal["review", "coder"] = "review"
) -> ProxyGatewayClient: ...
class Coder:
    def __init__(self, *, loop: AgentLoop | None = None, logs_dir: Path | None = None) -> None: ...
```

- `Coder.__init__` is the one construction site of the Coder client: with
  no injected `loop` it builds `AgentLoop(..., chain_role="coder")`.
  `run_coder_fix_from_findings` calls `Coder()` only with an open blocking
  finding, before its first LLM call.
- With `"coder"`, `AgentLoop` calls `_gateway_client` whatever
  `route.kind` is; with `"review"` it keeps today's route selection.
- With `"coder"`, `_gateway_client` skips `require_configured` (it checks
  the review URL) and takes the base URL from
  `require_coder_llm_proxy_base_url`; the shared secret is the same.
- `_gateway_client` calls `require_gateway_chain_role` with its
  `chain_role`, once per process, base URL and role. No other caller.

`src/repoach/core/config.py`: `coder_llm_proxy_base_url`
(`REPOACH_CODER_LLM_PROXY_BASE_URL`, default `None`) and
`require_coder_llm_proxy_base_url(settings) -> str`, which raises
`GatewayConfigError` naming the variable.

CLI: `repoach review fix` catches `GatewayConfigError` and
`GatewayChainRoleError`: one line, exit 2.

`auto-review.yml`, job `auto_fix`, after the step "Start LLM proxy
sidecar", which is unchanged:

- step "Start review LLM proxy sidecar". It does nothing unless
  `src/repoach/core/config.py` of the checkout contains
  `coder_llm_proxy_base_url`, so an older branch gets no review URL and
  its Coder fails. Else, under `set -e`, it writes the base ref's
  `.github/review-chains.env` by `git show` to
  `$RUNNER_TEMP/review-chains.env` (same `BASE_REF` as the `coder` step)
  and runs `bash "$RUNNER_TEMP/job_proxy.sh" start`. Its `env:` holds the
  `coder` step's secrets and tunables, `REPOACH_PROXY_CHAIN_ROLE: review`,
  `REPOACH_CHAINS_FILE` (that file) and `JOB_PROXY_DIR: logs/review`, so
  PID file and log are its own;
- step "Stop review LLM proxy sidecar", `if: always()`,
  `JOB_PROXY_DIR: logs/review`, placed before the job's last step, which
  stays the `coder` proxy's stop.

Catch sites: no row of the umbrella's table is S3b's. That table lists who
catches `ChainsFileError` and `ChainsUnconfiguredError`, and
`repoach review fix` is not one.

Other names this slice cites (untouched keywords omitted):

```python
class ChainsFileError(ValueError): ...
class ChainsUnconfiguredError(RuntimeError): ...
class GatewayConfigError(ValueError): ...
class Settings: ...
class ProxyGatewayClient: ...
def require_configured(route, gateway_url: str | None) -> None: ...
def run_coder_fix_from_findings(pr_number: int): ...
def reverify_resolution_for_pr(db_path: Path, *, pr_number: int): ...
def make_refuter_judge(): ...
def _hermetic_xdg_dirs(
    monkeypatch: pytest.MonkeyPatch, tmp_path_factory: pytest.TempPathFactory
) -> None: ...
```

Modules and owners:

| Names | Module | Owning spec |
|---|---|---|
| `ProxyGatewayClient`, `GatewayChainRoleError`, `require_gateway_chain_role` | `src/repoach/agent_engine/adapters.py` | SP-UNIVERSAL-PROVIDERS |
| `AgentLoop`, `_gateway_client` | `src/repoach/agent_engine/agent_loop.py` | SP-UNIVERSAL-PROVIDERS |
| `require_configured` | `src/repoach/providers/select.py` | SP-UNIVERSAL-PROVIDERS |
| `Coder` | `src/repoach/review/reviewer.py` | SP-RETRY-BACKOFF-DEDUP |
| `run_coder_fix_from_findings`, `reverify_resolution_for_pr` | `src/repoach/review/coder_findings.py` | SP-DEDUP-CLASSIFICATION-CONSTANTS |
| `make_refuter_judge` | `src/repoach/review/refuter.py` | SP-REFUTER-JUDGES-WHAT-IT-CAN |
| `Settings`, `coder_llm_proxy_base_url`, `require_coder_llm_proxy_base_url`, `GatewayConfigError` | `src/repoach/core/config.py` | SP-DB-PATH-XDG |
| `repoach review fix` | `src/repoach/cli/review_cmds.py` | unowned |
| `job_proxy.sh start` | `scripts/job_proxy.sh` | SP-JOB-PROXY-IS-PRIVATE-TO-ITS-JOB |
| workflow steps and embedded copies | `.github/workflows/auto-review.yml` | unowned |
| review chain | `.github/review-chains.env` | SP-CI-USER-CHAINS-FILES |
| `_hermetic_xdg_dirs` | `tests/conftest.py` | SP-STRUCTLOG-CACHE-TEST-FIXTURE |
| `ChainsFileError`, `ChainsUnconfiguredError` | `src/repoach/llm_proxy/config/settings.py` | SP-PROXY-FIRST-BYTE-DEADLINE |

## Behavior

### Nominal

`repoach review fix` runs the Coder on the `coder` proxy and its judge on
the review side. The state after the slice is the S3b row of the umbrella's
table "State after each slice".

### Edge cases

- No review gateway when the judge is needed → its client fails like any
  review-side one, after the push.

### Failure scenarios

- `.github/review-chains.env` absent from the base ref → the review proxy
  step fails and the job stops red.

## Architecture Impact

- Adds dependency: SP-CODER-PROXY-OWN-CHAIN -> the owners of the module
  table, and, for ordering or what it extends, SP-PROXY-REPORTS-CHAIN-ROLE,
  SP-USER-CHAINS-FILE-RESOLVER, SP-CHAINS-INIT-AND-WRITERS,
  SP-CI-JOBS-READ-CI-CHAINS and SP-UNIVERSAL-INSTALL (gateway fields).
- New / changed coupling: `Coder` builds a client of its own role; the
  `auto_fix` job runs two proxies.

## Diagram

See the umbrella.

## Acceptance Criteria

- [ ] AC7g: repository facts, the Coder URL. `.env.example` declares
  `REPOACH_CODER_LLM_PROXY_BASE_URL`, asserted by the completeness test,
  which S3b extends.
  `tests/unit/test_env_example_completeness.py`
- [ ] AC12: the Coder's own proxy (D12), against a fake gateway at the
  HTTP boundary. With an open blocking finding, `repoach review fix` exits
  2 with `REPOACH_CODER_LLM_PROXY_BASE_URL` unset, even with
  `REPOACH_LLM_PROXY_BASE_URL` set, and against a gateway reporting
  `chain_role: review`. With a direct `[provider].kind`, `Coder()` still
  builds the gateway client on the Coder URL. A default `AgentLoop` (the
  judge, a reviewer, the Developer) raises against `coder`. All raise when
  `/health` lacks `chain_role`, and none when the role matches.
  `job_proxy.sh start` with `REPOACH_PROXY_CHAIN_ROLE=coder` exports
  `REPOACH_CODER_LLM_PROXY_BASE_URL` and not `REPOACH_LLM_PROXY_BASE_URL`;
  S3b re-targets the S2 test of that export
  (`tests/unit/test_job_proxy_coder_url_export.py`, AC7f) to the same
  absence.
  `tests/unit/test_coder_chain_role.py`
- [ ] AC12b: repository facts, the Coder job. `auto_fix` has the two
  review proxy steps of the Interface, in that order around the `review
  fix` and `review pr` steps, with that guard, `env:` and base-ref file.
  The guard's path is `Settings`' module and its string a key of
  `Settings.model_fields`: a rename or move turns the test red.
  The S2 test `test_chains_per_user_workflow.py` (AC7b) reads the `coder`
  step only and stays untouched.
  `tests/unit/test_coder_job_review_proxy.py`

## Open Questions

None. The owner answered every question on 2026-11-30 (Approval in
SP-CHAINS-PER-USER).
