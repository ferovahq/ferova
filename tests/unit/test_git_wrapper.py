"""Pin the ``.claude/scripts/git-wrapper.sh`` push contract.

The wrapper defines a ``git`` shell function that refuses
``git push --no-verify`` (or ``-n``) while the current branch is
``develop``, ``main`` or ``master``, refuses the ``EMERGENCY_PUSH`` bypass without a
TTY, and passes every other invocation through to the real ``git``.
``spec/*`` is no longer protected: the branch model is ``<type>/<slug>``
and ``spec`` is not a commit type.

Each test sources the wrapper in a non-interactive ``bash`` whose
``PATH`` leads with a fake ``git`` binary: it answers
``rev-parse --abbrev-ref HEAD`` with ``$FAKE_BRANCH`` and records every
other argv in ``$FAKE_GIT_LOG``, so a refusal shows as an empty log.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

_REPO = Path(__file__).resolve().parents[2]
_WRAPPER = _REPO / ".claude" / "scripts" / "git-wrapper.sh"
_BASH = shutil.which("bash") or "bash"

_FAKE_GIT = """#!/bin/sh
if [ "$1" = "rev-parse" ] && [ "$2" = "--abbrev-ref" ]; then
    echo "$FAKE_BRANCH"
    exit 0
fi
echo "$*" >> "$FAKE_GIT_LOG"
exit 0
"""


def _run_push(
    tmp_path: Path,
    branch: str,
    *push_args: str,
    emergency: bool = False,
) -> tuple[subprocess.CompletedProcess[str], str]:
    """Source the wrapper and run ``git push <push_args>`` on ``branch``.

    Returns the completed process and the argv lines the fake ``git``
    received for anything other than the branch lookup.
    """
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake = bin_dir / "git"
    fake.write_text(_FAKE_GIT, encoding="utf-8")
    fake.chmod(0o755)
    log = tmp_path / "git.log"
    dropped = {"EMERGENCY_PUSH", "BASH_ENV", "ENV"}
    env = {key: value for key, value in os.environ.items() if key not in dropped}
    env.update(
        {
            "PATH": f"{bin_dir}{os.pathsep}{env.get('PATH', '')}",
            "FAKE_BRANCH": branch,
            "FAKE_GIT_LOG": str(log),
            "HOME": str(tmp_path),
        }
    )
    if emergency:
        env["EMERGENCY_PUSH"] = "1"
    result = subprocess.run(
        [_BASH, "-c", 'source "$0" && git push "$@"', str(_WRAPPER), *push_args],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        env=env,
        cwd=tmp_path,
        timeout=30,
    )
    recorded = log.read_text(encoding="utf-8") if log.exists() else ""
    return result, recorded


@pytest.mark.parametrize("branch", ["develop", "main", "master"])
@pytest.mark.parametrize("flag", ["--no-verify", "-n"])
def test_no_verify_push_is_refused_on_protected_branches(
    tmp_path: Path, branch: str, flag: str
) -> None:
    result, recorded = _run_push(tmp_path, branch, flag, "origin", branch)
    assert result.returncode == 1
    assert "--no-verify is DISABLED on protected branches" in result.stderr
    assert f"Branch: {branch}" in result.stderr
    assert recorded == ""


@pytest.mark.parametrize("branch", ["develop", "main", "master"])
def test_emergency_bypass_is_refused_without_a_tty(tmp_path: Path, branch: str) -> None:
    result, recorded = _run_push(tmp_path, branch, "--no-verify", "origin", branch, emergency=True)
    assert result.returncode == 1
    assert "no TTY available" in result.stderr
    assert recorded == ""
    assert not (tmp_path / ".push-audit.log").exists()


@pytest.mark.parametrize("branch", ["develop", "main", "master"])
def test_plain_push_on_protected_branches_reaches_git(tmp_path: Path, branch: str) -> None:
    result, recorded = _run_push(tmp_path, branch, "origin", branch)
    assert result.returncode == 0
    assert recorded == f"push origin {branch}\n"


@pytest.mark.parametrize("branch", ["docs/uniform-agent-rules", "feat/sp-x-impl", "spec/legacy"])
def test_no_verify_push_on_other_branches_reaches_git(tmp_path: Path, branch: str) -> None:
    result, recorded = _run_push(tmp_path, branch, "--no-verify", "origin", branch)
    assert result.returncode == 0
    assert recorded == f"push --no-verify origin {branch}\n"
    assert "DISABLED" not in result.stderr
