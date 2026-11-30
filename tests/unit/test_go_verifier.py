"""Tests for the ``go_vet`` verifier (SP-LANG-GO-VERIFIER)."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest
from typer.testing import CliRunner

from repoach.cli.main import app
from repoach.gates.config import GatesConfig
from repoach.gates.verifiers import VerifierStatus, run_verifiers


def _config(
    command: str | None = None,
    *,
    advisory: tuple[str, ...] = (),
    disabled: tuple[str, ...] = (),
) -> GatesConfig:
    overrides = {"go_vet": command} if command is not None else {}
    return GatesConfig.from_mapping(
        {
            "project": {"languages": ["go"]},
            "gates": {
                "verifier_commands": overrides,
                "advisory_verifiers": list(advisory),
                "disabled_verifiers": list(disabled),
            },
        }
    )


def _fake_go(root: Path, monkeypatch: pytest.MonkeyPatch, script: str) -> list[str]:
    """Put a shell ``go`` alone on ``PATH`` and write the two changed files."""
    fake_go = root / "go"
    fake_go.write_text(f"#!/bin/sh\n{script}\n")
    fake_go.chmod(0o755)
    monkeypatch.setenv("PATH", str(root))
    files = ["one.go", "two.go"]
    for path in files:
        (root / path).write_text("package fixture\n")
    return files


@pytest.fixture
def go_module(tmp_path: Path) -> Path:
    go = shutil.which("go")
    if go is None or subprocess.run([go, "version"], capture_output=True, check=False).returncode:
        pytest.skip("Go toolchain not installed")
    (tmp_path / "go.mod").write_text("module example.com/fixture\n\ngo 1.21\n")
    (tmp_path / "helper.go").write_text("package fixture\nfunc helper() int { return 2 }\n")
    return tmp_path


def test_go_vet_passes_with_package_siblings(go_module: Path) -> None:
    (go_module / "use.go").write_text("package fixture\nfunc Use() int { return helper() }\n")

    report = run_verifiers(go_module, ["use.go"], _config())

    (outcome,) = report.outcomes
    assert outcome.verifier == "go_vet"
    assert outcome.status is VerifierStatus.PASS
    assert outcome.paths == ("use.go",)


def test_go_vet_reports_diagnostics(go_module: Path) -> None:
    (go_module / "bad.go").write_text('package fixture\nfunc Bad() int { return "bad" }\n')

    default = run_verifiers(go_module, ["bad.go"], _config())
    explicit = run_verifiers(go_module, ["bad.go"], _config("go vet ./..."))

    assert default.passed
    assert default.outcomes[0].status is VerifierStatus.ADVISORY
    assert not explicit.passed
    assert explicit.outcomes[0].status is VerifierStatus.FAIL
    assert "bad.go:" in explicit.outcomes[0].detail
    assert "cannot use" in explicit.outcomes[0].detail


def test_go_vet_runs_a_project_command_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = _fake_go(tmp_path, monkeypatch, 'printf "%s\\n" "$*" >> calls')

    default = run_verifiers(tmp_path, files, _config())
    assert default.outcomes[0].status is VerifierStatus.PASS
    assert default.outcomes[0].paths == ("one.go", "two.go")
    assert run_verifiers(tmp_path, files, _config("go vet ./pkg")).passed
    assert run_verifiers(tmp_path, files, _config("go vet {file}")).passed
    assert (tmp_path / "calls").read_text().splitlines() == [
        "vet ./...",
        "vet ./pkg",
        "vet one.go",
        "vet two.go",
    ]


@pytest.mark.parametrize(
    ("command", "status"),
    [(None, VerifierStatus.ADVISORY), ("go vet ./...", VerifierStatus.FAIL)],
)
def test_go_vet_default_failure_is_advisory(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    command: str | None,
    status: VerifierStatus,
) -> None:
    files = _fake_go(tmp_path, monkeypatch, 'printf "project diagnostic\\n"\nexit 1')

    report = run_verifiers(tmp_path, files, _config(command))

    (outcome,) = report.outcomes
    assert outcome.status is status
    assert "project diagnostic" in outcome.detail


@pytest.mark.parametrize("name", ["-x.go", "+x.go", "@x.go"])
def test_go_vet_file_scoped_option_like_filename_is_not_parsed_as_flag(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    _fake_go(tmp_path, monkeypatch, 'printf "%s\\n" "$@" >> calls')
    (tmp_path / name).write_text("package fixture\n")

    assert run_verifiers(tmp_path, [name], _config("go vet {file}")).passed
    assert (tmp_path / "calls").read_text().splitlines() == ["vet", f"./{name}"]


def test_go_vet_is_not_run_for_an_undeclared_language(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = _fake_go(tmp_path, monkeypatch, "printf ran > calls")
    config = GatesConfig.from_mapping({"project": {"languages": ["python"]}})

    (outcome,) = run_verifiers(tmp_path, files, config).outcomes

    assert outcome.status is VerifierStatus.NOT_APPLICABLE
    assert outcome.detail == "language not declared: go"
    assert not (tmp_path / "calls").exists()


@pytest.mark.parametrize(
    ("advisory", "status"),
    [((), VerifierStatus.FAIL), (("go_vet",), VerifierStatus.ADVISORY)],
)
def test_go_vet_file_scoped_failures_are_all_reported(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    advisory: tuple[str, ...],
    status: VerifierStatus,
) -> None:
    files = _fake_go(tmp_path, monkeypatch, 'printf "diagnostic for %s\\n" "$2"\nexit 1')

    report = run_verifiers(tmp_path, files, _config("go vet {file}", advisory=advisory))

    (outcome,) = report.outcomes
    assert outcome.status is status
    assert "diagnostic for one.go" in outcome.detail
    assert "diagnostic for two.go" in outcome.detail


def test_go_vet_override_marked_advisory_stays_advisory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = _fake_go(tmp_path, monkeypatch, "exit 1")

    report = run_verifiers(tmp_path, files, _config("go vet ./...", advisory=("go_vet",)))

    assert report.passed
    assert report.outcomes[0].status is VerifierStatus.ADVISORY


def test_go_vet_disabled_is_not_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    files = _fake_go(tmp_path, monkeypatch, "printf ran > calls")

    report = run_verifiers(tmp_path, files, _config(disabled=("go_vet",)))

    assert report.outcomes[0].status is VerifierStatus.NOT_APPLICABLE
    assert report.outcomes[0].detail == "disabled by [gates].disabled_verifiers"
    assert not (tmp_path / "calls").exists()


@pytest.mark.parametrize("command", [None, "go vet {file}"])
def test_go_vet_pins_the_local_toolchain(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, command: str | None
) -> None:
    files = _fake_go(tmp_path, monkeypatch, 'printf "%s\\n" "$GOTOOLCHAIN" >> toolchains')
    monkeypatch.setenv("GOTOOLCHAIN", "auto")

    assert run_verifiers(tmp_path, files, _config(command)).passed
    assert set((tmp_path / "toolchains").read_text().splitlines()) == {"local"}


def test_doctor_shows_go_vet_availability(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "repoach.toml").write_text('[project]\nlanguages = ["go"]\n')
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    git = shutil.which("git")
    assert git is not None
    (bin_dir / "git").symlink_to(git)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PATH", str(bin_dir))

    result = CliRunner().invoke(app, ["doctor", "--gates"])

    assert result.exit_code == 0, result.output
    row = next(line for line in result.output.splitlines() if line.startswith("go "))
    assert " yes " in row
    assert "go_vet=missing: go" in row
