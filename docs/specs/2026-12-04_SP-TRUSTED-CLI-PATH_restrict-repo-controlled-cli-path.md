---
id: SP-TRUSTED-CLI-PATH
title: Restrict repository-controlled cli_path for all CLI provider kinds
version: 0.1.0
status: approved
author: agent
created: 2026-12-04
updated: 2026-12-04

owns:
  code: [tests/unit/test_trusted_cli_path.py]
  resources: []

depends_on: [SP-UNIVERSAL-PROVIDERS, SP-DIRECT-ANTIGRAVITY-ROUTE]
provides_to: []

constraints: {}
---

# Restrict repository-controlled cli_path for all CLI provider kinds

## Context

`repoach.toml` is repository content versioned in the project under review.
A pull request under review can modify `repoach.toml` to set `[provider].cli_path`.
Both `claude_code` and `antigravity` run local CLI executables (`claude` and `agy`).
In #361, `antigravity_cli` was hardened against relative paths and paths inside the repository,
because `shutil.which` resolves relative paths against the process `cwd` (often the repository checkout under review),
and self-hosted CI runner checkout paths are predictable.

However, `claude_code` remained vulnerable: `claude_cli` accepted any `[provider].cli_path`
from `repoach.toml`, permitting an untrusted pull request to commit a malicious script at
`./tools/claude` or an absolute path inside the runner checkout and have it executed during
`repoach doctor` or review runs with review credentials.

Issue #362 standardises this trust boundary across all CLI provider kinds.

## Goals

- G1: Enforce a uniform repository-trust policy across all CLI provider kinds (`claude_code`, `antigravity`).
- G2: When `cli_path` comes from `repoach.toml` (`[provider].cli_path`):
  - It MUST be an absolute path: relative paths raise `ProviderConfigError` naming `[provider].cli_path`.
  - It MUST NOT point inside the repository root (`route.root.resolve()`), symlinks followed: paths resolving inside raise `ProviderConfigError` naming `[provider].cli_path`.
- G3: When `cli_path` comes from the operator's environment (`REPOACH_CLAUDE_CODE_CLI_PATH`, `REPOACH_ANTIGRAVITY_CLI_PATH`) or CLI flags, it is trusted: relative paths and paths inside the workspace are permitted if the operator configured them.
- G4: Consolidate CLI resolution in `src/repoach/providers/select.py` via a shared helper `_trusted_cli_path` so `claude_cli` and `antigravity_cli` share the identical security boundary without drift.

## Non-Goals

- NG1: No change to API-based in-process providers (`anthropic`, `gemini`, `openai_compatible`, `gateway`).
- NG2: No change to transport-level execution or session sandboxing.

## Acceptance Criteria

- [x] AC1: `claude_cli` raises `ProviderConfigError` naming `[provider].cli_path` when `repoach.toml` specifies a relative `cli_path`.
- [x] AC2: `claude_cli` raises `ProviderConfigError` naming `[provider].cli_path` when `repoach.toml` specifies an absolute `cli_path` resolving inside `route.root` (or a symlink outside pointing inside).
- [x] AC3: `claude_cli` accepts an absolute `[provider].cli_path` outside `route.root`.
- [x] AC4: `claude_cli` accepts a relative or workspace-local `cli_path` when set via `REPOACH_CLAUDE_CODE_CLI_PATH` (operator environment).
- [x] AC5: `antigravity_cli` preserves identical behavior through the shared helper.
