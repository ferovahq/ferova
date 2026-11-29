from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest
from typer.testing import CliRunner

from repoach.cli.main import app
from repoach.gates.config import GatesConfig
from repoach.gates.verifiers import VerifierStatus, run_verifiers


def _config(command: str | None = None) -> GatesConfig:
    overrides = {"go_vet": command} if command is not None else {}
    return GatesConfig.from_mapping(
        {"project": {"languages": ["go"]}, "gates": {"verifier_commands": overrides}}
    )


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
    fake_go = tmp_path / "go"
    fake_go.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> calls\n')
    fake_go.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path))
    files = ["one.go", "two.go"]
    for path in files:
        (tmp_path / path).write_text("package fixture\n")

    assert run_verifiers(tmp_path, files, _config()).outcomes[0].status is VerifierStatus.PASS
    assert run_verifiers(tmp_path, files, _config("go vet {file}")).passed
    assert (tmp_path / "calls").read_text().splitlines() == [
        "vet ./...",
        "vet one.go",
        "vet two.go",
    ]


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
