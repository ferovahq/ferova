"""Acceptance corpus of SP-RECORDER-REDACTS-BY-CLASS 0.17: one row, one input, one outcome.

Every row runs through :func:`repoach.forge.fixture_pipeline.record_live`, the public
path of ``scripts/record_forge_fixture.py``, against a fake forge (live) and
through :func:`repoach.forge.fixture_pipeline.redact_fixture`, the offline
transform ``scripts/redact_forge_fixtures.py`` runs (offline). Each row carries exactly one expected outcome:

- ``Written``: the exact text at the row's position (``body``, ``title``,
  raw ``stdout``, ``stderr``, ``stdin``, ``args``, ``kwargs`` or the
  exchange argv), the exact ``title`` when the input has one, named
  item fields such as ``headRefName``, and no planted marker surviving
  anywhere in the written fixture (casefolded);
- ``Refused``: the refusal's reason prefix, nothing written;
- ``Bounded``: past the interpreter's bound (0.21, B3), written as it
  stands or refused with the reason prefix, never a crash.

Sources: every row of ``tests/unit/test_forge_recording_regression_corpus.py``
(rounds 5 to 9), every planted survivor, refusal and corruption of
verifier round 10 (``tmp/verify10/``, ``tmp/REPORT-r10.md``) and new rows
generated along the 0.17 axes (host class, position, syntactic carrier,
ordinary code in eight languages). Values are synthetic.

The corpus is frozen: a row is never edited to match an implementation.
"""

from __future__ import annotations

import base64
import copy
import importlib.util
import json
import re
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from repoach.core import denylist as deny_list
from repoach.forge import fixture_judge, fixture_pipeline
from repoach.forge import recording as rec_mod
from repoach.forge.github import GitHubForge, comment_from_github
from repoach.forge.gitlab import GitLabForge, note_to_comment
from repoach.forge.protocol import Diff, Forge, diff_files
from repoach.forge.runner import CommandResult
from tests.forge_corpus_model import (
    FAKE_HOST,
    Bounded,
    Refused,
    Row,
    Sample,
    Written,
)
from tests.forge_corpus_rows_1 import ROWS_1
from tests.forge_corpus_rows_2 import ROWS_2
from tests.forge_corpus_rows_3 import ROWS_3
from tests.forge_corpus_rows_4 import ROWS_4
from tests.forge_corpus_rows_5 import ROWS_5

ROWS: tuple[Row, ...] = ROWS_1 + ROWS_2 + ROWS_3 + ROWS_4 + ROWS_5


ROOT = Path(__file__).resolve().parents[2]


def _load_script(name: str) -> ModuleType:
    """Load a script under ``scripts/`` once, reusing any already-loaded module."""
    loaded = sys.modules.get(name)
    if loaded is not None:
        return loaded
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


REC = _load_script("record_forge_fixture")


OFF = fixture_pipeline


FAKE_LOGIN_2 = "zqreviewer"


FAKE_HOST_2 = "mirror.zqcorp.net"


FAKE_PID = 88442211


PLACEHOLDER = rec_mod.PLACEHOLDER_HOST


def _position(inp: Sample) -> str:
    """The position the row's ``Written.text`` describes."""
    if inp.second_api_path is not None:
        return "argv2"
    if inp.raw_text_stdout is not None:
        return "stdout"
    if inp.stderr:
        return "stderr"
    if inp.stdin:
        return "stdin"
    if tuple(inp.top_args) != (42,):
        return "args"
    if inp.top_kwargs:
        return "kwargs"
    if inp.call_args is not None or inp.api_path is not None:
        return "argv"
    return "body"


def _planted_text(inp: Sample) -> str:
    """The raw text a residual row plants at its position: its raw stdout, or its body (0.27)."""
    return inp.raw_text_stdout if inp.raw_text_stdout is not None else inp.body


def _items(inp: Sample) -> list[dict[str, Any]]:
    """The raw JSON answer of the recorded call (``None`` for a raw text answer)."""
    user_key = "login" if inp.forge == "github" else "username"
    item: dict[str, Any] = {
        "user" if inp.forge == "github" else "author": {user_key: inp.login, "id": inp.uid},
        "body": inp.body,
        "created_at": "2026-11-19T12:00:00Z",
        "html_url" if inp.forge == "github" else "web_url": inp.url
        or (
            f"https://github.com/{inp.ns}/{inp.repo}/pull/42#issuecomment-100"
            if inp.forge == "github"
            else f"https://{FAKE_HOST}/{inp.ns}/{inp.repo}/-/merge_requests/42#note_100"
        ),
    }
    if inp.title is not None:
        item["title"] = inp.title
    if inp.head_ref is not None:
        item["headRefName" if inp.forge == "github" else "source_branch"] = inp.head_ref
    if inp.base_ref is not None:
        item["baseRefName" if inp.forge == "github" else "target_branch"] = inp.base_ref
    if inp.extra_item:
        item.update(copy.deepcopy(inp.extra_item))
    return [item, *(copy.deepcopy(x) for x in inp.extra_items)]


def _stdout(inp: Sample) -> str:
    """The raw stdout the fake forge answers."""
    if inp.raw_text_stdout is not None:
        return inp.raw_text_stdout
    return json.dumps(_items(inp))


def _argv(inp: Sample) -> list[str]:
    """The argv the fake forge's method issues (the recorder records it verbatim)."""
    if inp.raw_text_stdout is not None:
        return ["pr" if inp.forge == "github" else "mr", "diff", "42", *inp.argv_extra]
    if inp.call_args is not None:
        return list(inp.call_args)
    default_api = (
        "repos/:owner/:repo/issues/42/comments"
        if inp.forge == "github"
        else "projects/:id/merge_requests/42/notes"
    )
    return ["api", inp.api_path or default_api, *inp.argv_extra]


def _method(inp: Sample) -> str:
    return "diff" if inp.raw_text_stdout is not None else "conversation_comments"


def _top_kwargs(inp: Sample) -> dict[str, Any]:
    """The method's keyword arguments, the row's only: the stdin goes to the call, as a real method sends it (0.28)."""
    return dict(inp.top_kwargs)


def _top_args(inp: Sample) -> list[Any]:
    """The method's positional arguments: the row's, then a planted argv the fake method issues."""
    args = list(inp.top_args)
    if inp.call_args is not None or inp.api_path is not None:
        args += _argv(inp)
    return args


def _fake_forge(inp: Sample, tmp_path: Path, bot: str | None = None) -> Forge:
    """A forge whose protocol method issues the row's argv and whose binary answers the row's stdout.

    ``bot`` is the ``bot_username`` the recorder's replay asks :func:`select_forge` for.
    """
    binary = tmp_path / ("gh" if inp.forge == "github" else "glab")
    binary.write_text("")
    fixed_argv = _argv(inp)
    planted_argv = inp.call_args is not None or inp.api_path is not None
    stdout = _stdout(inp)

    def _issued(extra: tuple[Any, ...]) -> list[str]:
        """The argv the method issues: the (classified) extra arguments when the row plants argv."""
        return [str(a) for a in extra] if planted_argv else fixed_argv

    def _spawn(argv_: list[str], *, input_data: str | None = None) -> CommandResult:
        return CommandResult(returncode=0, stdout=stdout, stderr=inp.stderr, argv=list(argv_))

    if inp.forge == "github":

        class _FakeGitHub(GitHubForge):
            def conversation_comments(self, number: int, *extra: Any, **_k: Any) -> Any:
                res = self._spawn([str(binary), *_issued(extra)], input_data=inp.stdin)
                if inp.second_api_path is not None:
                    self._spawn([str(binary), "api", inp.second_api_path])
                return [
                    comment_from_github(c) for c in json.loads(res.stdout) if isinstance(c, dict)
                ]

            def diff(self, number: int, *extra: Any, **_k: Any) -> Diff:
                res = self._spawn([str(binary), *_issued(extra)], input_data=inp.stdin)
                return Diff(text=res.stdout, files=diff_files(res.stdout))

        forge: Any = _FakeGitHub(cwd=tmp_path, gh_path=str(binary), bot_login=bot or inp.bot)
    else:

        class _FakeGitLab(GitLabForge):
            def conversation_comments(self, number: int, *extra: Any, **_k: Any) -> Any:
                res = self._spawn([str(binary), *_issued(extra)], input_data=inp.stdin)
                if inp.second_api_path is not None:
                    self._spawn([str(binary), "api", inp.second_api_path])
                return [note_to_comment(n) for n in json.loads(res.stdout) if isinstance(n, dict)]

            def diff(self, number: int, *extra: Any, **_k: Any) -> Diff:
                res = self._spawn([str(binary), *_issued(extra)], input_data=inp.stdin)
                return Diff(text=res.stdout, files=diff_files(res.stdout))

        forge = _FakeGitLab(cwd=tmp_path, glab_path=str(binary), bot_username=bot or inp.bot)
    forge._spawn = _spawn
    return forge


def _record_live(
    row: Row, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> tuple[str, str, dict[str, Any] | None]:
    """Run the row through ``record_live()``: the public live path, every helper real but the forge."""
    inp = row.inp
    monkeypatch.setenv(deny_list.DENYLIST_ENV, "\n".join(inp.deny))
    monkeypatch.setattr(
        OFF, "select_forge", lambda **kw: _fake_forge(inp, tmp_path, kw.get("bot_username"))
    )
    monkeypatch.setattr(OFF, "origin_url", lambda _cwd: inp.remote)
    monkeypatch.setattr(OFF, "_author_of", lambda *_a: inp.author)
    out_root = tmp_path / "out" / row.id
    try:
        path = OFF.record_live(
            forge_name=inp.forge,
            cwd=tmp_path,
            case=inp.case,
            method=_method(inp),
            args=_top_args(inp),
            kwargs=_top_kwargs(inp),
            trim=None,
            out_root=out_root,
        )
    except (
        fixture_judge.UnclassifiedValueError,
        deny_list.DenylistError,
        rec_mod.SyntheticIdsExhaustedError,
        rec_mod.NeedleError,
        SystemExit,
    ) as exc:
        assert not out_root.exists(), f"{row.id}: a refusal wrote a fixture"
        return "REFUSED", str(exc), None
    except rec_mod.ReplayMismatchError as exc:
        return "REPLAY_MISMATCH", str(exc), None
    return "WRITTEN", "", json.loads(path.read_text())


def _written_parts(row: Row, fixture: dict[str, Any]) -> tuple[str, str | None, dict[str, str]]:
    """The text at the row's position, the title and the named item fields of the written fixture."""
    inp = row.inp
    call = fixture["calls"][0]
    pos = _position(inp)
    title: str | None = None
    fields: dict[str, str] = {}
    if inp.raw_text_stdout is None:
        item = json.loads(call["stdout"])[0]
        if inp.title is not None:
            title = str(item["title"])
        for key in ("headRefName", "source_branch", "baseRefName", "target_branch", "path"):
            if key in item:
                fields[key] = str(item[key])
    if pos == "stdout":
        return str(call["stdout"]), title, fields
    if pos == "stderr":
        return str(call["stderr"]), title, fields
    if pos == "stdin":
        return str(call["stdin"]), title, fields
    if pos == "args":
        return json.dumps(fixture["args"], ensure_ascii=False), title, fields
    if pos == "kwargs":
        return json.dumps(fixture["kwargs"], ensure_ascii=False), title, fields
    if pos == "argv":
        return json.dumps(call["args"], ensure_ascii=False), title, fields
    if pos == "argv2":
        return json.dumps(fixture["calls"][1]["args"], ensure_ascii=False), title, fields
    return str(json.loads(call["stdout"])[0]["body"]), title, fields


def _judge_live(row: Row, status: str, msg: str, fixture: dict[str, Any] | None) -> list[str]:
    """Every way the live outcome differs from the row's one expected outcome."""
    problems: list[str] = []
    outcome = row.outcome
    if isinstance(outcome, Bounded):
        if status == "REFUSED":
            return [] if msg.startswith(outcome.prefix) else [f"expected prefix {outcome.prefix!r}"]
        outcome = Written(text=_planted_text(row.inp))
    if isinstance(outcome, Refused):
        if status != "REFUSED":
            return [f"expected REFUSED {outcome.prefix!r}, got {status}"]
        if not msg.startswith(outcome.prefix):
            problems.append(f"expected prefix {outcome.prefix!r}, got {msg!r}")
        return problems
    if status != "WRITTEN" or fixture is None:
        return [f"expected WRITTEN, got {status} ({msg!r})"]
    blob = json.dumps(fixture, ensure_ascii=False).casefold()
    survivors = [m for m in row.markers if m.casefold() in blob]
    if survivors:
        problems.append(f"survived={survivors}")
    text, title, fields = _written_parts(row, fixture)
    if text != outcome.text:
        problems.append(f"text {text!r} != {outcome.text!r}")
    if outcome.title is not None and title != outcome.title:
        problems.append(f"title {title!r} != {outcome.title!r}")
    for key, expected in outcome.fields:
        if fields.get(key) != expected:
            problems.append(f"{key} {fields.get(key)!r} != {expected!r}")
    return problems


_RAW_TEXT_KEYS = ("body", "title", "headRefName", "source_branch", "baseRefName", "target_branch")


def _node_legacy(number: int) -> str:
    """Encode ``number`` as a legacy GitHub ``04:User<n>`` base64 node id."""
    return base64.b64encode(f"04:User{number}".encode()).decode()


def _node_new(number: int) -> str:
    """Encode ``number`` as a current-format ``U_`` MessagePack node id."""
    raw = b"\x92\x00\xce" + number.to_bytes(4, "big")
    return "U_" + base64.urlsafe_b64encode(raw).decode().rstrip("=")


_MAILBOX_KEYS = ("email", "public_email", "commit_email", "author_email", "committer_email")


def _live_only_values(inp: Sample) -> list[str]:
    """Values only the live recorder learns from the recording.

    Every login under a ``login`` or ``username`` key and its ``[bot]``
    stem, each word of a ``name``, a mailbox, its local part and its
    host, and every ``id`` with its node forms, wherever the object
    stands: the offline transform sees a committed fixture, where the
    keys that held them are already dropped.
    """
    values: list[str] = []

    def _walk(node: object) -> None:
        if isinstance(node, list):
            for member in node:
                _walk(member)
        if not isinstance(node, dict):
            return
        for key, value in node.items():
            if key in ("login", "username") and isinstance(value, str):
                values.append(value)
                if value.casefold().endswith("[bot]"):
                    values.append(value[:-5])
            elif key in ("name", "author_name", "committer_name") and isinstance(value, str):
                values.extend([value, *re.findall(r"[^\W_]+", value)])
            elif key in _MAILBOX_KEYS and isinstance(value, str):
                local, _at, host = value.rpartition("@")
                values.extend([value, local, host])
            elif key == "id" and isinstance(value, int):
                values.extend([str(value), _node_legacy(value), _node_new(value)])
            else:
                _walk(value)

    for item in _items(inp):
        _walk(item)
    if inp.author:
        values.append(inp.author)
    folded = {v.casefold() for v in values if v}
    return sorted(folded - {"author", "bot", "maintainer", "service"})


def _raw_strings(inp: Sample) -> list[str]:
    """Every raw text position of the row's input."""
    out = [
        inp.body,
        inp.title or "",
        inp.head_ref or "",
        inp.base_ref or "",
        inp.stderr,
        inp.stdin or "",
    ]
    out += [inp.raw_text_stdout or "", json.dumps(list(inp.top_args)), json.dumps(inp.top_kwargs)]
    out += [json.dumps(list(inp.call_args or ())), inp.api_path or "", inp.second_api_path or ""]
    for item in [inp.extra_item, *inp.extra_items]:
        out += [str(v) for k, v in item.items() if isinstance(v, str)]
    return out


def _offline_parity_possible(inp: Sample) -> bool:
    """True when no raw text position holds a value only the live recorder can learn."""
    text = "\n".join(_raw_strings(inp)).casefold()
    return not any(v in text for v in _live_only_values(inp))


def _restore_raw_text(row: Row, live: dict[str, Any]) -> dict[str, Any]:
    """The live fixture with every raw text position put back, structured fields kept in class form."""
    inp = row.inp
    out = copy.deepcopy(live)
    for n, (call, argv) in enumerate(zip(out["calls"], _argvs(inp), strict=True)):
        if inp.raw_text_stdout is not None:
            call["stdout"] = inp.raw_text_stdout
        else:
            written = json.loads(call["stdout"])
            raw = _items(inp)
            for w_item, r_item in zip(written, raw, strict=True):
                for key in _RAW_TEXT_KEYS:
                    if key in r_item:
                        w_item[key] = r_item[key]
            call["stdout"] = json.dumps(written, ensure_ascii=False)
        call["stderr"] = inp.stderr
        call["stdin"] = inp.stdin if n == 0 else None
        call["args"] = argv
    out["args"] = _top_args(inp)
    out["kwargs"] = _top_kwargs(inp)
    return out


def _argvs(inp: Sample) -> list[list[str]]:
    """The argv of each call the method issues: the row's, then its second API path when it has one."""
    second = [] if inp.second_api_path is None else [["api", inp.second_api_path]]
    return [_argv(inp), *second]


def _judge_offline(row: Row, live: dict[str, Any]) -> list[str]:
    """The offline transform agrees with the live recorder: parity on the raw text, idempotence on the written text."""
    problems: list[str] = []
    forge = row.inp.forge
    deny = deny_list.Denylist(tuple(row.inp.deny))
    again = OFF.redact_fixture(
        copy.deepcopy(live), forge=forge, remote=row.inp.remote, denylist=deny
    )
    if again != live:
        problems.append("offline: the written fixture is not a fixed point")
    if _offline_parity_possible(row.inp) and not row.url_field_class:
        restored = _restore_raw_text(row, live)
        offline = OFF.redact_fixture(restored, forge=forge, remote=row.inp.remote, denylist=deny)
        if offline != live:
            problems.append("offline: the raw text does not transform to the live text")
    return problems


def _judge_offline_refusal(row: Row, live_msg: str) -> list[str]:
    """An offline transform of the raw recording refuses with the same reason prefix."""
    assert isinstance(row.outcome, (Refused, Bounded))
    inp = row.inp
    raw_fixture: dict[str, Any] = {
        "forge": inp.forge,
        "case": inp.case,
        "method": _method(inp),
        "args": _top_args(inp),
        "kwargs": _top_kwargs(inp),
        "bot_username": inp.bot,
        "source": rec_mod.recorded_source("2026-11-22", inp.forge),
        "trimmed": None,
        "calls": [
            {
                "program": "gh" if inp.forge == "github" else "glab",
                "args": argv,
                "stdin": inp.stdin if n == 0 else None,
                "returncode": 0,
                "stdout": _stdout(inp),
                "stderr": inp.stderr,
            }
            for n, argv in enumerate(_argvs(inp))
        ],
        "result": None,
        "raises": None,
    }
    if not _offline_parity_possible(inp) or live_msg.startswith(("needle ", "refusing to write")):
        return []
    try:
        OFF.redact_fixture(
            raw_fixture,
            forge=inp.forge,
            remote=inp.remote,
            denylist=deny_list.Denylist(tuple(inp.deny)),
        )
    except (
        OFF.ResidualValueError,
        fixture_judge.UnclassifiedValueError,
        deny_list.DenylistError,
        rec_mod.NeedleError,
    ) as exc:
        return _offline_prefix_problems(row.outcome.prefix, str(exc))
    return ["offline: the raw recording was not refused"]


def _offline_prefix_problems(prefix: str, message: str) -> list[str]:
    """The one problem an offline refusal can have: a reason that does not start with the row's prefix."""
    if not message.startswith(prefix):
        return [f"offline: expected prefix {prefix!r}, got {message[:120]!r}"]
    return []


def _judge_offline_bounded(row: Row, msg: str, fixture: dict[str, Any] | None) -> list[str]:
    """A bounded row offline: either outcome of the interpreter's bound, a refusal with the row's prefix."""
    assert isinstance(row.outcome, Bounded)
    try:
        if fixture is not None:
            return _judge_offline(row, fixture)
        problems = _judge_offline_refusal(row, msg)
    except OFF.ResidualValueError as exc:
        return _offline_prefix_problems(row.outcome.prefix, str(exc))
    return [p for p in problems if p != "offline: the raw recording was not refused"]


FAILURES: list[tuple[str, list[str]]] = []


def _is_planted(row: Row) -> bool:
    """A planted row: a marker, a refusal or a documented residual."""
    return bool(row.markers) or row.residual or not isinstance(row.outcome, Written)


def test_the_planted_and_ordinary_split_is_computed_from_the_rows() -> None:
    """AC1 (0.19, 0.20): the counts of the spec come from the file, and a residual is a written, unmarked, planted row."""
    planted = [row for row in ROWS if _is_planted(row)]
    ordinary = [row for row in ROWS if not _is_planted(row)]
    assert len(planted) + len(ordinary) == len(ROWS)
    residual = [row for row in ROWS if row.residual]
    assert residual
    assert all(_is_planted(row) for row in residual)
    refused = [row for row in ROWS if isinstance(row.outcome, Refused)]
    bounded = [row for row in ROWS if isinstance(row.outcome, Bounded)]
    assert (len(ROWS), len(planted), len(ordinary), len(refused), len(bounded)) == (
        1108,
        796,
        312,
        216,
        2,
    )
    assert len(residual) == 26
    assert all(not row.residual for row in refused)
    prose = [row for row in ROWS if "NG4_16" in row.id]
    assert len(prose) == 7 and all(row.residual for row in prose)
    assert {_position(row.inp) for row in prose} == {"body", "stdout"}
    assert sum("path" in row.inp.extra_item for row in prose) == 1
    assert [row.id for row in ROWS if row.url_field_class] == [
        "v26_url_field_namespace_keeps_its_class_before_an_argv_repository"
    ]
    for row in residual:
        assert isinstance(row.outcome, Written) and not row.markers, row.id
        assert row.outcome.text == _planted_text(row.inp), row.id
    for row in ordinary:
        assert isinstance(row.outcome, Written) and not row.markers, row.id
    unmarked = [
        row
        for row in ROWS
        if isinstance(row.outcome, Written) and not row.markers and "NG4" in row.id
    ]
    assert all(row.residual for row in unmarked), [row.id for row in unmarked if not row.residual]


def test_the_corpus_runs_the_function_the_script_runs() -> None:
    """PR #319 round 9 (4689482897): the script's one recorder is the pipeline's, so a row needs no script."""
    assert REC.record_live is OFF.record_live


def test_acceptance_corpus_live_and_offline(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Every row yields exactly its one expected outcome, live through ``record`` and offline."""
    ids = [row.id for row in ROWS]
    assert len(ids) == len(set(ids))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg"))
    FAILURES.clear()
    for row in ROWS:
        status, msg, fixture = _record_live(row, monkeypatch, tmp_path)
        problems = _judge_live(row, status, msg, fixture)
        if not problems:
            try:
                if isinstance(row.outcome, Bounded):
                    problems += _judge_offline_bounded(row, msg, fixture)
                elif fixture is not None:
                    problems += _judge_offline(row, fixture)
                else:
                    problems += _judge_offline_refusal(row, msg)
            except TypeError as exc:
                problems.append(f"offline: {exc}")
        if problems:
            FAILURES.append((row.id, problems))
    assert FAILURES == [], f"{len(FAILURES)} of {len(ROWS)} rows differ from their expected outcome"
