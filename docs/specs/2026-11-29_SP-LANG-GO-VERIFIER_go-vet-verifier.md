---
id: SP-LANG-GO-VERIFIER
title: Go vet verifier for changed Go files
version: 0.5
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

Installing Go on CI runners, which is a workflow or runner change. AC1 and
AC2 need a real toolchain and report as skipped, with the reason, where it is
absent. Argv, grouping, failure policy and environment are verified on every
runner against a shell `go` at the process boundary (AC3 and AC5 to AC10).

## Assumptions

The project provides a Go module or configures a command for its layout. The default command needs Go on `PATH`.

## Interface

`run_verifiers(root, paths, config)` returns a `go_vet` outcome covering the changed Go paths. `go_vet` accepts the existing command override and disable settings.

## Behavior

### Nominal

Run the default package command once for the group of Go files. An override containing `{file}` runs separately for each changed file.

The default and the overriding command run with `GOTOOLCHAIN=local`,
replacing any inherited value: a `go` or `toolchain` directive in the checked
`go.mod` must not make a gate fetch and execute another toolchain. A module
requiring a newer Go than the installed one therefore fails vet with Go’s own
message. A project that wants switching says so in its override
(`env GOTOOLCHAIN=auto go vet ./...`).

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

Diagnostic output is preserved on failure. The verifier is advisory by default and becomes blocking for a configured command unless configured as advisory.

## Architecture Impact

This spec extends the verifier and language contracts owned by SP-UNIVERSAL-GATES.
`run_argv` gains an optional `env_overrides` mapping applied over the scrubbed
environment; callers that omit it are unaffected.

## Acceptance Criteria

- [ ] AC1: Go vet passes when the changed file depends on a sibling in its package. `tests/unit/test_go_verifier.py::test_go_vet_passes_with_package_siblings`
- [ ] AC2: A fixture that fails vet produces an advisory outcome by default and a blocking outcome with an override. `tests/unit/test_go_verifier.py::test_go_vet_reports_diagnostics`
- [ ] AC3: A project command runs once for a group, and a file-scoped override runs per file. `tests/unit/test_go_verifier.py::test_go_vet_runs_a_project_command_once`
- [ ] AC4: Doctor lists the Go verifier and identifies a missing binary. `tests/unit/test_go_verifier.py::test_doctor_shows_go_vet_availability`
- [ ] AC5: Failures of every file-scoped run are kept, blocking unless configured as advisory. `tests/unit/test_go_verifier.py::test_go_vet_file_scoped_failures_are_all_reported` `tests/unit/test_go_verifier.py::test_go_vet_override_marked_advisory_stays_advisory`
- [ ] AC6: The default and an overriding command run with the local toolchain. `tests/unit/test_go_verifier.py::test_go_vet_pins_the_local_toolchain`
- [ ] AC7: A disabled `go_vet` does not run. `tests/unit/test_go_verifier.py::test_go_vet_disabled_is_not_run`
- [ ] AC8: A project-wide failure keeps its diagnostics, advisory by default and blocking for a configured command. `tests/unit/test_go_verifier.py::test_go_vet_default_failure_is_advisory`
- [ ] AC9: An option-like filename reaches the command as a path. `tests/unit/test_go_verifier.py::test_go_vet_file_scoped_option_like_filename_is_not_parsed_as_flag`
- [ ] AC10: An undeclared Go language does not run `go_vet`. `tests/unit/test_go_verifier.py::test_go_vet_is_not_run_for_an_undeclared_language`

## Verification Notes

As of 2026-11-30, no workflow under `.github/workflows/` installs Go. The two
toolchain-gated tests (AC1, AC2) therefore run only where the runner or
workstation already provides `go`; they were skipped on the authoring
workstation, and no run of them with a real toolchain has been observed. A
green CI is not evidence for AC1 or AC2. The coverage of every changed path by
the single project-wide outcome is asserted without Go (AC3).

## Open Questions
