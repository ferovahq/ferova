---
id: SP-USER-CHAINS-FILE-RESOLVER
title: Each user's review and Coder chains resolve to files outside the repository, composed by hand or by chains-init, with no fallback
version: "0.14"
status: proposed
author: jfaye
created: 2026-11-30
updated: 2026-11-30

owns:
  code:
    - src/repoach/llm_proxy/config/chains.example.env
  resources: []

depends_on:
  - SP-CI-JOBS-READ-CI-CHAINS
  - SP-CHAINS-SINGLE-SOURCE
  - SP-UNIVERSAL-INSTALL
  - SP-CHAINPILOT-APPLY-WRITE
  - SP-MFC-GENERATE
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

Amended (0.14, 2026-11-30): D7, D8 moved to S3c; AC8a states its pins.

Slice S3a of SP-CHAINS-PER-USER: the resolver and the CLI. Facts,
rationale and history are in the umbrella.

## Decisions

- D1: role `review` reads `$REPOACH_CHAINS_FILE`, else
  `user_config_dir()/chains.env`; role `coder` reads
  `$REPOACH_CODER_CHAINS_FILE`, else `user_config_dir()/coder-chains.env`.
  Precedence `.env` < `$FCC_ENV_FILE` < user chains file < `os.environ`.
  Only the proxy entry and `job_proxy.sh` read
  `$REPOACH_PROXY_CHAIN_ROLE` (unset = review); every CLI command passes
  its own role through `settings_for_role`.
- D2-D4, D6, D9, D11: the Interface and criteria below digest them.
- D7 and D8 (`doctor`) are S3c (SP-LEGACY-CHAINS-MIGRATION).
- D5 (owner, 2026-11-30): S3a removes the two `source` steps from
  `.github/workflows/auto-review.yml`, with the owner's approval. S3a's own
  `pull_request` run has no `source`; its review workspace is the base ref
  (S2 code, `auto-review.yml:195-198`), where `REPOACH_CHAINS_FILE` is inert
  and the proxy reads the root `chains.env` (`settings.py:31-51`), which
  must carry the same `MODEL_*` values as `.github/review-chains.env`
  (check C2, reported in the PR's `## Measured`). Keeping `source` until
  S4 is rejected.
- D12 is S3b (SP-CODER-PROXY-OWN-CHAIN): until then the Coder calls
  `REPOACH_LLM_PROXY_BASE_URL`.

Also in S3a: `tests/conftest.py::_hermetic_xdg_dirs` deletes the three
variables of AC7c; `RestartPreventExitStatus=2` on
`repoach-llm-proxy.service`. The PR body tells users to put their chains
in the user file (`chains-init`, or a copy of the root `chains.env`)
before restarting a proxy; `migrate-config` moves it only from S3c.

## Goals

- G1, G3, G4, G9 of the umbrella, G2 for the proxy and the chain commands,
  and G8 for the pins of AC8a.
- G5 and G7 in part (no CI `source`, the messages).

## Non-Goals

- NG1: no untracking of `chains.env` (`git rm`, `.gitignore`), no
  Coder-jail change, no `test_routing_*` re-target (S4).
- NG2: no Coder gateway URL, `chain_role` check or `coder` unit (S3b),
  no deprecation line, migration or `doctor` line (S3c).
- NG3: NG1, NG2, NG4 and NG6 of the umbrella.

## Assumptions

- The umbrella's.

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
def resolve_chains_path(role: ChainRole) -> ChainsFileResolution: ...
def resolve_chains_file(role: ChainRole) -> ChainsFileResolution: ...
def require_chain_source(resolution: ChainsFileResolution) -> None: ...
def settings_for_role(role: ChainRole) -> Settings: ...
```

- `_env_files(role: ChainRole | None = None)` returns
  `(.env, [$FCC_ENV_FILE], resolve_chains_file(role or proxy_chain_role()).path)`.
  `settings_for_role(role)` is `Settings(_env_file=_env_files(role))`.
- `chains-init` and the writers' default target use
  `resolve_chains_path` only.

CLI:

- `repoach chains-init [--role review|coder] [--force]`: exit 0 or 2.
- `repoach autopilot` / `regenerate-chains`: `--role` default `review`,
  `--chains-path` default `None` (resolved user file of that role).

Catch sites of the two errors (from the umbrella; library code never
catches them):

| # | Site | Catches | Outcome |
|---|------|---------|---------|
| 1 | proxy entry, `python -m repoach.llm_proxy` | both | the message as one line, exit 2, no traceback |
| 2 | CLI frontier: `chains-audit`, `chain-status`, `autopilot`, `regenerate-chains`, `chains-init` | both | same as 1 |

## Behavior

Until S3c merges, a checkout `chains.env` is ignored, with no
deprecation line and no migration command.

## Architecture Impact

- Adds dependency: this spec -> each of its `depends_on` (umbrella).
- New / changed coupling: `settings.py` gains the resolver, no new
  module, no new import edge (it already imports `core.paths`,
  `settings.py:16`).

## Diagram

See the umbrella.

## Acceptance Criteria

- [ ] AC1: users A and B, on two clones of one origin
  with distinct `XDG_CONFIG_HOME`s, run `chains-init`, then write different
  chains with `autopilot --apply`. Each `Settings().model_opus` is that
  user's value, both clones stay clean (`git status --porcelain` and
  `git diff origin/develop` empty), each `.bak` sits beside its user's file,
  and neither file is opened while resolving or writing the other's.
  `tests/integration/test_chains_per_user_two_users.py`
- [ ] AC2: resolution (D1), for each role. The absolute role variable
  wins. A relative one raises `ChainsFileError` from `resolve_chains_path`,
  which never tests existence. `resolve_chains_file` raises
  `ChainsFileError` for a variable naming a missing file and for an unsafe
  file (AC11), and returns `exists=False` for an absent XDG file;
  `require_chain_source` raises `ChainsUnconfiguredError` for that (AC3),
  so `Settings()` builds without the XDG file. `XDG_CONFIG_HOME` is
  honoured, a relative one ignored; a later change of either variable
  takes effect. No role reads a cwd or project-root `chains.env`. A
  `coder` proxy never opens the review
  file and a `review` proxy never the Coder file; an unknown
  `REPOACH_PROXY_CHAIN_ROLE` raises `ChainsFileError` from `Settings()`.
  With `REPOACH_PROXY_CHAIN_ROLE=coder` (or `developer`) exported,
  `settings_for_role("review")` loads the review file,
  `settings_for_role("coder")` the Coder file, and `chains-audit` and
  `chain-status` load the review file.
  `tests/unit/test_chains_file_resolution.py`
- [ ] AC3: absent file (D2), catch sites 1 and 2. The proxy entry exits 2
  with the line naming the role, the path, `REPOACH_CHAINS_FILE` and
  `repoach chains-init --role <role>`;
  `chains-audit`, `chain-status`, `autopilot` and `regenerate-chains` do
  the same, even with all three `MODEL_*` exported; no template or
  `DEFAULT` chain is loaded. With the review file present and the Coder
  file absent, a `coder` proxy entry exits 2 and loads no chain. No
  refusal creates a file.
  `tests/unit/test_chains_source_required.py`
- [ ] AC4: `chains-init` (D4) resolves the target with
  `resolve_chains_path`, so a role variable may name a new file.
  It writes the packaged template byte-for-byte to both roles' files, or to
  one with `--role`. With one selected file existing it exits 2 and writes
  neither; with `--force` it backs each existing file up to `.bak`. Files
  are `0600`, created directories `0700`. The template is reachable through
  `importlib.resources`. No other command calls `chains-init`.
  `tests/unit/test_chains_init_cmd.py`
- [ ] AC5: writers (D6). The default target is the resolved user file of
  `--role`; the other role's file stays byte-identical. A template target
  exits 2. A tracked target in a temp git repo exits 2 with the file
  byte-identical and no `.bak`, and so does a symlink outside the repo
  pointing at it. With no `git` on `PATH` the write exits 2. An absent
  target exits 2 with no traceback. A successful `--apply` leaves `.bak`
  beside the target and, even under umask 002, keeps the target's mode.
  `tests/unit/test_chains_writers_target_user_file.py`
- [ ] AC7c: repository facts, the declared variables. `.env.example`
  declares `REPOACH_CHAINS_FILE`, `REPOACH_CODER_CHAINS_FILE` and
  `REPOACH_PROXY_CHAIN_ROLE`, asserted by the re-targeted test of AC8a.
- [ ] AC7e: the template (D3), a copy of `chains.env` under a template
  header, is tracked, parses with `Chain.parse`, carries exactly the three
  `MODEL_*` keys, and its header says it is a template never read at
  runtime. No resolver returns its path. No assertion compares it with
  another chain file.
  `tests/unit/test_chains_template.py`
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
- [ ] AC11: isolation (D11). An unsafe file is one whose owner differs from
  the effective user (`os.geteuid` faked at the OS boundary) or that is
  group- or world-writable. A resolved unsafe file raises `ChainsFileError`
  and is not parsed. The writers and `chains-init` (also with `--force`)
  refuse an existing unsafe target with exit 2 and leave it
  byte-identical.
  `tests/unit/test_chains_file_isolation.py`
- [ ] AC13: no `source` of a chain file remains under
  `.github/workflows/` (D5); the review job still sets
  `REPOACH_CHAINS_FILE`, the Coder job `REPOACH_PROXY_CHAIN_ROLE` and
  `REPOACH_CODER_CHAINS_FILE`.
  `tests/unit/test_chains_no_source_in_workflow.py`

## Open Questions

None.
