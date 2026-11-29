---
id: SP-LANG-RUST-VERIFIER
title: Cargo check verifier and Rust test selectors
version: 0.1
status: draft
author: agent
created: 2026-11-29
updated: 2026-11-29

owns:
  code: [tests/unit/test_rust_verifier.py]
  resources: []

depends_on: [SP-UNIVERSAL-GATES]
provides_to: []

constraints: {}
---

# Cargo check verifier and Rust test selectors

## Intent

Check Rust changes using Cargo and let a review plan name an exact Rust test.

## Context

Rust source extensions are detected by the language table. Its verifier and promised-test selector were missing. See [#225](https://github.com/repoachhq/repoach/issues/225).

## Goals

- G1: Register `cargo_check` for `.rs` files and show its availability in `doctor --gates`.
- G2: Run `cargo check --workspace` once for the changed Rust files. Make the default advisory.
- G3: Parse and run `cargo test <qualified-test-name>` selectors.

## Non-Goals

Automatic Cargo installation and changes to the external CI matrix.

## Assumptions

The project root is a Cargo package or workspace, or the project declares an override. Rust selectors use test harness names such as `tests::addition`.

## Interface

`run_verifiers(root, paths, config)` returns a `cargo_check` outcome. `parse_selector` accepts `cargo test <qualified-test-name>`, and `run_selector` runs it with Cargo’s exact matching.

## Behavior

### Nominal

Run the workspace check once for the changed Rust files. A file-scoped override substitutes `{file}` per path. A Rust selector runs the named test across the workspace.

### Edge cases

Report an absent executable as `not_applicable`. Reject options and other Cargo subcommands as test selectors.

### Failure scenarios

An unconfigured check failure is advisory. An explicit override can block. A Rust selector that runs zero passing tests does not pass.

## Architecture Impact

This spec extends the verifier and language contracts owned by SP-UNIVERSAL-GATES.

## Acceptance Criteria

- [ ] AC1: Compilation passes for a valid crate and preserves diagnostics for a broken crate under both verifier policies. `tests/unit/test_rust_verifier.py::test_cargo_check_valid_and_invalid_crates`
- [ ] AC2: A project command runs once even when several Rust files change. `tests/unit/test_rust_verifier.py::test_cargo_check_runs_a_project_command_once`
- [ ] AC3: Doctor lists the Cargo verifier, its selector kind, and the missing binary. `tests/unit/test_rust_verifier.py::test_doctor_shows_cargo_check_availability`
- [ ] AC4: A Cargo selector checks for a test in Rust source and runs the exact name. A missing or ignored test does not pass. `tests/unit/test_rust_verifier.py::test_cargo_selector_runs_the_exact_test`
- [ ] AC5: Cargo selectors reject extra arguments and unknown subcommands. `tests/unit/test_rust_verifier.py::test_cargo_selector_rejects_flags`

## Open Questions
