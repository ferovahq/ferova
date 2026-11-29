from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest
from typer.testing import CliRunner

from repoach.cli.main import app
from repoach.gates.config import GatesConfig
from repoach.gates.selectors import (
    SelectorKind,
    parse_selector,
    promised_file,
    run_selector,
    selector_present,
)
from repoach.gates.verifiers import VerifierStatus, run_verifiers


def _config(command: str | None = None) -> GatesConfig:
    overrides = {"cargo_check": command} if command is not None else {}
    return GatesConfig.from_mapping(
        {"project": {"languages": ["rust"]}, "gates": {"verifier_commands": overrides}}
    )


@pytest.fixture
def crate(tmp_path: Path) -> Path:
    if shutil.which("cargo") is None:
        pytest.skip("Cargo toolchain not installed")
    (tmp_path / "Cargo.toml").write_text(
        '[package]\nname = "fixture"\nversion = "0.1.0"\nedition = "2021"\n'
    )
    (tmp_path / "src").mkdir()
    (tmp_path / "src/lib.rs").write_text("pub fn value() -> u32 { 2 }\n")
    return tmp_path


def test_cargo_check_valid_and_invalid_crates(crate: Path) -> None:
    paths = ["src/lib.rs"]
    valid = run_verifiers(crate, paths, _config())
    assert valid.outcomes[0].verifier == "cargo_check"
    assert valid.outcomes[0].status is VerifierStatus.PASS

    (crate / "src/lib.rs").write_text('pub fn value() -> u32 { "invalid" }\n')
    invalid = run_verifiers(crate, paths, _config())
    explicit = run_verifiers(crate, paths, _config("cargo check --workspace"))

    assert invalid.passed
    assert invalid.outcomes[0].status is VerifierStatus.ADVISORY
    assert not explicit.passed
    assert explicit.outcomes[0].status is VerifierStatus.FAIL
    assert "src/lib.rs:" in explicit.outcomes[0].detail
    assert "mismatched types" in explicit.outcomes[0].detail


def test_cargo_check_runs_a_project_command_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake_cargo = tmp_path / "cargo"
    fake_cargo.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> calls\n')
    fake_cargo.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path))
    files = ["one.rs", "two.rs"]
    for path in files:
        (tmp_path / path).write_text("pub fn value() -> u32 { 2 }\n")

    report = run_verifiers(tmp_path, files, _config())

    assert report.outcomes[0].status is VerifierStatus.PASS
    assert (tmp_path / "calls").read_text().splitlines() == ["check --workspace"]


def test_doctor_shows_cargo_check_availability(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "repoach.toml").write_text('[project]\nlanguages = ["rust"]\n')
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    git = shutil.which("git")
    assert git is not None
    (bin_dir / "git").symlink_to(git)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PATH", str(bin_dir))

    result = CliRunner().invoke(app, ["doctor", "--gates"])

    assert result.exit_code == 0, result.output
    row = next(line for line in result.output.splitlines() if line.startswith("rust "))
    assert row.split()[1:4] == ["yes", ".rs", "cargo"]
    assert "cargo_check=missing: cargo" in row


def test_cargo_selector_runs_the_exact_test(crate: Path) -> None:
    (crate / "src/lib.rs").write_text(
        """
#[cfg(test)]
mod tests {
    #[test]
    fn addition() { assert_eq!(1 + 1, 2); }
    #[test]
    fn addition_other() { panic!("must not run"); }
    #[test]
    #[ignore]
    fn ignored() {}
    fn helper() {}
}
"""
    )
    config = _config()
    selector = parse_selector("cargo test tests::addition")
    assert selector is not None and selector.kind is SelectorKind.CARGO
    assert promised_file(selector.raw) is None
    assert selector_present(crate, selector)
    passed, tail = run_selector(crate, selector, config)
    assert passed, tail

    helper = parse_selector("cargo test tests::helper")
    assert helper is not None
    assert not selector_present(crate, helper)

    for name in ("other::addition", "tests::ignored"):
        absent = parse_selector(f"cargo test {name}")
        assert absent is not None
        passed, tail = run_selector(crate, absent, config)
        assert not passed
        assert f"no passing Cargo test matched {name!r}" in tail


@pytest.mark.parametrize(
    "text",
    ["cargo test", "cargo test --workspace", "cargo test addition -- --exact", "cargo check"],
)
def test_cargo_selector_rejects_flags(text: str) -> None:
    assert parse_selector(text) is None
