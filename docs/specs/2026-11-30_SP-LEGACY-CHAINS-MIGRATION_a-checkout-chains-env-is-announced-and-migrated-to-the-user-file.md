---
id: SP-LEGACY-CHAINS-MIGRATION
title: A checkout chains.env is announced and migrated to the user chains file, and doctor shows both chains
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
  - SP-CODER-PROXY-OWN-CHAIN
  - SP-UNIVERSAL-INSTALL
  - SP-PROXY-FIRST-BYTE-DEADLINE
  - SP-CHAIN-STATUS-DIGEST
  - SP-CHAINS-SINGLE-SOURCE
provides_to: []

constraints: {}
---

# A checkout chains.env is announced and moved to the user chains file

## Intent

Amended (0.7, 2026-12-01, review findings): migrating the resolved file
onto itself does nothing.

Amended (0.6, 2026-12-01, review findings): `depends_on` names the
owner of `chains.env`.

Amended (0.5, 2026-12-01, review findings): depends on S3b, the previous
slice.

Amended (0.4, 2026-12-01, review findings): every cited name is declared.

Amended (0.3, 2026-12-01, review findings): the Interface names the
module and owning spec of every signature.

Amended (0.2, 2026-11-30, review findings): scoping sections are this
slice's own, and the unsafe-file predicate is listed.

Slice S3c of SP-CHAINS-PER-USER: the legacy path (D7) and the `doctor`
lines (D8), split from S3a on 2026-11-30. Facts, rationale and history are
in the umbrella. After S3c a user whose checkout still holds `chains.env`
is told so, can move it with one command, and sees both chains in
`doctor`.

## Context

- S3a (SP-USER-CHAINS-FILE-RESOLVER) has merged: no role reads a checkout
  `chains.env`, and `chains.env` is still tracked until S4.

## Decisions

- D1: the user chains file of a role is the one its variable names, else
  its default under `user_config_dir()`; S3a implements it.
- D7: the legacy path is the review role's alone. `migrate-config` gains a
  third step, `migrate_chains`, with the semantics of `migrate_env`:
  when both paths, symlinks followed, are the same file, do nothing;
  `<root>/chains.env` present and user file absent, move it; both present
  and byte-identical, remove the checkout copy; both present and different,
  `MigrationRefusedError`; `--dry-run` prints the step. It never creates
  the Coder chains file. It runs no git command: a tracked copy it moves or
  removes leaves an unstaged deletion (` D chains.env`), and the pull of S4
  succeeds. A checkout `chains.env` that is not the resolved file is
  announced by one deprecation line and never read.
- D8: `repoach doctor` prints one line per role.
- D11: a file is *unsafe* when, symlinks followed, its owner is not the
  effective user or it is writable by group or others. `migrate_chains`
  refuses an existing unsafe user file before writing anything, and the
  moved file is `0600`.

The PR body tells users to run `repoach migrate-config` before pulling S4:
once a checkout pulls the removal, git deletes an unmodified local
`chains.env`, and a modified one blocks the pull.

## Goals

- `migrate-config` moves a checkout `chains.env` to the user chains file
  without losing or overwriting state.
- A review user whose checkout still holds the file is told so.
- `doctor` shows both roles' chains files.

## Non-Goals

- No change to resolution or loading (S3a), or to `chains-init` and the
  writers (S3d).
- No Coder chains file is created or migrated.
- No untracking of `chains.env` (S4).

## Assumptions

- Today's `chains.env` is the chain the reviewers run with.
- `chains.env` stays tracked until S4.

## Interface

`src/repoach/llm_proxy/config/settings.py`, beside S3a's resolver, whose
types it uses:

```python
ChainRole = Literal["review", "coder"]

@dataclass(frozen=True)
class ChainsFileResolution:
    role: ChainRole
    path: Path
    source: Literal["REPOACH_CHAINS_FILE", "REPOACH_CODER_CHAINS_FILE", "xdg"]
    exists: bool

def resolve_chains_path(role: ChainRole) -> ChainsFileResolution: ...
def resolve_chains_file(role: ChainRole) -> ChainsFileResolution: ...
def legacy_chains_file(root: Path, resolution: ChainsFileResolution) -> Path | None: ...
def chains_file_is_unsafe(path: Path) -> bool: ...
```

- `resolve_chains_path` raises `ChainsFileError` only for a relative role
  variable and never tests existence; `migrate_chains` uses it.
- `resolve_chains_file` raises `ChainsFileError` for a variable naming a
  missing file and for an unsafe file, and returns `exists=False` for an
  absent XDG file; `doctor` uses it.
- `chains_file_is_unsafe` (S3a) takes an existing file and is True for
  a foreign owner or group or world write access, symlinks followed;
  `migrate_chains` calls it on an existing user file.
- `legacy_chains_file` returns `None` for `coder`. It only decides the
  deprecation line, printed through `paths.notify_deprecated`: "ignoring
  <root>/chains.env; run 'repoach migrate-config' to move it to
  <user file>". The CLI passes the project root, the proxy `Path.cwd()`.
- Printers: a `review` proxy and each chain command running with role
  `review` (`chains-audit`, `chain-status`, and `autopilot` or
  `regenerate-chains` with `--role review`).

CLI:

- `repoach migrate-config`: third step
  `migrate_chains(root: Path, *, dry_run: bool) -> str`.
- `repoach doctor`: per role
  `chains[<role>]: <path> (<variable|xdg>, <present|absent>)`.

`migrate_chains` lives in `src/repoach/cli/migrate_cmds.py`, next to
`migrate_env` and `MigrationRefusedError`; no spec owns that file, so it
adds no `depends_on` entry.

Catch sites (from the umbrella; library code never catches
`ChainsFileError` or `ChainsUnconfiguredError`):

| # | Site | Catches | Outcome |
|---|------|---------|---------|
| 2 | CLI frontier: `migrate-config` | both | the message as one line, exit 2, no traceback |
| 3 | `repoach doctor` | `ChainsFileError` only | prints `chains[<role>]: <value> (<variable>, invalid: <reason>)`, goes on, exit code as today |

`doctor` calls `resolve_chains_file(role)` for each role. It never calls
`require_chain_source` and never builds proxy `Settings`, so an absent XDG
file is only `absent` for it.

Other names this slice cites (signatures as they stand after it):

```python
class ChainsFileError(ValueError): ...
class ChainsUnconfiguredError(RuntimeError): ...
class Settings(BaseSettings): ...
def require_chain_source(resolution: ChainsFileResolution) -> None: ...
def user_config_dir() -> Path: ...
def notify_deprecated(message: str) -> None: ...
class MigrationRefusedError(RuntimeError): ...
def migrate_env(root: Path, *, dry_run: bool) -> str: ...
def migrate_chains(root: Path, *, dry_run: bool) -> str: ...
def migrate_config(dry_run: bool = False) -> None: ...
```

Modules and owners:

| Names | Module | Owning spec |
|---|---|---|
| `ChainRole`, `ChainsFileResolution`, `ChainsFileError`, `ChainsUnconfiguredError`, `resolve_chains_path`, `resolve_chains_file`, `legacy_chains_file`, `chains_file_is_unsafe`, `require_chain_source`, `Settings` | `src/repoach/llm_proxy/config/settings.py` | SP-PROXY-FIRST-BYTE-DEADLINE |
| `migrate_chains`, `migrate_config`, beside `migrate_env` and `MigrationRefusedError` | `src/repoach/cli/migrate_cmds.py` | unowned |
| `doctor` | `src/repoach/cli/doctor_cmds.py` | unowned |
| `notify_deprecated`, `user_config_dir` | `src/repoach/core/paths.py` | SP-UNIVERSAL-INSTALL |
| proxy entry | `src/repoach/llm_proxy/__main__.py` | unowned |
| `chains-audit`, `autopilot`, `regenerate-chains` | `src/repoach/cli/main.py` | unowned |
| `chain-status` | `src/repoach/cli/chain_status.py` | SP-CHAIN-STATUS-DIGEST |
| the migrated chain file | `chains.env` | SP-CHAINS-SINGLE-SOURCE |

## Behavior

### Nominal

A review user with a checkout `chains.env` sees the deprecation line, runs
`repoach migrate-config`, and the file is then the user chains file.

### Edge cases

- A `coder` proxy or a `--role coder` command prints no line.

### Failure scenarios

- Both files present and different → exit 2, nothing moved.

## Architecture Impact

- Adds dependency: SP-LEGACY-CHAINS-MIGRATION ->
  SP-USER-CHAINS-FILE-RESOLVER (the resolver), SP-CHAINS-INIT-AND-WRITERS
  (the writers' `--role`), SP-CODER-PROXY-OWN-CHAIN (ordering),
  SP-UNIVERSAL-INSTALL
  (`migrate-config`, `doctor`, `notify_deprecated`),
  SP-PROXY-FIRST-BYTE-DEADLINE (`settings.py`), SP-CHAIN-STATUS-DIGEST
  (`cli/chain_status.py`) and SP-CHAINS-SINGLE-SOURCE (the `chains.env` it
  moves).
- New / changed coupling, cycles, or shared state: none.

## Diagram

See the umbrella.

## Acceptance Criteria

- [ ] AC2b: the legacy line (D7). With a cwd or project-root `chains.env`
  that is not the resolved file, a `review` proxy and each review-role
  chain command emit one deprecation line and do not read it; a `coder`
  proxy and `--role coder` commands emit none.
  `tests/unit/test_legacy_chains_deprecation.py`
- [ ] AC6: migration (D7), review role only. `migrate-config` moves a
  checkout `chains.env`, removes an identical one, refuses a different one
  with exit 2, and `--dry-run` changes nothing. A moved file is `0600`,
  even from a `0664` copy. It creates no Coder file and runs no git
  command. With `REPOACH_CHAINS_FILE` naming `<root>/chains.env`,
  directly or through a symlink, it changes nothing and the file stays.
  `tests/unit/test_migrate_chains.py`
- [ ] AC6b: migration while `chains.env` is tracked (D7), real git, a
  temp origin and a clone. After `migrate_chains` moved the tracked
  `chains.env` (identical or modified), the index is unchanged and
  `git status --porcelain` is exactly ` D chains.env`; an origin
  commit that removes `chains.env`, as S4 does, then pulls with exit 0
  and no conflict. A refused migration leaves the clone untouched.
  `tests/integration/test_migrate_chains_tracked_pull.py`
- [ ] AC9: `doctor` (D8), catch site 3, prints one `chains[<role>]:` line
  per role for the present, absent and invalid variable cases, and exits as
  it does today.
  `tests/unit/test_chains_doctor_lines.py`
- [ ] AC11b: isolation (D11). `migrate-config` refuses an existing unsafe
  user file (`os.geteuid` faked at the OS boundary, or group- or
  world-writable) with exit 2 and leaves it byte-identical.
  `tests/unit/test_migrate_chains.py`

## Open Questions

None. The owner answered every question on 2026-11-30 (Approval in
SP-CHAINS-PER-USER).
