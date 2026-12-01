---
id: SP-CHAINS-INIT-AND-WRITERS
title: chains-init composes a user's chains from a packaged template, and the writers rewrite only the user chains file
version: "0.5"
status: proposed
author: jfaye
created: 2026-11-30
updated: 2026-12-01

owns:
  code:
    - src/repoach/llm_proxy/config/chains.example.env
  resources: []

depends_on:
  - SP-USER-CHAINS-FILE-RESOLVER
  - SP-UNIVERSAL-INSTALL
  - SP-CHAINPILOT-APPLY-WRITE
  - SP-MFC-GENERATE
  - SP-PROXY-FIRST-BYTE-DEADLINE
  - SP-CHAINS-SINGLE-SOURCE
provides_to: []

constraints: {}
---

# chains-init and the writers target the user's own chains file

## Intent

Amended (0.5, 2026-12-01, review findings): `depends_on` names the
owner of `chains.env`.

Amended (0.4, 2026-12-01, review findings): every cited name is declared.

Amended (0.3, 2026-12-01, review findings): the writer commands build
their settings for their own `--role` (D1).

Amended (0.2, 2026-12-01, review findings): the Interface names the
module and owning spec of every signature.

Slice S3d of SP-CHAINS-PER-USER: the write path. It was part of slice S3a
until S3a was split on 2026-11-30. Facts, rationale and history are in the
umbrella.

## Context

- S3a (SP-USER-CHAINS-FILE-RESOLVER) has merged: the resolver, its errors
  and `chains_file_is_unsafe` exist, and no role reads a checkout
  `chains.env`.

## Decisions

- D1 (the CLI part): `autopilot` and `regenerate-chains` build their proxy
  `Settings` only through `settings_for_role(role)` with their `--role`,
  then call `require_chain_source` for that role. They never read
  `$REPOACH_PROXY_CHAIN_ROLE`.
- D3: S3d creates and owns the template
  `src/repoach/llm_proxy/config/chains.example.env`, a copy of
  `chains.env` under a template header. Only `chains-init` reads it, through
  `importlib.resources`; it is never loaded as a chain.
- D4: `chains-init` copies the template to the user chains files (AC4). It
  never runs implicitly, except from the future `repoach onboard`.
- D6: `autopilot` and `regenerate-chains` take `--role`, write the user
  file of that role by default, and refuse a bad target (AC5). Write guards
  live in the CLI only. `apply_chain_rewrite` and `write_chains_env` resolve
  nothing and gain no import of `llm_proxy.config.settings`; only the staged
  file's mode changes. A target outside any git repository is untracked, and
  the write is allowed.
- D11: the CLI calls `chains_file_is_unsafe` on an existing target before
  writing anything. A successful write never leaves an unsafe file:
  `write_chains_env` gives its staged file the target's mode, as
  `apply_chain_rewrite` does.

The PR body tells users that `repoach chains-init` now composes the user
chains files.

## Goals

- A user composes either or both chains files with one command.
- A writer changes only the user's own chains file, never a tracked one.

## Non-Goals

- No change to resolution, loading or their refusals (S3a).
- No migration, deprecation line or `doctor` line (S3c).
- No change to the Autopilot or generation decision logic.
- No untracking of `chains.env` (S4).

## Assumptions

- The user config directory is writable by the user who runs the command.

## Interface

Used from `src/repoach/llm_proxy/config/settings.py` (S3a):

```python
ChainRole = Literal["review", "coder"]

class ChainsFileError(ValueError): ...
class ChainsUnconfiguredError(RuntimeError): ...

@dataclass(frozen=True)
class ChainsFileResolution:
    role: ChainRole
    path: Path
    source: Literal["REPOACH_CHAINS_FILE", "REPOACH_CODER_CHAINS_FILE", "xdg"]
    exists: bool

def resolve_chains_file(role: ChainRole) -> ChainsFileResolution: ...
def resolve_chains_path(role: ChainRole) -> ChainsFileResolution: ...
def chains_file_is_unsafe(path: Path) -> bool: ...
def require_chain_source(resolution: ChainsFileResolution) -> None: ...
def settings_for_role(role: ChainRole) -> Settings: ...
```

`resolve_chains_path` returns the role's target (`.path`) without testing
existence and raises `ChainsFileError` only for a relative role variable.
`settings_for_role(role)` builds proxy `Settings` on that role's user
chains file, ignoring `$REPOACH_PROXY_CHAIN_ROLE`.
`require_chain_source` takes the resolution that
`resolve_chains_file(role)` returns and raises
`ChainsUnconfiguredError` when its `exists` is false.
`resolve_chains_file` raises `ChainsFileError` for a variable naming a
missing file and for an unsafe file, and returns `exists=False` for an
absent XDG file.
`chains_file_is_unsafe` takes an existing file and is True for a foreign
owner or group or world write access, symlinks followed.

`write_chains_env` keeps its signature (below); only its staged-file mode
changes.

CLI:

- `repoach chains-init [--role review|coder] [--force]`: exit 0 composed,
  exit 2 refused.
- `repoach autopilot` / `regenerate-chains`: `--role` default `review`,
  `--chains-path` default `None` (resolved user file of that role).

Catch sites (from the umbrella; library code never catches the errors):

| # | Site | Catches | Outcome |
|---|------|---------|---------|
| 2 | CLI frontier: `chains-init`, `autopilot`, `regenerate-chains` | `ChainsFileError` and `ChainsUnconfiguredError` | the message as one line, exit 2, no traceback |

Other names this slice cites (signatures as they stand after it):

```python
class Settings(BaseSettings): ...
class NotARepositoryError(RuntimeError): ...
def is_tracked(root: Path, path: Path) -> bool: ...
def write_chains_env(new_content: str, chains_path: Path, *, enabled: bool) -> bool: ...
def apply_chain_rewrite(
    plan, mutations, *, db_path: Path, chains_path: Path, recorded_at: datetime,
    enabled: bool = False,
): ...
class Chain(BaseModel):
    @classmethod
    def parse(cls, spec: str) -> Chain: ...
```

Modules and owners:

| Names | Module | Owning spec |
|---|---|---|
| `ChainRole`, `ChainsFileError`, `ChainsFileResolution`, `resolve_chains_path`, `chains_file_is_unsafe`, `require_chain_source`, `settings_for_role` | `src/repoach/llm_proxy/config/settings.py` | SP-PROXY-FIRST-BYTE-DEADLINE |
| `write_chains_env` | `src/repoach/llm_proxy/routing/chain_generate.py` | SP-MFC-GENERATE |
| `apply_chain_rewrite` | `src/repoach/review/chain_apply.py` | SP-CHAINPILOT-APPLY-WRITE |
| `is_tracked`, `NotARepositoryError` | `src/repoach/core/paths.py` | SP-UNIVERSAL-INSTALL |
| `chains-init` (new, beside the other chain commands), `autopilot`, `regenerate-chains` | `src/repoach/cli/main.py` | unowned |
| the template | `src/repoach/llm_proxy/config/chains.example.env` | this spec |
| the copied chain file and its format | `chains.env` | SP-CHAINS-SINGLE-SOURCE |
| `Chain.parse` | `src/repoach/llm_proxy/routing/chain.py` | unowned |
| `Settings` | `src/repoach/llm_proxy/config/settings.py` | SP-PROXY-FIRST-BYTE-DEADLINE |
| `ChainsUnconfiguredError`, `resolve_chains_file` | `src/repoach/llm_proxy/config/settings.py` | SP-PROXY-FIRST-BYTE-DEADLINE |

## Behavior

### Nominal

A user runs `repoach chains-init`, edits the two files or lets
`autopilot --apply` rewrite them, and every checkout stays clean.

### Edge cases

- `--chains-path` naming an untracked file inside a checkout is allowed.

### Failure scenarios

- A refused write leaves the target byte-identical and creates no `.bak`.

## Architecture Impact

- Adds dependency: SP-CHAINS-INIT-AND-WRITERS ->
  SP-PROXY-FIRST-BYTE-DEADLINE (`settings.py`, called),
  SP-USER-CHAINS-FILE-RESOLVER (resolver and predicate),
  SP-UNIVERSAL-INSTALL (`is_tracked`), SP-CHAINPILOT-APPLY-WRITE and
  SP-MFC-GENERATE (it redirects their write target at the CLI; their
  contracts are unchanged) and SP-CHAINS-SINGLE-SOURCE (the template
  copies `chains.env`, in its format).
- New / changed coupling: none beyond the CLI calling the predicate.

## Diagram

See the umbrella.

## Acceptance Criteria

- [ ] AC1: users A and B, on two clones of one origin with distinct
  `XDG_CONFIG_HOME`s, run `chains-init`, then write different chains with
  `autopilot --apply`. Each `Settings().model_opus` is that user's value,
  both clones stay clean (`git status --porcelain` and
  `git diff origin/develop` empty), each `.bak` sits beside its user's file,
  and neither file is opened while resolving or writing the other's.
  `tests/integration/test_chains_per_user_two_users.py`
- [ ] AC4: `chains-init` (D4) resolves the target with
  `resolve_chains_path`, so a role variable may name a new file. It writes
  the packaged template byte-for-byte to both roles' files, or to one with
  `--role`. With one selected file existing it exits 2 and writes neither;
  with `--force` it backs each existing file up to `.bak`. A git-tracked
  target exits 2, untouched. Files are `0600`, created directories `0700`.
  The template is reachable through `importlib.resources`. No other command
  calls `chains-init`.
  `tests/unit/test_chains_init_cmd.py`
- [ ] AC5: writers (D1, D6). Each command builds its `Settings` through
  `settings_for_role` with its `--role`: with `--role coder` it loads the
  Coder file, and an exported `REPOACH_PROXY_CHAIN_ROLE` naming the other
  role changes nothing. The default target is the resolved user file of
  `--role`; the other role's file stays byte-identical. Among the write
  guards an absent target is checked first and exits 2 with no traceback. A template target exits 2. A
  tracked target in a temp git repo exits 2 with the file byte-identical and
  no `.bak`, and so does a symlink outside the repo pointing at it. With no
  `git` on `PATH` the write exits 2. A successful `--apply` leaves `.bak`
  beside the target and, even under umask 002, keeps the target's mode.
  `tests/unit/test_chains_writers_target_user_file.py`
- [ ] AC7e: the template (D3), a copy of `chains.env` under a template
  header, is tracked, parses with `Chain.parse`, carries exactly the three
  `MODEL_*` keys, and its header says it is a template never read at
  runtime. No resolver returns its path. No assertion compares it with
  another chain file.
  `tests/unit/test_chains_template.py`
- [ ] AC11c: isolation (D11). The writers and `chains-init` (also with
  `--force`) refuse an existing unsafe target with exit 2 and leave it
  byte-identical.
  `tests/unit/test_chains_writers_unsafe_target.py`

## Open Questions

None. The owner answered every question on 2026-11-30 (Approval in
SP-CHAINS-PER-USER).
