---
id: SP-DOCTOR-INSTALL-HINTS
title: Install hints for missing tools in doctor
version: 0.2
status: approved
author: agent
created: 2026-11-29
updated: 2026-11-30

owns:
  code: []
  resources: []

depends_on: [SP-UNIVERSAL-GATES]
provides_to: []

constraints: {}
---

# Install hints for missing tools in doctor

## Intent

Help developers install the tools needed to run Python, Go, and Rust checks by printing actionable guidance in `repoach doctor --gates`.

## Context

Doctor already uses lockfiles to suggest Node dependency installation. It reports the configured languages even when a language has no registered verifier. See [#226](https://github.com/repoachhq/repoach/issues/226).

## Goals

- G1: Show installation guidance for missing `ruff`, `pytest`, `go`, and `cargo` alongside their declared language rows.
- G2: Show guidance only when the relevant executable is absent on `PATH`.

## Non-Goals

Installing software automatically or changing the verifier outcomes.

## Assumptions

The documented toolchain is the standard one for the declared language. A project can install the tool with its own package manager.

## Interface

`repoach doctor --gates` prints an install hint below the declared language row for each missing standard tool.

## Behavior

### Nominal

For each declared language, check its standard executables on `PATH` and print a hint for each absent executable.

### Edge cases

Omit hints for tools already on `PATH` and languages the project did not declare. Keep Node’s existing lockfile-based hint.

### Failure scenarios

Doctor succeeds when tools are missing and reports the information as guidance.

## Architecture Impact

This spec extends the verifier and language contracts owned by SP-UNIVERSAL-GATES.

## Acceptance Criteria

- [ ] AC1: Doctor shows hints for absent Python, Go, and Rust tools and omits hints for tools found on PATH. `tests/unit/test_doctor_node_install_hint.py::test_doctor_gates_hints_for_missing_toolchains`
- [ ] AC2: Doctor omits hints for languages the project did not declare. `tests/unit/test_doctor_node_install_hint.py::test_doctor_gates_omits_hints_for_undeclared_languages`
- [ ] AC3: The existing Node install hint still uses the package lockfile. `tests/unit/test_doctor_node_install_hint.py::test_doctor_gates_prints_one_install_line`

## Open Questions
