"""Helpers shared by the split forge recorder redaction tests (SP-RECORDER-REDACTS-BY-CLASS)."""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any, cast

import pytest

from repoach.core import denylist as deny_list
from repoach.forge import (
    closure,
    fixture_judge,
    fixture_pipeline,
    recording,
)
from repoach.forge.fixture_reading import (
    SYNTHETIC_IDS_KEY,
)
from repoach.forge.github import GitHubForge
from repoach.forge.gitlab import GitLabForge
from repoach.forge.protocol import Forge

ROOT = Path(__file__).resolve().parents[1]


FIXTURES = ROOT / "tests" / "fixtures" / "forge"


NO_DENYLIST = deny_list.Denylist()
"""An explicit empty deny-list: omitted, the recorder and the offline transform read the maintainer's."""


def _load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


rec = _load("record_forge_fixture")


redact_fixtures = _load("redact_forge_fixtures")


def needles(
    raw: object,
    *,
    roles: dict[str, str],
    remote: str = "",
    denylist: tuple[str, ...] = (),
    min_length: int = recording.NEEDLE_MIN_LENGTH,
) -> closure.Known:
    """The known values of a recording (:func:`repoach.forge.recording.known_values`)."""
    return recording.known_values(
        raw,
        roles=roles,
        remote=remote,
        denylist=deny_list.Denylist(denylist),
        min_length=min_length,
    )


def unredacted_host(text: str, **_options: object) -> bool:
    """Whether the closure oracle finds a host, an address or a mailbox in ``text`` that it refuses."""
    return closure.judge(text, closure.Known(())) is not None


_REFUSAL_RE = re.compile(
    r"^(?:residual (?P<kind>[a-z-]+) (?P<n>[0-9]+)|deny-list entry (?P<deny>[0-9]+)|[a-z _]+?) at (?P<path>.*)$"
)


def residual(fixture: dict[str, Any], known: closure.Known) -> tuple[str, int, str] | None:
    """The first refusal the recorder's judge makes of ``fixture``, as ``(kind, ordinal, path)``, or ``None``."""
    try:
        fixture_judge.refuse_unclassified(
            fixture, deny_list.Denylist(known.values("deny-list")), known
        )
    except fixture_judge.UnclassifiedValueError as exc:
        found = _REFUSAL_RE.match(str(exc))
        assert found is not None, str(exc)
        if found.group("deny"):
            return "deny-list", int(found.group("deny")), found.group("path")
        kind = found.group("kind") or str(exc).partition(" at ")[0]
        return kind, int(found.group("n") or 0), found.group("path")
    return None


def _build(forge_name: str, tmp_path: Path, bot: str) -> Forge:
    """A forge whose binary exists under ``tmp_path`` (``available()`` holds)."""
    binary = tmp_path / ("gh" if forge_name == "github" else "glab")
    binary.write_text("")
    if forge_name == "github":
        return GitHubForge(cwd=tmp_path, gh_path=str(binary), bot_login=bot)
    return GitLabForge(cwd=tmp_path, glab_path=str(binary), bot_username=bot)


def _no_denylist(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Point the deny-list at an empty config directory and clear its variable; return the directory."""
    config = tmp_path / "xdg-config"
    monkeypatch.setenv("XDG_CONFIG_HOME", str(config))
    monkeypatch.delenv(deny_list.DENYLIST_ENV, raising=False)
    return config / "repoach"


def _checkout(path: Path) -> Path:
    """Make ``path`` a real git checkout with no remote, wherever the test's scratch directory stands.

    The recorder reads the ``origin`` remote of its ``--cwd`` and refuses a directory that is no
    checkout, so a test that records from a bare scratch directory passed only where that
    directory happened to stand inside a repository.
    """
    subprocess.run(["git", "init", "-q", str(path)], check=True, env=fixture_pipeline.git_env())
    return path


def _exchange(payload: object) -> dict[str, Any]:
    """A recorded exchange answering ``payload`` as JSON."""
    return {"args": [], "returncode": 0, "stdin": None, "stderr": "", "stdout": json.dumps(payload)}


def _fixture(
    forge: str,
    method: str,
    payloads: list[object],
    result: object = None,
    declared: list[int] | None = None,
) -> dict[str, Any]:
    """A minimal fixture of ``method`` on ``forge``, optionally declaring synthetic ids."""
    data: dict[str, Any] = {
        "forge": forge,
        "method": method,
        "args": [7],
        "calls": [_exchange(p) for p in payloads],
        "result": result,
    }
    if declared is not None:
        data[SYNTHETIC_IDS_KEY] = declared
    return data


def _placed(text: str, position: str) -> dict[str, Any]:
    """A recorded fixture holding ``text`` at ``position``, as the forge would have printed it."""
    call: dict[str, Any] = {"args": ["api", "x"], "returncode": 0, "stdin": None, "stderr": ""}
    call["stdout"] = json.dumps({"body": "ok"})
    fixture: dict[str, Any] = {"source": "s", "kwargs": {}, "result": None, "calls": [call]}
    if position in ("prose", "diff"):
        call["stdout"] = json.dumps({"body" if position == "prose" else "diff": text})
    elif position == "text":
        call["stdout"] = text
    elif position in ("stderr", "stdin"):
        call[position] = text
    elif position == "argv":
        call["args"] = ["api", text]
    elif position == "kwargs":
        fixture["kwargs"] = {"k": text}
    else:
        fixture[position] = text
    return fixture


def _one_call(stdout: object, args: list[str] | None = None) -> list[dict[str, Any]]:
    """The raw exchanges of one call answering ``stdout`` as JSON (or as text when it is a string)."""
    text = stdout if isinstance(stdout, str) else json.dumps(stdout)
    return [
        {"args": args or ["api", "x"], "returncode": 0, "stdin": None, "stderr": "", "stdout": text}
    ]


def _kinds(found: closure.Known, kind: str) -> list[str]:
    """The values of ``found`` of one kind; fake values only, for assertions on needle sources."""
    return [value for k, value in found.entries if k == kind]


def _roles_data(*answers: object) -> dict[str, Any]:
    """A hand-written fixture holding ``answers`` as exchanges."""
    return {"forge": "github", "calls": [_exchange(a) for a in answers]}


def _record_through(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    forge: Forge,
    *,
    method: str,
    args: list[Any],
    kwargs: dict[str, Any] | None = None,
    trim: int | None = None,
    remote: str = "",
    author: str | None = None,
) -> dict[str, Any]:
    """Run :func:`fixture_pipeline.record_live` against ``forge`` and read the fixture back."""
    _no_denylist(monkeypatch, tmp_path)
    monkeypatch.setattr(
        fixture_pipeline, "select_forge", lambda **kw: _as_bot(forge, kw.get("bot_username"))
    )
    monkeypatch.setattr(fixture_pipeline, "origin_url", lambda _cwd: remote)
    monkeypatch.setattr(fixture_pipeline, "_author_of", lambda *_a: author)
    path = fixture_pipeline.record_live(
        forge_name="github",
        cwd=tmp_path,
        case="c",
        method=method,
        args=args,
        kwargs=kwargs or {},
        trim=trim,
        out_root=tmp_path / "out",
    )
    return cast(dict[str, Any], json.loads(path.read_text()))


def _as_bot(forge: Forge, bot: str | None) -> Forge:
    """``forge`` as :func:`select_forge` builds it for ``bot_username=bot``: the test's stand-in."""
    if bot is not None:
        cast(Any, forge)._bot_login = bot
    return forge


def _stderr_call(stderr: str, *, stdin: str | None = None) -> list[dict[str, Any]]:
    """One call answering a JSON body ``ok`` whose stderr (and stdin) the test sets."""
    return [{**_one_call([{"body": "ok"}])[0], "stderr": stderr, "stdin": stdin}]
