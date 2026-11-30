---
id: SP-USER-CHAINS-FILE-RESOLVER
title: Each user's review and Coder chains resolve to files outside the repository, composed by hand or by chains-init, with no fallback
version: 0.3
status: proposed
author: jfaye
created: 2026-11-30
updated: 2026-11-30

owns:
  code:
    - deploy/systemd/repoach-llm-proxy-coder.service
    - src/repoach/llm_proxy/config/chains.example.env
  resources: []

depends_on:
  - SP-CI-JOBS-READ-CI-CHAINS
  - SP-CHAINS-SINGLE-SOURCE
  - SP-UNIVERSAL-INSTALL
  - SP-CHAINPILOT-APPLY-WRITE
  - SP-MFC-GENERATE
  - SP-SUITE-HOST-ISOLATION
provides_to: []

constraints: {}
---

# Each user's chains resolve to the user's own files, and a missing file is refused

## Intent

Slice S3 of SP-CHAINS-PER-USER, the code slice. The umbrella holds the
facts F1–F17, the full text of D1–D12, the Interface and the rationale;
it is normative, and this spec restates only what S3 implements. After
S3 each user owns two chains, a review chain and a Coder chain, each in a
file outside every checkout, resolved per role at each `Settings()`
construction. A missing file is refused loudly (exit 2) and nothing
stands in for it. S3 also creates the packaged template that
`chains-init` copies (D3) and removes the CI `source` steps (D5).
`chains.env` stays tracked but is no longer read; S4 untracks it.

## Decisions

Digest of the umbrella decisions this slice implements:

- D1: role `review` reads `$REPOACH_CHAINS_FILE`, else
  `user_config_dir()/chains.env`; role `coder` reads
  `$REPOACH_CODER_CHAINS_FILE`, else `user_config_dir()/coder-chains.env`.
  A proxy serves one role (`$REPOACH_PROXY_CHAIN_ROLE`, unset = review).
  A variable must be absolute. Path resolution (no existence test) is
  split from loading. Loading raises `ChainsFileError` from
  `resolve_chains_file` for a role variable naming a missing file and
  for an unsafe file; an absent XDG file returns `exists=False` there,
  and `require_chain_source` raises `ChainsUnconfiguredError`. Precedence
  `.env` < `$FCC_ENV_FILE` < user chains file < `os.environ`.
- D2: no fallback of any kind; the proxy, `chains-audit`, `chain-status`,
  `autopilot`, `regenerate-chains` and `repoach review fix` exit 2 with
  one line naming the role, the path, the variable and
  `repoach chains-init --role <role>`; `Settings()` still builds when
  the absent file is the XDG default (an explicit role variable naming a
  missing file raises `ChainsFileError` there, D1).
- D3: S3 creates and owns the template
  `src/repoach/llm_proxy/config/chains.example.env`, a copy of
  `chains.env` under a template header (D4 and D6 need it; S4 only
  removes `chains.env`). Never resolved, loaded or a fallback; its only
  reader is `chains-init`, through `importlib.resources`.
- D4: `repoach chains-init [--role] [--force]` copies the packaged
  template to the user chains files (`0600`, directories `0700`). No
  command calls it except `repoach onboard` (future SP-INSTALL-DAEMON).
- D6: the writers take `--role`, default to the user file, and refuse an
  absent, tracked, template or foreign-owned target.
- D5 (owner, 2026-11-30): S3 removes the two `source` steps of the
  job's chain file from `.github/workflows/auto-review.yml`: the proxy
  reads the role variable itself. Made in the S3 implementation PR, with
  the owner's approval.
- D7: `migrate-config` gains `migrate_chains` (review role only) and the
  deprecation line. `chains.env` is tracked until S4, so it runs no
  git: a moved or removed tracked copy leaves an unstaged ` D chains.env`,
  and the pull of S4 succeeds (AC6b).
- D8: `doctor` prints one `chains[<role>]:` line per role.
- D9: the re-targets of the pins that do not depend on the rename.
- D11: a file owned by another user, or writable by group or others, is
  refused.
- D12: the Coder's own proxy: `coder_llm_proxy_base_url`, `chain_role` in
  `/health`, the `job_proxy.sh` export, the `coder` unit. Every
  review-side client, the Developer included, refuses a gateway whose
  `chain_role` is not `review`; a missing `chain_role` is refused too.

The slice list adds: `tests/conftest.py::_hermetic_xdg_dirs` also deletes
`REPOACH_CHAINS_FILE`, `REPOACH_CODER_CHAINS_FILE`,
`REPOACH_PROXY_CHAIN_ROLE` and `REPOACH_CODER_LLM_PROXY_BASE_URL`;
`RestartPreventExitStatus=2` on both proxy units. The PR body tells users to run
`repoach migrate-config` before pulling S4, and
`repoach chains-init --role coder` (or to write `coder-chains.env` by
hand) before running the Coder locally.

## Goals

- G1 to G4, G9, G10 of the umbrella, and G8 for the pins listed in AC8a.
- G3 (the template, D3), G5 in part (no CI `source`, D5), G6 in part
  (`migrate-config`; untracking is S4).
- G7 in part: `doctor` and the messages name the user chains file.

## Non-Goals

- NG1: no untracking of `chains.env` (`git rm`, `.gitignore`), no
  Coder-jail change, no `test_routing_*` re-target (S4).
- NG2: NG1, NG2, NG4 and NG6 of the umbrella.

## Assumptions

- A1 to A4 of the umbrella.

## Interface

As the umbrella's Interface: the resolver functions in
`src/repoach/llm_proxy/config/settings.py`,
`core.config.coder_llm_proxy_base_url`, the CLI changes,
`deploy/systemd/repoach-llm-proxy-coder.service`, the template
`chains.example.env`, and `.github/workflows/auto-review.yml` (D5).

## Behavior

As the umbrella's Behavior (nominal, edge cases, failure scenarios).

## Architecture Impact

- Adds dependency: SP-USER-CHAINS-FILE-RESOLVER -> SP-CHAINS-SINGLE-SOURCE,
  SP-UNIVERSAL-INSTALL, SP-CHAINPILOT-APPLY-WRITE, SP-MFC-GENERATE,
  SP-SUITE-HOST-ISOLATION (as in the umbrella) and
  SP-CI-JOBS-READ-CI-CHAINS (ordering).
- New / changed coupling: `settings.py` gains the resolver, no new
  module, no new import edge.

## Diagram

See the umbrella.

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
  values raise `ChainsFileError` from `resolve_chains_path`, which never
  tests existence. `resolve_chains_file` (loading) raises
  `ChainsFileError` for a role variable naming a missing file and for an
  unsafe file (AC11), and returns `exists=False`, without raising, for
  an absent XDG file; `require_chain_source` is the function that raises
  `ChainsUnconfiguredError` for that case (AC3). `Settings()` therefore
  builds without the XDG file. `XDG_CONFIG_HOME` is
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
  No refusal creates a file.
- [ ] AC4: `chains-init` resolves the target with `resolve_chains_path`, so
  it creates a file whose `REPOACH_CHAINS_FILE` or
  `REPOACH_CODER_CHAINS_FILE` target does not exist yet. It writes the packaged template byte-for-byte to
  both roles' files, or to one with `--role`. With one selected file
  existing it exits 2 and writes neither; with `--force` it backs each
  existing file up to `.bak`. The created file has mode `0600` and a created directory
  `0700`. The template is reachable through `importlib.resources`. No
  other command calls `chains-init` (`onboard` is future).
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
  `--dry-run` changes nothing. It runs no git command.
  `tests/unit/test_migrate_chains.py`
- [ ] AC6b: migration while `chains.env` is tracked (D7), real git, a
  temp origin and a clone. After `migrate_chains` moved the tracked
  `chains.env` (identical or modified), the index is unchanged and
  `git status --porcelain` is exactly ` D chains.env`; an origin
  commit that removes `chains.env`, as S4 does, then pulls with exit 0
  and no conflict, the user file unchanged. A refused migration leaves
  the clone untouched.
  `tests/integration/test_migrate_chains_tracked_pull.py`
- [ ] AC7c: repository facts, the declared variables. `.env.example`
  declares `REPOACH_CHAINS_FILE`, `REPOACH_CODER_CHAINS_FILE`,
  `REPOACH_PROXY_CHAIN_ROLE` and `REPOACH_CODER_LLM_PROXY_BASE_URL`,
  asserted by the re-targeted test of AC8a.
- [ ] AC7e: the template (D3) is tracked, parses with `Chain.parse`,
  carries exactly the three `MODEL_*` keys, and its header says it is a
  template never read at runtime. No resolver returns its path. No
  assertion compares it with another chain file.
  `tests/unit/test_chains_template.py`
- [ ] AC8a: re-targeted pins (D9) are green with the stated assertions:
  `tests/unit/test_chains_single_source.py`,
  `tests/unit/test_settings_chains_env_precedence.py`,
  `tests/unit/test_proxy_env_residue.py::test_env_files_excludes_foreign_path`,
  `tests/integration/test_chains_audit_cli.py`,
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
  and the Developer exit 2 against one reporting `coder`; the Coder, a
  review and the Developer all exit 2 against one whose `/health` lacks
  `chain_role`. `job_proxy.sh start` with
  `REPOACH_PROXY_CHAIN_ROLE=coder` exports
  `REPOACH_CODER_LLM_PROXY_BASE_URL` and not `REPOACH_LLM_PROXY_BASE_URL`.
  `tests/unit/test_coder_chain_role.py`
- [ ] AC13: no `source` of a chain file remains under
  `.github/workflows/` (D5); the review job still sets
  `REPOACH_CHAINS_FILE`, the Coder job `REPOACH_PROXY_CHAIN_ROLE` and
  `REPOACH_CODER_CHAINS_FILE`.
  `tests/unit/test_chains_no_source_in_workflow.py`

## Open Questions

None. The owner decided on 2026-11-30 that S3 removes the CI `source`
steps (D5, AC13).
