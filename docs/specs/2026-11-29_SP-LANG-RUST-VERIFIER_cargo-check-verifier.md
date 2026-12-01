---
id: SP-LANG-RUST-VERIFIER
title: Cargo check verifier and Rust test selectors
version: 0.2
status: approved
author: agent
created: 2026-11-29
updated: 2026-12-01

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
- G2: Run `cargo check --workspace` once for the changed Rust files, only when the project opts in.
- G3: Parse and run `cargo test <qualified-test-name>` selectors.

## Non-Goals

Automatic Cargo installation and changes to the external CI matrix.

Sandboxing Cargo. The opt-in moves the decision to the project; it does not
make an opted-in run safe.

## Assumptions

The project root is a Cargo package or workspace, or the project declares an override. Rust selectors use test harness names such as `tests::addition`.

## Decision: Cargo runs only on opt-in

`cargo check` compiles and runs the `build.rs` scripts and procedural macros of
the checked crate and of every dependency. On reviewed code that is arbitrary
code execution chosen by the change's author, unlike a static check such as
`gcc -fsyntax-only`. It is the same class as the `go vet` / cgo advisory raised
on #333.

By default `cargo_check` does not start Cargo. It reports a visible
`not_applicable` outcome whose detail says it was skipped, why, and how to opt
in. The opt-in is the existing per-verifier override: a project that writes
`cargo_check = "cargo check --workspace"` (or any command) under
`[gates].verifier_commands` in `repoach.toml` has chosen to run that command
on its own tree. No new setting or environment variable is added; a value
under `[gates].disabled_verifiers` still wins.

An opted-in command follows the existing policy for a declared command: a
failure blocks, unless `cargo_check` is also listed in
`[gates].advisory_verifiers`.

The opt-in is read from the `repoach.toml` of the tree being verified, like
every declared command. `run_verifiers` is called by the Coder and Developer
gates, which also run that tree's tests, and `repoach.toml` is in the Coder's
`FORBIDDEN_PATHS`, so a Coder patch cannot add the opt-in. The opt-in is not a
boundary against the author of the checked tree: verifying a tree means
trusting its `repoach.toml`. Child processes get the secret-scrubbed
environment.

Promised-test selectors (`cargo test <name>`) are out of this decision.
Running a promised test executes the project's code in every language
(`pytest`, `go test`, Vitest); a selector is run only when a plan promises it.

## Interface

`run_verifiers(root, paths, config)` returns a `cargo_check` outcome. `parse_selector` accepts `cargo test <qualified-test-name>`, and `run_selector` runs it with Cargo’s exact matching.

`CommandVerifier` gains `runs_project_code: str = ""`, naming what the
checker executes from the checked tree. When non-empty, the verifier runs
only if `[gates].verifier_commands` declares a non-empty command for it;
otherwise its outcome is `not_applicable` with the skip reason. `doctor --gates` shows the
same state for the verifier.

## Behavior

### Nominal

Without an opt-in, report `cargo_check` as skipped and start no process. With
an opt-in, run the declared command once for the changed Rust files. A
file-scoped override substitutes `{file}` per path. A Rust selector runs the
named test across the workspace.

### Edge cases

The skip is reported whether or not Cargo is installed. With an opt-in, an
absent executable is `not_applicable`. Reject options and other Cargo
subcommands as test selectors.

### Failure scenarios

An opted-in check failure blocks and keeps its diagnostics; it is advisory
when listed in `[gates].advisory_verifiers`. A Rust selector that runs zero
passing tests does not pass.

## Architecture Impact

This spec extends the verifier and language contracts owned by SP-UNIVERSAL-GATES.

## Verification limits

Every acceptance criterion cites at least one toolchain-free test: a fake
`cargo` script on `PATH` that records its argv and prints the output to
parse. These tests pin the contract (argv, exit-code and output parsing,
opt-in, skip) and run on every runner. Tests that build a real crate fixture
(`test_cargo_check_valid_and_invalid_crates`,
`test_cargo_selector_runs_the_exact_test`) are additional evidence of real
Cargo behaviour; they skip when Cargo is not installed. Installing a Rust
toolchain in CI is out of scope for this spec and tracked in
[#336](https://github.com/repoachhq/repoach/issues/336).

## Acceptance Criteria

- [ ] AC1: With an opt-in, compilation passes for a valid crate and keeps diagnostics for a broken crate, blocking or advisory per policy. `tests/unit/test_rust_verifier.py::test_cargo_check_runs_a_project_command_once` `tests/unit/test_rust_verifier.py::test_cargo_check_opt_in_failure_blocks_unless_advisory` `tests/unit/test_rust_verifier.py::test_cargo_check_valid_and_invalid_crates`
- [ ] AC2: An opted-in project command runs once even when several Rust files change. `tests/unit/test_rust_verifier.py::test_cargo_check_runs_a_project_command_once` `tests/unit/test_rust_verifier.py::test_cargo_check_file_override_runs_per_path`
- [ ] AC3: Doctor lists the Cargo verifier, its selector kind, the missing binary and the opt-in state. `tests/unit/test_rust_verifier.py::test_doctor_shows_cargo_check_availability`
- [ ] AC4: A Cargo selector checks for a test in Rust source and runs the exact name. A missing or ignored test does not pass. The presence scan skips `target/`, dot directories, symlinked and unreadable sources, and stays linear on hostile sources. `tests/unit/test_rust_verifier.py::test_cargo_selector_runs_the_exact_test` `tests/unit/test_rust_verifier.py::test_cargo_selector_with_zero_passing_tests_does_not_pass` `tests/unit/test_rust_verifier.py::test_cargo_selector_with_an_ignored_test_does_not_pass` `tests/unit/test_rust_verifier.py::test_cargo_test_present_matches_attribute_variants` `tests/unit/test_rust_verifier.py::test_cargo_test_present_ignores_build_and_dot_directories` `tests/unit/test_rust_verifier.py::test_cargo_test_present_ignores_symlinked_sources` `tests/unit/test_rust_verifier.py::test_cargo_test_present_skips_unreadable_source` `tests/unit/test_rust_verifier.py::test_cargo_test_present_is_linear_on_hostile_sources` `tests/unit/test_rust_verifier.py::test_cargo_selector_passes_when_one_of_several_binaries_runs_it` `tests/unit/test_rust_verifier.py::test_cargo_selector_with_a_failing_exit_does_not_pass` `tests/unit/test_rust_verifier.py::test_cargo_selector_names_no_promised_file` `tests/unit/test_rust_verifier.py::test_cargo_selector_without_cargo_does_not_pass`
- [ ] AC5: Cargo selectors reject extra arguments and unknown subcommands. `tests/unit/test_rust_verifier.py::test_cargo_selector_rejects_flags`
- [ ] AC6: By default `cargo_check` starts no process, even with Cargo on `PATH`, and its `not_applicable` outcome names the reason and `[gates].verifier_commands`. `tests/unit/test_rust_verifier.py::test_cargo_check_is_skipped_without_opt_in` `tests/unit/test_rust_verifier.py::test_cargo_check_empty_override_is_not_an_opt_in` `tests/unit/test_rust_verifier.py::test_cargo_check_opted_in_without_cargo_is_not_applicable`
- [ ] AC7: An opted-in failure blocks with its diagnostics, and is advisory when listed in `[gates].advisory_verifiers`. `tests/unit/test_rust_verifier.py::test_cargo_check_opt_in_failure_blocks_unless_advisory`
- [ ] AC8: A disabled `cargo_check` does not run even with an opt-in. `tests/unit/test_rust_verifier.py::test_cargo_check_disabled_wins_over_opt_in`

## Open Questions

None.
