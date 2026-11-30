---
id: SP-CHAINS-PER-USER
title: Each user owns their capability chains in a file outside the repository
version: 0.2
status: draft
author: jfaye
created: 2026-11-29
updated: 2026-11-30

owns:
  code:
    - src/repoach/llm_proxy/config/chains.example.env
    - .github/review-chains.env
    - .github/coder-chains.env
  resources: []

depends_on:
  - SP-CHAINS-SINGLE-SOURCE
  - SP-UNIVERSAL-INSTALL
  - SP-CHAINPILOT-APPLY-WRITE
  - SP-MFC-GENERATE
  - SP-CODER-CHAINS-GUARD
  - SP-SUITE-HOST-ISOLATION
provides_to: []

constraints: {}
---

# Each user owns their capability chains in a file outside the repository

## Intent

The capability chains (`MODEL_OPUS`, `MODEL_SONNET`, `MODEL_HAIKU`) are a
user's choice: which providers they hold keys for, which they pay for,
what Chain Autopilot learned on their traffic. Today one tracked
`chains.env` at the repository root imposes repoach's own chains on every
checkout, and every Autopilot write dirties the working tree. After this
spec the chain is a client-side setting owned by each user, in a per-user
file outside any checkout. A user either writes the chain they want by
hand, or runs `repoach chains-init`, which creates the file from a
template. Nothing in the repository, the installed package, a working
directory or a server dictates a user's chain, and no user's chain is
ever read for another user. The repository ships only that template and,
separately, the two chains repoach's own CI runs with: one for the review
job, one for the Coder job. Two users with different chains pull
`develop` and see no diff. A missing chain is refused loudly; nothing
stands in for it.

## Context

Measured at `e24bd88` (`origin/develop`, 2026-11-29).

| # | Fact | Where |
|---|------|-------|
| F1 | `chains.env` is tracked at the root, 113 lines, three keys: `MODEL_OPUS` (l. 90), `MODEL_SONNET` (l. 102), `MODEL_HAIKU` (l. 113). Its header says "To change a chain, even on one machine, edit it HERE." | `chains.env:13-14` |
| F2 | SP-CHAINS-SINGLE-SOURCE NG3 forbids a per-machine chain: "a machine-specific chain is made by editing `chains.env`, the canonical file". It owns `code: [chains.env]` and `format:capability-chains`. | `docs/specs/2026-06-21_SP-CHAINS-SINGLE-SOURCE_chains-env-authoritative.md` |
| F3 | The proxy reads `Path(".env")`, `$FCC_ENV_FILE`, then `Path("chains.env")` last. Both are relative: they resolve against the process working directory, not the repository. | `src/repoach/llm_proxy/config/settings.py:31-51` |
| F4 | `_env_files()` is evaluated once, at import, into `model_config`. | `src/repoach/llm_proxy/config/settings.py:572-576` |
| F5 | When no file defines a tier, the slot is `None` and `RoutingTable.from_settings` routes that tier to the `DEFAULT` chain, `MODEL`, default `nvidia_nim/z-ai/glm4.7`. A missing `chains.env` therefore degrades every tier to one hard-coded model, silently. | `settings.py:291-295`, `src/repoach/llm_proxy/routing/table.py:47-53` |
| F6 | The CLI and agent side never read `chains.env` or the host `.env`. They read `$XDG_CONFIG_HOME/repoach/env`, then `<project>/.repoach.env`. `user_config_dir()` already honours `XDG_CONFIG_HOME` (absolute values only). | `src/repoach/core/config.py:1-16`, `src/repoach/core/paths.py:145-170` |
| F7 | On a tool install (`pipx`, wheel), the proxy run from a foreign project reads *that project's* `chains.env` (F3). The wheel ships no chains file at all. | `pyproject.toml:88-93` |
| F8 | Two writers rewrite the chains file. Both default `--chains-path` to the relative `"chains.env"` and back up to `<name>.bak` beside it: `repoach autopilot` → `apply_chain_rewrite`, and `repoach regenerate-chains` → `write_chains_env`. | `src/repoach/cli/main.py:283-292`, `main.py:385-392`, `src/repoach/review/chain_apply.py:108-150`, `src/repoach/llm_proxy/routing/chain_generate.py:136-159` |
| F9 | If the file is missing, `autopilot` journals in shadow and writes nothing. `regenerate-chains` raises an unhandled `FileNotFoundError`. | `src/repoach/review/chain_loop.py:144`, `src/repoach/llm_proxy/routing/chain_regen.py:414` |
| F10 | `.gitignore` ignores `chains.env.bak` and not `chains.env`. | `.gitignore:57-58` |
| F11 | `auto-review.yml` runs `set -a; source chains.env; set +a` before starting the job proxy, in the review job (l. 531) and the Coder job (l. 1090). The review job's workspace is the **base** ref (l. 195-198), so a PR cannot change its own reviewers' chains. The Coder job's workspace is the **PR branch**, checked out with `fetch-depth: 0` (l. 776-780), so the base branch is reachable there through `git show`. | `.github/workflows/auto-review.yml` |
| F12 | `.github/affected-jobs.toml` lists `chains.env` among the suite's trigger prefixes. | `.github/affected-jobs.toml:53-55` |
| F13 | The Coder jail refuses the exact basename `chains.env` at any depth, plus the `.github/` prefix. | `src/repoach/review/coder_loop.py:86-95`, `coder_loop.py:155` |
| F14 | The suite isolates `XDG_CONFIG_HOME`/`XDG_DATA_HOME` per session (autouse). Pytest runs from the repository root, so any `Settings()` built without `_env_file=None` reads the tracked `chains.env` through F3. `test_chain_status.py` sets `MODEL_*` explicitly "so `chains.env` cannot shadow". | `tests/conftest.py:34-50`, `tests/unit/test_chain_status.py:67` |
| F15 | `repoach migrate-config` already moves legacy checkout state (`.env`, `data/repoach.db`) to the XDG locations. It supports `--dry-run`, and `MigrationRefusedError` (exit 2) refuses any step that would lose or overwrite state. | `src/repoach/cli/migrate_cmds.py:59`, `:90`, `:219`, `:277-298` |
| F16 | `paths.is_tracked(root, path)` wraps `git ls-files --error-unmatch`. | `src/repoach/core/paths.py:445-471` |
| F17 | The deployed proxy unit runs with `WorkingDirectory=@REPOACH_HOME@` and `Restart=on-failure`. The chainpilot unit runs `repoach regenerate-chains` from the same directory. | `deploy/systemd/repoach-llm-proxy.service`, `deploy/systemd/repoach-chainpilot.service` |

Consumers of the name `chains.env` outside `docs/specs/` and `docs/plans/`
(`grep -rln "chains.env"` at `e24bd88`):

- Code that reads or writes it: `llm_proxy/config/settings.py`, `cli/main.py`
  (`autopilot`, `regenerate-chains`, `chains-audit`), `review/coder_loop.py`.
- Operator-facing messages: `llm_proxy/api/runtime.py:49,68`
  ("remove it from chains.env").
- Docstrings only: `review/{chain_apply,chain_plan,chain_loop,chain_rewrite,audit_log}.py`,
  `llm_proxy/routing/{chain_regen,chain_generate,chain,refs}.py`,
  `llm_proxy/providers/thinking_audit.py`, `llm_proxy/api/{model_router,services}.py`,
  `agent_engine/{adapters,agent_loop}.py`, `core/config.py:14`.
- CI and config: `.github/workflows/auto-review.yml`, `.github/affected-jobs.toml`,
  `.gitignore`, `.env.example:4,66-70`, `src/repoach/llm_proxy/config/env.example:20-23`.
- Deploy: `deploy/systemd/{repoach-llm-proxy.service,repoach-chainpilot.service,README.md}`.
- Docs: `README.md:188`, `CLAUDE.md:49`, `docs/getting_started.md:34,129,148-178,331`,
  `docs/llm_proxy_functional_overview.md:32`, `docs/merge_gate.md:363`,
  `docs/chain_autopilot_architecture.md`, `docs/chain_resilience_architecture.md`,
  `docs/model_first_chains_architecture.md`, `docs/tech_debt.md` rows 7, 108, 111.
- Tests: listed in D9.

Starters of the proxy entry that rely on the root `chains.env` through the
working directory without naming it: `scripts/job_proxy.sh:135`
(`nohup "$py" -m repoach.llm_proxy`, run by both CI jobs) and
`tests/integration/test_job_proxy_collision.py:115,131`
(`subprocess.Popen([sys.executable, "-m", "repoach.llm_proxy"], cwd=ROOT)`).

## Decisions

- **D1 — Resolution, per user.** The chain is a client-side setting owned
  by the user who runs the process. The proxy reads exactly one chains
  file, the *user chains file*, chosen from that user's own environment
  by one rule:
  1. `$REPOACH_CHAINS_FILE` when set and non-empty. It must be an
     absolute path to an existing file. A relative value or a missing file
     is refused (`ChainsFileError`). A relative value would bring back the
     working-directory dependence of F3.
  2. Otherwise `user_config_dir() / "chains.env"`, i.e.
     `$XDG_CONFIG_HOME/repoach/chains.env`, default
     `~/.config/repoach/chains.env`. It reuses F6, so a relative
     `XDG_CONFIG_HOME` is ignored as the XDG specification requires.

  The rule picks one path and stops. It is not a chain of fallbacks: an
  explicit `$REPOACH_CHAINS_FILE` that is unusable never falls through to
  the XDG path, and an absent resolved file is refused (D2). No other
  location is ever consulted: not the repository, not the packaged
  template, not the working directory, not a server.

  Resolution runs at each `Settings()` construction, not at import (F4).
  `_env_file=None` still disables every file. Precedence is unchanged
  from SP-CHAINS-SINGLE-SOURCE G1/G3, re-targeted: `.env` <
  `$FCC_ENV_FILE` < user chains file < `os.environ`. A `chains.env` in the
  working directory or the project root is never read.

- **D2 — Absent file: loud refusal, no fallback of any kind** (decided by
  the owner, 2026-11-30, former Q1). The only *chain source* is the
  resolved user chains file. Exported `MODEL_OPUS`/`MODEL_SONNET`/
  `MODEL_HAIKU` still override the file's keys (precedence, D1), but they
  never stand in for a missing file. Without the file:
  - the proxy (`python -m repoach.llm_proxy`) refuses to start. It exits
    with code 2 and prints one line naming the resolved path, the
    `REPOACH_CHAINS_FILE` variable and the command that creates the file
    (`repoach chains-init`);
  - `chains-audit`, `chain-status`, `autopilot` and `regenerate-chains`
    exit 2 with the same line, before any network call;
  - `Settings()` itself still builds (as `core.config.Settings` does
    without a gateway, SP-UNIVERSAL-INSTALL), so `repoach --version`,
    `doctor` and the suite are unaffected.

  Nothing stands in for the missing file: not the template, not a
  tracked file, not exported variables, not the `DEFAULT` chain of F5.
  The reasons:
  1. Today's substitute is already silent and wrong (F5).
  2. Any substitute is someone else's chain. The template heads every
     tier with metered `anthropic/…` hops and `claude_code`: a user
     without those keys would walk dead hops on every request, and a user
     with them would spend money on a chain they never chose. That would
     re-impose the repository's chain, which is what this spec removes.
  3. The owner's rule is "no fallback that hides a failure", and
     SP-CONFIG-ENV-ANCHOR set the precedent by retiring the `:8082`
     fallback.

  The cost is one command, `repoach chains-init`, or writing the file by
  hand. A present file that lacks a tier keeps today's per-tier `DEFAULT`
  routing. That rule is out of scope (NG4).

- **D3 — Template (proposed, Q2 open).** The proposed tracked template is
  `src/repoach/llm_proxy/config/chains.example.env`, next to the proxy's
  `env.example`. It starts as today's `chains.env` values with a header
  saying it is a template, never read at runtime. Its only reader is
  `repoach chains-init`; it is a starting point a user copies, not a
  default anything resolves to. It sits under the package
  and not at the root because both wheel and editable installs then ship
  it with no `force-include` mapping (F7). `repoach chains-init` reads it
  through `importlib.resources`. This deviates from a root-level
  `chains.example.env`; the location awaits the owner's decision (Q2).

- **D4 — `repoach chains-init [--force]`.** This is the automatic way to
  create a user's chain; writing the file by hand is the other, and both
  yield the same thing: a file the user owns. It copies the template
  byte-for-byte to the resolved user chains file of the user who runs it.
  It creates missing parent directories with mode `0700` and the file
  with mode `0600`. If the file exists, it refuses with exit 2. `--force`
  first backs the existing file up to `<file>.bak`. It refuses a target
  that a git repository tracks or that another user owns (D6). It never
  runs implicitly: no other command calls it.

- **D5 — repoach's own CI: two dedicated chains.** CI is a user like any
  other: it gets its chain through `REPOACH_CHAINS_FILE` (D1), never
  through a user's file. Each job has its own tracked file, and neither
  job reads the other's.
  - *Review chain.* `.github/review-chains.env` holds the chains repoach
    reviews itself with (dogfooding config). Its initial content is
    today's `chains.env`, with a header saying what it is and that
    SP-REVIEW-CHAINS-ANTHROPIC-FIRST D1 now applies to it. The review
    job's proxy-start step sets
    `REPOACH_CHAINS_FILE: ${{ github.workspace }}/.github/review-chains.env`
    in its `env:`. The workspace is the base ref (F11), so a PR cannot
    change its reviewers' chain.
  - *Coder chain* (decided by the owner, 2026-11-30, former Q3).
    `.github/coder-chains.env` holds the chain the Coder job fixes PRs
    with. It is separate from every user's chain and from the review
    chain, and is edited on its own. Its initial content is today's
    `chains.env`, with a header saying it is the Coder job's chain only.
    The Coder job's workspace is the PR branch (F11), so the file is read
    from the **base ref**, like the review chain: the proxy-start step
    runs
    `git show "origin/${BASE_REF}:.github/coder-chains.env" > "$RUNNER_TEMP/coder-chains.env"`
    under `set -e`, with `BASE_REF` set from
    `github.event.pull_request.base.ref || 'develop'` (the expression the
    job's other base-ref steps use), and sets
    `REPOACH_CHAINS_FILE: ${{ runner.temp }}/coder-chains.env`. A PR
    therefore cannot change the chain that fixes it.
  - *No fallback.* If the job's file is missing (absent from the base
    ref, `git show` fails), the step fails and the job stops red. The
    Coder job never falls back to `.github/review-chains.env`, to the
    workspace copy, or to a `chains.env`; the review job never falls back
    to anything either. The proxy's own refusal (D2) is the second line.
  - Both steps then run `set -a; source "$REPOACH_CHAINS_FILE"; set +a`
    before `job_proxy.sh start`, so the proxy reads the same file through
    D1 and through the environment.
  - The `.github/` prefix already puts both files in the Coder jail
    (F13).

- **D6 — Writers write the user chains file, never a tracked file.** The
  `autopilot` and `regenerate-chains` `--chains-path` defaults become "the
  resolved user chains file" (D1). Before any write, the CLI refuses with
  exit 2 when:
  - the target does not exist (F9; replaces `regenerate-chains`'
    traceback). This check runs first;
  - the target, resolved with `Path.resolve(strict=True)` so a symlink
    into a checkout is followed, is tracked by the git repository that
    contains it (`paths.is_tracked(resolved.parent, resolved)`, F16);
    this covers `.github/review-chains.env`, `.github/coder-chains.env`
    and the template;
  - the resolved target is owned by another user (D11);
  - the tracking check cannot run: `is_tracked` raises
    `NotARepositoryError` because the `git` executable is missing. The
    guard fails closed rather than writing a file it could not check.

  A resolved target outside any git repository is untracked by
  definition: `git ls-files` exits non-zero there, and the write is
  allowed. That is the default `~/.config/repoach/` case.

  The `.bak` stays `<target>.bak` beside the target, so under
  `~/.config/repoach/` by default. Enforcement lives in the CLI, the only
  production entry of both writers. `apply_chain_rewrite` and
  `write_chains_env` keep their contracts (SP-CHAINPILOT-APPLY-WRITE AC5,
  SP-MFC-GENERATE AC4), and their owners gain no import edge.

- **D7 — Migration of a checkout's `chains.env`.**
  - `repoach migrate-config` gains a third step,
    `migrate_chains(root, dry_run)`, with the semantics of `migrate_env`
    (F15):
    - `<root>/chains.env` present and user file absent: move it.
    - Both present and byte-identical: remove the checkout copy.
    - Both present and different: `MigrationRefusedError`.
    - `--dry-run` prints the step.
  - While a `<project_root>/chains.env` exists that is not the resolved
    file, the proxy and the four CLI commands print one deprecation line
    (`paths.notify_deprecated`): "ignoring <root>/chains.env; run 'repoach
    migrate-config' to move it to <user file>".
  - `/chains.env` is added to `.gitignore`. The tracked file leaves the
    index by `git mv chains.env src/repoach/llm_proxy/config/chains.example.env`
    (history kept).
  - Order matters (S1–S4 below). Once a checkout pulls the rename, git
    deletes an unmodified local `chains.env` (its content survives as the
    template), and a modified one blocks the pull. Either way nothing is
    lost silently: users must run `migrate-config` before pulling S4,
    which the S3 PR body states.

- **D8 — `repoach doctor`** prints one line, `chains: <path>
  (<REPOACH_CHAINS_FILE|xdg>, <present|absent>)`, so a user sees which
  file is live.

- **D9 — Tests that pin today's behaviour, re-targeted with equal or greater
  strength.** No assertion is dropped.

  | Test | Today | After |
  |------|-------|-------|
  | `tests/unit/test_chains_single_source.py::test_chains_env_is_read_last` | `_env_files()[-1] == Path("chains.env")` | `_env_files()[-1]` equals the resolved user chains file, for both D1 branches |
  | `tests/unit/test_chains_single_source.py::test_chains_env_wins_over_dotenv_shadow` | cwd `chains.env` beats cwd `.env` | user file (under the test's `XDG_CONFIG_HOME`) beats `.env` with the same two shadow keys; added assertion: a cwd `chains.env` with a third value is not read |
  | `tests/unit/test_chains_single_source.py` (alias tests) | unchanged | unchanged |
  | `tests/unit/test_settings_chains_env_precedence.py::test_proxy_env_files_reads_chains_env_after_dotenv` | `.env` index < `"chains.env"` index | `.env` index < resolved user file index; added assertion: no relative `chains.env` entry |
  | `tests/unit/test_proxy_env_residue.py::test_env_files_excludes_foreign_path` | `files[-1] == Path("chains.env")`, file written to cwd | `files[-1] ==` resolved file, written via `REPOACH_CHAINS_FILE` in `tmp_path`; foreign-path assertions unchanged |
  | `tests/integration/test_chains_audit_cli.py::test_chains_audit_reports_reasoner_head` | temp `chains.env` + `chdir` | temp file + `REPOACH_CHAINS_FILE`; the three asserts unchanged; new sibling test: no user chains file exits 2 with the D2 line, even with `MODEL_*` exported |
  | `tests/unit/test_routing_chain.py`, `tests/unit/test_routing_refs.py` | parse repo-root `chains.env` | parametrised over the three tracked chain files (template, `.github/review-chains.env`, `.github/coder-chains.env`); same round-trip assertions on each |
  | `tests/unit/test_review_coder_loop.py` (`chains.env` cases) | `chains.env`, `a/b/chains.env` refused | unchanged, plus `chains.example.env`, `.github/review-chains.env` and `.github/coder-chains.env` refused (D10) |
  | `tests/integration/test_job_proxy_collision.py` | proxy started with `cwd=ROOT`, so it reads the root `chains.env` | each `helper_env` sets `REPOACH_CHAINS_FILE` to a file in `tmp_path`; collision assertions unchanged |
  | `tests/unit/test_proxy_output_cap_is_not_transport.py:394` | message says "remove it from chains.env" | message names the resolved user chains file |
  | `tests/unit/test_config.py::test_host_dotenv_and_chains_env_are_never_read` | core never reads a project `chains.env` | unchanged (still true) |
  | `tests/unit/test_env_example_completeness.py` | chain keys excluded as living in `chains.env` | same exclusions, docstring re-targeted; `REPOACH_CHAINS_FILE` asserted declared in `.env.example` |
  | writer suites (`test_chain_apply.py`, `test_chain_loop.py`, `test_chain_regen.py`, `test_chain_generate.py`, `tests/integration/test_chain_regen_freshness.py`) | explicit `tmp_path / "chains.env"` | unchanged: they pass explicit paths |

  `tests/conftest.py::_hermetic_xdg_dirs` also deletes `REPOACH_CHAINS_FILE`,
  so an operator's exported variable cannot leak into the suite.

- **D10 — Coder jail.** `is_path_allowed` also refuses the basename
  `chains.example.env`. `chains.env` stays refused: a stray local copy
  must not be committed by a bot either. Both CI chain files sit under
  `.github/`, already refused (F13).

- **D11 — Multiple users, one host.** The chain belongs to the OS user
  who runs the process, and isolation follows from that:
  - Resolution reads only the running user's own environment
    (`$REPOACH_CHAINS_FILE`, `$XDG_CONFIG_HOME`, `$HOME`). Two users on a
    shared host resolve two different files, under their own homes.
  - A proxy process serves the chain of the user who runs it, and only
    that one. Users on a shared host each run their own proxy (the
    deployed unit is a `systemctl --user` unit, A3). No request header,
    project file or server response selects or supplies a chain.
  - `resolve_chains_file` refuses (`ChainsFileError`) a resolved file
    whose owner is not the effective user (`st_uid != os.geteuid()`), or
    that is writable by group or others. So a `REPOACH_CHAINS_FILE`
    pointing into another user's home is never read, and another user
    cannot plant a chain in yours. The writers (D6) and `chains-init`
    (D4) apply the same ownership check to their target.
  - `chains-init` creates the file `0600` under a `0700` directory (D4),
    so it is not readable by other users either.
  - Nothing in the repository or the package names a user's file:
    `migrate-config` (D7) acts only on the running user's checkout and
    file, and only when that user runs it.

## Goals

- G1: The proxy resolves the user chains file per D1, at construction,
  and never reads a working-directory or project-root `chains.env`.
- G2: Without the user chains file, the proxy and the four chain commands
  refuse with exit 2 and the D2 line, whatever `MODEL_*` is exported.
  Nothing substitutes for the file. `Settings()` still builds.
- G3: `chains-init` seeds the user chains file from the packaged template
  (D3, D4).
- G4: `autopilot` and `regenerate-chains` write the user chains file by
  default, refuse a tracked or absent target, and keep `.bak` beside the
  target (D6).
- G5: The review job reads `.github/review-chains.env` and the Coder job
  reads `.github/coder-chains.env` from the base ref, each through
  `REPOACH_CHAINS_FILE`, with no fallback (D5). No `source chains.env`
  remains in `.github/workflows/`.
- G6: `chains.env` is untracked and ignored; `migrate-config` moves a
  checkout copy (D7).
- G7: Every consumer listed in Context names the new locations. Messages
  and docstrings say "user chains file"; `doctor` shows it (D8).
- G8: Every test in D9 is re-targeted as stated, none weakened.
- G9: On a shared host, each user's processes read only that user's
  chains file; a file owned by another user, or writable by others, is
  refused (D11).

## Non-Goals

- NG1: No change to the `MODEL_*` format (`format:capability-chains` stays
  with SP-CHAINS-SINGLE-SOURCE), to the router, breaker or Autopilot
  decision logic.
- NG2: No change to how `.env` / `$FCC_ENV_FILE` are located. They stay
  relative (F3); a follow-up may anchor them.
- NG3: No change to which ref each CI job checks out as its workspace
  (F11). Only the Coder job's chain moves to the base ref, through its
  own file (D5).
- NG4: No change to per-tier `DEFAULT` routing when a present file lacks
  a tier.
- NG5: Historical specs and plans under `docs/specs/` and `docs/plans/`
  are not rewritten, except the SP-CHAINS-SINGLE-SOURCE amendment note.
- NG6: No multi-profile or per-project chain selection beyond
  `REPOACH_CHAINS_FILE`.

## Assumptions

- A1: `user_config_dir()` is the right home for a user's chains. It is
  already where the user's `env` lives (F6).
- A2: The three `MODEL_*` keys are the whole chain contract (F1). The
  template and the CI file carry exactly them.
- A3: The deployed proxy runs as the owner's user (`systemctl --user`), so
  `~/.config/repoach/chains.env` is the owner's file.
- A4: One proxy process serves one user. A multi-tenant proxy that serves
  several users' chains is not a supported deployment (D11).

## Interface

`src/repoach/llm_proxy/config/settings.py` (no new module, so no new
import edge):

```python
CHAINS_FILE_ENV = "REPOACH_CHAINS_FILE"

class ChainsFileError(ValueError): ...
class ChainsUnconfiguredError(RuntimeError): ...

@dataclass(frozen=True)
class ChainsFileResolution:
    path: Path
    source: Literal["REPOACH_CHAINS_FILE", "xdg"]
    exists: bool

def resolve_chains_file() -> ChainsFileResolution: ...
def require_chain_source(resolution: ChainsFileResolution) -> None: ...
def legacy_chains_file(root: Path, resolution: ChainsFileResolution) -> Path | None: ...
```

- `resolve_chains_file` raises `ChainsFileError` for a relative or missing
  `$REPOACH_CHAINS_FILE`, and for an existing resolved file owned by
  another user or writable by group or others (D11). It never raises for
  an absent XDG file.
- `require_chain_source` raises `ChainsUnconfiguredError` (message = the
  D2 line) when the resolved file is absent. Exported `MODEL_*` values do
  not change that outcome.
- `_env_files()` returns `(.env, [$FCC_ENV_FILE], resolve_chains_file().path)`;
  `Settings` applies it per construction, so an invalid
  `$REPOACH_CHAINS_FILE` raises `ChainsFileError` from `Settings()`.
- Error contract. `ChainsFileError` and `ChainsUnconfiguredError` are
  caught at two places only: the proxy entry
  (`python -m repoach.llm_proxy`) and the CLI frontier (the four chain
  commands, `chains-init`, `migrate-config`). Both print the exception
  message as one line and exit 2, with no traceback. Library code never
  catches them.
- `doctor` calls `resolve_chains_file()` directly and never builds proxy
  `Settings`. On `ChainsFileError` it prints
  `chains: <value> (REPOACH_CHAINS_FILE, invalid: <reason>)` and goes on
  with its other checks, so D2's "doctor is unaffected" holds.
- `legacy_chains_file(root, resolution)` only decides whether to print
  the D7 deprecation line; it never makes a file readable. The CLI passes
  the project root it already resolves for `.repoach.env` (F6). The proxy
  passes `Path.cwd()`, which is the `WorkingDirectory` of the deployed
  unit (F17). That keeps a working-directory dependence, but only for a
  warning: the file read stays `resolution.path` (D1), so F3 is not
  reintroduced.

CLI (`src/repoach/cli/`):
- `repoach chains-init [--force]`: exit 0 seeded, exit 2 refused.
- `repoach autopilot` / `regenerate-chains`: `--chains-path` default
  `None` = resolved user file; exit 2 on a tracked, foreign-owned or
  absent target.
- `repoach chains-audit` / `chain-status`: exit 2 without the user chains
  file.
- `repoach migrate-config`: third step, `migrate_chains`.
- `repoach doctor`: one `chains:` line.

Files:
- `src/repoach/llm_proxy/config/chains.example.env`: tracked template, never read at runtime.
- `.github/review-chains.env`: tracked chain of the CI review job.
- `.github/coder-chains.env`: tracked chain of the CI Coder job, read from
  the base ref.
- `chains.env`: untracked, `/chains.env` ignored.

## Behavior

### Nominal

A user writes `~/.config/repoach/chains.env` by hand, or runs
`repoach chains-init` and edits the result, or lets Autopilot rewrite it
with `--apply`. The proxy, run as that user, reads it at start. `git
status` in every checkout stays clean. Another user on the same host does
the same in their own home and never sees the first user's file. In CI,
the review job exports `REPOACH_CHAINS_FILE` to `.github/review-chains.env`
and the Coder job to the base ref's `.github/coder-chains.env`.

### Edge cases

- `REPOACH_CHAINS_FILE` relative → `ChainsFileError` at `Settings()`;
  the proxy and CLI exit 2; `doctor` reports it as invalid.
- `REPOACH_CHAINS_FILE` set to a missing file → same. An explicit choice
  never falls through to XDG.
- `XDG_CONFIG_HOME` relative → ignored, `~/.config` used (F6).
- `MODEL_OPUS` exported, no file → no source; the proxy exits 2 with the
  D2 line.
- `REPOACH_CHAINS_FILE` pointing at a file another user owns, or a file
  writable by group or others → `ChainsFileError`, exit 2, file not
  read.
- `.github/coder-chains.env` absent from the base ref → the Coder job's
  proxy-start step fails; the review chain is not used in its place.
- Checkout still holds `chains.env` → deprecation line, file not read.
- `--chains-path` pointing at a tracked file, directly or through a
  symlink → exit 2, file untouched, no `.bak`.
- `git` executable missing → the writers exit 2 (fail closed), file
  untouched.
- `--chains-path` pointing at an untracked file inside a checkout →
  allowed (explicit user choice). Its `.bak` goes beside it, and only the
  root `chains.env.bak` is ignored, unchanged.

### Failure scenarios

- No user chains file → proxy exits 2 with the D2 line. S3 adds
  `RestartPreventExitStatus=2` to the proxy unit, so systemd does not
  loop on a configuration error.
- `migrate-config` with both files present and different → exit 2,
  nothing moved.
- Write fails mid-way → unchanged atomic semantics of the writers
  (SP-CHAINPILOT-APPLY-WRITE, SP-MFC-GENERATE).

## Delivery slices

Ordered. Each slice is one PR, and each leaves CI green.

- S1 — add `.github/review-chains.env` and `.github/coder-chains.env`,
  each a copy of `chains.env` with its own header. No workflow change,
  because both jobs read these files from the base ref (D5) and base must
  hold them first. From S1 until S4 merges, `chains.env` and
  `.github/review-chains.env` carry the same `MODEL_*` values: a review
  chain change in that window edits both files in the same PR. The Coder
  file is not read until S2; from S2 on it is edited independently and is
  not synced with either. The template needs no sync, since S4 creates it
  by `git mv` from `chains.env`.
- S2 — `auto-review.yml` switches the review job to
  `.github/review-chains.env` and the Coder job to the base ref's
  `.github/coder-chains.env`, both through `REPOACH_CHAINS_FILE` (D5),
  plus `.github/affected-jobs.toml` (both files listed). Needs the
  owner's approval (workflow change).
- S3 — resolver, fail-loud with no substitute, ownership and mode checks
  (D11), `chains-init`, writer defaults with the tracked and foreign-owner
  refusals, `migrate_chains`, deprecation line, `doctor` line, conftest
  `delenv`, proxy unit `RestartPreventExitStatus=2`, and the D9 re-targets
  that do not depend on the rename (including
  `test_job_proxy_collision.py`). `chains.env` stays tracked but is no
  longer read; the PR body tells users to run `repoach migrate-config`
  before pulling S4.
- S4 — `git mv chains.env src/repoach/llm_proxy/config/chains.example.env`,
  header rewrite, a check that the template and
  `.github/review-chains.env` carry identical `MODEL_*` values at S4's
  base (any drift is fixed in the CI file within S4), `/chains.env` in `.gitignore`, Coder jail (D10),
  `test_routing_*` re-targets, docs and docstrings (G7). In the same PR,
  SP-CHAINS-SINGLE-SOURCE `owns.code` drops `chains.env`.

## Architecture Impact

- Adds dependency: SP-CHAINS-PER-USER -> SP-CHAINS-SINGLE-SOURCE (it
  consumes `format:capability-chains` and amends that spec's NG3).
- Adds dependency: SP-CHAINS-PER-USER -> SP-UNIVERSAL-INSTALL
  (`user_config_dir`, `is_tracked`, `notify_deprecated`, `migrate-config`,
  `doctor`).
- Adds dependency: SP-CHAINS-PER-USER -> SP-CHAINPILOT-APPLY-WRITE and
  SP-MFC-GENERATE (it redirects their write target at the CLI; their
  contracts are unchanged).
- Adds dependency: SP-CHAINS-PER-USER -> SP-CODER-CHAINS-GUARD (extends
  the jail to the template; the two CI chain files are already under
  `.github/`).
- Adds dependency: SP-CHAINS-PER-USER -> SP-SUITE-HOST-ISOLATION. That
  spec makes the suite independent of host facts, and its context cites
  the tracked chain heads (#321). After this spec the suite reads no
  user's chains at all: XDG is already isolated (F14) and
  `REPOACH_CHAINS_FILE` is deleted. Running pytest from the root no
  longer picks up a chains file through the cwd (F3, F14). Tests needing
  concrete heads pin them, as its G3 does.
- New / changed coupling: `settings.py` (owned by
  SP-PROXY-FIRST-BYTE-DEADLINE) gains the resolver functions. That keeps
  the import graph unchanged. The CLI (frontier) imports them.
- Interactions:
  - SP-REVIEW-CHAINS-ANTHROPIC-FIRST D1/G1 now constrain
    `.github/review-chains.env`, not a root file. They do not constrain
    `.github/coder-chains.env`, which starts from the same values but is
    the Coder job's own setting.
  - SP-BYO-PROVIDERS ("a third party still authors their own
    `chains.env`") becomes the default path.

## Diagram

```mermaid
flowchart TD
    A[REPOACH_CHAINS_FILE absolute] -->|set| R[resolve_chains_file]
    X[XDG_CONFIG_HOME/repoach/chains.env] -->|else| R
    R -->|file exists, owned by the user| P[proxy Settings: .env < chains file < os.environ]
    R -->|file absent| E[exit 2: run repoach chains-init, no fallback]
    R -->|other owner or group/world-writable| F[exit 2: ChainsFileError]
    I[repoach chains-init] -->|copies template, 0600| X
    W[autopilot / regenerate-chains] -->|untracked, own target only, .bak beside| X
    C[CI review job: .github/review-chains.env at base] -->|REPOACH_CHAINS_FILE| A
    K[CI Coder job: base ref .github/coder-chains.env via git show] -->|REPOACH_CHAINS_FILE| A
```

## Acceptance Criteria

- [ ] AC1 (two users, no diff): two clones of one origin pull `develop`.
  User A and user B each get a distinct `XDG_CONFIG_HOME`, run
  `chains-init`, then write different chains through the `autopilot`
  write path with `--apply`. Afterwards each user's
  `Settings().model_opus` is their own value, `git status --porcelain` is
  empty in both clones, `git diff origin/develop` is empty, and each
  `.bak` sits beside its user's file, outside the clones. Neither
  user's file is opened while resolving or writing the other's.
  `tests/integration/test_chains_per_user_two_users.py`
- [ ] AC2: resolution (D1). Absolute `REPOACH_CHAINS_FILE` wins. Relative
  and missing values raise `ChainsFileError`. `XDG_CONFIG_HOME` is
  honoured and a relative one is ignored. A change of either variable
  after import takes effect. A cwd or project-root `chains.env` is not
  read and emits one deprecation line. Precedence is `.env` < chains file
  < `os.environ`.
  `tests/unit/test_chains_file_resolution.py`
- [ ] AC3: absent file (D2). The proxy entry exits 2 with the line
  naming the path, `REPOACH_CHAINS_FILE` and `repoach chains-init`;
  `chains-audit`, `chain-status`, `autopilot` and `regenerate-chains` do
  the same; with all three `MODEL_*` exported and no file, the proxy
  entry still exits 2; no template or `DEFAULT` chain is loaded in that
  case; `Settings()` builds without the file.
  `tests/unit/test_chains_source_required.py`
- [ ] AC4: `chains-init` writes the packaged template byte-for-byte,
  refuses an existing file with exit 2, and with `--force` backs up to
  `.bak`. The created file has mode `0600` and a created directory
  `0700`. The template is reachable through `importlib.resources`.
  `tests/unit/test_chains_init_cmd.py`
- [ ] AC5: writers (D6). The default target is the resolved user file. A
  tracked target in a temp git repo exits 2 with the file byte-identical
  and no `.bak`, and so does a symlink outside the repo pointing at it.
  With no `git` on `PATH` the write exits 2. An absent target exits 2
  with no traceback. A successful
  `--apply` leaves `.bak` beside the target.
  `tests/unit/test_chains_writers_target_user_file.py`
- [ ] AC6: migration (D7). `migrate-config` moves a checkout `chains.env`,
  removes an identical one, refuses a different one with exit 2, and
  `--dry-run` changes nothing.
  `tests/unit/test_migrate_chains.py`
- [ ] AC7: repository facts. `git ls-files chains.env` is empty and
  `git check-ignore -q chains.env` succeeds. The template and
  `.github/review-chains.env` are tracked, parse with `Chain.parse`, and
  carry exactly the three `MODEL_*` keys, and so does
  `.github/coder-chains.env`. No `source chains.env` remains under
  `.github/workflows/`. The review job's proxy-start step sets
  `REPOACH_CHAINS_FILE` to `.github/review-chains.env`; the Coder job's
  sets it to a `runner.temp` file produced by `git show` of
  `.github/coder-chains.env` from the base ref, and names neither
  `review-chains.env` nor `chains.env`. `.github/affected-jobs.toml` lists
  both CI chain files and not `chains.env`. `.env.example` declares
  `REPOACH_CHAINS_FILE`.
  `tests/unit/test_chains_per_user_tracking.py`
- [ ] AC8: re-targeted pins (D9) are green with the stated assertions:
  `tests/unit/test_chains_single_source.py`,
  `tests/unit/test_settings_chains_env_precedence.py`,
  `tests/unit/test_proxy_env_residue.py::test_env_files_excludes_foreign_path`,
  `tests/integration/test_chains_audit_cli.py`,
  `tests/unit/test_routing_chain.py`, `tests/unit/test_routing_refs.py`,
  `tests/unit/test_review_coder_loop.py`,
  `tests/integration/test_job_proxy_collision.py`,
  `tests/unit/test_proxy_output_cap_is_not_transport.py`,
  `tests/unit/test_env_example_completeness.py`.
- [ ] AC9: `doctor` prints the `chains:` line for the present, absent
  and invalid `REPOACH_CHAINS_FILE` cases, and exits as it does today. `tests/unit/test_chains_source_required.py`
- [ ] AC10: `scripts/ci_local.sh` is green. With a developer's real
  `~/.config/repoach/chains.env` and an exported `REPOACH_CHAINS_FILE` on
  the host, the suite's outcome is unchanged.
- [ ] AC11: isolation (D11). A resolved file whose owner differs from the
  effective user (`os.geteuid` faked at the OS boundary) raises
  `ChainsFileError` and is not parsed; so does a group- or
  world-writable file; the writers and `chains-init` refuse such a
  target with exit 2 and leave it byte-identical.
  `tests/unit/test_chains_file_isolation.py`

## Open Questions

- Q2 (awaiting the owner): confirm D3, the template at
  `src/repoach/llm_proxy/config/chains.example.env` (packaged with no
  mapping) rather than a root `chains.example.env` plus a wheel
  `force-include` that editable installs do not honour. The package
  location stays the proposal until the owner decides.

Decided by the owner on 2026-11-30:
- Q1: a missing chains file is a loud refusal with exit 2 and no fallback
  of any kind; the chain is each user's client-side setting (D1, D2,
  D11).
- Q3: the Coder job gets its own chain, `.github/coder-chains.env`, read
  from the base ref, separate from users' chains and from the review
  chain, with no fallback (D5).
