---
id: SP-CHAINS-PER-USER
title: Each user owns their capability chains in a file outside the repository
version: 0.3
status: approved
author: jfaye
created: 2026-11-29
updated: 2026-11-30

owns:
  code:
    - src/repoach/llm_proxy/config/chains.example.env
    - .github/review-chains.env
    - .github/coder-chains.env
    - deploy/systemd/repoach-llm-proxy-coder.service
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
spec the chains are a client-side setting owned by each user, in per-user
files outside any checkout. Each user owns two chains, resolved the same
way and never mixed: the *review chain*, used by the reviewers, and the
*Coder chain*, used by the Coder. For each one, a user either writes the
chain they want by hand, or runs `repoach chains-init`, which composes it
from a template. Nothing in the repository, the installed package, a
working directory or a server dictates a user's chain, and no user's
chain is ever read for another user. A missing chain is refused loudly;
nothing stands in for it, and the review chain never stands in for the
Coder chain. repoach's own CI is one more user: its two chains are
provided the same way, and happen to be tracked files under `.github/`
read from the base ref. The repository ships nothing else but the
template, which is never read as a chain. Two users with different
chains pull `develop` and see no diff.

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

- **D1 — Resolution, per user and per role.** A chain is a client-side
  setting owned by the user who runs the process. Each user has two
  chains, one per *role*, each in its own file with the same
  `MODEL_*` format:

  | Role | Used by | Variable | Default file |
  |------|---------|----------|--------------|
  | `review` | the reviewers, `chains-audit`, `chain-status` | `$REPOACH_CHAINS_FILE` | `user_config_dir() / "chains.env"` |
  | `coder` | the Coder (`repoach review fix`, CI Coder job) | `$REPOACH_CODER_CHAINS_FILE` | `user_config_dir() / "coder-chains.env"` |

  A proxy process serves exactly one role, chosen at start by
  `$REPOACH_PROXY_CHAIN_ROLE` (`review` or `coder`; unset means
  `review`; any other value is refused with `ChainsFileError`). It reads
  exactly one chains file, the *user chains file* of that role, chosen
  from the running user's own environment by one rule:
  1. The role's variable when set and non-empty. It must be an
     absolute path. A relative value is refused (`ChainsFileError`); it
     would bring back the working-directory dependence of F3. Path
     resolution does not test existence: that belongs to loading, below.
  2. Otherwise the role's default file under `user_config_dir()`, i.e.
     `$XDG_CONFIG_HOME/repoach/`, default `~/.config/repoach/`. It reuses
     F6, so a relative `XDG_CONFIG_HOME` is ignored as the XDG
     specification requires.

  The two roles never cross: a `coder` proxy never reads the review
  file, and a `review` proxy never reads the Coder file. The Coder
  reaches a `coder` proxy through its own gateway URL,
  `$REPOACH_CODER_LLM_PROXY_BASE_URL` (D12), never through the reviewers'
  `$REPOACH_LLM_PROXY_BASE_URL`.

  Resolution has two steps. *Path resolution* applies the rule above and
  returns the target path, with no existence check, so that `chains-init`
  and the writers can name a file that does not exist yet. *Loading*
  resolves the path, then refuses (`ChainsFileError`, exit 2, no
  fallback) a file that is missing or fails D11. The proxy and the Coder
  load; `chains-init` and the writers only resolve the path. Both steps
  apply to each role, the Coder chain included.

  For each role, the rule picks one path and stops. It is not a chain of fallbacks: an
  explicit `$REPOACH_CHAINS_FILE` that is unusable never falls through to
  the XDG path, and an absent resolved file is refused (D2). No other
  location is ever consulted: not the repository, not the packaged
  template, not the working directory, not a server.

  Resolution runs at each `Settings()` construction, not at import (F4).
  The rest of this spec says "user chains file" for either role; every
  rule applies to both.
  `_env_file=None` still disables every file. Precedence is unchanged
  from SP-CHAINS-SINGLE-SOURCE G1/G3, re-targeted: `.env` <
  `$FCC_ENV_FILE` < user chains file < `os.environ`. A `chains.env` in the
  working directory or the project root is never read.

- **D2 — Absent file: loud refusal, no fallback of any kind** (decided by
  the owner, 2026-11-30, Q1). For each role, the only *chain source* is
  that role's resolved user chains file. Exported `MODEL_OPUS`/`MODEL_SONNET`/
  `MODEL_HAIKU` still override the file's keys (precedence, D1), but they
  never stand in for a missing file. Without the file:
  - the proxy (`python -m repoach.llm_proxy`) refuses to start. It exits
    with code 2 and prints one line naming the role, the resolved path,
    the role's variable and the command that creates the file
    (`repoach chains-init --role <role>`);
  - `chains-audit`, `chain-status`, `autopilot` and `regenerate-chains`
    exit 2 with the same line, before any network call;
  - `Settings()` itself still builds (as `core.config.Settings` does
    without a gateway, SP-UNIVERSAL-INSTALL), so `repoach --version`,
    `doctor` and the suite are unaffected.

  - the Coder (`repoach review fix`) refuses with the same exit 2 when
    `$REPOACH_CODER_LLM_PROXY_BASE_URL` is unset, and its `coder` proxy
    refuses to start without the Coder chains file;

  Nothing stands in for the missing file: not the template, not a
  tracked file, not exported variables, not the `DEFAULT` chain of F5,
  and not the other role's file.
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

- **D3 — Template** (decided by the owner, 2026-11-30, Q2). The tracked
  template is `src/repoach/llm_proxy/config/chains.example.env`, in the
  package config directory, next to the proxy's `env.example`. It is
  only an example that shows a user how to compose a chain, for either
  role. It starts as today's `chains.env` values with a header saying it
  is a template, never read at runtime. It is never resolved, read or
  loaded as a chain, and is never a fallback. Its only reader is
  `repoach chains-init`, which may copy it; a user may also read it to
  write their own file by hand. Being under the package, both wheel and
  editable installs ship it with no `force-include` mapping (F7).
  `repoach chains-init` reads it through `importlib.resources`.

- **D4 — `repoach chains-init [--role review|coder] [--force]`.** This is
  the automatic way to compose a user's chains; writing a file by hand is
  the other, and both yield the same thing: a file the user owns. Without
  `--role` it composes both roles; with it, only that role. For each
  selected role it copies the template byte-for-byte to that role's
  user chains file path of the user who runs it, obtained by path
  resolution (D1), so the file need not exist. It creates missing
  parent directories with mode `0700` and each file with mode `0600`.
  If a selected file exists, it refuses with exit 2 before writing
  anything, so it never composes one role and refuses the other.
  `--force` first backs each existing selected file up to `<file>.bak`.
  It refuses a target that a git repository tracks or that another user
  owns (D6). It never runs implicitly: no other command calls it, and no
  refusal of D2 runs it on the user's behalf.

- **D5 — repoach's own CI is one more user.** The CI runner gets its two
  chains exactly as any user does (D1): through the role variables, never
  through another user's file. Its chains happen to be tracked under
  `.github/`, because the runner has no home of its own that survives a
  job; they are the CI user's chains, not chains the repository imposes on
  anyone, and no other user's process reads them.
  - *CI review chain.* `.github/review-chains.env` is the chain the CI
    user reviews with. Its initial content is today's `chains.env`, with
    a header saying it is the CI user's review chain and that
    SP-REVIEW-CHAINS-ANTHROPIC-FIRST D1 now applies to it. The review
    job's proxy-start step sets
    `REPOACH_CHAINS_FILE: ${{ github.workspace }}/.github/review-chains.env`
    in its `env:`. The workspace is the base ref (F11), so a PR cannot
    change its reviewers' chain.
  - *CI Coder chain* (decided by the owner, 2026-11-30, Q3).
    `.github/coder-chains.env` is the chain the CI user's Coder fixes PRs
    with, the CI counterpart of a user's `coder-chains.env`. It is
    separate from the CI review chain and edited on its own. Its initial
    content is today's `chains.env`, with a header saying it is the CI
    user's Coder chain only. The Coder job's workspace is the PR branch
    (F11), so the file is read from the **base ref**: the proxy-start step
    runs
    `git show "origin/${BASE_REF}:.github/coder-chains.env" > "$RUNNER_TEMP/coder-chains.env"`
    under `set -e`, with `BASE_REF` set from
    `github.event.pull_request.base.ref || 'develop'` (the expression the
    job's other base-ref steps use), and sets
    `REPOACH_PROXY_CHAIN_ROLE: coder` and
    `REPOACH_CODER_CHAINS_FILE: ${{ runner.temp }}/coder-chains.env`. A
    PR therefore cannot change the chain that fixes it. `job_proxy.sh`
    then exports `REPOACH_CODER_LLM_PROXY_BASE_URL` for the Coder step
    (D12).
  - *No fallback.* If the job's file is missing (absent from the base
    ref, `git show` fails), the step fails and the job stops red. The
    Coder job never falls back to `.github/review-chains.env`, to the
    workspace copy, or to a `chains.env`; the review job never falls back
    to anything either. The proxy's own refusal (D2) is the second line.
  - Until S3 lands, both steps also run
    `set -a; source "<the job's chain file>"; set +a` before
    `job_proxy.sh start`, so the proxy gets the same chain through the
    environment; the role variables are inert until then.
  - The `.github/` prefix already puts both files in the Coder jail
    (F13).

- **D6 — Writers write the user chains file, never a tracked file.** The
  `autopilot` and `regenerate-chains` commands gain
  `--role review|coder` (default `review`), and their `--chains-path`
  default becomes "the resolved user chains file of that role" (D1). A
  writer never touches the other role's file unless `--chains-path`
  names it explicitly. Before any write, the CLI refuses with
  exit 2 when:
  - the target does not exist (F9; replaces `regenerate-chains`'
    traceback). This check runs first;
  - the target, resolved with `Path.resolve(strict=True)` so a symlink
    into a checkout is followed, is tracked by the git repository that
    contains it (`paths.is_tracked(resolved.parent, resolved)`, F16);
    this covers `.github/review-chains.env`, `.github/coder-chains.env`
    and the template;
  - the resolved target is owned by another user (D11);
  - the target is the template, whatever its path (D3);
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
    - It acts on the review role only: today's `chains.env` is the chain
      the reviewers run with. It never creates the Coder chains file,
      which the user composes by hand or with `chains-init --role coder`
      (D4).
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

- **D8 — `repoach doctor`** prints one line per role,
  `chains[<role>]: <path> (<variable|xdg>, <present|absent>)`, so a user
  sees which files are live.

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
  | `tests/unit/test_routing_chain.py`, `tests/unit/test_routing_refs.py` | parse repo-root `chains.env` | parametrised over the three tracked chain-format files (template, `.github/review-chains.env`, `.github/coder-chains.env`); same round-trip assertions on each |
  | `tests/unit/test_review_coder_loop.py` (`chains.env` cases) | `chains.env`, `a/b/chains.env` refused | unchanged, plus `chains.example.env`, `coder-chains.env`, `a/b/coder-chains.env`, `.github/review-chains.env` and `.github/coder-chains.env` refused (D10) |
  | `tests/integration/test_job_proxy_collision.py` | proxy started with `cwd=ROOT`, so it reads the root `chains.env` | each `helper_env` sets `REPOACH_CHAINS_FILE` to a file in `tmp_path`; collision assertions unchanged |
  | `tests/unit/test_proxy_output_cap_is_not_transport.py:394` | message says "remove it from chains.env" | message names the resolved user chains file |
  | `tests/unit/test_config.py::test_host_dotenv_and_chains_env_are_never_read` | core never reads a project `chains.env` | unchanged (still true) |
  | `tests/unit/test_env_example_completeness.py` | chain keys excluded as living in `chains.env` | same exclusions, docstring re-targeted; `REPOACH_CHAINS_FILE` asserted declared in `.env.example` |
  | writer suites (`test_chain_apply.py`, `test_chain_loop.py`, `test_chain_regen.py`, `test_chain_generate.py`, `tests/integration/test_chain_regen_freshness.py`) | explicit `tmp_path / "chains.env"` | unchanged: they pass explicit paths |

  `tests/conftest.py::_hermetic_xdg_dirs` also deletes `REPOACH_CHAINS_FILE`,
  `REPOACH_CODER_CHAINS_FILE`, `REPOACH_PROXY_CHAIN_ROLE` and
  `REPOACH_CODER_LLM_PROXY_BASE_URL`, so an operator's exported variables
  cannot leak into the suite.

- **D10 — Coder jail.** `is_path_allowed` also refuses the basenames
  `chains.example.env` and `coder-chains.env`. `chains.env` stays
  refused: a stray local copy of a user's chain must not be committed by
  a bot either. Both CI chain files sit under
  `.github/`, already refused (F13).

- **D11 — Multiple users, one host.** The chain belongs to the OS user
  who runs the process, and isolation follows from that:
  - Resolution reads only the running user's own environment
    (`$REPOACH_CHAINS_FILE`, `$REPOACH_CODER_CHAINS_FILE`,
    `$XDG_CONFIG_HOME`, `$HOME`). Two users on a
    shared host resolve two different files, under their own homes.
  - A proxy process serves one role of the user who runs it, and only
    that one. Users on a shared host each run their own proxies (the
    deployed units are `systemctl --user` units, A3). No request header,
    project file or server response selects or supplies a chain.
  - `resolve_chains_file` refuses (`ChainsFileError`) a resolved file
    whose owner is not the effective user (`st_uid != os.geteuid()`), or
    that is writable by group or others. So a `REPOACH_CHAINS_FILE`
    pointing into another user's home is never read, and another user
    cannot plant a chain in yours. The writers (D6) and `chains-init`
    (D4) apply the same ownership check to their target.
  - `chains-init` creates each file `0600` under a `0700` directory
    (D4), so it is not readable by other users either.

- **D12 — The Coder's own proxy.** The Coder chain is served by a proxy
  started with `REPOACH_PROXY_CHAIN_ROLE=coder`, distinct from the
  reviewers' proxy.
  - `core.config.Settings` gains `coder_llm_proxy_base_url`
    (`REPOACH_CODER_LLM_PROXY_BASE_URL`) and
    `require_coder_llm_proxy_base_url`, the Coder's analogue of
    `require_llm_proxy_base_url`. The Coder builds its gateway client
    from it only; when it is unset, the Coder refuses (D2) and never uses
    `llm_proxy_base_url`.
  - The proxy's authenticated `/health` answer carries `chain_role`. The
    Coder refuses (exit 2) a gateway whose role is not `coder`, and a
    review refuses one whose role is not `review`, so a mis-pointed URL
    cannot run one role on the other's chain.
  - `scripts/job_proxy.sh start` exports
    `REPOACH_CODER_LLM_PROXY_BASE_URL` instead of
    `REPOACH_LLM_PROXY_BASE_URL` when `REPOACH_PROXY_CHAIN_ROLE=coder`.
  - `deploy/systemd/` gains `repoach-llm-proxy-coder.service`, the same
    unit with `REPOACH_PROXY_CHAIN_ROLE=coder`, its own port and
    `RestartPreventExitStatus=2`.
  - Nothing in the repository or the package names a user's file:
    `migrate-config` (D7) acts only on the running user's checkout and
    file, and only when that user runs it.

## Goals

- G1: The proxy resolves the user chains file per D1, at construction,
  and never reads a working-directory or project-root `chains.env`.
- G2: Without the user chains file of a role, the proxy of that role,
  the four chain commands (review role) and the Coder (coder role) refuse
  with exit 2 and the D2 line, whatever `MODEL_*` is exported. Nothing
  substitutes for the file, and neither role's file substitutes for the
  other. `Settings()` still builds.
- G3: `chains-init` composes either or both user chains files from the
  packaged template (D3, D4); the template is never read as a chain.
- G4: `autopilot` and `regenerate-chains` write the user chains file by
  default, refuse a tracked or absent target, and keep `.bak` beside the
  target (D6).
- G5: In CI, the CI user's review chain is `.github/review-chains.env`
  through `REPOACH_CHAINS_FILE`, and its Coder chain is the base ref's
  `.github/coder-chains.env` through `REPOACH_CODER_CHAINS_FILE` on a
  `coder` proxy, with no fallback (D5). No `source chains.env` remains in
  `.github/workflows/`.
- G6: `chains.env` is untracked and ignored; `migrate-config` moves a
  checkout copy (D7).
- G7: Every consumer listed in Context names the new locations. Messages
  and docstrings say "user chains file"; `doctor` shows it (D8).
- G8: Every test in D9 is re-targeted as stated, none weakened.
- G9: On a shared host, each user's processes read only that user's
  chains files; a file owned by another user, or writable by others, is
  refused (D11).
- G10: The Coder runs only on its own chain, through a `coder` proxy at
  `REPOACH_CODER_LLM_PROXY_BASE_URL`; the reviewers run only on the
  review chain (D12).

## Non-Goals

- NG1: No change to the `MODEL_*` format (`format:capability-chains` stays
  with SP-CHAINS-SINGLE-SOURCE), to the router, breaker or Autopilot
  decision logic.
- NG2: No change to how `.env` / `$FCC_ENV_FILE` are located. They stay
  relative (F3); a follow-up may anchor them.
- NG3: No change to which ref each CI job checks out as its workspace
  (F11). Only the CI user's Coder chain is read from the base ref,
  through its own file (D5).
- NG4: No change to per-tier `DEFAULT` routing when a present file lacks
  a tier.
- NG5: Historical specs and plans under `docs/specs/` and `docs/plans/`
  are not rewritten, except the SP-CHAINS-SINGLE-SOURCE amendment note.
- NG6: No multi-profile or per-project chain selection beyond the two
  role variables. No role other than `review` and `coder` (the
  Developer keeps using the review chain's proxy, as today).

## Assumptions

- A1: `user_config_dir()` is the right home for a user's chains. It is
  already where the user's `env` lives (F6).
- A2: The three `MODEL_*` keys are the whole chain contract (F1), for
  both roles. The template and both CI files carry exactly them.
- A3: The deployed proxies run as the owner's user (`systemctl --user`),
  so `~/.config/repoach/chains.env` and `coder-chains.env` are the
  owner's files.
- A4: One proxy process serves one user. A multi-tenant proxy that serves
  several users' chains is not a supported deployment (D11).

## Interface

`src/repoach/llm_proxy/config/settings.py` (no new module, so no new
import edge):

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
```

- `proxy_chain_role` reads `$REPOACH_PROXY_CHAIN_ROLE` and raises
  `ChainsFileError` for a value other than `review` or `coder`.
- `resolve_chains_path` (path resolution) raises `ChainsFileError` only
  for a relative role variable. It never tests existence and never
  raises for a missing file, whatever the source. `chains-init` and the
  writers use it.
- `resolve_chains_file` (loading) calls `resolve_chains_path`, then raises
  `ChainsFileError` for a role variable naming a missing file, and for an
  existing file owned by another user or writable by group or others
  (D11). It never raises for an absent XDG file; `require_chain_source`
  refuses that case. The proxy, the Coder and the other readers use it.
  The same pair serves the `coder` role.
- `require_chain_source` raises `ChainsUnconfiguredError` (message = the
  D2 line) when the resolved file is absent. Exported `MODEL_*` values do
  not change that outcome.
- `_env_files()` returns
  `(.env, [$FCC_ENV_FILE], resolve_chains_file(proxy_chain_role()).path)`;
  `Settings` applies it per construction, so an invalid role or role
  variable raises `ChainsFileError` from `Settings()`.
- Error contract. `ChainsFileError` and `ChainsUnconfiguredError` are
  caught at two places only: the proxy entry
  (`python -m repoach.llm_proxy`) and the CLI frontier (the four chain
  commands, `chains-init`, `migrate-config`, `review fix`). Both print the exception
  message as one line and exit 2, with no traceback. Library code never
  catches them.
- `doctor` calls `resolve_chains_file(role)` for each role directly and
  never builds proxy `Settings`. On `ChainsFileError` it prints
  `chains[<role>]: <value> (<variable>, invalid: <reason>)` and goes on
  with its other checks, so D2's "doctor is unaffected" holds.
- `legacy_chains_file(root, resolution)` only decides whether to print
  the D7 deprecation line; it never makes a file readable. The CLI passes
  the project root it already resolves for `.repoach.env` (F6). The proxy
  passes `Path.cwd()`, which is the `WorkingDirectory` of the deployed
  unit (F17). It is consulted for the review role only. That keeps a working-directory dependence, but only for a
  warning: the file read stays `resolution.path` (D1), so F3 is not
  reintroduced.

`src/repoach/core/config.py`: `coder_llm_proxy_base_url`
(`REPOACH_CODER_LLM_PROXY_BASE_URL`, default `None`) and
`require_coder_llm_proxy_base_url(settings) -> str` (D12).

CLI (`src/repoach/cli/`):
- `repoach chains-init [--role review|coder] [--force]`: exit 0 composed,
  exit 2 refused.
- `repoach autopilot` / `regenerate-chains`: `--role` default `review`;
  `--chains-path` default `None` = resolved user file of that role;
  exit 2 on a tracked, template, foreign-owned or absent target.
- `repoach review fix`: exit 2 without `REPOACH_CODER_LLM_PROXY_BASE_URL`
  or against a gateway whose `chain_role` is not `coder`.
- `repoach chains-audit` / `chain-status`: exit 2 without the user chains
  file.
- `repoach migrate-config`: third step, `migrate_chains`.
- `repoach doctor`: one `chains[<role>]:` line per role.

Files:
- `src/repoach/llm_proxy/config/chains.example.env`: tracked template for
  composing a chain, never read at runtime, never a fallback.
- `.github/review-chains.env`: the CI user's review chain.
- `.github/coder-chains.env`: the CI user's Coder chain, read from the
  base ref.
- `deploy/systemd/repoach-llm-proxy-coder.service`: the user's `coder`
  proxy unit.
- `chains.env`: untracked, `/chains.env` ignored.

## Behavior

### Nominal

A user writes `~/.config/repoach/chains.env` and
`~/.config/repoach/coder-chains.env` by hand, or runs
`repoach chains-init` and edits the results, or lets Autopilot rewrite
them with `--apply`. The user's review proxy reads the first at start,
their `coder` proxy the second; `repoach review fix` talks to the
`coder` proxy. `git status` in every checkout stays clean. Another user
on the same host does the same in their own home and never sees the
first user's files. In CI, the CI user does the same: the review job
exports `REPOACH_CHAINS_FILE` to `.github/review-chains.env`, and the
Coder job starts a `coder` proxy with `REPOACH_CODER_CHAINS_FILE` set to
the base ref's `.github/coder-chains.env`.

### Edge cases

- `REPOACH_CHAINS_FILE` relative → `ChainsFileError` at `Settings()`;
  the proxy and CLI exit 2; `doctor` reports it as invalid.
- `REPOACH_CHAINS_FILE` set to a missing file → same. An explicit choice
  never falls through to XDG.
- `XDG_CONFIG_HOME` relative → ignored, `~/.config` used (F6).
- `MODEL_OPUS` exported, no file → no source; the proxy exits 2 with the
  D2 line.
- Review chains file present, Coder chains file absent → the `coder`
  proxy exits 2 with the D2 line; the review file is not used in its
  place, and `repoach review fix` exits 2.
- `REPOACH_PROXY_CHAIN_ROLE=developer` → `ChainsFileError`, exit 2.
- `REPOACH_CODER_LLM_PROXY_BASE_URL` pointing at a `review` proxy → the
  Coder exits 2 before any LLM call.
- `REPOACH_CHAINS_FILE` pointing at a file another user owns, or a file
  writable by group or others → `ChainsFileError`, exit 2, file not
  read.
- `.github/coder-chains.env` absent from the base ref → the Coder job's
  proxy-start step fails; the CI user's review chain is not used in its
  place.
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
  `RestartPreventExitStatus=2` to both proxy units, so systemd does not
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
  `.github/review-chains.env` through `REPOACH_CHAINS_FILE`, and the Coder
  job to the base ref's `.github/coder-chains.env` through
  `REPOACH_PROXY_CHAIN_ROLE=coder` and `REPOACH_CODER_CHAINS_FILE` (D5),
  each still sourced into the environment, plus
  `.github/affected-jobs.toml` (both files listed). Needs the owner's
  approval (workflow change).
- S3 — per-role resolver, fail-loud with no substitute, ownership and
  mode checks (D11), `chains-init` for both roles, writer defaults and
  `--role` with the tracked, template and foreign-owner refusals,
  `migrate_chains`, deprecation line, `doctor` lines, the Coder's own
  proxy (D12: core setting, `chain_role` in `/health`, `job_proxy.sh`
  export, `coder` unit), conftest `delenv`, `RestartPreventExitStatus=2`
  on both units, and the D9 re-targets that do not depend on the rename
  (including `test_job_proxy_collision.py`). `chains.env` stays tracked
  but is no longer read; the PR body tells users to run
  `repoach migrate-config` before pulling S4, and `repoach chains-init
  --role coder` (or to write `coder-chains.env` by hand) before running
  the Coder locally.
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
  `doctor`, and the `core.config.Settings` gateway fields that D12
  extends with `coder_llm_proxy_base_url`).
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
  - SP-REVIEW-CHAINS-ANTHROPIC-FIRST D1/G1 now constrain the CI user's
    `.github/review-chains.env`, not a root file. They do not constrain
    `.github/coder-chains.env` or any user's chains: the CI Coder chain
    starts from the same values but is the CI user's own Coder setting.
  - The Coder loop (`review/coder_loop.py`) builds its gateway client
    from `require_coder_llm_proxy_base_url` instead of
    `require_llm_proxy_base_url` (D12).
  - SP-BYO-PROVIDERS ("a third party still authors their own
    `chains.env`") becomes the default path.

## Diagram

```mermaid
flowchart TD
    O[REPOACH_PROXY_CHAIN_ROLE] -->|review or coder| R[resolve_chains_file role]
    A[REPOACH_CHAINS_FILE absolute] -->|review, set| R
    AC[REPOACH_CODER_CHAINS_FILE absolute] -->|coder, set| R
    X[XDG_CONFIG_HOME/repoach/chains.env] -->|review, else| R
    XC[XDG_CONFIG_HOME/repoach/coder-chains.env] -->|coder, else| R
    R -->|file exists, owned by the user| P[proxy Settings: .env < chains file < os.environ]
    R -->|file absent| E[exit 2: run repoach chains-init --role, no fallback]
    R -->|other owner or group/world-writable| F[exit 2: ChainsFileError]
    T[template chains.example.env, never read as a chain] -->|copied by| I[repoach chains-init]
    I -->|0600| X
    I -->|0600| XC
    W[autopilot / regenerate-chains --role] -->|untracked, own target only, .bak beside| X
    W --> XC
    D[repoach review fix] -->|REPOACH_CODER_LLM_PROXY_BASE_URL, chain_role coder| P
    C[CI user review chain: .github/review-chains.env at base] -->|REPOACH_CHAINS_FILE| A
    K[CI user Coder chain: base ref .github/coder-chains.env via git show] -->|REPOACH_CODER_CHAINS_FILE| AC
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
- [ ] AC2: resolution (D1), for each role. The role variable
  (`REPOACH_CHAINS_FILE`, `REPOACH_CODER_CHAINS_FILE`) when absolute wins. Relative
  values raise `ChainsFileError`; a missing file is refused at loading
  (`resolve_chains_file`, exit 2, no fallback) but not at path
  resolution (`resolve_chains_path`). `XDG_CONFIG_HOME` is
  honoured and a relative one is ignored. A change of either variable
  after import takes effect. A cwd or project-root `chains.env` is not
  read and emits one deprecation line. Precedence is `.env` < chains file
  < `os.environ`. A `coder` proxy never opens the review file and a
  `review` proxy never opens the Coder file; an unknown
  `REPOACH_PROXY_CHAIN_ROLE` raises `ChainsFileError`.
  `tests/unit/test_chains_file_resolution.py`
- [ ] AC3: absent file (D2). The proxy entry exits 2 with the line
  naming the path, `REPOACH_CHAINS_FILE` and `repoach chains-init`;
  `chains-audit`, `chain-status`, `autopilot` and `regenerate-chains` do
  the same; with all three `MODEL_*` exported and no file, the proxy
  entry still exits 2; no template or `DEFAULT` chain is loaded in that
  case; `Settings()` builds without the file. With the review file
  present and the Coder file absent, a `coder` proxy entry exits 2 and
  loads no chain.
  `tests/unit/test_chains_source_required.py`
- [ ] AC4: `chains-init` resolves the target with `resolve_chains_path`, so
  it creates a file whose `REPOACH_CHAINS_FILE` or
  `REPOACH_CODER_CHAINS_FILE` target does not exist yet. It writes the packaged template byte-for-byte to
  both roles' files, or to one with `--role`. With one selected file
  existing it exits 2 and writes neither; with `--force` it backs each
  existing file up to `.bak`. The created file has mode `0600` and a created directory
  `0700`. The template is reachable through `importlib.resources`.
  `tests/unit/test_chains_init_cmd.py`
- [ ] AC5: writers (D6). The default target is the resolved user file of
  `--role` (`review` by default), and the other role's file is left
  byte-identical. A target that is the template exits 2. A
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
  sets `REPOACH_PROXY_CHAIN_ROLE` to `coder` and
  `REPOACH_CODER_CHAINS_FILE` to a `runner.temp` file produced by
  `git show` of `.github/coder-chains.env` from the base ref, and names
  neither `review-chains.env` nor `chains.env`. `.github/affected-jobs.toml` lists
  both CI chain files and not `chains.env`. `.env.example` declares
  `REPOACH_CHAINS_FILE`, `REPOACH_CODER_CHAINS_FILE`,
  `REPOACH_PROXY_CHAIN_ROLE` and `REPOACH_CODER_LLM_PROXY_BASE_URL`.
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
- [ ] AC9: `doctor` prints one `chains[<role>]:` line per role for the
  present, absent and invalid variable cases, and exits as it does today. `tests/unit/test_chains_source_required.py`
- [ ] AC10: `scripts/ci_local.sh` is green. With a developer's real
  `~/.config/repoach/chains.env` and an exported `REPOACH_CHAINS_FILE` on
  the host, the suite's outcome is unchanged.
- [ ] AC11: isolation (D11). A resolved file whose owner differs from the
  effective user (`os.geteuid` faked at the OS boundary) raises
  `ChainsFileError` and is not parsed; so does a group- or
  world-writable file; the writers and `chains-init` refuse such a
  target with exit 2 and leave it byte-identical.
  `tests/unit/test_chains_file_isolation.py`
- [ ] AC12: the Coder's own proxy (D12). `repoach review fix` exits 2
  with `REPOACH_CODER_LLM_PROXY_BASE_URL` unset, even with
  `REPOACH_LLM_PROXY_BASE_URL` set, and exits 2 against a fake gateway
  (HTTP boundary) whose `/health` reports `chain_role: review`; a review
  exits 2 against one reporting `coder`. `job_proxy.sh start` with
  `REPOACH_PROXY_CHAIN_ROLE=coder` exports
  `REPOACH_CODER_LLM_PROXY_BASE_URL` and not `REPOACH_LLM_PROXY_BASE_URL`.
  `tests/unit/test_coder_chain_role.py`

## Open Questions

None. The owner answered every question on 2026-11-30 (Approval below).

## Approval

Approved by the owner on 2026-11-30 (owner decisions):

- Q1: a missing chains file is a loud refusal with exit 2 and no fallback
  of any kind; each chain is the user's client-side setting, composed by
  hand or by `repoach chains-init` (D1, D2, D4, D11).
- Q2: the template lives in the package config directory,
  `src/repoach/llm_proxy/config/chains.example.env`. It only shows a
  user how to compose a chain; it is never read at runtime as a chain and
  never a fallback, and `chains-init` may copy it (D3).
- Clarification (2026-11-30, no change of decision): path resolution is
  split from loading so that `chains-init` can create a file the loader
  would refuse (D1, D4, Interface, AC2, AC4); D12 and `migrate-config`
  are confirmed unchanged.
- Q3: the Coder has its own chain, distinct from the review chain and
  resolved on the same principle: per user, composed by hand or by
  `chains-init`, no fallback, loud refusal when missing (D1, D4, D12). In
  CI the runner is one more user; its Coder chain is
  `.github/coder-chains.env`, read from the base ref (D5).
- Also accepted: exported `MODEL_*` never replace a missing file (D2);
  the "present file lacking a tier routes to `DEFAULT`" rule stays out
  of scope (NG4); the CI Coder chain is read from the base ref (D5).
