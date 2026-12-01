"""Tests for the ``cargo_check`` verifier and Cargo selectors (SP-LANG-RUST-VERIFIER)."""

from __future__ import annotations

import shutil
import subprocess
import time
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

_OPT_IN = "cargo check --workspace"
"""The documented opt-in command."""


def _config(
    command: str | None = None,
    *,
    advisory: tuple[str, ...] = (),
    disabled: tuple[str, ...] = (),
) -> GatesConfig:
    overrides = {"cargo_check": command} if command is not None else {}
    return GatesConfig.from_mapping(
        {
            "project": {"languages": ["rust"]},
            "gates": {
                "verifier_commands": overrides,
                "advisory_verifiers": list(advisory),
                "disabled_verifiers": list(disabled),
            },
        }
    )


def _fake_cargo(root: Path, monkeypatch: pytest.MonkeyPatch, script: str) -> list[str]:
    """Put a shell ``cargo`` alone on ``PATH``; write two changed Rust files."""
    fake_cargo = root / "cargo"
    fake_cargo.write_text(f'#!/bin/sh\nprintf "%s\\n" "$*" >> calls\n{script}\n')
    fake_cargo.chmod(0o755)
    monkeypatch.setenv("PATH", str(root))
    files = ["one.rs", "two.rs"]
    for path in files:
        (root / path).write_text("pub fn value() -> u32 { 2 }\n")
    return files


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
    valid = run_verifiers(crate, paths, _config(_OPT_IN))
    assert valid.outcomes[0].verifier == "cargo_check"
    assert valid.outcomes[0].status is VerifierStatus.PASS

    (crate / "src/lib.rs").write_text('pub fn value() -> u32 { "invalid" }\n')
    advisory = run_verifiers(crate, paths, _config(_OPT_IN, advisory=("cargo_check",)))
    blocking = run_verifiers(crate, paths, _config(_OPT_IN))

    assert advisory.passed
    assert advisory.outcomes[0].status is VerifierStatus.ADVISORY
    assert not blocking.passed
    assert blocking.outcomes[0].status is VerifierStatus.FAIL
    assert "src/lib.rs:" in blocking.outcomes[0].detail
    assert "mismatched types" in blocking.outcomes[0].detail


def test_cargo_check_is_skipped_without_opt_in(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = _fake_cargo(tmp_path, monkeypatch, "exit 0")

    report = run_verifiers(tmp_path, files, _config())

    assert not (tmp_path / "calls").exists()
    assert report.passed
    [outcome] = report.outcomes
    assert outcome.verifier == "cargo_check"
    assert outcome.status is VerifierStatus.NOT_APPLICABLE
    assert outcome.paths == tuple(files)
    assert outcome.detail.startswith("skipped: cargo_check runs the build scripts")
    assert "procedural macros" in outcome.detail
    assert '"<command>" under [gates].verifier_commands' in outcome.detail


def test_cargo_check_empty_override_is_not_an_opt_in(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = _fake_cargo(tmp_path, monkeypatch, "exit 0")

    report = run_verifiers(tmp_path, files, _config(""))

    assert not (tmp_path / "calls").exists()
    assert report.outcomes[0].detail.startswith("skipped: cargo_check")


def test_cargo_check_runs_a_project_command_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = _fake_cargo(tmp_path, monkeypatch, "exit 0")

    report = run_verifiers(tmp_path, files, _config(_OPT_IN))

    assert report.outcomes[0].status is VerifierStatus.PASS
    assert report.outcomes[0].paths == tuple(files)
    assert (tmp_path / "calls").read_text().splitlines() == ["check --workspace"]


def test_cargo_check_file_override_runs_per_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = _fake_cargo(tmp_path, monkeypatch, "exit 0")

    report = run_verifiers(tmp_path, files, _config("cargo check --bin {file}"))

    [outcome] = report.outcomes
    assert outcome.status is VerifierStatus.PASS
    assert outcome.paths == tuple(files)
    assert (tmp_path / "calls").read_text().splitlines() == [
        "check --bin one.rs",
        "check --bin two.rs",
    ]


def test_cargo_check_opted_in_without_cargo_is_not_applicable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PATH", str(tmp_path))
    (tmp_path / "one.rs").write_text("pub fn value() -> u32 { 2 }\n")

    report = run_verifiers(tmp_path, ["one.rs"], _config(_OPT_IN))

    [outcome] = report.outcomes
    assert outcome.status is VerifierStatus.NOT_APPLICABLE
    assert outcome.detail == "binary not found: cargo"


def test_cargo_check_opt_in_failure_blocks_unless_advisory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = _fake_cargo(
        tmp_path, monkeypatch, 'echo "src/lib.rs:1:25: mismatched types" >&2\nexit 101'
    )

    blocking = run_verifiers(tmp_path, files, _config(_OPT_IN))
    advisory = run_verifiers(tmp_path, files, _config(_OPT_IN, advisory=("cargo_check",)))

    assert not blocking.passed
    assert blocking.outcomes[0].status is VerifierStatus.FAIL
    assert "mismatched types" in blocking.outcomes[0].detail
    assert advisory.passed
    assert advisory.outcomes[0].status is VerifierStatus.ADVISORY
    assert "mismatched types" in advisory.outcomes[0].detail


def test_cargo_check_disabled_wins_over_opt_in(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = _fake_cargo(tmp_path, monkeypatch, "exit 0")

    report = run_verifiers(tmp_path, files, _config(_OPT_IN, disabled=("cargo_check",)))

    assert not (tmp_path / "calls").exists()
    assert report.outcomes[0].status is VerifierStatus.NOT_APPLICABLE
    assert report.outcomes[0].detail == "disabled by [gates].disabled_verifiers"


@pytest.mark.parametrize(
    ("toml", "opt_in_note"),
    [
        ('[project]\nlanguages = ["rust"]\n', True),
        (
            '[project]\nlanguages = ["rust"]\n'
            f'[gates.verifier_commands]\ncargo_check = "{_OPT_IN}"\n',
            False,
        ),
    ],
)
def test_doctor_shows_cargo_check_availability(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, toml: str, opt_in_note: bool
) -> None:
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "repoach.toml").write_text(toml)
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
    note = "skipped until declared in [gates].verifier_commands: runs project code"
    assert (note in row) is opt_in_note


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


def test_cargo_selector_with_zero_passing_tests_does_not_pass(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _fake_cargo(tmp_path, monkeypatch, 'echo "test result: ok. 0 passed; 0 failed"')
    selector = parse_selector("cargo test tests::absent")
    assert selector is not None

    passed, tail = run_selector(tmp_path, selector, _config())

    assert not passed
    assert "no passing Cargo test matched 'tests::absent'" in tail
    assert (tmp_path / "calls").read_text().splitlines() == [
        "test --workspace tests::absent -- --exact"
    ]


@pytest.mark.parametrize(
    ("source", "present"),
    [
        ('#[tokio::test(flavor = "multi_thread")]\nasync fn target() {}\n', True),
        ("#[test]\n#[should_panic]\nfn target() {}\n", True),
        ("#[test]\n/// Documented.\n// Noted.\nfn target() {}\n", True),
        ("#[test]\npub fn target() {}\n", True),
        ("#[test]\npub(crate) fn target() {}\n", True),
        ("#[tokio::test]\npub(in crate::tests) async fn target() {}\n", True),
        ('#[test]\n#[should_panic(expected = "a]b")]\nfn target() {}\n', True),
        ("#[test]\n#[rstest(case(vec![1]))]\nfn target() {}\n", True),
        ("#[test] #[ignore]\nfn target() {}\n", True),
        ("#[test]\n// fn target() {}\nfn other() {}\n", False),
        ("pub fn target() {}\n", False),
    ],
)
def test_cargo_test_present_matches_attribute_variants(
    tmp_path: Path, source: str, present: bool
) -> None:
    (tmp_path / "lib.rs").write_text(source)
    selector = parse_selector("cargo test tests::target")
    assert selector is not None

    assert selector_present(tmp_path, selector) is present


@pytest.mark.parametrize(
    "source",
    [
        "#[test]\n" + "#[]" * 3000 + "x",
        "#[test(" + ")" * 3000,
        "\n" * 200000,
        "#[test]" + "//x\n" * 20000,
    ],
    ids=["empty-attributes", "open-test-parens", "blank-lines", "comment-lines"],
)
def test_cargo_test_present_is_linear_on_hostile_sources(tmp_path: Path, source: str) -> None:
    (tmp_path / "lib.rs").write_text(source)
    selector = parse_selector("cargo test tests::target")
    assert selector is not None

    started = time.perf_counter()
    present = selector_present(tmp_path, selector)
    elapsed = time.perf_counter() - started

    assert not present
    assert elapsed < 2.0


def test_cargo_selector_names_no_promised_file(tmp_path: Path) -> None:
    (tmp_path / "lib.rs").write_text("#[test]\nfn other() {}\nfn helper() {}\n")
    selector = parse_selector("cargo test tests::helper")
    assert selector is not None and selector.kind is SelectorKind.CARGO

    assert promised_file(selector.raw) is None
    assert not selector_present(tmp_path, selector)


def test_cargo_selector_without_cargo_does_not_pass(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PATH", str(tmp_path))
    selector = parse_selector("cargo test tests::addition")
    assert selector is not None

    passed, tail = run_selector(tmp_path, selector, _config())

    assert not passed
    assert "command not found: cargo" in tail


@pytest.mark.parametrize("directory", ["target", ".hidden"])
def test_cargo_test_present_ignores_build_and_dot_directories(
    tmp_path: Path, directory: str
) -> None:
    (tmp_path / directory).mkdir()
    (tmp_path / directory / "lib.rs").write_text("#[test]\nfn target() {}\n")
    selector = parse_selector("cargo test target")
    assert selector is not None

    assert not selector_present(tmp_path, selector)


def test_cargo_test_present_ignores_symlinked_sources(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "lib.rs").write_text("#[test]\nfn target() {}\n")
    root = tmp_path / "root"
    root.mkdir()
    (root / "linked.rs").symlink_to(outside / "lib.rs")
    (root / "linked_dir").symlink_to(outside, target_is_directory=True)
    selector = parse_selector("cargo test tests::target")
    assert selector is not None

    assert not selector_present(root, selector)


def test_cargo_test_present_skips_unreadable_source(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    unreadable = tmp_path / "unreadable.rs"
    unreadable.write_text("#[test]\nfn other() {}\n")
    (tmp_path / "src").mkdir()
    (tmp_path / "src/lib.rs").write_text("#[test]\nfn target() {}\n")
    real_read_text = Path.read_text
    read: list[Path] = []

    def read_text(path: Path, *args: object, **kwargs: object) -> str:
        read.append(path)
        if path == unreadable:
            raise PermissionError(13, "Permission denied", str(path))
        return real_read_text(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", read_text)
    selector = parse_selector("cargo test tests::target")
    assert selector is not None

    assert selector_present(tmp_path, selector)
    assert read == [unreadable, tmp_path / "src/lib.rs"]


def test_cargo_selector_with_an_ignored_test_does_not_pass(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _fake_cargo(tmp_path, monkeypatch, 'echo "test result: ok. 0 passed; 0 failed; 1 ignored"')
    selector = parse_selector("cargo test tests::ignored")
    assert selector is not None

    passed, tail = run_selector(tmp_path, selector, _config())

    assert not passed
    assert "no passing Cargo test matched 'tests::ignored'" in tail


def test_cargo_selector_passes_when_one_of_several_binaries_runs_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _fake_cargo(
        tmp_path,
        monkeypatch,
        'echo "test result: ok. 0 passed; 0 failed"\necho "test result: ok. 1 passed; 0 failed"',
    )
    selector = parse_selector("cargo test tests::present")
    assert selector is not None

    passed, tail = run_selector(tmp_path, selector, _config())

    assert passed, tail
    assert (tmp_path / "calls").read_text().splitlines() == [
        "test --workspace tests::present -- --exact"
    ]


def test_cargo_selector_with_a_failing_exit_does_not_pass(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _fake_cargo(tmp_path, monkeypatch, 'echo "test result: ok. 1 passed; 0 failed"\nexit 101')
    selector = parse_selector("cargo test tests::present")
    assert selector is not None

    passed, tail = run_selector(tmp_path, selector, _config())

    assert not passed
    assert "exit status 101" in tail


@pytest.mark.parametrize(
    "text",
    ["cargo test", "cargo test --workspace", "cargo test addition -- --exact", "cargo check"],
)
def test_cargo_selector_rejects_flags(text: str) -> None:
    assert parse_selector(text) is None
