"""The ``ci.yml`` ``test`` job puts cargo on PATH before its pytest steps.

The real-toolchain cargo tests skip when cargo is absent, so the job
reuses a rustup already under ``CARGO_HOME`` or installs the stable
toolchain, then logs ``cargo --version``. Only the ``test`` job runs
pytest over ``tests/unit``, so no other job carries these steps.
"""

from __future__ import annotations

from pathlib import Path

import yaml

_CI = Path(__file__).resolve().parents[2] / ".github" / "workflows" / "ci.yml"
_LOCATE = "Locate Rust toolchain"
_INSTALL = "Install Rust toolchain (stable, minimal profile)"
_VERSION = "Rust toolchain version"


def _jobs() -> dict:
    return yaml.safe_load(_CI.read_text(encoding="utf-8"))["jobs"]


def _names(job: dict) -> list[str]:
    return [str(step.get("name", "")) for step in job["steps"]]


def _step(job: dict, name: str) -> dict:
    matches = [step for step in job["steps"] if step.get("name") == name]
    assert len(matches) == 1, name
    return matches[0]


def test_test_job_provisions_cargo_before_pytest() -> None:
    names = _names(_jobs()["test"])
    first_pytest = min(i for i, name in enumerate(names) if name.startswith("Pytest"))
    assert names.index(_LOCATE) < names.index(_INSTALL) < names.index(_VERSION) < first_pytest


def test_existing_rustup_is_reused_without_an_install() -> None:
    job = _jobs()["test"]
    locate = _step(job, _LOCATE)
    assert locate["id"] == "rust"
    assert '"${CARGO_HOME:-$HOME/.cargo}/bin"' in locate["run"]
    assert '>> "$GITHUB_PATH"' in locate["run"]
    install = _step(job, _INSTALL)
    assert "steps.rust.outputs.found != 'true'" in install["if"]


def test_install_uses_the_pinned_action_on_stable() -> None:
    install = _step(_jobs()["test"], _INSTALL)
    assert install["uses"].startswith("dtolnay/rust-toolchain@")
    assert install["with"] == {"toolchain": "stable"}


def test_test_job_logs_the_cargo_version() -> None:
    version = _step(_jobs()["test"], _VERSION)
    assert version["run"].strip() == "cargo --version"
    assert version["if"] == "needs.gate.outputs.job_test == 'true'"


def test_only_the_test_job_provisions_rust() -> None:
    for job_id, job in _jobs().items():
        if job_id == "test":
            continue
        assert not {_LOCATE, _INSTALL, _VERSION} & set(_names(job)), job_id
