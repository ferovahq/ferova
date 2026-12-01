---
id: SP-CHAINS-PER-USER
title: Umbrella — each user owns their capability chains in a file outside the repository
version: "0.28"
status: proposed
author: jfaye
created: 2026-11-29
updated: 2026-12-01

owns:
  code: []
  resources: []

depends_on:
  - SP-CI-USER-CHAINS-FILES
  - SP-CI-JOBS-READ-CI-CHAINS
  - SP-USER-CHAINS-FILE-RESOLVER
  - SP-CHAINS-INIT-AND-WRITERS
  - SP-PROXY-REPORTS-CHAIN-ROLE
  - SP-CODER-PROXY-OWN-CHAIN
  - SP-LEGACY-CHAINS-MIGRATION
  - SP-CHAINS-ENV-LEAVES-THE-REPO
provides_to: []

constraints: {}
---

# Umbrella — each user owns their capability chains in a file outside the repository

Amendment (0.28, 2026-12-01, review findings): the C1 row cites S1's
Goals, which are no longer numbered.

Amendment (0.27, 2026-12-01, review findings): `migrate_chains` does
nothing when the checkout file is the resolved user file (D7, AC6).

Amendment (0.26, 2026-12-01, review findings): S3d and S3c declare the
owner of `chains.env`, and AC2 dates each criterion split.

Amendment (0.25, 2026-12-01, review findings): S4 declares the owner of
the CI chain files and lists every earlier slice it depends on.

Amendment (0.24, 2026-12-01, review findings and owner mandate): the
Coder client is built in `Coder.__init__`, not in the Coder loop; `repoach
review fix` keeps judging on the review chain, so the Coder job also
starts a `review` proxy (D5, D12); the Coder ignores direct providers.
Under the budget the proxy side of D12 (`/health`, the `coder` unit, the
new AC12c) is the new slice S3e (SP-PROXY-REPORTS-CHAIN-ROLE), before
S3b; S3b gains AC12b.

Amendment (0.23, 2026-12-01, review findings): the S3c bullet of the
delivery slices says it follows S3b.

Amendment (0.22, 2026-12-01, review findings): S3c depends on S3b, its
previous slice in the delivery order.

Amendment (0.21, 2026-12-01, review findings): *Declared names*: every
project function or type a slice cites is declared there, with its
signature, module and owner, whether the slice adds it, changes it or only
uses it.

Amendment (0.20, 2026-12-01, review findings): one more rule of the slice
contract. *Named modules*: every signature names its module and the spec
that owns it, or says `unowned`, and `depends_on` carries each owner a
slice edits or calls. Each Interface ends with that table. S3b and S3d add
SP-PROXY-FIRST-BYTE-DEADLINE, S4 adds SP-UNIVERSAL-GATES, and
`chains-init` goes beside the other chain commands in `cli/main.py`.

Amendment (0.19, 2026-11-30, review findings): the Approval cites AC4 under
SP-CHAINS-INIT-AND-WRITERS, where 0.18 moved it.

Amendment (0.18, 2026-11-30, review findings): one more rule of the slice
contract of 0.17. *Own scope*: each slice states its own Goals, Non-Goals
and Assumptions, 2 to 5 bullets each, bounded to its work, because
non-goals are what bounds a Developer's work; a pointer to this umbrella
there serves rationale only. Under the budget, slice S3a is split: S3a
keeps the resolver, the read path and its refusals and declares the
predicate `chains_file_is_unsafe`; the new S3d (SP-CHAINS-INIT-AND-WRITERS)
takes `chains-init`, the writers, the template, AC1, AC4, AC5, AC7e and the
new AC11c. S3b reads the proxy role of `/health` from
`app.state.chain_role`. Earlier notes say S3a for what is now S3a and S3d.

Amendment (0.17, 2026-11-30, review findings): the contract of a slice
spec. The review tooling reads only the first 12 000 characters of a spec
(`planner.py`, `dev_runner.py`, `spec.py`), so the planner and the
Developer never see this umbrella.
- *Self-sufficiency*: a slice carries everything it is implemented or
  graded against (signatures, messages, per-test assertions, cross-slice
  re-targets). A pointer to this umbrella serves only rationale, facts and
  history; no criterion names an umbrella table as the source of its
  assertions.
- *Budget*: each slice is at most 11 400 characters at push (hard cap
  12 000).
- *Overflow*: a slice over budget is split; normative text is never trimmed
  or swapped for a pointer.
- *Cross-slice pins*: a test assertion that a later slice invalidates is
  named in both slices (the AC7f and AC12 pattern).
Under it a new slice S3c (SP-LEGACY-CHAINS-MIGRATION) takes D7, D8, AC6,
AC6b, AC9 and the new AC2b and AC11b from S3a; AC8a states its assertions;
S2 and S4 name the assertion S4 re-targets. Earlier notes say S3 or S3a for
what is now S3a to S3c.

Amendment (0.16, 2026-11-30, review findings): slice S3 is split into
S3a (SP-USER-CHAINS-FILE-RESOLVER: resolver and CLI) and S3b
(SP-CODER-PROXY-OWN-CHAIN: the Coder's own proxy, D12, AC12 and the new
AC7g). Each half copies the signatures and catch-site rows it implements
against, so that they sit within the 12 000 characters the tooling reads;
rationale stays here. The earlier notes below say S3 for what is now both.

Amendment (0.15, 2026-11-30, review findings): AC2 and the 0.4 note count a
lettered sub-criterion of AC7 or AC8 as the unit that lives in one slice.

Amendment (0.14, 2026-11-30, review findings): 0.13 missed owners declared
as a single string in `owns.code`. S4 adds the five SP-CHAINPILOT owners of
its G7 docstring files, and S3 adds SP-CHAIN-STATUS-DIGEST.

Amendment (0.13, 2026-11-30, review findings): S2 and S4 declare, as S3
does, the owner of every owned file they edit (Architecture Impact). S1
only creates files.

Amendment (0.12, 2026-11-30, review findings): D1 says who loads. "Only the
proxy" contrasts it with the Coder; the four chain commands load their
role's file, `doctor` resolves it, and path resolution alone serves
`chains-init`, `migrate_chains` and the writers' default target. S3
declares the owner of every owned file it edits (Architecture Impact).

Amendment (0.11, 2026-11-30, review findings): readers and writers refuse
the same *unsafe file* (foreign owner, or group/world-writable), defined
once in D11. Before, D6 and D11 gave the writers only the ownership check.
`chains-init` and `migrate_chains` write `0600`, and `write_chains_env`
keeps the target's mode, so no successful write is refused by the loader.

Amendment (0.10, 2026-11-30, review findings): one more table, "State
after each slice" (Delivery slices), is the single source for what each
role reads after S1, S2, S3 and S4, what G1 to G3 of
SP-CHAINS-SINGLE-SOURCE apply to at each point, and what the legacy
`chains.env` path does per role. It is the review role's alone:
`legacy_chains_file`, the deprecation line and `migrate_chains` never
apply to the `coder` role (D7, Interface). SP-CHAINS-SINGLE-SOURCE and the
slice specs refer to the table and do not restate it.

Amendment (0.9, 2026-11-30, review findings): two tables are now the single
source for what the slices used to restate. "Catch sites" (Interface) lists
the three places that catch `ChainsFileError` and `ChainsUnconfiguredError`,
`doctor` included. "One-time checks" (Delivery slices) says which slice
reports which value comparison (C1 to C3), so S1's G2 and S3's reliance on
the root `chains.env` are owned. Of the proxy and the Coder, only the proxy
loads a chains file: the Coder is a gateway client and loads none (D1,
D12). D5 states what S3's own `pull_request` run reads. The Approval lists
the review decisions already settled on this PR.

Amendment (0.8, 2026-11-30, review findings): the Coder URL export of
`scripts/job_proxy.sh` moves in two steps, so that each merge keeps its own
CI green whichever copy of the workflow runs (F18, D12): S2 exports
`REPOACH_CODER_LLM_PROXY_BASE_URL` beside the old variable for the `coder`
role (new AC7f), S3 consumes it and drops the old export, and a branch cut
before S3 fails its Coder job loudly until it merges `develop`. S2 keeps the
root `chains.env` entry of `affected-jobs.toml` and S4 drops it (AC7b, AC7d),
because the suite's root-file tests are re-targeted only in S4. The role
variable has two readers, the Python proxy entry and `job_proxy.sh` (D1). S4
lists all it carries. The slice specs say "Digest of D5", not "Verbatim".

Amendment (0.7, 2026-11-30, review findings): the role of a command is
explicit. Among the Python entry points only the proxy entry reads
`$REPOACH_PROXY_CHAIN_ROLE`; every CLI command that builds proxy
`Settings` passes its own role through
`settings_for_role`, so an exported value never makes a command read the
other role's file (D1, Interface, AC2 and AC3 of S3). The `chain_role`
check of D12 has one home, `require_gateway_chain_role` in
`agent_engine/adapters.py`, called by `agent_loop._gateway_client` for
every review-side client and by `repoach review fix` for the Coder
(Interface, AC12 of S3). New AC4 caps each slice spec at 12 000
characters, and S3 was trimmed under it.

Amendment (0.6, 2026-11-30, review findings): D12 and NG6 give the
Developer the same `chain_role == review` check as the reviewers, and a
`/health` without `chain_role` is refused by both checks. Loading has one
contract, worded the same in D1, D2, G2 and the Interface:
`resolve_chains_path` raises only for a relative variable;
`resolve_chains_file` raises `ChainsFileError` for a variable naming a
missing file or an unsafe file and returns `exists=False` for an absent XDG
file, which `require_chain_source` refuses.

Amendment (0.5, 2026-11-30, owner decisions): the template
`chains.example.env` is now created and owned by S3 as a copy of
`chains.env` (D4 and D6 need it, so S3 could not go green without it),
and S4 only removes `chains.env` (`git rm` and `.gitignore`); S3 also
removes the CI `source` steps from `auto-review.yml` (D5); no command
calls `chains-init` except `repoach onboard`, the future
SP-INSTALL-DAEMON (D4); the template-equals-CI check is a one-time
verification in S4, not a test; S3 gains AC6b, AC7e and AC13 for the
tracked-migration state, the template and the removed `source` steps.

Amendment (0.4, 2026-11-30): split into one slice spec per delivery
slice. The design below is unchanged and was approved by the owner on
2026-11-30 (Approval). The status goes back to `proposed` and this spec
becomes an umbrella that owns no code and names no test selector: the
merge gate grades the acceptance selectors of an `approved` spec at the
PR head, so a documentation-only PR could not carry an approved spec
whose tests do not exist yet, and a later code PR must carry every
selector of the spec it names, which four slices cannot do for one
spec. Each slice now has its own spec, status `proposed`, owning the
code paths and the acceptance criteria of its slice (S1
SP-CI-USER-CHAINS-FILES, S2 SP-CI-JOBS-READ-CI-CHAINS, S3
SP-USER-CHAINS-FILE-RESOLVER, S4 SP-CHAINS-ENV-LEAVES-THE-REPO). Of the
12 acceptance criteria of 0.3, AC7 and AC8 span several slices and are
split by sentence into lettered sub-criteria; each other criterion, and
each sub-criterion, lands with its wording in exactly one slice (mapping
in Delivery slices). The facts F1–F18 and the full decisions D1–D12 live
here, and each slice follows the contract of 0.17 (AC4). This umbrella owns
no code and is never planned, so its own length is not capped.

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
| F18 | `job_proxy.sh` runs from a copy embedded in each of the two jobs, byte-identical to `scripts/job_proxy.sh`, because the checkout may predate the script. A run uses the workflow file of its event: the merged PR's for `pull_request`, the default branch's for `issue_comment` and review events. | `auto-review.yml:253-259`, `:837-843`, `tests/unit/test_job_proxy_workflow_wiring.py` |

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
  | `coder` | the Coder, through its `coder` proxy (`repoach review fix`, CI Coder job) | `$REPOACH_CODER_CHAINS_FILE` | `user_config_dir() / "coder-chains.env"` |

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
  file, and a `review` proxy never reads the Coder file. Who chooses
  the role: of the Python entry points only the proxy entry reads
  `$REPOACH_PROXY_CHAIN_ROLE`; `scripts/job_proxy.sh` reads it too, to pick
  the URL it exports (D12). Every CLI command that builds proxy
  `Settings` names its role itself and
  ignores that variable: `chains-audit` and `chain-status` use `review`,
  `autopilot` and `regenerate-chains` use their `--role` (default
  `review`), all through `settings_for_role(role)` (Interface). A value
  exported for a proxy, or a stray one, never makes a command read the
  other role's file or fail on an unknown role. The Coder
  reaches a `coder` proxy through its own gateway URL,
  `$REPOACH_CODER_LLM_PROXY_BASE_URL` (D12), never through the reviewers'
  `$REPOACH_LLM_PROXY_BASE_URL`.

  Resolution has two steps. *Path resolution* applies the rule above and
  returns the target path, with no existence check, so that `chains-init`
  can name a file that does not exist yet and `autopilot` and
  `regenerate-chains` can name their default write target. *Loading*
  resolves the path, then checks the file, and which function raises
  depends on the source (one contract, used by every other mention of
  loading in this spec):
  - an explicit role variable naming a missing file, and any existing
    file that fails D11, raise `ChainsFileError` from
    `resolve_chains_file`;
  - an absent XDG default file does not raise there:
    `resolve_chains_file` returns it with `exists=False`, and
    `require_chain_source` raises `ChainsUnconfiguredError` (the D2
    line, exit 2, no fallback) at the point of use. So `Settings()`
    builds without the XDG file, and raises `ChainsFileError` only for an
    unknown role, a relative or missing role variable, or an unsafe file.

  Who loads. Of the proxy and the Coder, only the proxy loads a chains
  file: the `review` proxy the review file, the `coder` proxy the Coder
  file. The Coder (`repoach review fix`) is a gateway client: it reads no
  chains file and imports no resolver (D12). The four chain commands
  (`chains-audit`, `chain-status`, `autopilot`, `regenerate-chains`) also
  load, and require, the file of their own role through
  `settings_for_role`, and `doctor` calls `resolve_chains_file` without
  requiring the file. Path resolution alone (`resolve_chains_path`) is what
  `chains-init` and `migrate_chains` use, and what `autopilot` and
  `regenerate-chains` use to name their default write target (D6); their
  library writers
  (`apply_chain_rewrite`, `write_chains_env`) resolve nothing. Both steps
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
  - `Settings()` itself still builds when the absent file is the XDG
    default (as `core.config.Settings` does without a gateway,
    SP-UNIVERSAL-INSTALL), so `repoach --version`, `doctor` and the
    suite are unaffected. An explicit role variable naming a missing file
    raises `ChainsFileError` from `Settings()` (D1), with the same exit 2
    line at the proxy and CLI frontier.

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
  is a template, never read at runtime. Slice S3d creates it, as a copy of
  `chains.env`, because D4 and D6 need it. It is never resolved, read or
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
  It refuses a target that a git repository tracks (D6) or an existing
  target that is unsafe (D11). It never runs implicitly: no command calls
  it except `repoach onboard` (the future SP-INSTALL-DAEMON, outside this
  umbrella), and no refusal of D2 runs it on the user's behalf.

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
  - *Review proxy of the Coder job* (S3b). `repoach review fix` judges
    findings after its push, and the job re-reviews the pushed head: both
    are review-side clients (D12). The job therefore starts a second,
    `review` proxy on the base ref's `.github/review-chains.env`, read by
    `git show` like the Coder's file, in its own `JOB_PROXY_DIR`, and
    stops it before its last step. The step does nothing on a checkout
    whose `core/config.py` has no `coder_llm_proxy_base_url`, so an older
    branch still fails (D12). The review chain pays for the judge and the
    re-review. A workflow edit, with the owner's approval. Rejected:
    `review fix` no longer judging (changes its convergence counts), and
    judging on the Coder chain (D12).
  - *No fallback.* If a job's file is missing (absent from the base
    ref, `git show` fails), the step fails and the job stops red. The
    `coder` proxy never falls back to `.github/review-chains.env`, to the
    workspace copy, or to a `chains.env`; the review job never falls back
    to anything either. The proxy's own refusal (D2) is the second line.
  - Until S3a lands, both steps also run
    `set -a; source "<the job's chain file>"; set +a` before
    `job_proxy.sh start`, so the proxy gets the same chain through the
    environment; the role variables are inert until then. S3a removes both
    `source` steps (owner decision, 2026-11-30): from S3a the proxy reads
    the role variable itself. That workflow edit needs the owner's
    approval and is made in the S3a implementation PR.
  - *S3a's own `pull_request` run* uses S3a's workflow, which has no
    `source`, while the review job's workspace is the base ref
    (F11, `auto-review.yml:195-198`), that is S2 code. There
    `REPOACH_CHAINS_FILE` is inert and the proxy reads the root
    `chains.env` through the working directory (F3,
    `settings.py:31-51`). So that run reviews S3a with the base's root
    `chains.env`, which must carry the same `MODEL_*` values as
    `.github/review-chains.env`: the S1 to S4 sync (Delivery slices) holds
    for it, and S3a reports it as check C2. Keeping `source` until S4 is
    rejected: it contradicts the owner decision above, and after S3a it
    would let the environment override the file the proxy now reads.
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
  - the resolved target is unsafe (D11);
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
  SP-MFC-GENERATE AC4); the one change is the mode of the staged file in
  `write_chains_env` (D11), and their owners gain no import edge.

- **D7 — Migration of a checkout's `chains.env`.**
  - `repoach migrate-config` gains a third step,
    `migrate_chains(root, dry_run)`, with the semantics of `migrate_env`
    (F15):
    - It acts on the review role only: today's `chains.env` is the chain
      the reviewers run with. It never creates the Coder chains file,
      which the user composes by hand or with `chains-init --role coder`
      (D4).
    - Both paths, symlinks followed, are the same file: do nothing, so
      the only copy is never removed.
    - `<root>/chains.env` present and user file absent: move it.
    - Both present and byte-identical: remove the checkout copy.
    - Both present and different: `MigrationRefusedError`.
    - An existing user file that is unsafe is refused, and the moved file
      is `0600` (D11): a checkout copy may be group-writable.
    - `--dry-run` prints the step.
  - While a `<project_root>/chains.env` exists that is not the resolved
    file, a `review` proxy and each chain command running with role
    `review` (`chains-audit`, `chain-status`, and `autopilot` or
    `regenerate-chains` with `--role review`) print one deprecation line
    (`paths.notify_deprecated`): "ignoring <root>/chains.env; run 'repoach
    migrate-config' to move it to <user file>". The `coder` role has no
    legacy file: a `coder` proxy and a `--role coder` command print no
    line. Neither role reads the file (D1).
  - `/chains.env` is added to `.gitignore`. The tracked file leaves the
    index by `git rm chains.env` in S4; its content survives as the
    template created by S3d, and in history.
  - `chains.env` is still tracked between S3a and S4, so `migrate_chains`
    runs no git command. A tracked copy it moves or removes leaves an
    unstaged working-tree deletion (` D chains.env`); git accepts that
    state, and the pull of S4 succeeds with no conflict (S3c, AC6b).
  - Order matters (S1–S4 below). Once a checkout pulls the removal, git
    deletes an unmodified local `chains.env` (its content survives as the
    template), and a modified one blocks the pull. Either way nothing is
    lost silently: users must run `migrate-config` before pulling S4,
    which the S3c PR body states.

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
  | `tests/unit/test_env_example_completeness.py` | chain keys excluded as living in `chains.env` | same exclusions, docstring re-targeted; `REPOACH_CHAINS_FILE`, `REPOACH_CODER_CHAINS_FILE` and `REPOACH_PROXY_CHAIN_ROLE` (AC7c of S3a), then `REPOACH_CODER_LLM_PROXY_BASE_URL` (AC7g of S3b), asserted declared in `.env.example` |
  | writer suites (`test_chain_apply.py`, `test_chain_loop.py`, `test_chain_regen.py`, `test_chain_generate.py`, `tests/integration/test_chain_regen_freshness.py`) | explicit `tmp_path / "chains.env"` | unchanged: they pass explicit paths |

  `tests/conftest.py::_hermetic_xdg_dirs` also deletes `REPOACH_CHAINS_FILE`,
  `REPOACH_CODER_CHAINS_FILE`, `REPOACH_PROXY_CHAIN_ROLE` and
  `REPOACH_CODER_LLM_PROXY_BASE_URL`, so an operator's exported variables
  cannot leak into the suite.

  Cross-slice re-targets, each named in both slices: S3b re-targets the
  coder-role assertion of S2's `test_job_proxy_coder_url_export.py` (AC7f,
  AC12); S4 re-targets the root-entry assertion of S2's
  `test_chains_per_user_workflow.py` (AC7b, AC7d). That S2 test asserts
  nothing about the job's own `source`, so S3a leaves it untouched.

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
  - *Unsafe file* (one rule for readers and writers): a file, symlinks
    followed, whose owner is not the effective user
    (`st_uid != os.geteuid()`), or that is writable by group or others.
    - `resolve_chains_file` refuses (`ChainsFileError`) an unsafe
      resolved file. So a `REPOACH_CHAINS_FILE` pointing into another
      user's home is never read, and another user cannot plant a chain in
      yours.
    - The writers (D6), `chains-init` (D4) and `migrate_chains` (D7)
      refuse, with exit 2, an existing target that is unsafe, before
      writing anything, and leave it byte-identical.
    - A successful write never leaves an unsafe file:
      `write_chains_env` gives its staged file the target's mode, as
      `apply_chain_rewrite` already does (`chain_apply.py:142`). Today it
      takes the umask (`chain_generate.py:158-159`), so under umask 002
      the rewritten file would be group-writable.
    - Reason: an ownership check alone would let a writer fill a file
      that others can change and the loader then refuses, a success that
      hides a broken chain.
  - `chains-init` and `migrate_chains` create each file `0600`, as
    `migrate-config` does for env files (`PRIVATE_FILE_MODE`,
    `migrate_cmds.py:55`), and `chains-init` creates directories `0700`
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
  - The client is built in `Coder.__init__` (`review/reviewer.py`) as
    `AgentLoop(chain_role="coder")`, which takes the gateway whatever
    `[provider].kind` says. Behaviour change: `review fix` no longer runs
    its Coder on a direct provider (SP-UNIVERSAL-PROVIDERS); the S3b PR
    body says so.
  - The judge of `review fix` (`make_refuter_judge`) stays review-side:
    it never runs on the `coder` proxy (D5 starts it a `review` one in
    CI).
  - The proxy's authenticated `/health` answer carries `chain_role`, the
    role it started with. The check has one home,
    `require_gateway_chain_role` (Interface). The
    Coder refuses (exit 2) a gateway whose role is not `coder`, and every
    review-side client refuses one whose role is not `review`, so a
    mis-pointed URL cannot run one role on the other's chain. The
    Developer is a review-side client: it builds its gateway client from
    `require_llm_proxy_base_url` (NG6) and gets the same `chain_role`
    check, so it cannot be pointed at a `coder` proxy.
  - A `/health` answer without `chain_role` (a proxy older than this
    change) is refused by both checks, exit 2, with a line telling the
    owner to restart the proxy from the current code. The role cannot be
    verified, and accepting would reopen the silent mis-pointing this
    check exists to prevent (the owner's rule: no fallback that hides a
    failure). The proxy and its clients ship from the same repository,
    so the refusal only occurs until the proxy unit is restarted.
  - `scripts/job_proxy.sh start` exports
    `REPOACH_CODER_LLM_PROXY_BASE_URL` instead of
    `REPOACH_LLM_PROXY_BASE_URL` when `REPOACH_PROXY_CHAIN_ROLE=coder`.
    It lands in two steps, because the `job_proxy.sh` copy a Coder job
    runs is chosen by the event and may be the base's, not the PR's
    (F18). S2 exports both variables for the `coder` role (the review
    role is unchanged), which nothing reads yet, so base holds the export
    before S3b's own CI runs. S3b switches the Coder to the new variable
    and drops the old export for the `coder` role. A branch cut before
    S3b, whose Coder still reads `REPOACH_LLM_PROXY_BASE_URL`, fails its
    Coder job loudly until it merges `develop`; the S3b PR body says so.
    Nothing falls back.
  - `deploy/systemd/` gains `repoach-llm-proxy-coder.service`, the same
    unit with `REPOACH_PROXY_CHAIN_ROLE=coder`, its own port and
    `RestartPreventExitStatus=2`.
  - Nothing in the repository or the package names a user's file:
    `migrate-config` (D7) acts only on the running user's checkout and
    file, and only when that user runs it.

## Goals

- G1: The proxy resolves the user chains file per D1, at construction,
  and never reads a working-directory or project-root `chains.env`.
- G2: Without the user chains file of a role, the proxy of that role
  and the four chain commands (each with its own explicit role, D1) refuse
  with exit 2 and the D2 line, whatever `MODEL_*` is exported. The Coder
  loads no file and refuses without its gateway URL (D2, D12). Nothing
  substitutes for the file, and neither role's file substitutes for the
  other. `Settings()` still builds when the absent file is the XDG
  default (D1).
- G3: `chains-init` composes either or both user chains files from the
  packaged template (D3, D4); the template is never read as a chain.
- G4: `autopilot` and `regenerate-chains` write the user chains file by
  default, refuse a tracked, template, unsafe or absent target, and keep
  `.bak` beside the target (D6, D11).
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
  chains files; readers and writers refuse an unsafe file (D11).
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
  (F11). Only the Coder job reads chain files from the base ref: its
  Coder's and its review proxy's (D5).
- NG4: No change to per-tier `DEFAULT` routing when a present file lacks
  a tier.
- NG5: Historical specs and plans under `docs/specs/` and `docs/plans/`
  are not rewritten, except the SP-CHAINS-SINGLE-SOURCE amendment note.
- NG6: No multi-profile or per-project chain selection beyond the two
  role variables. No role other than `review` and `coder` (the
  Developer keeps using the review chain's proxy, as today, and is
  subject to the review-side `chain_role` check of D12).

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
def settings_for_role(role: ChainRole) -> Settings: ...
def chains_file_is_unsafe(path: Path) -> bool: ...
```

- `chains_file_is_unsafe` is the one predicate of D11's unsafe file,
  called on an existing file by the loader, the writers, `chains-init` and
  `migrate_chains`.

- `proxy_chain_role` reads `$REPOACH_PROXY_CHAIN_ROLE` and raises
  `ChainsFileError` for a value other than `review` or `coder`.
- `resolve_chains_path` (path resolution) raises `ChainsFileError` only
  for a relative role variable. It never tests existence and never
  raises for a missing file, whatever the source. `chains-init` and
  `migrate_chains` use it, as do `autopilot` and `regenerate-chains` to
  name their default write target (D1).
- `resolve_chains_file` (loading) calls `resolve_chains_path`, then raises
  `ChainsFileError` for a role variable naming a missing file, and for an
  existing unsafe file (D11). It never raises for an absent XDG file: it
  returns `exists=False`. The proxy entry, the four chain commands (through
  `settings_for_role`) and `doctor` use it; the Coder never does (D12). The
  same pair serves the `coder` role.
- `require_chain_source` raises `ChainsUnconfiguredError` (message = the
  D2 line) when `resolution.exists` is false, which after
  `resolve_chains_file` means the absent XDG file (a missing role
  variable file already raised `ChainsFileError`). It is the only
  function that refuses the absent XDG file, and the frontier callers
  (proxy entry, the four chain commands) call it; `Settings()`
  does not. Exported `MODEL_*` values do not change that outcome.
- `_env_files(role: ChainRole | None = None)` returns
  `(.env, [$FCC_ENV_FILE], resolve_chains_file(role or proxy_chain_role()).path)`.
  `Settings()` with no argument is the proxy's: it takes the role from
  `proxy_chain_role()`, so an invalid role or role variable raises
  `ChainsFileError` from it. `settings_for_role(role)` is
  `Settings(_env_file=_env_files(role))`: the role is explicit and
  `$REPOACH_PROXY_CHAIN_ROLE` is not read. The CLI commands build their
  proxy `Settings` only through it (D1).
- Error contract. `ChainsFileError` and `ChainsUnconfiguredError` are
  caught at the three sites of the table "Catch sites" below, and
  nowhere else. Library code never catches them. S3a, S3d and S3c, which
  implement the rows, copy them (decisions 0.16 and 0.17).
- `legacy_chains_file(root, resolution)` only decides whether to print
  the D7 deprecation line; it never makes a file readable. It concerns the
  review role only: it returns `None` for a `coder` resolution (table "State
  after each slice"). The CLI passes the project root it already resolves
  for `.repoach.env` (F6). The proxy passes `Path.cwd()`, which is the
  `WorkingDirectory` of the deployed unit (F17). That keeps a
  working-directory dependence, but only for a warning: the file read
  stays `resolution.path` (D1), so F3 is not reintroduced.

`src/repoach/agent_engine/adapters.py`, next to `ProxyGatewayClient`
(already imported by every review-side caller; the module imports nothing
new):

```python
class GatewayChainRoleError(ValueError): ...

def require_gateway_chain_role(
    base_url: str, api_key: str, expected: Literal["review", "coder"]
) -> None: ...
```

It sends the authenticated `GET /health` and raises
`GatewayChainRoleError` when `chain_role` differs from `expected` or is
absent (D12; the message names the URL, both roles and, when absent, the
proxy restart). It takes the role as a literal, so the client side
imports nothing from `llm_proxy`. Its one caller is
`agent_loop._gateway_client(timeout_s, route, chain_role="review")`, once
per process, base URL and role. `AgentLoop(chain_role="review")`, the
default (the reviewers, planner, refuter and Developer), reaches it only
on the gateway route (never a direct one); `AgentLoop(chain_role="coder")`,
built by `Coder.__init__`, reaches it whatever the route, with the base
URL of `require_coder_llm_proxy_base_url`. The callers exit 2 on the
error. The proxy side (S3e) is `api/routes.py`'s
authenticated `/health`, which adds `chain_role` from
`app.state.chain_role`, the role the proxy started with, set once by
`AppRuntime.startup` as `app.state.provider_registry` is.

`src/repoach/core/config.py`: `coder_llm_proxy_base_url`
(`REPOACH_CODER_LLM_PROXY_BASE_URL`, default `None`) and
`require_coder_llm_proxy_base_url(settings) -> str` (D12).

CLI (`src/repoach/cli/`):
- `repoach chains-init [--role review|coder] [--force]`: exit 0 composed,
  exit 2 refused (an existing selected file without `--force`, a tracked or
  unsafe target).
- `repoach autopilot` / `regenerate-chains`: `--role` default `review`;
  `--chains-path` default `None` = resolved user file of that role;
  exit 2 on a tracked, template, unsafe or absent target.
- `repoach review fix`: with an open blocking finding, exit 2 without
  `REPOACH_CODER_LLM_PROXY_BASE_URL` or against a gateway whose
  `chain_role` is not `coder`.
- `repoach chains-audit` / `chain-status`: exit 2 without the user chains
  file.
- `repoach migrate-config`: third step, `migrate_chains`; exit 2 on an
  unsafe user file.
- `repoach doctor`: one `chains[<role>]:` line per role.

Files:
- `src/repoach/llm_proxy/config/chains.example.env`: tracked template for
  composing a chain, never read at runtime, never a fallback.
- `.github/review-chains.env`: the CI user's review chain.
- `.github/coder-chains.env`: the CI user's Coder chain, read from the
  base ref.
- `deploy/systemd/repoach-llm-proxy-coder.service`: the user's `coder`
  proxy unit.
- `chains.env`: untracked in S4, `/chains.env` ignored.

Catch sites of `ChainsFileError` and `ChainsUnconfiguredError`
(authoritative; the slice that implements a row copies it, decision 0.16):

| # | Site | Slice | Catches | Outcome |
|---|------|-------|---------|---------|
| 1 | proxy entry, `python -m repoach.llm_proxy` | S3a | both | the message as one line, exit 2, no traceback |
| 2 | CLI frontier: `chains-audit`, `chain-status`, `autopilot`, `regenerate-chains`, `chains-init`, `migrate-config` | S3a (`chains-init`: S3d; `migrate-config`: S3c) | both | same as 1 |
| 3 | `repoach doctor` | S3c | `ChainsFileError` only | prints `chains[<role>]: <value> (<variable>, invalid: <reason>)`, goes on with its other checks, exit code as today |

`doctor` calls `resolve_chains_file(role)` for each role directly. It never
calls `require_chain_source` and never builds proxy `Settings`, so an
absent XDG file is only `absent` for it and D2's "doctor is unaffected"
holds. `repoach review fix` is not a catch site: it loads no chains file
(D1) and exits 2 on its own errors, a missing
`REPOACH_CODER_LLM_PROXY_BASE_URL` or a `GatewayChainRoleError` (D12).

Modules and owners:

| Names | Module | Owning spec |
|---|---|---|
| resolver names, `settings_for_role`, `chains_file_is_unsafe`, `legacy_chains_file` | `src/repoach/llm_proxy/config/settings.py` | SP-PROXY-FIRST-BYTE-DEADLINE |
| `GatewayChainRoleError`, `require_gateway_chain_role` | `src/repoach/agent_engine/adapters.py` | SP-UNIVERSAL-PROVIDERS |
| `AgentLoop`, `_gateway_client` | `src/repoach/agent_engine/agent_loop.py` | SP-UNIVERSAL-PROVIDERS |
| `Coder` | `src/repoach/review/reviewer.py` | SP-RETRY-BACKOFF-DEDUP |
| `make_refuter_judge` | `src/repoach/review/refuter.py` | SP-REFUTER-JUDGES-WHAT-IT-CAN |
| `coder_llm_proxy_base_url`, `require_coder_llm_proxy_base_url` | `src/repoach/core/config.py` | SP-DB-PATH-XDG |
| `AppRuntime.startup` | `src/repoach/llm_proxy/api/runtime.py` | unowned |
| `/health` (`health`) | `src/repoach/llm_proxy/api/routes.py` | unowned |
| proxy entry | `src/repoach/llm_proxy/__main__.py` | unowned |
| `chains-init`, `chains-audit`, `autopilot`, `regenerate-chains` | `src/repoach/cli/main.py` | unowned |
| `chain-status` | `src/repoach/cli/chain_status.py` | SP-CHAIN-STATUS-DIGEST |
| `migrate_chains`, beside `migrate_env` and `MigrationRefusedError` | `src/repoach/cli/migrate_cmds.py` | unowned |
| `doctor` | `src/repoach/cli/doctor_cmds.py` | unowned |
| `repoach review fix` | `src/repoach/cli/review_cmds.py` | unowned |
| `write_chains_env` | `src/repoach/llm_proxy/routing/chain_generate.py` | SP-MFC-GENERATE |
| `apply_chain_rewrite` | `src/repoach/review/chain_apply.py` | SP-CHAINPILOT-APPLY-WRITE |
| `is_tracked`, `notify_deprecated`, `user_config_dir` | `src/repoach/core/paths.py` | SP-UNIVERSAL-INSTALL |
| `is_path_allowed` | `src/repoach/review/coder_loop.py` | SP-CI-STATUS-CLIENT-CLASSIFY |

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
- `REPOACH_PROXY_CHAIN_ROLE=developer` → `ChainsFileError` and exit 2 at
  the proxy entry. The CLI commands ignore the variable (D1).
- `REPOACH_PROXY_CHAIN_ROLE=coder` exported in a shell →
  `chains-audit` and `chain-status` still load the review file, and
  `autopilot` and `regenerate-chains` the file of their `--role`.
- `REPOACH_CODER_LLM_PROXY_BASE_URL` pointing at a `review` proxy → the
  Coder exits 2 before any LLM call.
- `REPOACH_CHAINS_FILE` pointing at an unsafe file (D11) →
  `ChainsFileError`, exit 2, file not read.
- `chains-init`, a writer or `migrate-config` with an existing unsafe
  target → exit 2, file untouched, no `.bak` (D11).
- `.github/coder-chains.env` absent from the base ref → the Coder job's
  proxy-start step fails; the CI user's review chain is not used in its
  place.
- Checkout still holds `chains.env` → file not read by either role; the
  review role prints the deprecation line, the `coder` role none (D7).
- S3a's own `pull_request` run → reviewed with the base's root `chains.env`,
  equal to `.github/review-chains.env` (D5, C2).
- `--chains-path` pointing at a tracked file, directly or through a
  symlink → exit 2, file untouched, no `.bak`.
- `git` executable missing → the writers exit 2 (fail closed), file
  untouched.
- `--chains-path` pointing at an untracked file inside a checkout →
  allowed (explicit user choice). Its `.bak` goes beside it, and only the
  root `chains.env.bak` is ignored, unchanged.

### Failure scenarios

- No user chains file → proxy exits 2 with the D2 line. Both proxy units
  carry `RestartPreventExitStatus=2` (S3a on the existing unit, S3e on the
  `coder` unit), so systemd does not loop on a configuration error.
- `migrate-config` with both files present and different → exit 2,
  nothing moved.
- Write fails mid-way → unchanged atomic semantics of the writers
  (SP-CHAINPILOT-APPLY-WRITE, SP-MFC-GENERATE).

## Delivery slices

Ordered. Each slice is one PR, and each leaves CI green. Each slice has
its own spec (status `proposed` until its implementation PR, which
carries the slice's tests and moves the spec to `approved`), so the PR
carries exactly the selectors of the slice it implements.

- S1 — add `.github/review-chains.env` and `.github/coder-chains.env`,
  each a copy of `chains.env` with its own header. No workflow change,
  because both jobs read these files from the base ref (D5) and base must
  hold them first. From S1 until S4 merges, `chains.env` and
  `.github/review-chains.env` carry the same `MODEL_*` values: a review
  chain change in that window edits both files in the same PR (S3a's own
  run depends on it, D5). S1's PR reports check C1 (the three files agree
  at its base). The Coder file is not read until S2; from S2 on it is
  edited independently and is not synced with either. The template needs
  no sync: S3d creates it as a copy of `chains.env`, and S4 compares it once
  with `.github/review-chains.env` (check C3, not a test).
- S2 — `auto-review.yml` switches the review job to
  `.github/review-chains.env` through `REPOACH_CHAINS_FILE`, and the Coder
  job to the base ref's `.github/coder-chains.env` through
  `REPOACH_PROXY_CHAIN_ROLE=coder` and `REPOACH_CODER_CHAINS_FILE` (D5),
  each still sourced into the environment until S3a; the same PR makes
  `scripts/job_proxy.sh` (and its two embedded copies, F18) export
  `REPOACH_CODER_LLM_PROXY_BASE_URL` beside the old variable for the
  `coder` role (D12), and lists both files in `.github/affected-jobs.toml`
  while keeping its root `chains.env` entry, which S4 drops. Needs the
  owner's approval (workflow change).
- S3a — per-role resolver with the role explicit at the CLI
  (`settings_for_role`), the predicate `chains_file_is_unsafe`, fail-loud
  with no substitute, conftest `delenv` of the three chain variables,
  `RestartPreventExitStatus=2` on the existing proxy unit, and the D9
  re-targets that do not depend on the rename (including
  `test_job_proxy_collision.py`). It removes the two `source` steps from
  `auto-review.yml` (D5, owner decision of 2026-11-30; a workflow edit made
  in the S3a implementation PR with the owner's approval). `chains.env`
  stays tracked but is no longer read; the PR body tells users to copy it to
  the user chains file before restarting a proxy. S3a's PR reports check C2.
- S3d — the write path: `chains-init` for both roles (D4), the writers'
  `--role` and default target with the tracked, template, absent and
  unsafe-target refusals (D6, D11), the staged-file mode of
  `write_chains_env`, and the template it creates and owns,
  `src/repoach/llm_proxy/config/chains.example.env`, a copy of `chains.env`
  under a template header (D3). It follows S3a.
- S3e — the proxy side of D12, inert: `chain_role` in `/health` and the
  `coder` unit it owns, with `RestartPreventExitStatus=2`. It follows S3d.
- S3b — the Coder's own proxy (D12), client side: core setting, the check
  `require_gateway_chain_role`, the Coder client of `Coder.__init__`,
  `job_proxy.sh` and its embedded copies dropping the old export for the
  `coder` role, the Coder job's review proxy (D5) (workflow edits,
  owner's approval), and conftest `delenv` of the Coder URL. The PR body
  states the direct-provider behaviour change, tells users to run
  `repoach chains-init --role coder` (or to write `coder-chains.env` by
  hand) before running the Coder locally, and tells branches cut before
  S3b to merge `develop` (D12). It follows S3e.
- S3c — the legacy path (D7) and the `doctor` lines (D8):
  `legacy_chains_file`, the deprecation line, `migrate_chains` in
  `migrate-config`, tested while `chains.env` is still tracked, and
  `doctor`. It follows S3b, the previous slice, and needs S3d's `--role`.
  Its PR body tells users to run `repoach migrate-config` before pulling
  S4.
- S4 — `git rm chains.env`, `/chains.env` in `.gitignore`, the root
  `chains.env` entry out of `.github/affected-jobs.toml` (F12), Coder jail
  (D10), `test_routing_*` re-targets (over the template and the two CI
  chain files), docs and docstrings (G7). Check C3 in the PR, not a test:
  at S4's base the template and `.github/review-chains.env` carry
  identical `MODEL_*` values (any drift is fixed in the CI file within S4). In the same PR,
  SP-CHAINS-SINGLE-SOURCE `owns.code` drops `chains.env`.

### One-time checks by slice

Authoritative; each slice spec refers to its row and does not restate the
table. Each check is a comparison of `MODEL_*` values made once, at the
base of the slice's own PR, and reported in that PR's `## Measured`.

| Check | Slice | Compared at the slice's base | If they differ |
|-------|-------|------------------------------|----------------|
| C1 | S1 | `chains.env`, `.github/review-chains.env` and `.github/coder-chains.env` carry the same `MODEL_*` values (second bullet of S1's Goals) | fixed in S1 before merge |
| C2 | S3a | `chains.env` and `.github/review-chains.env` carry the same `MODEL_*` values (S3a's own `pull_request` run reads the root file, D5) | fixed by a PR merged before S3a |
| C3 | S4 | the template and `.github/review-chains.env` carry the same `MODEL_*` values | fixed in the CI file within S4 |

None is a test. A lasting equality assertion would couple files that are
edited independently: the Coder file from S2 on, and the template and the
CI file always (S4 AC7d). Between C1 and C2 the S1 sync rule keeps the root
file and the CI review file equal; it is a rule for the PRs of that
window, enforced by C2, not by a test.

### State after each slice

Authoritative; SP-CHAINS-SINGLE-SOURCE and the slice specs refer to this
table and do not restate it. A row is the state once that slice has
merged, for every run that uses the merged code.

| After | Review role reads | Coder role reads | G1 and G3 of SP-CHAINS-SINGLE-SOURCE apply to | Root `chains.env` | Legacy path, review role | Legacy path, `coder` role |
|-------|-------------------|------------------|-----------------------------------------------|--------------------|--------------------------|------------------------------|
| S1 | the root `chains.env`, through the working directory | the same root file (one shared proxy; no Coder role yet) | the root `chains.env`, as written | tracked, read | none: the root file is the chain | none |
| S2 | as S1; the CI jobs also `source` their `.github/` file into `os.environ`, which wins (A2 of that spec), and the role variables are inert | as S1 | as S1 | tracked, read | none | none |
| S3a | the user chains file of D1 (`$REPOACH_CHAINS_FILE`, else XDG `chains.env`); absent: exit 2 (D2) | the Coder chains file of D1, loaded by a `coder` proxy only (the CI Coder job's); the Coder client still calls `REPOACH_LLM_PROXY_BASE_URL`, so a local Coder runs on whichever proxy that names | the user chains file of the proxy's role (S3a re-targets the pins, AC8a); G2 unchanged | tracked, read by nothing; only S3a's own `pull_request` run still reads it (D5, C2) | a checkout `chains.env` is not read; no line and no migration command yet | no legacy file |
| S3d | as S3a; the writers rewrite the user chains file by default | as S3a | as S3a | as S3a | as S3a | as S3a |
| S3e | as S3d; `/health` reports `chain_role`, read by nothing | as S3a | as S3a | as S3a | as S3a | as S3a |
| S3b | as S3d; clients check `chain_role`, and the CI Coder job also runs a `review` proxy on the base ref's review chain (D5) | the Coder chains file, through a `coder` proxy at `REPOACH_CODER_LLM_PROXY_BASE_URL` only; the client loads no file and checks `chain_role` (D12) | as S3a | as S3a | as S3a | as S3a |
| S3c | as S3b | as S3b | as S3b | as S3b | a checkout `chains.env` is not read; one deprecation line; `migrate_chains` (D7) | no legacy file: `legacy_chains_file` returns `None`, no line, `migrate_chains` never creates a Coder file |
| S4 | as S3c | as S3c | as S3c; `owns.code` of that spec drops `chains.env`, its only change | untracked and ignored | as S3c, for a copy still on disk | as S3c |

The legacy path is the review role's alone: `legacy_chains_file`, the
deprecation line and `migrate_chains` never apply to the `coder` role
(D7, Interface). The S1 to S4 sync rule above runs to S4 so that S4's PR
needs no extra case; after S3a merges nothing reads the root file.

### Acceptance criteria by slice

| Slice | Spec | Owns (code) | Criteria of 0.3 it carries |
|-------|------|-------------|----------------------------|
| S1 | SP-CI-USER-CHAINS-FILES | `.github/review-chains.env`, `.github/coder-chains.env` | AC7a (the CI chain files are tracked and parse) |
| S2 | SP-CI-JOBS-READ-CI-CHAINS | none (the workflow is frontier; `scripts/job_proxy.sh` belongs to SP-JOB-PROXY-IS-PRIVATE-TO-ITS-JOB) | AC7b (workflow steps and `affected-jobs.toml`); added in 0.8: AC7f (the transitional Coder URL export) |
| S3a | SP-USER-CHAINS-FILE-RESOLVER | none | AC2, AC3, AC7c (`.env.example`, the three chain variables), AC8a (seven re-targeted pins), AC10, AC11; added in 0.5: AC13 (no `source` step in the workflow) |
| S3d | SP-CHAINS-INIT-AND-WRITERS | `src/repoach/llm_proxy/config/chains.example.env` | AC1, AC4, AC5; added in 0.5: AC7e (the template); added in 0.18: AC11c (the writers' unsafe-target refusal, split from AC11) |
| S3e | SP-PROXY-REPORTS-CHAIN-ROLE | `deploy/systemd/repoach-llm-proxy-coder.service` | added in 0.24: AC12c (the proxy side, split from AC12) |
| S3b | SP-CODER-PROXY-OWN-CHAIN | none | AC12; added in 0.16: AC7g (`.env.example`, the Coder URL, split from AC7c); added in 0.24: AC12b (the Coder job's review proxy) |
| S3c | SP-LEGACY-CHAINS-MIGRATION | none | AC6, AC9; added in 0.5: AC6b; added in 0.17: AC2b (the deprecation line, split from AC2), AC11b (the `migrate-config` refusal, split from AC11) |
| S4 | SP-CHAINS-ENV-LEAVES-THE-REPO | none (it removes `chains.env`; `.gitignore` and the jail are frontier or shared) | AC7d (`chains.env` untracked and ignored, template still tracked, no root `chains.env` entry in `affected-jobs.toml`), AC8b (three re-targeted pins) |

No slice spec owns a test file (the original spec owned none, and an
owned test importing source would add import edges). The 19 selectors of
0.3 are all carried (0.5 adds three selectors, 0.8 one, and 0.16, 0.17 and
0.24 the lettered criteria listed in the table): AC7's single
`test_chains_per_user_tracking.py` is split into three files, one per
slice that owns a part of it (S1, S2, S4), because a file belongs to at
most one spec. AC9 named the same file as AC3; since 0.17 it has its own,
`test_chains_doctor_lines.py`, in S3c.

## Architecture Impact

- Edges: this umbrella owns no code, so it declares only its eight
  children (front-matter `depends_on`) and adds no other dependency. The
  edges below are declared by the slice spec that holds the coupling, and
  each is stated in that slice's Architecture Impact:
  - S1, SP-CI-USER-CHAINS-FILES -> SP-CHAINS-SINGLE-SOURCE (it consumes
    `format:capability-chains`).
  - S2, SP-CI-JOBS-READ-CI-CHAINS -> SP-JOB-PROXY-IS-PRIVATE-TO-ITS-JOB
    (it owns `scripts/job_proxy.sh`, whose export S2 extends, D12) and
    SP-AFFECTED-JOBS-TABLE (`.github/affected-jobs.toml`).
  - S3a, SP-USER-CHAINS-FILE-RESOLVER -> SP-CHAINS-SINGLE-SOURCE (it
    consumes `format:capability-chains` and, with S4, supersedes that
    spec's NG3), SP-UNIVERSAL-INSTALL (`user_config_dir`, `is_tracked`,
    `notify_deprecated`),
    SP-JOB-PROXY-IS-PRIVATE-TO-ITS-JOB (`test_job_proxy_collision.py`),
    and SP-SUITE-HOST-ISOLATION. That spec makes the suite independent of
    host facts, and its context cites the tracked chain heads (#321). After
    S3a the suite reads no user's chains at all: XDG is already isolated
    (F14) and `REPOACH_CHAINS_FILE` is deleted. Running pytest from the
    root no longer picks up a chains file through the cwd (F3, F14). Tests
    needing concrete heads pin them, as its G3 does.
    S3a also declares the owner of each other owned file it edits:
    SP-PROXY-FIRST-BYTE-DEADLINE (`llm_proxy/config/settings.py`),
    SP-SCRUB-PERSONAL-DATA-AT-HEAD (`repoach-llm-proxy.service`),
    SP-STRUCTLOG-CACHE-TEST-FIXTURE (`tests/conftest.py`),
    SP-CHAIN-STATUS-DIGEST (`cli/chain_status.py`) and
    SP-REVIEW-SURVIVES-TRANSPORT-FAILURES
    (`test_proxy_output_cap_is_not_transport.py`, D9).
  - S3d, SP-CHAINS-INIT-AND-WRITERS -> SP-USER-CHAINS-FILE-RESOLVER (the
    resolver and predicate), SP-UNIVERSAL-INSTALL (`is_tracked`),
    SP-CHAINPILOT-APPLY-WRITE and SP-MFC-GENERATE (it redirects their write
    target at the CLI; their contracts are unchanged), and
    SP-PROXY-FIRST-BYTE-DEADLINE (`settings.py`, called). S3d and S3c also
    declare SP-CHAINS-SINGLE-SOURCE (the `chains.env` the template
    copies and the migration moves).
  - S3e, SP-PROXY-REPORTS-CHAIN-ROLE -> SP-PROXY-FIRST-BYTE-DEADLINE
    (`settings.py`, called).
  - S3b, SP-CODER-PROXY-OWN-CHAIN -> SP-PROXY-FIRST-BYTE-DEADLINE
    (`settings.py`, called), SP-CI-USER-CHAINS-FILES (the review chain),
    SP-CI-JOBS-READ-CI-CHAINS (the Coder job steps), SP-UNIVERSAL-INSTALL
    (the `core.config.Settings` gateway fields that D12 extends with
    `coder_llm_proxy_base_url`), SP-UNIVERSAL-PROVIDERS
    (`agent_engine/adapters.py`, `agent_loop.py`, `providers/select.py`),
    SP-DB-PATH-XDG (`core/config.py`), SP-RETRY-BACKOFF-DEDUP
    (`review/reviewer.py`), SP-DEDUP-CLASSIFICATION-CONSTANTS
    (`review/coder_findings.py`), SP-REFUTER-JUDGES-WHAT-IT-CAN
    (`review/refuter.py`), SP-JOB-PROXY-IS-PRIVATE-TO-ITS-JOB (it drops
    the old `job_proxy.sh` export, D12) and
    SP-STRUCTLOG-CACHE-TEST-FIXTURE (`tests/conftest.py`).
  - S3c, SP-LEGACY-CHAINS-MIGRATION -> SP-USER-CHAINS-FILE-RESOLVER (the
    resolver), SP-UNIVERSAL-INSTALL (`migrate-config`, `doctor`,
    `notify_deprecated`), SP-PROXY-FIRST-BYTE-DEADLINE (`settings.py`) and
    SP-CHAIN-STATUS-DIGEST (`cli/chain_status.py`).
  - S4, SP-CHAINS-ENV-LEAVES-THE-REPO -> SP-CHAINS-SINGLE-SOURCE (drops
    `chains.env` from its `owns.code`) and SP-CODER-CHAINS-GUARD (extends
    the jail to the template and `coder-chains.env`; the two CI chain
    files are already under `.github/`).
    S4 declares SP-UNIVERSAL-GATES (`GatesConfig`) for its jail signature.
    S4 also declares the owner of each other owned file it edits:
    SP-CI-STATUS-CLIENT-CLASSIFY (`review/coder_loop.py`),
    SP-AFFECTED-JOBS-TABLE (`.github/affected-jobs.toml`) and, for the G7
    docs and docstrings, SP-PROXY-FIRST-BYTE-DEADLINE,
    SP-UNIVERSAL-PROVIDERS, SP-DB-PATH-XDG, SP-MFC-GENERATE,
    SP-MFC-REGEN, SP-BUDGET-RETRY-FIXES, SP-SCRUB-PERSONAL-DATA-AT-HEAD,
    SP-OPEN-THREADS-BLOCK-THE-MERGE, SP-CHAINPILOT-APPLY-WRITE,
    SP-CHAINPILOT-AUDIT-LOG, SP-CHAINPILOT-LOOP, SP-CHAINPILOT-PLAN and
    SP-CHAINPILOT-CHAIN-REWRITE (files in S4's Architecture Impact).
  - Each slice after S1 -> the previous slice (ordering), in the order
    S1, S2, S3a, S3d, S3e, S3b, S3c, S4: S3d depends on S3a, S3e on S3a
    and S3d, S3b on S3a, S3d and S3e, S3c on S3a, S3d and S3b, and S4 on
    S3a, S3d, S3e, S3b and S3c. S4 also depends on S1, whose CI chain
    files it may fix (C3) and reads (AC8b).
- New / changed coupling: `settings.py` (owned by
  SP-PROXY-FIRST-BYTE-DEADLINE) gains the resolver functions. That adds
  no import edge: `settings.py` already imports `core.paths`
  (`settings.py:16`), where `user_config_dir` and `notify_deprecated`
  live. The CLI (frontier) imports the resolver.
- Interactions:
  - SP-REVIEW-CHAINS-ANTHROPIC-FIRST D1/G1 now constrain the CI user's
    `.github/review-chains.env`, not a root file. They do not constrain
    `.github/coder-chains.env` or any user's chains: the CI Coder chain
    starts from the same values but is the CI user's own Coder setting.
  - `Coder.__init__` (`review/reviewer.py`) builds its gateway client
    from `require_coder_llm_proxy_base_url` instead of
    `require_llm_proxy_base_url`, whatever the provider route (D12).
  - SP-BYO-PROVIDERS ("a third party still authors their own
    `chains.env`") becomes the default path.

## Diagram

```mermaid
flowchart TD
    O[REPOACH_PROXY_CHAIN_ROLE, read by the proxy entry] -->|review or coder| R[resolve_chains_file role]
    CL[chains-audit, chain-status: review; writers: --role] -->|settings_for_role| R
    A[REPOACH_CHAINS_FILE absolute] -->|review, set| R
    AC[REPOACH_CODER_CHAINS_FILE absolute] -->|coder, set| R
    X[XDG_CONFIG_HOME/repoach/chains.env] -->|review, else| R
    XC[XDG_CONFIG_HOME/repoach/coder-chains.env] -->|coder, else| R
    R -->|file exists and is safe| P[proxy Settings: .env < chains file < os.environ]
    R -->|file absent| E[exit 2: run repoach chains-init --role, no fallback]
    R -->|other owner or group/world-writable| F[exit 2: ChainsFileError]
    T[template chains.example.env, never read as a chain] -->|copied by| I[repoach chains-init]
    I -->|0600| X
    I -->|0600| XC
    W[autopilot / regenerate-chains --role] -->|untracked, safe target only, .bak beside| X
    W --> XC
    D[Coder of repoach review fix] -->|REPOACH_CODER_LLM_PROXY_BASE_URL, chain_role coder| P
    J[judge of repoach review fix] -->|review gateway, chain_role review| P
    C[CI user review chain: .github/review-chains.env at base] -->|REPOACH_CHAINS_FILE| A
    K[CI user Coder chain: base ref .github/coder-chains.env via git show] -->|REPOACH_CODER_CHAINS_FILE| AC
```

## Acceptance Criteria

- [ ] AC1: the eight slice specs (SP-CI-USER-CHAINS-FILES,
  SP-CI-JOBS-READ-CI-CHAINS, SP-USER-CHAINS-FILE-RESOLVER,
  SP-CHAINS-INIT-AND-WRITERS, SP-PROXY-REPORTS-CHAIN-ROLE,
  SP-CODER-PROXY-OWN-CHAIN,
  SP-LEGACY-CHAINS-MIGRATION, SP-CHAINS-ENV-LEAVES-THE-REPO) are
  implemented and merged in that order; each implementation PR carries
  every selector of its own spec and moves it to `approved`; `repoach arch check --base origin/develop`
  → `edge-honesty: ok` at each merge.
- [ ] AC2: every acceptance criterion of 0.3, or every lettered
  sub-criterion of one split between slices (AC7 and AC8 since 0.4; AC2 and
  AC11 since 0.17; AC12 since 0.24), lives in
  exactly one slice spec (the table in Delivery slices); this umbrella names no test selector and owns no code,
  so no PR is graded against a selector of another slice.
- [ ] AC3 (end state, written beside this line by the verifier after S4):
  `git ls-files chains.env` is empty; `git check-ignore -q chains.env`
  succeeds; no `source chains.env` remains under `.github/workflows/` and
  `.github/affected-jobs.toml` has no root `chains.env` entry;
  `scripts/ci_local.sh` is green.
- [ ] AC4: every slice spec is at most 11 400 characters (`wc -m`) when
  pushed, under the 12 000 the tooling reads, and meets the contract of
  0.17, 0.18, 0.20 and 0.21, its own Goals, Non-Goals and Assumptions and
  the signature, module and owner of every name it cites included; a slice that grows past it
  is split before its PR.

## Open Questions

None. The owner answered every question on 2026-11-30 (Approval below),
including whether S3a removes the `source` steps of `auto-review.yml`:
it does (D5, S3a AC13).

## Approval

Design approved by the owner on 2026-11-30 (owner decisions). The same
day the owner decided to set this spec back to `proposed` and to split
it into four slice specs (five since 0.16, six since 0.17, seven since
0.18, eight since 0.24), one per delivery slice, so that each
implementation PR carries exactly the selectors of its own slice (see the
Amendment above). The decisions below are unchanged:

- Q1: a missing chains file is a loud refusal with exit 2 and no fallback
  of any kind; each chain is the user's client-side setting, composed by
  hand or by `repoach chains-init` (D1, D2, D4, D11).
- Q2: the template lives in the package config directory,
  `src/repoach/llm_proxy/config/chains.example.env`. It only shows a
  user how to compose a chain; it is never read at runtime as a chain and
  never a fallback, and `chains-init` may copy it (D3).
- Clarification (2026-11-30, no change of decision): path resolution is
  split from loading so that `chains-init` can create a file the loader
  would refuse (D1, D4, Interface, AC2 of SP-USER-CHAINS-FILE-RESOLVER and
  AC4 of SP-CHAINS-INIT-AND-WRITERS); D12 and `migrate-config` are
  confirmed unchanged.
- Q3: the Coder has its own chain, distinct from the review chain and
  resolved on the same principle: per user, composed by hand or by
  `chains-init`, no fallback, loud refusal when missing (D1, D4, D12). In
  CI the runner is one more user; its Coder chain is
  `.github/coder-chains.env`, read from the base ref (D5).
- Decision (2026-12-01, 0.24, same mandate): the Coder job also runs a
  `review` proxy for the judge, billed to the review chain; the Coder
  always needs a `coder` proxy (D5, D12).
- Decision (2026-11-30, 0.18, same mandate): each slice scopes its own
  Goals, Non-Goals and Assumptions; S3d takes the write path.
- Decision (2026-11-30, 0.17, same mandate): the slice contract of the
  0.17 note, and S3c for the legacy path and `doctor`.
- Decision (2026-11-30, 0.16, taken under the owner's mandate to unblock
  the review): S3 is split into S3a and S3b; each copies the signatures
  and catch-site rows it implements, and rationale is pointed to.
- Decision (2026-11-30, 0.5): S3a removes the CI `source` steps from
  `auto-review.yml` (D5), in the S3a implementation PR. No command calls
  `chains-init` except `repoach onboard` of the future
  SP-INSTALL-DAEMON (D4). S3d creates and owns the template; S4 only
  removes `chains.env` (D3, Delivery slices).
- Settled in review of this PR, not reopened without a change of the cited
  code: the catch sites are the three of the Interface table, `doctor`
  included; of the proxy and the Coder only the proxy loads a chains file,
  the Coder loads none (D1, D12); each value comparison belongs to one
  slice (One-time checks);
  S3a's own `pull_request` run reads the base's root `chains.env` and S3a
  still removes `source` (D5); the table "State after each slice" is the
  one statement of what applies between slices, and the legacy path is
  the review role's alone (D7); the template is created by S3d and never
  compared by a test (S3d AC7e, S4 AC7d); the slice specs stay under
  their budget (AC4).
- Also accepted: exported `MODEL_*` never replace a missing file (D2);
  the "present file lacking a tier routes to `DEFAULT`" rule stays out
  of scope (NG4); the CI Coder chain is read from the base ref (D5).
