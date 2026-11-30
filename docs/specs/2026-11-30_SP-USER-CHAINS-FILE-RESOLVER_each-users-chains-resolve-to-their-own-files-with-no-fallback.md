---
id: SP-USER-CHAINS-FILE-RESOLVER
title: Each user's review and Coder chains resolve to files outside the repository, composed by hand or by chains-init, with no fallback
version: "0.13"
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

Amended (0.13, 2026-11-30): digest of D2-D4, D6-D9, D11 restored.

Slice S3a of SP-CHAINS-PER-USER: the resolver and the CLI. The umbrella
holds the facts, decisions and rationale, and is normative. After S3a each
proxy reads its role's chains file, outside every checkout, and refuses a
missing one. `chains.env` stays tracked but is not read; S4 untracks it.

## Decisions

- D1: role `review` reads `$REPOACH_CHAINS_FILE`, else
  `user_config_dir()/chains.env`; role `coder` reads
  `$REPOACH_CODER_CHAINS_FILE`, else `user_config_dir()/coder-chains.env`.
  Precedence `.env` < `$FCC_ENV_FILE` < user chains file < `os.environ`.
  Only the proxy entry and `job_proxy.sh` read
  `$REPOACH_PROXY_CHAIN_ROLE` (unset = review); every CLI command passes
  its own role through `settings_for_role`.
- D2-D4, D6-D9, D11: the Interface and criteria below digest them.
- D5 (owner, 2026-11-30): S3a removes the two `source` steps from
  `.github/workflows/auto-review.yml`, with the owner's approval. S3a's own
  `pull_request` run has no `source`; its review workspace is the base ref
  (S2 code, `auto-review.yml:195-198`), where `REPOACH_CHAINS_FILE` is inert
  and the proxy reads the root `chains.env` (`settings.py:31-51`), which
  must equal `.github/review-chains.env` (check C2, umbrella). Keeping
  `source` until S4 is rejected.
- D12 is S3b (SP-CODER-PROXY-OWN-CHAIN): until then the Coder calls
  `REPOACH_LLM_PROXY_BASE_URL`.

Also in S3a: `tests/conftest.py::_hermetic_xdg_dirs` deletes the three
variables of AC7c; `RestartPreventExitStatus=2` on
`repoach-llm-proxy.service`. The PR body tells users to run
`repoach migrate-config` before pulling S4.

## Goals

- G1, G3, G4, G9 of the umbrella, G2 for the proxy and the chain commands,
  and G8 for the pins of AC8a.
- G5, G6 and G7 in part (no CI `source`, `migrate-config`, `doctor` and
  the messages).

## Non-Goals

- NG1: no untracking of `chains.env` (`git rm`, `.gitignore`), no
  Coder-jail change, no `test_routing_*` re-target (S4).
- NG2: no Coder gateway URL, `chain_role` check or `coder` unit (S3b).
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
def legacy_chains_file(root: Path, resolution: ChainsFileResolution) -> Path | None: ...
def settings_for_role(role: ChainRole) -> Settings: ...
```

- `_env_files(role: ChainRole | None = None)` returns
  `(.env, [$FCC_ENV_FILE], resolve_chains_file(role or proxy_chain_role()).path)`.
  `settings_for_role(role)` is `Settings(_env_file=_env_files(role))`.
- `chains-init`, `migrate_chains` and the
  writers' default target use `resolve_chains_path` only.
- `legacy_chains_file`: `None` for `coder`; the CLI passes the project
  root, the proxy `Path.cwd()`, only to print "ignoring <root>/chains.env;
  run 'repoach migrate-config' to move it to <user file>".

CLI:

- `repoach chains-init [--role review|coder] [--force]`: exit 0 or 2.
- `repoach autopilot` / `regenerate-chains`: `--role` default `review`,
  `--chains-path` default `None` (resolved user file of that role).
- `repoach migrate-config`: third step `migrate_chains(root, dry_run)`.
- `repoach doctor`: per role
  `chains[<role>]: <path> (<variable|xdg>, <present|absent>)`.

Catch sites of the two errors (from the umbrella; library code never
catches them):

| # | Site | Catches | Outcome |
|---|------|---------|---------|
| 1 | proxy entry, `python -m repoach.llm_proxy` | both | the message as one line, exit 2, no traceback |
| 2 | CLI frontier: `chains-audit`, `chain-status`, `autopilot`, `regenerate-chains`, `chains-init`, `migrate-config` | both | same as 1 |
| 3 | `repoach doctor` | `ChainsFileError` only | prints `chains[<role>]: <value> (<variable>, invalid: <reason>)`, goes on, exit code as today |

## Behavior

The S3a row of the umbrella's table "State after each slice".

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
  takes effect. No role reads a cwd or project-root `chains.env`;
  the review role emits one deprecation line for it, a `coder` proxy and
  `--role coder` commands none (D7). A `coder` proxy never opens the review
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
- [ ] AC6: migration (D7), review role only. `migrate-config` moves a
  checkout `chains.env`, removes an identical one, refuses a different one
  with exit 2, and `--dry-run` changes nothing. A moved file is `0600`,
  even from a `0664` copy. It runs no git command.
  `tests/unit/test_migrate_chains.py`
- [ ] AC6b: migration while `chains.env` is tracked (D7), real git, a
  temp origin and a clone. After `migrate_chains` moved the tracked
  `chains.env` (identical or modified), the index is unchanged and
  `git status --porcelain` is exactly ` D chains.env`; an origin
  commit that removes `chains.env`, as S4 does, then pulls with exit 0
  and no conflict. A refused migration leaves the clone untouched.
  `tests/integration/test_migrate_chains_tracked_pull.py`
- [ ] AC7c: repository facts, the declared variables. `.env.example`
  declares `REPOACH_CHAINS_FILE`, `REPOACH_CODER_CHAINS_FILE` and
  `REPOACH_PROXY_CHAIN_ROLE`, asserted by the re-targeted test of AC8a.
- [ ] AC7e: the template (D3), a copy of `chains.env` under a template
  header, is tracked, parses with `Chain.parse`, carries exactly the three
  `MODEL_*` keys, and its header says it is a template never read at
  runtime. No resolver returns its path. No assertion compares it with
  another chain file.
  `tests/unit/test_chains_template.py`
- [ ] AC8a: re-targeted pins are green with the assertions of the
  umbrella's D9 table (SP-CHAINS-PER-USER, column After):
  `tests/unit/test_chains_single_source.py`,
  `tests/unit/test_settings_chains_env_precedence.py`,
  `tests/unit/test_proxy_env_residue.py::test_env_files_excludes_foreign_path`,
  `tests/integration/test_chains_audit_cli.py`,
  `tests/integration/test_job_proxy_collision.py`,
  `tests/unit/test_proxy_output_cap_is_not_transport.py`,
  `tests/unit/test_env_example_completeness.py`.
- [ ] AC9: `doctor`, catch site 3, prints one `chains[<role>]:` line per
  role for the present, absent and invalid variable cases, and exits as it
  does today.
  `tests/unit/test_chains_source_required.py`
- [ ] AC10: `scripts/ci_local.sh` is green. With a developer's real
  `~/.config/repoach/chains.env` and an exported `REPOACH_CHAINS_FILE` on
  the host, the suite's outcome is unchanged.
- [ ] AC11: isolation (D11). An unsafe file is one whose owner differs from
  the effective user (`os.geteuid` faked at the OS boundary) or that is
  group- or world-writable. A resolved unsafe file raises `ChainsFileError`
  and is not parsed. The writers, `chains-init` (also with `--force`) and
  `migrate-config` refuse an existing unsafe target with exit 2 and leave
  it byte-identical.
  `tests/unit/test_chains_file_isolation.py`
- [ ] AC13: no `source` of a chain file remains under
  `.github/workflows/` (D5); the review job still sets
  `REPOACH_CHAINS_FILE`, the Coder job `REPOACH_PROXY_CHAIN_ROLE` and
  `REPOACH_CODER_CHAINS_FILE`.
  `tests/unit/test_chains_no_source_in_workflow.py`

## Open Questions

None.
