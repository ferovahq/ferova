---
id: SP-LANG-GO-VERIFIER
title: Go vet verifier for changed Go files
version: 0.2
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

## Non-Goals

Package filtering beyond the project’s default command and changes to Go test selectors.

## Assumptions

The project provides a Go module or configures a command for its layout. The default command needs Go on `PATH`.

## Interface

`run_verifiers(root, paths, config)` returns a `go_vet` outcome covering the changed Go paths. `go_vet` accepts the existing command override and disable settings.

## Behavior

### Nominal

Run the default package command once for the group of Go files. An override containing `{file}` runs separately for each changed file.

### Edge cases

An undeclared Go language uses the existing undeclared-language outcome. A missing binary is reported as `not_applicable`.

### Failure scenarios

Diagnostic output is preserved on failure. The verifier is advisory by default and becomes blocking for a configured command unless configured as advisory.

## Architecture Impact

This spec extends the verifier and language contracts owned by SP-UNIVERSAL-GATES.

## Acceptance Criteria

- [ ] AC1: Go vet passes when the changed file depends on a sibling in its package. `tests/unit/test_go_verifier.py::test_go_vet_passes_with_package_siblings`
- [ ] AC2: A fixture that fails vet produces an advisory outcome by default and a blocking outcome with an override. `tests/unit/test_go_verifier.py::test_go_vet_reports_diagnostics`
- [ ] AC3: A project command runs once for a group, and a file-scoped override runs per file. `tests/unit/test_go_verifier.py::test_go_vet_runs_a_project_command_once`
- [ ] AC4: Doctor lists the Go verifier and identifies a missing binary. `tests/unit/test_go_verifier.py::test_doctor_shows_go_vet_availability`

## Open Questions
