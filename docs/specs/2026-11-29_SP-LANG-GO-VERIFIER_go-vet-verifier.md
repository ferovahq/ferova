---
id: SP-LANG-GO-VERIFIER
title: Go vet verifier for changed Go files
version: 0.6
status: approved
author: agent
created: 2026-11-29
updated: 2026-11-30

owns:
  code: [tests/unit/test_go_verifier.py]
  resources: []

depends_on: [SP-UNIVERSAL-GATES]
provides_to: []

constraints: {}
---

# Go vet verifier for changed Go files

## Intent

Run Go’s package checks for a change that touches Go source so Repoach can report vet diagnostics through the verifier gate.

## Context

Go files already select the `go` language and Go test selectors already work. The per-language gate currently reports that Go has no verifier. See [#224](https://github.com/repoachhq/repoach/issues/224).

## Goals

- G1: Register `go_vet` for `.go` files and show its availability in `doctor --gates`.
- G2: Run `go vet ./...` from the project root once for the changed Go files.
- G3: Keep failures advisory unless a project declares a verifier command.
- G4: Unless a project override opts out, never let a checked `go.mod` select or download another Go toolchain.

## Non-Goals

Package filtering beyond the project’s default command and changes to Go test selectors.

Blocking module downloads. `GOPROXY=off` would fail every project whose
dependencies are not already cached; downloads stay under Go’s checksum
verification.

Installing Go on CI runners, which is a workflow or runner change. The two
real-toolchain tests (`test_go_vet_passes_with_package_siblings`,
`test_go_vet_reports_diagnostics`) are skipped, with the reason, where Go is
absent. Every acceptance criterion also names a test that runs against a shell
`go` at the process boundary, with no toolchain.

## Assumptions

The project provides a Go module or configures a command for its layout. The default command needs Go on `PATH`.

## Interface

`run_verifiers(root, paths, config)` returns a `go_vet` outcome covering the changed Go paths. `go_vet` accepts the existing command override and disable settings.

## Behavior

### Nominal

Run the default package command once for the group of Go files. An override containing `{file}` runs separately for each changed file.

The default and the overriding command run with `GOTOOLCHAIN=local`,
replacing any inherited value: a `go` or `toolchain` directive in the checked
`go.mod` must not make a gate fetch and execute another toolchain. With the
pin, Go itself refuses a module that requires a newer Go than the installed
one; that message is Go’s and is not asserted here. A project that wants
switching says so in its override (`env GOTOOLCHAIN=auto go vet ./...`). With
that form the command’s first word is `env`, so a missing `go` is not detected
as a missing binary: the run is a blocking failure carrying `env`’s exit status
127.

A changed path starting with `-`, `+` or `@` is substituted for `{file}` as
`./<path>`: the change’s author names the file, and `go vet` would otherwise
read `-vettool=./x.go` as a flag and run that file. The path is rewritten
rather than rejected so the file is still checked. This applies to every
command verifier, since they share the substitution.

`GOFLAGS` is not forced. `-mod=readonly` is already Go’s default for a module
without a `vendor` directory, it does not prevent downloads, and forcing it
would disable the vendor mode a vendored project relies on.

### Edge cases

An undeclared Go language uses the existing undeclared-language outcome. A missing binary is reported as `not_applicable`.

### Failure scenarios

Diagnostic output is preserved on failure. The verifier is advisory by default and becomes blocking for a configured command unless configured as advisory. A run that exceeds the
verifier timeout is a failure under the same policy.

## Architecture Impact

This spec extends the verifier and language contracts owned by SP-UNIVERSAL-GATES.
`run_argv` gains an optional `env_overrides` mapping applied over the scrubbed
environment; callers that omit it are unaffected.

## Acceptance Criteria

- [ ] AC1: Go vet passes when the changed file depends on a sibling in its package. Without a toolchain, the default command is asserted to be the package pattern `./...` run from the project root. `tests/unit/test_go_verifier.py::test_go_vet_passes_with_package_siblings` `tests/unit/test_go_verifier.py::test_go_vet_runs_a_project_command_once`
- [ ] AC2: A fixture that fails vet produces an advisory outcome by default and a blocking outcome with an override. `tests/unit/test_go_verifier.py::test_go_vet_reports_diagnostics` `tests/unit/test_go_verifier.py::test_go_vet_default_failure_is_advisory`
- [ ] AC3: A project command runs once for a group, and a file-scoped override runs per file. `tests/unit/test_go_verifier.py::test_go_vet_runs_a_project_command_once`
- [ ] AC4: Doctor lists the Go verifier, found or missing. `tests/unit/test_go_verifier.py::test_doctor_shows_go_vet_availability` `tests/unit/test_go_verifier.py::test_doctor_shows_go_vet_found_and_advisory`
- [ ] AC5: Failures of every file-scoped run are kept, blocking unless configured as advisory. `tests/unit/test_go_verifier.py::test_go_vet_file_scoped_failures_are_all_reported` `tests/unit/test_go_verifier.py::test_go_vet_override_marked_advisory_stays_advisory`
- [ ] AC6: The default and an overriding command run with the local toolchain. `tests/unit/test_go_verifier.py::test_go_vet_pins_the_local_toolchain`
- [ ] AC7: A disabled `go_vet` does not run. `tests/unit/test_go_verifier.py::test_go_vet_disabled_is_not_run`
- [ ] AC8: A project-wide failure keeps its diagnostics, advisory by default and blocking for a configured command. `tests/unit/test_go_verifier.py::test_go_vet_default_failure_is_advisory`
- [ ] AC9: An option-like filename reaches the command as a path. `tests/unit/test_go_verifier.py::test_go_vet_file_scoped_option_like_filename_is_not_parsed_as_flag` `tests/unit/test_gate_verifiers.py::test_option_like_filename_reaches_a_shell_verifier_as_a_path`
- [ ] AC10: An undeclared Go language does not run `go_vet`. `tests/unit/test_go_verifier.py::test_go_vet_is_not_run_for_an_undeclared_language`
- [ ] AC11: A project override can opt out of the local toolchain; with `go` absent that form is a blocking failure. `tests/unit/test_go_verifier.py::test_go_vet_override_can_opt_out_of_local_toolchain` `tests/unit/test_go_verifier.py::test_go_vet_opt_out_without_go_is_a_blocking_failure`
- [ ] AC12: `GOFLAGS` reaches `go` as inherited. `tests/unit/test_go_verifier.py::test_go_vet_does_not_force_goflags`
- [ ] AC13: A missing `go` binary is reported as `not_applicable`. `tests/unit/test_gate_verifiers.py::test_go_without_go_toolchain_names_the_binary`
- [ ] AC14: A timed-out run is a failure under the default policy. `tests/unit/test_go_verifier.py::test_go_vet_timeout_is_reported_as_a_failure`

## Verification Notes

As of 2026-11-30, no workflow under `.github/workflows/` installs Go. The two
toolchain-gated tests (AC1, AC2) therefore run only where the runner or
workstation already provides `go`; they were skipped on the authoring
workstation, and no run of them with a real toolchain has been observed. A
green CI is not evidence for those two tests. It is evidence for every
acceptance criterion, because each one names a test that runs without Go.

Statements about repoach’s own behaviour and the test, runnable without Go, that
asserts each. Tests are in `tests/unit/test_go_verifier.py` unless a file is
named.

| # | Statement | Test |
| --- | --- | --- |
| 1 | The Go row names `go_vet` | `test_gate_verifiers.py::test_go_without_go_toolchain_names_the_binary` |
| 2 | The default command is `vet ./...`, run from the root | `test_go_vet_runs_a_project_command_once` |
| 3 | The default command runs once for the group | `test_go_vet_runs_a_project_command_once` |
| 4 | The single outcome covers every changed path | `test_go_vet_runs_a_project_command_once` |
| 5 | An override without `{file}` runs once | `test_go_vet_runs_a_project_command_once` |
| 6 | An override with `{file}` runs per file | `test_go_vet_runs_a_project_command_once` |
| 7 | Exit status 0 passes | `test_go_vet_runs_a_project_command_once` |
| 8 | A default failure is advisory and keeps diagnostics | `test_go_vet_default_failure_is_advisory` |
| 9 | A configured command failure blocks and keeps diagnostics | `test_go_vet_default_failure_is_advisory` |
| 10 | A configured command marked advisory stays advisory | `test_go_vet_override_marked_advisory_stays_advisory` |
| 11 | Every file-scoped failure is kept | `test_go_vet_file_scoped_failures_are_all_reported` |
| 12 | A disabled `go_vet` does not run | `test_go_vet_disabled_is_not_run` |
| 13 | An undeclared Go language does not run `go_vet` | `test_go_vet_is_not_run_for_an_undeclared_language` |
| 14 | A missing `go` is `not_applicable` and named | `test_gate_verifiers.py::test_go_without_go_toolchain_names_the_binary` |
| 15 | Default and override run with `GOTOOLCHAIN=local` over an inherited value | `test_go_vet_pins_the_local_toolchain` |
| 16 | An `env` override opts out of the pin | `test_go_vet_override_can_opt_out_of_local_toolchain` |
| 17 | The opt-out form without `go` blocks with exit status 127 | `test_go_vet_opt_out_without_go_is_a_blocking_failure` |
| 18 | `GOFLAGS` is not forced | `test_go_vet_does_not_force_goflags` |
| 19 | An option-like path reaches `go_vet` as `./<path>` | `test_go_vet_file_scoped_option_like_filename_is_not_parsed_as_flag` |
| 20 | The substitution applies to other command verifiers | `test_gate_verifiers.py::test_option_like_filename_reaches_a_shell_verifier_as_a_path` |
| 21 | An ordinary path is passed unchanged | `test_go_vet_runs_a_project_command_once` |
| 22 | Doctor reports a missing `go` | `test_doctor_shows_go_vet_availability` |
| 23 | Doctor reports a found `go` and the advisory default | `test_doctor_shows_go_vet_found_and_advisory` |
| 24 | A timed-out run is a failure under the same policy | `test_go_vet_timeout_is_reported_as_a_failure` |
| 25 | `env_overrides` replaces inherited values; callers that omit it are unaffected | `test_go_vet_pins_the_local_toolchain`, `test_toolchain_spawn.py::test_run_argv_sets_the_typed_missing_module_flag` |
| 26 | A non-zero exit status is reported | `test_go_vet_opt_out_without_go_is_a_blocking_failure` |

Statements about Go’s own behaviour (sibling resolution, real vet diagnostics,
refusal of a newer Go) are exercised only by the two real-toolchain tests or not
at all, and have not been observed.

The lint and test columns of `docs/languages.md` name the tool a reader runs.
They are not `LanguageSpec` fields: its third field is `shebangs`.

## Open Questions
