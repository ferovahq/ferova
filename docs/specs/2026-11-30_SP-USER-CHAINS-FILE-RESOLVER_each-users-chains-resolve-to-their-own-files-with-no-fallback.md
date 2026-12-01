---
id: SP-USER-CHAINS-FILE-RESOLVER
title: Each user's review and Coder chains resolve to files outside the repository, with no fallback
version: "0.20"
status: proposed
author: jfaye
created: 2026-11-30
updated: 2026-12-01

owns:
  code: []
  resources: []

depends_on:
  - SP-CI-JOBS-READ-CI-CHAINS
  - SP-CHAINS-SINGLE-SOURCE
  - SP-UNIVERSAL-INSTALL
  - SP-SUITE-HOST-ISOLATION
  - SP-JOB-PROXY-IS-PRIVATE-TO-ITS-JOB
  - SP-PROXY-FIRST-BYTE-DEADLINE
  - SP-SCRUB-PERSONAL-DATA-AT-HEAD
  - SP-STRUCTLOG-CACHE-TEST-FIXTURE
  - SP-REVIEW-SURVIVES-TRANSPORT-FAILURES
  - SP-CHAIN-STATUS-DIGEST
provides_to: []

constraints: {}
---

# Each user's chains resolve to the user's own files, and a missing file is refused

## Intent

Amended (0.20, 2026-12-01, owner mandate): the `coder` unit is S3e's.

Amended (0.19, 2026-12-01, review findings): every cited name is declared.

Amended (0.18, 2026-12-01, review findings): AC2 covers the role of all
four chain commands.

Amended (0.17, 2026-12-01, review findings): the Interface names the
module and owning spec of every signature.

Amended (0.16, 2026-11-30): `chains-init`, the writers and the template
moved to S3d; the unsafe-file predicate is declared.

Slice S3a of SP-CHAINS-PER-USER: the resolver, the read path and its
refusals. Facts, rationale and history are in the umbrella.

## Decisions

- D1: role `review` reads `$REPOACH_CHAINS_FILE`, else
  `user_config_dir()/chains.env`; role `coder` reads
  `$REPOACH_CODER_CHAINS_FILE`, else `user_config_dir()/coder-chains.env`.
  Precedence `.env` < `$FCC_ENV_FILE` < user chains file < `os.environ`.
  Only the proxy entry and `job_proxy.sh` read
  `$REPOACH_PROXY_CHAIN_ROLE` (unset = review); every CLI command passes
  its own role through `settings_for_role`.
- D2, D9: the Interface and criteria below digest them.
- D5 (owner, 2026-11-30): S3a removes the two `source` steps from
  `.github/workflows/auto-review.yml`, with the owner's approval. S3a's own
  `pull_request` run reads the base's root `chains.env`, which must carry
  the same `MODEL_*` values as `.github/review-chains.env` (check C2,
  reported in the PR's `## Measured`; why: umbrella D5).
- D11: one predicate, `chains_file_is_unsafe`, holds the unsafe-file rule.
  The loader here, the writers (S3d) and the migration (S3c) call it, so the
  rule cannot drift.
- D6 is S3d (SP-CHAINS-INIT-AND-WRITERS), D12 is S3b
  (SP-CODER-PROXY-OWN-CHAIN): until S3b the Coder calls
  `REPOACH_LLM_PROXY_BASE_URL`.

Also in S3a: `tests/conftest.py::_hermetic_xdg_dirs` deletes the three
variables of AC7c; `RestartPreventExitStatus=2` on
`repoach-llm-proxy.service`. The PR body tells users to copy the root
`chains.env` to the user chains file before restarting a proxy;
`chains-init` arrives with S3d and `migrate-config` moves it from S3c.

## Goals

- A proxy and each chain command read only the running user's chains file
  for their role, outside every checkout.
- A missing or unsafe file is refused loudly, with no fallback.
- The CI jobs get their chains from the role variables, with no `source`.

## Non-Goals

- No `chains-init`, writer flag, writer guard or template (S3d).
- No Coder gateway URL or `chain_role` check (S3b), no `coder` unit
  (S3e).
- No deprecation line, migration or `doctor` line (S3c).
- No untracking of `chains.env`, Coder-jail change or `test_routing_*`
  re-target (S4).
- No change to the `MODEL_*` format, the router or `DEFAULT` routing.

## Assumptions

- S2 has merged: the CI jobs set the role variables.
- The proxy units run as the user who owns the chains files.

## Interface

`src/repoach/llm_proxy/config/settings.py`:

```python
CHAINS_FILE_ENV = "REPOACH_CHAINS_FILE"
CODER_CHAINS_FILE_ENV = "REPOACH_CODER_CHAINS_FILE"
CHAIN_ROLE_ENV = "REPOACH_PROXY_CHAIN_ROLE"

ChainRole = Literal["review", "coder"]

class ChainsFileError(ValueError): ...
class ChainsUnconfiguredError(RuntimeError): ...

@dataclass(frozen=True)
class ChainsFileResolution:
    role: ChainRole
    path: Path
    source: Literal["REPOACH_CHAINS_FILE", "REPOACH_CODER_CHAINS_FILE", "xdg"]
    exists: bool

def proxy_chain_role() -> ChainRole: ...
def chains_file_is_unsafe(path: Path) -> bool: ...
def resolve_chains_path(role: ChainRole) -> ChainsFileResolution: ...
def resolve_chains_file(role: ChainRole) -> ChainsFileResolution: ...
def require_chain_source(resolution: ChainsFileResolution) -> None: ...
def settings_for_role(role: ChainRole) -> Settings: ...
```

- `chains_file_is_unsafe` takes an existing file and returns True when,
  symlinks followed, its owner is not the effective user or it is writable
  by group or others.
- `_env_files(role: ChainRole | None = None)` returns
  `(.env, [$FCC_ENV_FILE], resolve_chains_file(role or proxy_chain_role()).path)`.
  `settings_for_role(role)` is `Settings(_env_file=_env_files(role))`.

Catch sites of the two errors (from the umbrella; library code never
catches them):

| # | Site | Catches | Outcome |
|---|------|---------|---------|
| 1 | proxy entry, `python -m repoach.llm_proxy` | both | the message as one line, exit 2, no traceback |
| 2 | CLI frontier: `chains-audit`, `chain-status`, `autopilot`, `regenerate-chains` | both | same as 1 |

Other names this slice cites (signatures as they stand after it):

```python
class Settings(BaseSettings): ...
def _env_files(role: ChainRole | None = None) -> tuple[Path, ...]: ...
def user_config_dir() -> Path: ...
def _hermetic_xdg_dirs(
    monkeypatch: pytest.MonkeyPatch, tmp_path_factory: pytest.TempPathFactory
) -> None: ...
```

Modules and owners:

| Names | Module | Owning spec |
|---|---|---|
| `ChainRole`, `ChainsFileError`, `ChainsUnconfiguredError`, `ChainsFileResolution`, `proxy_chain_role`, `chains_file_is_unsafe`, `resolve_chains_path`, `resolve_chains_file`, `require_chain_source`, `settings_for_role`, `_env_files`, `Settings` | `src/repoach/llm_proxy/config/settings.py` | SP-PROXY-FIRST-BYTE-DEADLINE |
| proxy entry | `src/repoach/llm_proxy/__main__.py` | unowned |
| `chains-audit`, `autopilot`, `regenerate-chains` | `src/repoach/cli/main.py` | unowned |
| `chain-status` | `src/repoach/cli/chain_status.py` | SP-CHAIN-STATUS-DIGEST |
| `_hermetic_xdg_dirs` | `tests/conftest.py` | SP-STRUCTLOG-CACHE-TEST-FIXTURE |
| `source` steps | `.github/workflows/auto-review.yml` | unowned |
| `RestartPreventExitStatus=2` | `deploy/systemd/repoach-llm-proxy.service` | SP-SCRUB-PERSONAL-DATA-AT-HEAD |
| `user_config_dir` | `src/repoach/core/paths.py` | SP-UNIVERSAL-INSTALL |

## Behavior

Until S3d merges, `autopilot` and `regenerate-chains` keep their
`--chains-path` default `chains.env`, a file nothing reads; they load the
review user file and refuse its absence.

## Architecture Impact

- Adds dependency: this spec -> each of its `depends_on` (umbrella).
- New / changed coupling: `settings.py` gains the resolver, no new
  module, no new import edge (it already imports `core.paths`,
  `settings.py:16`).

## Diagram

See the umbrella.

## Acceptance Criteria

- [ ] AC2: resolution (D1), for each role. The absolute role variable
  wins. A relative one raises `ChainsFileError` from `resolve_chains_path`,
  which never tests existence. `resolve_chains_file` raises
  `ChainsFileError` for a variable naming a missing file and for an unsafe
  file (AC11), and returns `exists=False` for an absent XDG file;
  `require_chain_source` raises `ChainsUnconfiguredError` for that (AC3),
  so `Settings()` builds without the XDG file. `XDG_CONFIG_HOME` is
  honoured, a relative one ignored; a later change of either variable
  takes effect. No role reads a cwd or project-root `chains.env`. A
  `coder` proxy never opens the review file and a `review` proxy never the
  Coder file; an unknown `REPOACH_PROXY_CHAIN_ROLE` raises
  `ChainsFileError` from `Settings()`. With
  `REPOACH_PROXY_CHAIN_ROLE=coder` (or `developer`) exported,
  `settings_for_role("review")` loads the review file,
  `settings_for_role("coder")` the Coder file, and `chains-audit`,
  `chain-status`, `autopilot` and `regenerate-chains` (these two by
  default) load the review file.
  `tests/unit/test_chains_file_resolution.py`
- [ ] AC3: absent file (D2), catch sites 1 and 2. The proxy entry exits 2
  with the line naming the role, the path, the role's variable and
  `repoach chains-init --role <role>`;
  `chains-audit`, `chain-status`, `autopilot` and `regenerate-chains` do
  the same, before any network call, even with all three `MODEL_*`
  exported; no template or `DEFAULT` chain is loaded. With the review file
  present and the Coder file absent, a `coder` proxy entry exits 2 and
  loads no chain. No refusal creates a file.
  `tests/unit/test_chains_source_required.py`
- [ ] AC7c: repository facts, the declared variables. `.env.example`
  declares `REPOACH_CHAINS_FILE`, `REPOACH_CODER_CHAINS_FILE` and
  `REPOACH_PROXY_CHAIN_ROLE`, asserted by the re-targeted test of AC8a.
- [ ] AC8a: the re-targeted pins are green, no assertion dropped.
  - `tests/unit/test_chains_single_source.py`: in
    `test_chains_env_is_read_last`, `_env_files()[-1]` equals the resolved
    user file, for both D1 branches; in
    `test_chains_env_wins_over_dotenv_shadow` the user file (under the
    test's `XDG_CONFIG_HOME`) beats `.env` with the same two shadow keys,
    and a cwd `chains.env` with a third value is not read; the alias tests
    are unchanged.
  - `tests/unit/test_settings_chains_env_precedence.py`: `.env` comes
    before the resolved user file, and no relative `chains.env` entry
    exists.
  - `tests/unit/test_proxy_env_residue.py::test_env_files_excludes_foreign_path`:
    `files[-1]` is the resolved file, written through `REPOACH_CHAINS_FILE`
    in `tmp_path`; the foreign-path assertions are unchanged.
  - `tests/integration/test_chains_audit_cli.py`: a temp file named by
    `REPOACH_CHAINS_FILE`, the three asserts unchanged; a new sibling test:
    with no user file it exits 2 with the line of AC3, even with `MODEL_*`
    exported.
  - `tests/integration/test_job_proxy_collision.py`: each `helper_env` sets
    `REPOACH_CHAINS_FILE` to a file in `tmp_path`; the collision assertions
    are unchanged.
  - `tests/unit/test_proxy_output_cap_is_not_transport.py`: the message
    names the resolved user chains file instead of `chains.env`.
  - `tests/unit/test_env_example_completeness.py`: same chain-key
    exclusions, docstring re-targeted, and the variables of AC7c are
    asserted declared.
- [ ] AC10: `scripts/ci_local.sh` is green. With a developer's real
  `~/.config/repoach/chains.env` and an exported `REPOACH_CHAINS_FILE` on
  the host, the suite's outcome is unchanged.
- [ ] AC11: isolation (D11). `chains_file_is_unsafe` is True for a file
  whose owner differs from the effective user (`os.geteuid` faked at the OS
  boundary), for a group- or world-writable file and for a symlink to one,
  and False otherwise. A resolved unsafe file raises `ChainsFileError` and
  is not parsed.
  `tests/unit/test_chains_file_isolation.py`
- [ ] AC13: no `source` of a chain file remains under
  `.github/workflows/` (D5); the review job still sets
  `REPOACH_CHAINS_FILE`, the Coder job `REPOACH_PROXY_CHAIN_ROLE` and
  `REPOACH_CODER_CHAINS_FILE`.
  `tests/unit/test_chains_no_source_in_workflow.py`

## Open Questions

None.
