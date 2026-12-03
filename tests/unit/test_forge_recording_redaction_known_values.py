"""Known-value reading and replacement of the forge recorder (SP-RECORDER-REDACTS-BY-CLASS).

Split from ``test_forge_recording_redaction.py`` so that no test file outgrows what the
review reads whole; the shared helpers live in ``tests/forge_recording_support.py``.
"""

from __future__ import annotations

import ast
import inspect
import json
import textwrap
from pathlib import Path
from typing import Any, cast

import pytest
from structlog.testing import capture_logs

from repoach.core import denylist as deny_list
from repoach.forge import (
    closure,
    fixture_judge,
    fixture_pipeline,
    recording,
    recording_tables,
)
from repoach.forge.github import GitHubForge
from repoach.forge.protocol import Forge, ForgeError
from repoach.forge.recording import (
    NeedleError,
    UserIdMap,
    redact_url,
)
from repoach.forge.runner import CommandResult
from tests.forge_recording_support import (
    FIXTURES,
    NO_DENYLIST,
    _build,
    _exchange,
    _fixture,
    _kinds,
    _one_call,
    _record_through,
    _roles_data,
    _stderr_call,
    needles,
)


def test_known_values_url_keys_and_hard_versus_soft_sources() -> None:
    """D7: a structured URL's namespace and repository are hard values, the same text elsewhere only soft ones."""
    soft = recording.known_values(
        [[{"stdout": json.dumps({"note": "https://zqhost.io/ab/zqrepo"}), "args": []}], [], {}, ""],
        roles={},
        denylist=NO_DENYLIST,
    )
    assert "ab" not in soft.values("segment")
    assert "zqrepo" in soft.values("segment")
    with pytest.raises(NeedleError, match=r"^needle segment 1: too short$"):
        recording.known_values(
            [
                [{"stdout": json.dumps({"web_url": "https://zqhost.io/ab/zqrepo"}), "args": []}],
                [],
                {},
                "",
            ],
            roles={},
            denylist=NO_DENYLIST,
        )
    for url in (
        "https://example.com/zqaaaa/zqbbbb",
        "https://docs.python.org/zqaaaa/zqbbbb",
        "https://github.com/zqaaaa/zqbbbb",
        "zqaaaa/zqbbbb",
    ):
        known = recording.known_values(
            [[{"stdout": json.dumps({"web_url": url}), "args": []}], [], {}, ""],
            roles={},
            denylist=NO_DENYLIST,
        )
        assert "zqaaaa" not in known.values("segment"), url
    recording.known_values(
        [
            [{"stdout": json.dumps({"web_url": "file://zqhost.io/ab/zqrepo"}), "args": []}],
            [],
            {},
            "",
        ],
        roles={},
        denylist=NO_DENYLIST,
    )
    nonstring = recording.known_values(
        [[{"stdout": json.dumps({"web_url": 5, "url": None}), "args": []}], [], {}, ""],
        roles={},
        denylist=NO_DENYLIST,
    )
    assert nonstring.values("segment") == ()
    private = recording.known_values(
        [
            [{"stdout": json.dumps({"web_url": "https://zqhost.io/zqaaaa/zqbbbb"}), "args": []}],
            [],
            {},
            "",
        ],
        roles={},
        denylist=NO_DENYLIST,
    )
    assert private.values("segment") == ("zqaaaa", "zqbbbb")
    assert "zqhost.io" in private.values("host")
    encoded = recording.known_values(
        [[{"stdout": "", "args": ["api", "projects/zqonlyname%2F"]}], [], {}, ""],
        roles={},
        denylist=NO_DENYLIST,
    )
    assert "zqonlyname" not in encoded.values("segment")
    both = recording.known_values(
        [[{"stdout": "", "args": ["api", "projects/zqgrp%2Fzqprj/x"]}], [], {}, ""],
        roles={},
        denylist=NO_DENYLIST,
    )
    assert both.values("segment") == ("zqgrp", "zqprj")


def test_replay_spawn_normalises_the_issued_argv_and_stdin_before_comparing() -> None:
    """The replay of a recorded fixture compares redacted text; the recorder normalises what a forge computes itself."""
    exchange = recording.Exchange("gh", ["api", "red"], "red", 0, "out", "")
    plain = recording.ReplaySpawn([copy_exchange(exchange)])
    with pytest.raises(recording.ReplayMismatchError, match="expected gh"):
        plain(["/bin/gh", "api", "raw"], input_data="red")
    normal = recording.ReplaySpawn(
        [copy_exchange(exchange)], lambda text: text.replace("raw", "red")
    )
    assert normal(["/bin/gh", "api", "raw"], input_data="raw").stdout == "out"
    wrong_stdin = recording.ReplaySpawn(
        [copy_exchange(exchange)], lambda text: text.replace("raw", "red")
    )
    with pytest.raises(recording.ReplayMismatchError, match="stdin differs"):
        wrong_stdin(["/bin/gh", "api", "raw"], input_data="other")
    without = recording.ReplaySpawn(
        [recording.Exchange("gh", ["api"], None, 0, "o", "")], lambda text: text.lower()
    )
    assert without(["gh", "api"]).stdout == "o"
    with pytest.raises(recording.ReplayMismatchError, match="unrecorded call"):
        without(["gh", "api"])


def copy_exchange(exchange: recording.Exchange) -> recording.Exchange:
    """A fresh copy of one recorded exchange, since a replay consumes it."""
    return recording.Exchange(
        exchange.program,
        list(exchange.args),
        exchange.stdin,
        exchange.returncode,
        exchange.stdout,
        exchange.stderr,
    )


def test_api_project_reads_the_namespace_and_the_repository_of_an_argv_path() -> None:
    """D7 source 1: a ``repos/<o>/<r>`` or ``projects/<g>%2F<r>`` path names the project; templates and numbers name none."""
    read = recording._api_project
    assert read("repos/zqo/zqr/pulls/3") == ("zqo", "zqr")
    assert read("/api/v3/repos/zqo/zqr") == ("zqo", "zqr")
    assert read("api/v4/projects/zqg%2Fzqr/merge_requests") == ("zqg", "zqr")
    assert read("projects/zqg%2Fzqs%2Fzqr") == ("zqg", "zqs", "zqr")
    assert read("repos/zqo/:repo") == ()
    assert read("repos/:owner/zqr") == ()
    assert read("repos/{owner}/{repo}/pulls") == ()
    assert read("repos/{zq}x/zqr") == ("{zq}x", "zqr")
    assert read("repos/x{zq}/zqr") == ("x{zq}", "zqr")
    assert read("repos/{zq/zqr") == ("{zq", "zqr")
    assert read("repos/ORG/PROJECT/x") == ()
    assert read("repos/Org/zqr") == ()
    assert read("repos/zqo/Project") == ()
    assert read("repos/zqo") == ()
    assert read("repos/zqo/") == ()
    assert read("projects/123") == ()
    assert read("projects/zqg%2F123") == ()
    assert read("projects/123%2Fzqr") == ()
    assert read("users/zqo/zqr") == ()
    assert read("nothing") == ()


def test_classify_text_expands_a_bot_stem_only_when_no_role_names_it_already() -> None:
    """D2: the ``@<stem>`` of a ``[bot]`` login is a role of its own unless an explicit key spells it, in any case."""
    assert recording.classify_text("@zqbot and zqbot", {"zqbot[bot]": "bot"}) == "@bot and zqbot"
    assert recording.classify_text("@ZQBOT", {"ZQBot[bot]": "bot"}) == "@bot"
    assert recording.classify_text("@zqbot", {"ZQBot[bot]": "bot", "ZQBOT": "author"}) == "@author"
    assert recording.classify_text("@zqbot", {"zqbot[bot]": "bot", "@ZQBOT": "author-2"}) == (
        "@author-2"
    )
    assert recording.classify_text("@zqbot", {"zqbot[bot]": "bot", "@zqbot": "author-2"}) == (
        "@author-2"
    )
    assert recording.classify_text("@zqbot", {"ZQBot[bot]": "bot", "zqbot[BOT]": "bot-2"}) == "@bot"
    assert recording.classify_text("x[bot] @x", {"x[bot]": "bot"}) == "bot @bot"
    assert recording.classify_text("@cla", {"cla[bot]": "bot"}) == "@bot"
    assert recording.classify_text("a :owner b zqlogin", {"zqlogin": "author", "owner": "x"}) == (
        "a :owner b author"
    )
    assert recording.outside_literals("a :id b :id", lambda piece: piece.upper()) == "A :id B :id"
    assert recording.outside_literals(":id", lambda piece: piece + "!") == "!:id!"
    assert recording.outside_literals("", lambda piece: piece + "!") == "!"
    assert recording.outside_literals("x", lambda piece: piece + "!") == "x!"


def test_known_values_soft_sources_never_raise_and_hard_ones_do() -> None:
    """D7: a short value of a structured source is a configuration error, one found in text is just not a value."""

    def known(stdout: object, *, args: list[str] | None = None, remote: str = "") -> closure.Known:
        call = {
            "stdout": json.dumps(stdout) if not isinstance(stdout, str) else stdout,
            "args": args or [],
        }
        return recording.known_values(
            [[call], [], {}, remote], roles={}, remote=remote, denylist=NO_DENYLIST
        )

    short_user = {"user": {"login": "zqlogin", "name": "Jo", "email": "ab@zqmail.io"}}
    soft = known(short_user)
    assert soft.values("name") == ()
    assert soft.values("mailbox") == ("ab@zqmail.io",)
    assert "zqmail.io" in soft.values("host")
    spaced = known({"user": {"login": "zqlogin", "name": "Ab C", "email": "abc@zqmail.io"}})
    assert spaced.values("name") == ("ab c",)
    assert known({"user": {"login": "zqlogin", "name": "Anna"}}).values("name") == ("anna",)
    assert known({"user": {"login": "zqlogin", "name": "Ann"}}).values("name") == ()
    assert known({"user": {"login": "zqlogin", "name": "Author Agent"}}).values("name") == (
        "author agent",
    )
    assert known({"user": {"login": "zqlogin", "name": "Agent"}}).values("name") == ()
    assert known({"user": {"login": "zqlogin", "name": "Bot Marta"}}).values("name") == (
        "bot marta",
        "marta",
    )
    assert known({"user": {"login": "zqlogin", "email": "zqnoat"}}).values("mailbox") == ()
    assert known({"user": {"login": "zqlogin", "email": "abcd@zqmail.io"}}).values("mailbox") == (
        "abcd@zqmail.io",
        "abcd",
    )
    assert known({"user": {"login": "zqlogin", "email": "abc@zqmail.io"}}).values("mailbox") == (
        "abc@zqmail.io",
    )
    for domain in ("example.com", "sub.example.org", "localhost", "pypi.org", "docs.python.org"):
        mail = known({"user": {"login": "zqlogin", "email": f"zqmartak@{domain}"}})
        assert domain not in mail.values("host"), domain
    assert known({"note": "see https://zqhost.io/ab/zqrepo"}).values("segment") == ("zqrepo",)
    with pytest.raises(NeedleError, match=r"^needle segment 1: too short$"):
        known("", args=["api", "repos/ab/zqrepo/pulls"])
    with pytest.raises(NeedleError, match=r"^needle segment 1: too short$"):
        known("", remote="git@git.zqcorp.io:ab/zqrepo.git")
    assert known({"body": "run glab api projects/ab%2Fzqrepo/x"}).values("segment") == ("zqrepo",)
    assert known({"web_url": "https://zqhost.io//zqaaaa//zqbbbb"}).values("segment") == (
        "zqaaaa",
        "zqbbbb",
    )
    assert known({"web_url": "  https://zqhost.io/zqaaaa/zqbbbb  "}).values("segment") == (
        "zqaaaa",
        "zqbbbb",
    )
    assert (
        known({"web_url": "  https://zqhost.io/zqaaaa/zqbbbb  "}).values("host")[-1] == "zqhost.io"
    )
    assert known({"web_url": "https://zqhost.io/zqaaaa/zqbbbb"}).values("host") == (
        "api.github.com",
        "github.com",
        "gitlab.com",
        "zqhost.io",
    )
    uppercase = known({"body": "see HTTPS://GIT.ZQCORP.IO/ZQAAAA/ZQBBBB"})
    assert uppercase.values("host")[-1] == "git.zqcorp.io"
    assert uppercase.values("segment") == ("zqaaaa", "zqbbbb")
    nested = known(
        {"user": {"login": "zqlogin", "id": 74928163}}, args=["api", "projects/77665544/x"]
    )
    assert nested.values("id")[:1] == ("74928163",)
    assert "77665544" in nested.values("id")
    order = known({"body": "see projects/55667788/x"}, args=["api"])
    assert order.values("id") == ("55667788",)
    with pytest.raises(NeedleError, match=r"^needle login 1: too short$"):
        recording.known_values([[], [], {}, ""], roles={"abc": "author"}, denylist=NO_DENYLIST)
    assert inspect.signature(recording.known_values).parameters["forge"].default == "github"
    assert inspect.signature(recording.known_values).parameters["min_length"].default == 4


def test_known_values_ids_ordering_and_json_in_strings() -> None:
    """D7: ids come first in the order they are met, user ids then repository ids, JSON inside strings included."""
    padded = " " + json.dumps({"user": {"login": "zqlogin", "id": 74928163}})
    raw = [[{"stdout": padded, "args": ["api", "projects/77665544/x"]}], [], {}, ""]
    known = recording.known_values(
        raw, roles={}, ids=UserIdMap(), projects=UserIdMap.for_projects(), denylist=NO_DENYLIST
    )
    ids = known.values("id")
    assert ids[0] == "74928163" and "77665544" in ids
    assert recording.user_id_values(padded) == [74928163]
    assert recording.user_id_values(json.dumps([{"login": "a", "id": 7}])) == [7]
    assert recording.user_id_values("[nope") == []
    assert recording.project_id_values(
        " " + json.dumps({"id": 5, "web_url": "https://h.io/o/r"})
    ) == [5]
    assert [list(d) for d in recording._walk_dicts(" " + json.dumps([{"a": 1}]))] == [["a"]]
    with capture_logs() as logs:
        assert recording._instance_host([{"url": "https://[bad/a/b"}]) is None
        recording.known_values(
            [[{"stdout": json.dumps({"web_url": "https://[bad/a/b"}), "args": []}], [], {}, ""],
            roles={},
            denylist=NO_DENYLIST,
        )
    assert {e["event"] for e in logs} == {"forge.recording.not_a_url"}
    assert len(logs) >= 2
    after = recording.known_values(
        [
            [
                {
                    "stdout": json.dumps(
                        [
                            {"web_url": "https://[bad/a/b"},
                            {"web_url": "https://zqhost.io/zqaaaa/zqbbbb"},
                        ]
                    ),
                    "args": [],
                }
            ],
            [],
            {},
            "",
        ],
        roles={},
        denylist=NO_DENYLIST,
    )
    assert "zqhost.io" in after.values("host")
    with pytest.raises(recording.ReplayMismatchError, match=r"^unrecorded call: \['api', 'x'\]$"):
        recording.ReplaySpawn([])(["/bin/gh", "api", "x"])
    with pytest.raises(
        recording.ReplayMismatchError, match=r"^expected gh \['a'\], got \('gh', \['b'\]\)$"
    ):
        recording.ReplaySpawn([recording.Exchange("gh", ["a"], None, 0, "", "")])(["gh", "b"])
    with pytest.raises(recording.ReplayMismatchError, match=r"^stdin differs for \['a'\]$"):
        recording.ReplaySpawn([recording.Exchange("gh", ["a"], "in", 0, "", "")])(["gh", "a"])


def test_offline_and_live_roles_give_a_bot_stem_its_own_word_only_when_mentioned() -> None:
    """D2: ``<name>[bot]`` and its bare stem share a word when the recording mentions the stem, in either order."""
    bot = {"user": {"login": "zqbot[bot]"}, "body": "ok"}
    mention = {"body": "cc @zqbot please"}
    both = {"zqbot[bot]": "bot", "zqbot": "bot"}
    assert fixture_pipeline.fixture_roles(_roles_data(bot, mention)) == both
    assert fixture_pipeline.fixture_roles(_roles_data(mention, bot)) == both
    assert fixture_pipeline.fixture_roles(_roles_data(bot)) == {"zqbot[bot]": "bot"}
    assert fixture_pipeline.fixture_roles(_roles_data(mention)) == {"@zqbot": "author-2"}
    assert fixture_pipeline.fixture_roles(
        _roles_data({"user": {"login": "ci[bot]"}, "body": "cc @ci"})
    ) == {"ci[bot]": "bot"}
    assert fixture_pipeline.fixture_roles(
        _roles_data({"user": {"login": "project[bot]"}, "body": "cc @project"})
    ) == {"project[bot]": "bot"}
    assert fixture_pipeline.fixture_roles(
        _roles_data({"user": {"login": "Dependabot[BOT]"}, "body": "cc @dependabot"})
    ) == {"Dependabot[BOT]": "bot", "dependabot": "bot"}
    assert fixture_pipeline.fixture_roles(
        _roles_data({"user": {"login": "zqbot[bot]"}, "body": "cc @ZQBOT"})
    ) == {"zqbot[bot]": "bot", "ZQBOT": "bot"}
    two = fixture_pipeline.fixture_roles(
        _roles_data({"user": {"login": "zqone[bot]"}}, {"user": {"login": "zqtwo[bot]"}})
    )
    assert two == {"zqone[bot]": "bot", "zqtwo[bot]": "bot-2"}
    gitlab = fixture_pipeline.fixture_roles(
        _roles_data({"user": {"login": "project_88442211_bot_a1b2c3d4e5f6"}})
    )
    assert gitlab == {"project_88442211_bot_a1b2c3d4e5f6": "service"}
    calls = [
        {"args": [], "stdout": json.dumps(mention)},
        {"args": [], "stdout": json.dumps(bot)},
    ]
    assert fixture_pipeline.build_roles(calls, bot="", maintainer=None, author=None) == both
    assert fixture_pipeline.build_roles(calls[::-1], bot="", maintainer=None, author=None) == both
    assert fixture_pipeline.build_roles(calls[1:], bot="", maintainer=None, author=None) == {
        "zqbot[bot]": "bot"
    }
    assert fixture_pipeline.build_roles(calls[:1], bot="", maintainer=None, author=None) == {
        "@zqbot": "author"
    }
    short = [{"args": [], "stdout": json.dumps({"user": {"login": "ci[bot]"}, "body": "cc @ci"})}]
    assert fixture_pipeline.build_roles(short, bot="", maintainer=None, author=None) == {
        "ci[bot]": "bot"
    }
    assert fixture_pipeline.build_roles(
        [], bot="repoach-bot", maintainer="zqmaint", author="zqauth"
    ) == {
        "zqmaint": "maintainer",
        "zqauth": "author",
    }
    assert fixture_pipeline.build_roles([], bot="zqrobot", maintainer=None, author=None) == {
        "zqrobot": "bot"
    }


def test_the_offline_transform_replaces_known_values_everywhere_but_the_closed_fields() -> None:
    """D4: every string is rewritten but ``forge``, ``method``, ``case``, keys and the source head."""
    known = recording.known_values(
        [[], [], {}, "git@git.zqcorp.io:zqgroup/zqmainrepo.git"],
        roles={},
        remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
        denylist=NO_DENYLIST,
    )
    data = {
        "forge": "zqgroup",
        "method": "zqgroup",
        "case": "zqgroup",
        "source": "recorded 2026-11-22 from a live github change request on zqgroup",
        "zqgroup": "zqgroup",
        "args": ["zqgroup", 5, None],
        "calls": [
            {
                "returncode": 0,
                "args": ["zqgroup"],
                "stdout": json.dumps({"body": "zqgroup"}),
                "stderr": "zqgroup",
                "stdin": "zqgroup",
            },
            {"stdout": "zqgroup", "args": ["zqgroup"]},
        ],
    }
    out = fixture_pipeline._replace_known(data, known)
    assert out["forge"] == out["method"] == out["case"] == "zqgroup"
    assert out["source"] == "recorded 2026-11-22 from a live github change request on org"
    assert out["zqgroup"] == "org"
    assert out["args"] == ["org", 5, None]
    first, second = out["calls"]
    assert json.loads(first["stdout"]) == {"body": "org"}
    assert (first["args"], first["stderr"], first["stdin"]) == (["org"], "org", "org")
    assert second["stdout"] == "org"
    headless = fixture_pipeline._replace_known({"source": "zqgroup elsewhere"}, known)
    assert headless["source"] == "org elsewhere"
    assert fixture_pipeline._replace_known(7, known) == 7
    calls = fixture_pipeline.replace_known_in_calls(
        [
            {
                "args": ["zqgroup"],
                "stdout": json.dumps({"b": "zqgroup"}),
                "stderr": "zqgroup",
                "stdin": None,
            }
        ],
        known,
    )
    assert calls == [
        {"args": ["org"], "stdout": json.dumps({"b": "org"}), "stderr": "org", "stdin": None}
    ]
    bare = fixture_pipeline.replace_known_in_calls([{"stdout": "zqgroup"}], known)
    assert bare == [{"stdout": "org"}]
    known_offline = fixture_pipeline.fixture_known(
        {
            "calls": [_exchange({"user": {"login": "author", "id": 1001}})],
            "synthetic_user_ids": [1001],
            "synthetic_project_ids": [2001],
            "args": [],
            "kwargs": {},
        },
        roles={"zqlogin": "author"},
        forge="gitlab",
        denylist=NO_DENYLIST,
    )
    assert ("login", "zqlogin") in known_offline.entries
    assert not known_offline.values("id")


def test_remaining_edges_of_the_path_reader_the_roles_and_the_soft_names() -> None:
    """D1b, D7: trailing slashes, a dash deep in a path, the closed API roots, one-digit ports, role cases, soft names."""
    identity = recording.path_identity
    assert identity(["api", "v4", "projects", "123", ""]).segments == [
        "api",
        "v4",
        "projects",
        "123",
        "",
    ]
    assert identity(["foo", "-", "jobs", ""]).segments == ["org", "-", "jobs", ""]
    deep = identity(["zqa", "zqb", "zqc.git", "-", "x"])
    assert deep.segments == ["org", "project.git", "-", "x"]
    assert (deep.namespace, deep.repository) == (("zqa", "zqb"), "zqc")
    assert {"api", "repos", "users", "orgs", "apps", "groups"} == recording._API_ROOTS
    for root in ("api", "repos", "users", "orgs", "apps", "groups"):
        assert recording._follow_segments([root, "x", "y", "z"], full=False) == [
            root,
            "x",
            "y",
            "z",
        ]
    assert recording._follow_segments(["other", "x", "y", "z"], full=False) == ["other", "x"]
    assert recording._path_after("h.io:5/a/b", 4) == ["a", "b"]
    assert recording._path_after("h.io:12/a/b", 4) == ["a", "b"]
    assert recording._instance_host([{"web_url": "  https://zqhost.io/x  "}]) == "zqhost.io"
    assert recording._unique([("a", "1"), ("A", "2"), ("B", "3"), ("b", "4")]) == [
        ("a", "1"),
        ("B", "3"),
    ]
    user = {"login": "zqlogin", "name": "Marta Zqkowalska"}
    raw = [[{"stdout": json.dumps({"user": user}), "args": []}], [], {}, ""]
    known = recording.known_values(raw, roles={"ZQLogin": "maintainer"}, denylist=NO_DENYLIST)
    assert known.mapping()["marta"] == "maintainer"
    for odd in ("Project", "Org", "Forge.Example.Com", "Maintainer", "AUTHOR", "Jo", "A B"):
        odd_user = {"user": {"login": "zqlogin", "name": odd, "email": "a@b"}}
        odd_known = recording.known_values(
            [[{"stdout": json.dumps(odd_user), "args": []}], [], {}, ""],
            roles={"zqlogin": "author"},
            denylist=NO_DENYLIST,
        )
        assert not set(odd_known.values("name")) & {"project", "org", "maintainer", "author", "jo"}
    short = recording.known_values(
        [
            [{"stdout": json.dumps({"user": {"login": "zqlogin", "email": "a@b"}}), "args": []}],
            [],
            {},
            "",
        ],
        roles={},
        denylist=NO_DENYLIST,
    )
    assert short.values("mailbox") == ()
    remote = "git@git.zqcorp.io:zqgroup/zqmainrepo.git"
    upper = recording.known_values(
        [
            [{"stdout": "see HTTPS://GIT.ZQCORP.IO/zqgroup/zqmainrepo/zqextra/zqfile", "args": []}],
            [],
            {},
            remote,
        ],
        roles={},
        remote=remote,
        denylist=NO_DENYLIST,
    )
    assert "zqextra" in upper.values("segment")
    assert recording.known_values(raw, roles={}, denylist=NO_DENYLIST).values("name") == (
        "marta zqkowalska",
        "marta",
        "zqkowalska",
    )


def _github_answering(tmp_path: Path, answers: list[CommandResult]) -> Forge:
    """A GitHub forge whose calls answer ``answers`` in order, the last one repeated."""
    forge = _build("github", tmp_path, "repoach-bot")
    queue = list(answers)

    def _spawn(argv: list[str], *, input_data: str | None = None) -> CommandResult:
        done = queue.pop(0) if len(queue) > 1 else queue[0]
        return CommandResult(
            returncode=done.returncode, stdout=done.stdout, stderr=done.stderr, argv=list(argv)
        )

    cast(Any, forge)._spawn = _spawn
    return forge


def test_record_trims_classifies_the_maintainer_and_names_its_refusals(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The recorder: ``--trim``, the ``is_maintainer`` login, the declared keys, and each refusal's exact words."""
    permission = json.dumps(
        {"permission": "admin", "role_name": "admin", "user": {"login": "zqmaint"}}
    )
    forge = _github_answering(tmp_path, [CommandResult(0, permission, "", [])])
    fixture = _record_through(
        monkeypatch, tmp_path, forge, method="is_maintainer", args=["zqmaint"]
    )
    assert fixture["args"] == ["maintainer"]
    assert json.loads(fixture["calls"][0]["stdout"])["user"]["login"] == "maintainer"
    assert fixture["calls"][0]["args"][1].endswith("collaborators/maintainer/permission")
    assert set(fixture) == {
        "forge",
        "case",
        "method",
        "args",
        "kwargs",
        "bot_username",
        "source",
        "trimmed",
        "calls",
        "result",
        "raises",
    }
    assert fixture["method"] == "is_maintainer" and fixture["trimmed"] is None
    assert fixture["bot_username"] == "repoach-bot"
    listing = json.dumps(
        [
            {"id": 1, "body": f"body {n}", "user": {"login": "zqlogin", "id": 74928163 + n}}
            for n in range(3)
        ]
    )
    many = _github_answering(tmp_path, [CommandResult(0, listing, "", [])])
    trimmed = _record_through(
        monkeypatch, tmp_path, many, method="conversation_comments", args=[7], trim=2
    )
    assert trimmed["trimmed"] == 2
    assert len(json.loads(trimmed["calls"][0]["stdout"])) == 2
    whole = _record_through(
        monkeypatch,
        tmp_path,
        _github_answering(tmp_path, [CommandResult(0, listing, "", [])]),
        method="conversation_comments",
        args=[7],
    )
    assert len(json.loads(whole["calls"][0]["stdout"])) == 3
    binary = tmp_path / "gh"

    class _Extra(GitHubForge):
        def conversation_comments(self, number: int, *extra: Any, **_kw: Any) -> list[Any]:
            self._spawn([str(binary), "api", "x"])
            return []

    extra = _Extra(cwd=tmp_path, gh_path=str(binary), bot_login="repoach-bot")
    cast(Any, extra)._spawn = lambda argv, *, input_data=None: CommandResult(
        0, "[]", "", list(argv)
    )
    host_only = _record_through(
        monkeypatch,
        tmp_path,
        extra,
        method="conversation_comments",
        args=[7, "see git.zqargs.io:8443"],
        kwargs={"note": "at git.zqkw.io:22 and zqmainrepo"},
        remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
    )
    assert host_only["args"] == [7, "see forge.example.com:8443"]
    assert host_only["kwargs"] == {"note": "at forge.example.com:22 and project"}
    with pytest.raises(
        SystemExit, match=r"^refusing to record write method 'post_comment': fixtures never post$"
    ):
        fixture_pipeline.record_live(
            forge_name="github",
            cwd=tmp_path,
            case="c",
            method="post_comment",
            args=[],
            kwargs={},
            trim=None,
            out_root=tmp_path / "w",
        )
    token = "ghp_" + "A1" * 12
    leaky = _github_answering(tmp_path, [CommandResult(0, json.dumps([{"body": token}]), "", [])])
    with pytest.raises(
        fixture_judge.UnclassifiedValueError,
        match=r"^secret-shaped value at exchanges\[0\]\.stdout",
    ):
        _record_through(monkeypatch, tmp_path, leaky, method="conversation_comments", args=[7])
    assert not (tmp_path / "w").exists()


def test_a_secret_in_any_string_of_the_fixture_is_refused(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """D3 (0.28, PR #319): the token scan reads every string written, live and offline, arguments and argv included."""
    token = "ghp_" + "B2" * 12
    quiet = _github_answering(tmp_path, [CommandResult(0, "{}", "", [])])
    with pytest.raises(
        fixture_judge.UnclassifiedValueError, match=r"^secret-shaped value at exchanges\[0\]\.args"
    ):
        _record_through(monkeypatch, tmp_path, quiet, method="branch_protection", args=[token])
    assert not (tmp_path / "w").exists()
    held = _fixture("github", "reviews", [[{"id": 1, "body": f"use {token} here"}]])
    with pytest.raises(
        fixture_pipeline.ResidualValueError, match=r"^secret-shaped value at exchanges\[0\]\.stdout"
    ):
        fixture_pipeline.redact_fixture(held, forge="github", denylist=NO_DENYLIST)


def test_replay_names_the_bot_and_the_error_the_redacted_fixture_raises(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The replay of the redacted exchanges sets the classified bot, reports a forge error by its class and disagrees by exit."""
    asked: list[str | None] = []
    forge = _build("github", tmp_path, "repoach-bot")
    monkeypatch.setattr(
        fixture_pipeline, "select_forge", lambda **kw: asked.append(kw.get("bot_username")) or forge
    )
    probe = _build("github", tmp_path, "repoach-bot")
    recorder = recording.RecordingSpawn(
        inner=lambda argv, *, input_data=None: CommandResult(1, "", "boom", list(argv))
    )
    cast(Any, probe)._spawn = recorder
    with pytest.raises(ForgeError):
        probe.pull_request(7)
    failing = [e.to_json() for e in recorder.exchanges]
    result, raises = fixture_pipeline._replay(
        "github", tmp_path, "pull_request", [7], {}, failing, "zqbotword"
    )
    assert (result, raises) == (None, "ForgeError") or raises is not None
    fixture_pipeline._replay("github", tmp_path, "pull_request", [7], {}, failing, None)
    assert asked == ["zqbotword", None]
    assert fixture_judge.generic_class("a /home/zqperson/x") == "home_path"
    with pytest.raises(
        fixture_judge.UnclassifiedValueError,
        match=r"^unclassified: exchanges\[0\]\.stdout\.user\.login$",
    ):
        fixture_judge.refuse_unclassified(
            {"source": "s", "calls": [_exchange({"user": {"login": "zqunknown"}})]},
            deny_list.Denylist(),
            None,
        )
    stdin = fixture_pipeline.replace_known_in_calls(
        [{"args": ["a"], "stdout": "x", "stdin": "zqgroup", "stderr": "zqgroup"}],
        recording.known_values(
            [[], [], {}, "git@h.io:zqgroup/zqrepo.git"],
            roles={},
            remote="git@h.io:zqgroup/zqrepo.git",
            denylist=NO_DENYLIST,
        ),
    )
    assert stdin[0]["stdin"] == "org" and stdin[0]["stderr"] == "org"


def test_build_roles_keeps_a_mention_when_a_longer_login_follows_and_skips_the_known_author() -> (
    None
):
    """D2: only a ``[bot]`` login promotes its mention-only stem, and an author already named is not added twice.

    The stem is keyed as the mention spells it, met before or after its bot, live as offline
    (one role builder since PR #319 round 4); keys are compared casefolded, so the spelling
    replaces nothing differently.
    """
    mention = {"args": [], "stdout": json.dumps({"body": "cc @zqname"})}
    other = {"args": [], "stdout": json.dumps({"user": {"login": "zqname12345"}})}
    assert fixture_pipeline.build_roles([mention, other], bot="", maintainer=None, author=None) == {
        "@zqname": "author",
        "zqname12345": "author-2",
    }
    upper = {"args": [], "stdout": json.dumps({"user": {"login": "ZQName[BOT]"}})}
    assert fixture_pipeline.build_roles([mention, upper], bot="", maintainer=None, author=None) == {
        "ZQName[BOT]": "bot",
        "zqname": "bot",
    }
    assert fixture_pipeline.build_roles([upper, mention], bot="", maintainer=None, author=None) == {
        "ZQName[BOT]": "bot",
        "zqname": "bot",
    }
    assert fixture_pipeline.build_roles([], bot="", maintainer=None, author="repoach-bot") == {}
    assert fixture_pipeline.build_roles([other], bot="", maintainer=None, author="repoach-bot") == {
        "zqname12345": "author-2"
    }
    assert fixture_pipeline.build_roles([], bot="zqrobot", maintainer=None, author="zqrobot") == {
        "zqrobot": "bot"
    }
    assert fixture_pipeline.build_roles([], bot="", maintainer="zqmaint", author="zqmaint") == {
        "zqmaint": "maintainer"
    }


def test_offline_roles_by_enumeration_of_orders_numbering_and_mention_text() -> None:
    """D4: the order a stem and its bot are met in, the numbering after a stem, longer logins first, mention-only words."""
    short_mention = {"body": "cc @ci"}
    short_bot = {"user": {"login": "ci[bot]"}}
    assert fixture_pipeline.fixture_roles(_roles_data(short_mention, short_bot)) == {
        "ci[bot]": "bot"
    }
    assert fixture_pipeline.fixture_roles(_roles_data(short_bot, short_mention)) == {
        "ci[bot]": "bot"
    }
    bot = {"user": {"login": "zqbot[bot]"}, "body": "cc @zqbot"}
    other = {"user": {"login": "zqother"}}
    assert fixture_pipeline.fixture_roles(_roles_data(bot, other)) == {
        "zqbot[bot]": "bot",
        "zqother": "author-2",
        "zqbot": "bot",
    }
    assert fixture_pipeline.fixture_roles(_roles_data(other, bot)) == {
        "zqother": "author-2",
        "zqbot[bot]": "bot",
        "zqbot": "bot",
    }
    upper_mention = _roles_data({"user": {"login": "zqbot[bot]"}}, {"body": "cc @ZQBOT"})
    assert fixture_pipeline.fixture_roles(upper_mention) == {"zqbot[bot]": "bot", "ZQBOT": "bot"}
    mention_text = recording.classify_text
    assert mention_text("zqname-x and zqname", {"zqname": "author", "zqname-x": "author-2"}) == (
        "author-2 and author"
    )
    assert mention_text("zqmention and @zqmention", {"@zqmention": "author-2"}) == (
        "zqmention and @author-2"
    )
    assert mention_text("@zqbot zqbot[bot] :owner", {"zqbot[bot]": "bot", "owner": "author"}) == (
        "@bot bot :owner"
    )
    assert mention_text("x", {}) == "x"


def test_offline_known_values_and_redaction_read_every_field_of_the_fixture() -> None:
    """D4: arguments, keyword arguments, results and the remote feed the known values; key order is kept."""
    data = {
        "forge": "github",
        "method": "reviews",
        "args": ["see git.zqcorp.io:8443"],
        "kwargs": {"note": "at git.acme.io:22"},
        "calls": [],
        "result": None,
    }
    known = fixture_pipeline.fixture_known(
        data, remote="git@git.remote.io:zqgroup/zqmainrepo.git", denylist=NO_DENYLIST
    )
    hosts = known.values("host")
    assert {"git.zqcorp.io", "git.acme.io"} <= set(hosts)
    assert known.values("segment") == ("zqgroup", "zqmainrepo")
    assert fixture_pipeline.fixture_known({"calls": []}, denylist=NO_DENYLIST).values("login") == ()
    assert ("login", "a") in fixture_pipeline.fixture_known(
        {"calls": []}, roles={"a": "author"}, denylist=NO_DENYLIST
    ).entries
    default_forge = inspect.signature(fixture_pipeline.fixture_known).parameters["forge"].default
    assert default_forge == "github"
    url = "https://github.com/zqpubown/zqpubrepo?tab=readme"
    fixture = {
        "forge": "github",
        "method": "reviews",
        "args": [url],
        "kwargs": {"k": url},
        "calls": [],
        "result": {"link": url, "body": url},
    }
    out = fixture_pipeline.redact_fixture(fixture, forge="github", denylist=NO_DENYLIST)
    placeholder = "https://forge.example.com/org/project"
    assert out["args"] == [placeholder]
    assert out["kwargs"] == {"k": placeholder}
    assert out["result"]["body"] == placeholder
    assert list(out) == ["forge", "method", "args", "kwargs", "calls", "result"]
    ordered = fixture_pipeline.redact_fixture(
        dict(sorted(fixture.items())), forge="github", denylist=NO_DENYLIST
    )
    assert list(ordered) == sorted(ordered)
    declared = {**fixture, "calls": [_exchange({"user": {"login": "author", "id": 74928163}})]}
    stamped = fixture_pipeline.redact_fixture(
        dict(sorted(declared.items())), forge="github", denylist=NO_DENYLIST
    )
    assert list(stamped) == sorted(stamped) and stamped["synthetic_user_ids"] == [1001]
    stamped_unsorted = fixture_pipeline.redact_fixture(
        declared, forge="github", denylist=NO_DENYLIST
    )
    assert list(stamped_unsorted)[-1] == "synthetic_user_ids"


def test_record_refuses_a_replay_that_disagrees_with_the_live_call(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The redacted replay must raise what the live call raised, or nothing is written."""
    binary = tmp_path / "gh"
    seen = {"calls": 0}

    class _Flaky(GitHubForge):
        def conversation_comments(self, number: int, *extra: Any, **_kw: Any) -> list[Any]:
            self._spawn([str(binary), "api", "x"])
            seen["calls"] += 1
            if seen["calls"] == 1:
                raise ForgeError("first call only")
            return []

    flaky = _Flaky(cwd=tmp_path, gh_path=str(binary), bot_login="repoach-bot")
    cast(Any, flaky)._spawn = lambda argv, *, input_data=None: CommandResult(
        0, "[]", "", list(argv)
    )
    with pytest.raises(
        SystemExit,
        match=r"^refusing to write a fixture whose redacted replay disagrees with the live call$",
    ):
        _record_through(monkeypatch, tmp_path, flaky, method="conversation_comments", args=[7])
    assert not (tmp_path / "out").exists()


def test_offline_words_skip_the_ones_the_fixture_already_holds_and_the_head_is_never_rewritten() -> (
    None
):
    """D4: a new login takes the next class word the fixture lacks; longer words win; the recorded head stays."""
    held = _roles_data(
        {"user": {"login": "author"}}, {"user": {"login": "author-2"}}, {"user": {"login": "zqnew"}}
    )
    assert fixture_pipeline.fixture_roles(held) == {"zqnew": "author-3"}
    bots = _roles_data(
        {"user": {"login": "bot"}},
        {"user": {"login": "zqone[bot]"}},
        {"user": {"login": "zqtwo[bot]"}},
    )
    assert fixture_pipeline.fixture_roles(bots) == {"zqone[bot]": "bot-2", "zqtwo[bot]": "bot-3"}
    services = _roles_data({"user": {"login": "project_88442211_bot_a1b2c3d4e5f6"}})
    services["bot_username"] = "repoach-bot"
    assert fixture_pipeline.fixture_roles(services) == {
        "project_88442211_bot_a1b2c3d4e5f6": "service"
    }
    padded = {
        "forge": "github",
        "calls": [
            {
                "args": [],
                "returncode": 0,
                "stdout": " " + json.dumps({"user": {"login": "zqpadded"}}),
            }
        ],
    }
    assert fixture_pipeline.fixture_roles(padded) == {"zqpadded": "author-2"}
    assert (
        recording.classify_text("zqname-x and zqname", {"zqname": "author-10", "zqname-x": "bot"})
        == "bot and author-10"
    )
    head = "recorded 2026-11-22 from a live github change request"
    known = recording.known_values(
        [[], [], {}],
        roles={},
        remote="git@git.zqcorp.io:recorded/zqmainrepo.git",
        denylist=NO_DENYLIST,
    )
    kept = fixture_pipeline._replace_known(
        {"source": f"{head}, tagged recorded", "case": "recorded"}, known
    )
    assert kept == {"source": f"{head}, tagged org", "case": "recorded"}
    other = fixture_pipeline._replace_known({"body": "recorded here", "note": f"{head}"}, known)
    assert other == {"body": "org here", "note": f"{head}".replace("recorded", "org")}


def test_offline_stems_touch_only_the_mention_of_their_own_bot() -> None:
    """D4: a mention is a stem only when ``<mention>[bot]`` is a login of the fixture, whatever else is mentioned."""
    mention = {"body": "cc @zqname"}
    long_login = {"user": {"login": "zqname12345"}}
    assert fixture_pipeline.fixture_roles(_roles_data(mention, long_login)) == {
        "@zqname": "author-2",
        "zqname12345": "author-3",
    }
    elsewhere = _roles_data({"body": "cc @zqother"}, {"user": {"login": "zqbot[bot]"}})
    assert fixture_pipeline.fixture_roles(elsewhere) == {
        "@zqother": "author-2",
        "zqbot[bot]": "bot",
    }
    plain = _roles_data({"user": {"login": "zqplain"}}, {"user": {"login": "zqbot[bot]"}})
    assert fixture_pipeline.fixture_roles(plain) == {"zqplain": "author-2", "zqbot[bot]": "bot"}


def test_known_values_read_encoded_forms_and_replace_them_without_a_stray_percent() -> None:
    """D2 (0.18): a host, a namespace and a repository behind ``%2F`` or ``%3A`` are known values, replaced whole."""
    for body in (
        "redirect=https%3A%2F%2Fcode.kvncloud.io%2Fkvnteam%2Fkvnbilling",
        "redirect=https%3A%2F%2Fcode.kvncloud.io/kvnteam/kvnbilling",
        "see code.kvncloud.io%2Fkvnteam%2Fkvnbilling",
        "see &#104;ttps://code.kvncloud.io/kvnteam/kvnbilling",
    ):
        found = needles(_one_call({"body": body}), roles={})
        assert "code.kvncloud.io" in _kinds(found, "host"), body
        assert {"kvnteam", "kvnbilling"} <= set(_kinds(found, "segment")), body
        assert not any(v.startswith("2f") for v in _kinds(found, "host")), body
        out = recording.replace_known(body, found)
        assert "%forge" not in out and "kvn" not in out, out
        assert closure.judge(out, found) is None, out
    found = needles(_one_call({"body": "see %2F%2Fgit.zqcorp.io/zqns/zqrepo"}), roles={})
    assert recording.replace_known("x%2F%2Fgit.zqcorp.io", found) == "x%2F%2Fforge.example.com"
    assert recording.replace_known("x%2F%2Fgit.zqcorp.io%2Fzqns", found) == (
        "x%2F%2Fforge.example.com%2Forg"
    )


def test_known_values_read_bracketed_ipv6_hosts_and_the_names_of_git_authors() -> None:
    """D8, D5 (0.18, 0.20): the namespace and repository after a led private IPv6 literal, a git author's name next to its mailbox."""
    for body, host in (
        ("http://[fd00::1]/kvnteam/kvnbilling/x", "[fd00::1]"),
        ("ssh://git@[fd00::1]:2222/kvnteam/kvnbilling", "[fd00::1]"),
        ("see //[2a00:1450::1]/kvnteam/kvnbilling/x", "[2a00:1450::1]"),
    ):
        found = needles(_one_call({"body": body}), roles={})
        assert {"kvnteam", "kvnbilling"} <= set(_kinds(found, "segment")), body
        assert host in _kinds(found, "host"), body
        out = recording.replace_known(body, found)
        assert "kvn" not in out and closure.judge(out, found) is None, out


def test_language_keywords_after_an_at_sign_are_no_mention() -> None:
    """D2 (0.20, C10 and C11): every word a language specification defines after ``@`` is code; a userinfo blocks a mention."""
    sets = {
        "PYTHON_DECORATORS": recording_tables.PYTHON_DECORATORS,
        "CSS_AT_RULES": recording_tables.CSS_AT_RULES,
        "DOC_TAGS": recording_tables.DOC_TAGS,
        "LANGUAGE_ANNOTATIONS": recording_tables.LANGUAGE_ANNOTATIONS,
    }
    union: set[str] = set()
    for name, words in sets.items():
        assert words, name
        assert all(w == w.casefold() and w and " " not in w for w in words), name
        union |= words
        for word in sorted(words):
            for carrier in ("cc @{} please", "@{} wrote:", "ping @{}.", "(@{})", "see @{}"):
                assert recording.mentions({"body": carrier.format(word)}) == [], (name, word)
            assert recording.mentions({"body": f"x @{word.upper()} y"}) == [], (name, word)
    assert union == recording.LANGUAGE_AT_WORDS
    for word in (
        "color-profile",
        "font-palette-values",
        "custom-media",
        "custom-selector",
        "nest",
        "config",
        "reference",
        "top-left",
        "swash",
        "when",
    ):
        assert word in recording_tables.CSS_AT_RULES, word
    for word in ("param", "returns", "throws", "inheritdoc", "var", "see", "brief", "retval", "a"):
        assert word in recording_tables.DOC_TAGS, word
    for word in (
        "override",
        "suppresswarnings",
        "jvmstatic",
        "objc",
        "escaping",
        "required",
        "state",
    ):
        assert word in recording_tables.LANGUAGE_ANNOTATIONS, word
    for word in ("dataclass_transform", "abstractproperty", "member", "verify"):
        assert word in recording_tables.PYTHON_DECORATORS, word
    for body, handles in (
        ("cc @zqperson and @Autowired and @Component", ["zqperson", "Autowired", "Component"]),
        ("@param x and @zqother", ["zqother"]),
        ("x-access-token:${GITHUB_TOKEN}@localhost and ${TOKEN}@h.io", []),
        ("user:@h.io and user:pw@h.io and {x}@h.io and $x@h.io", []),
        ('(@zqpar) "@zqquote" <@zqangle> =@zqeq', ["zqpar", "zqquote", "zqangle", "zqeq"]),
    ):
        assert recording.mentions({"body": body}) == handles, body
    for char in ":${}":
        assert recording.mentions({"body": f"x{char}@zqhandle"}) == [], char
    assert (
        recording.classify_text(
            "cc @param, @Override, @color-profile and @zqperson", {"@zqperson": "author-2"}
        )
        == "cc @param, @Override, @color-profile and @author-2"
    )


def test_an_ipv6_url_in_text_is_rewritten_by_the_convenience_layer_and_is_a_fixed_point() -> None:
    """D1b (0.20, C8): a bracketed IPv6 host is a text URL; rewritten it carries no port, kept it is byte-identical but for case."""
    text = recording.redact_urls_in_text
    for raw, expected in (
        (
            "see http://[2a00:1450::1]:8443/kvnteam/kvnbilling/x now",
            "see http://forge.example.com/org/project now",
        ),
        (
            "see https://[fd00::1]/kvnteam/kvnbilling now",
            "see https://forge.example.com/org/project now",
        ),
        (
            "ssh://git@[fd00::1]:2222/kvnteam/kvnbilling.git",
            "ssh://git@forge.example.com/org/project.git",
        ),
        ("http://[2a00:1450::1]:8443 now", "http://forge.example.com now"),
        ("http://[fe80::1%25eth0]:8080/kvnteam/kvnbilling", "http://forge.example.com/org/project"),
        ("curl http://[::1]:8000/health", "curl http://[::1]:8000/health"),
        ("see http://[2001:db8::1]:8080/docs", "see http://[2001:db8::1]:8080/docs"),
        ("see http://[2001:DB8:0:0::1]/kvnteam/x", "see http://[2001:db8:0:0::1]/kvnteam/x"),
        ("(http://[2a00:1450::1]/kvnteam/kvnbilling)", "(http://forge.example.com/org/project)"),
        (
            "<http://[2a00:1450::1]:443/kvnteam/kvnbilling>",
            "<http://forge.example.com/org/project>",
        ),
        ("see http://10.1.2.3:8080/kvnteam/kvnbilling", "see http://forge.example.com/org/project"),
        ("see http://code.kvncloud.io:8443/kvnteam", "see http://forge.example.com/org"),
    ):
        out = text(raw)
        assert out == expected, raw
        assert text(out) == out, raw
    assert recording._URL_IN_TEXT_RE.search("x [2a00::1] y") is None
    assert recording._URL_IN_TEXT_RE.search("http://[2a00::1]").group(0) == "http://[2a00::1]"
    assert recording._URL_IN_TEXT_RE.search("http://[bad host]/x") is None
    assert text("see http://[1]/x now") == "see http://[1]/x now"
    assert text("see http:///x and https://:8080/y now") == "see http:///x and https://:8080/y now"
    assert not recording._kept_host("FORGE.EXAMPLE.COM")
    assert not recording._kept_host("Forge.Example.Com") and not recording._kept_host(
        "forge.example.com"
    )
    assert recording._kept_host("Docs.GitHub.com") and recording._kept_host("pypi.org")
    assert not recording._kept_host("code.kvncloud.io")
    for raw, expected in (
        ("x@users.noreply.FORGE.EXAMPLE.COM", "author@users.noreply.forge.example.com"),
        ("BOT@users.noreply.github.com", "bot@users.noreply.forge.example.com"),
        ("NOREPLY@GITHUB.COM", "noreply@forge.example.com"),
        ("x@users.noreply.notforge.example.com", "x@users.noreply.notforge.example.com"),
        (
            "__https://code.kvncloud.io/kvnteam/kvnbilling#__init__",
            "__https://forge.example.com/org/project__",
        ),
        (
            "_https://code.kvncloud.io/kvnteam/kvnbilling#__init__",
            "_https://forge.example.com/org/project_",
        ),
    ):
        assert text(raw) == expected, raw


def test_a_lone_path_segment_after_a_host_is_a_page_not_a_namespace() -> None:
    """D7 source 3 (0.20, NG4-11): a text path yields values only with a repository or through an API root."""
    for body, segments in (
        ("open https://code.kvncloud.io/docs and read the docs", []),
        ("see //code.kvncloud.io/kvnteam now", []),
        ("curl https://code.kvncloud.io/explore/", []),
        ("https://code.kvncloud.io/kvnteam/kvnbilling", ["kvnteam", "kvnbilling"]),
        ("https://code.kvncloud.io/kvnteam/kvnbilling/issues/5", ["kvnteam", "kvnbilling"]),
        ("https://api.kvncloud.io/users/kvnperson", ["kvnperson"]),
        ("https://api.kvncloud.io/orgs/kvnteam/repos", ["kvnteam"]),
        ("https://api.kvncloud.io/repos/kvnteam/kvnbilling/pulls", ["kvnteam", "kvnbilling"]),
        ("https://api.kvncloud.io/api/v3/users/kvnperson", ["kvnperson"]),
        ("see https://code.kvncloud.io/kvnteam/-/issues?label_name=bug now", ["kvnteam"]),
        ("see https://code.kvncloud.io/kvnteam/-/merge_requests now", ["kvnteam"]),
        ("see https://gitlab.com/kvnteam/-/merge_requests now", []),
        ("see //code.kvncloud.io/kvnteam/-/epics/12 now", ["kvnteam"]),
        ("see https://code.kvncloud.io/groups/kvnteam/-/issues now", ["kvnteam"]),
        ("see https://code.kvncloud.io/groups/kvnteam/kvnsub/-/epics now", ["kvnteam", "kvnsub"]),
        ("see https://code.kvncloud.io/users/kvnperson/-/snippets now", ["kvnperson"]),
        (
            "see https://code.kvncloud.io/kvnteam/kvnbilling/-/issues/1 now",
            ["kvnteam", "kvnbilling"],
        ),
        ("see https://code.kvncloud.io/-/jobs/5 and https://code.kvncloud.io/-/snippets now", []),
    ):
        found = needles(_one_call({"body": body}), roles={})
        assert _kinds(found, "segment") == segments, body
    assert recording._api_route(["kvnteam", "-", "issues"]) and recording._api_route(["x", "-"])
    assert not recording._api_route(["-", "jobs", "5"]) and not recording._api_route(["-"])
    dashed = needles(
        _one_call({"body": "see https://code.kvncloud.io/kvnteam/-/issues and the kvnteam group"}),
        roles={},
    )
    assert recording.replace_known(
        "see https://code.kvncloud.io/kvnteam/-/issues and the kvnteam group", dashed
    ) == ("see https://forge.example.com/org/-/issues and the org group")
    found = needles(
        _one_call({"body": "open https://code.kvncloud.io/docs and read the docs"}), roles={}
    )
    assert recording.replace_known("read the docs", found) == "read the docs"
    for root in sorted(recording._API_ROOTS):
        assert recording._api_route([root, "x"]) and recording._api_route(["", root.upper(), "x"])
    assert not recording._api_route([]) and not recording._api_route(["", ""])
    assert not recording._api_route(["docs"]) and not recording._api_route(["x", "users"])
    instance = needles(
        _one_call(
            {
                "body": "see https://git.zqcorp.io/explore and https://git.zqcorp.io/zqgroup/zqother/-/jobs/5"
            }
        ),
        roles={},
        remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
    )
    assert "explore" not in _kinds(instance, "segment")
    assert {"zqgroup", "zqother"} <= set(_kinds(instance, "segment"))
    group_route = needles(
        _one_call({"body": "see https://git.zqcorp.io/zqother/-/issues now"}),
        roles={},
        remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
    )
    assert "zqother" in _kinds(group_route, "segment")


def test_a_reserved_route_word_is_never_an_identity() -> None:
    """D1b, D7 source 3 (0.22): a path led by a word a forge reserves names no one on any host; the word is written, never learnt; an identity after one is NG4-14."""
    identity = recording.path_identity
    words = recording_tables.RESERVED_ROUTE_WORDS
    gitlab = {
        "uploads",
        "help",
        "explore",
        "admin",
        "dashboard",
        "snippets",
        "search",
        "public",
        "s",
        "files",
        "assets",
        "import",
        "oauth",
        "jwt",
        ".well-known",
        "-",
    }
    assert gitlab <= words
    assert {"marketplace", "settings", "login", "repo", "account", "plugins"} <= words
    assert words.isdisjoint(recording._API_ROOTS) and "projects" not in words
    assert "user" not in words
    assert redact_url("https://github.com/user/repo") == "https://forge.example.com/org/project"
    for word in sorted(words):
        for path in (
            [word, "zqx", "zqy"],
            [word, "-", "system", "zqx"],
            [word],
            [word, "zqx", "zqy", ""],
            [word.upper(), "zqx", "zqy"],
        ):
            assert identity(path) == recording.PathIdentity(path), path
        assert redact_url(f"https://code.kvncloud.io/{word}/zqx/zqy") == (
            f"https://forge.example.com/{word}/zqx/zqy"
        )
    text = recording.redact_urls_in_text
    for body, expected in (
        (
            "see https://code.kvncloud.io/uploads/-/system/user/avatar/42/avatar.png and the uploads folder",
            "see https://forge.example.com/uploads/-/system/user/avatar/42/avatar.png and the uploads folder",
        ),
        (
            "see https://gitea.kvncorp.net/repo/create and https://gitea.kvncorp.net/milestones/x/y now",
            "see https://forge.example.com/repo/create and https://forge.example.com/milestones/x/y now",
        ),
        (
            "see https://github.com/marketplace/actions/checkout and the marketplace",
            "see https://forge.example.com/marketplace/actions/checkout and the marketplace",
        ),
        (
            "see https://bitbucket.org/account/signin/ and the account page",
            "see https://forge.example.com/account/signin/ and the account page",
        ),
        (
            "see https://code.kvncloud.io/-/snippets/42 and https://code.kvncloud.io/help/user/profile now",
            "see https://forge.example.com/-/snippets/42 and https://forge.example.com/help/user/profile now",
        ),
        (
            "see https://10.1.2.3:8443/explore/projects/topics and the topics",
            "see https://forge.example.com/explore/projects/topics and the topics",
        ),
    ):
        found = needles(_one_call({"body": body}), roles={})
        assert _kinds(found, "segment") == [], body
        assert text(body) == expected, body
    body = "see //code.kvncloud.io/public/projects/x now"
    found = needles(_one_call({"body": body}), roles={})
    assert _kinds(found, "segment") == []
    assert recording.replace_known(body, found) == "see //forge.example.com/public/projects/x now"
    instance = needles(
        _one_call({"body": "see https://git.zqcorp.io/uploads/-/system/user/avatar/42/a.png"}),
        roles={},
        remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
    )
    assert set(_kinds(instance, "segment")) == {"zqgroup", "zqmainrepo"}
    for path in (
        ["s", "zqu"],
        ["admin", "users", "zqu"],
        ["admin", "groups", "zqg"],
        ["admin", "projects", "zqg", "zqr"],
        ["snippets", "zqws", "42"],
    ):
        assert identity(path) == recording.PathIdentity(path), path


def test_a_web_ide_route_reads_its_project_path() -> None:
    """D1b, D7 source 3 (0.22): after ``-/ide/project/`` the segments up to an IDE word are the namespace and the repository, on every host; another dash-led path names no one."""
    identity = recording.path_identity
    ide = identity(["-", "ide", "project", "zqg", "zqr", "edit", "main", "-", "src", "app.py"])
    assert ide.segments == [
        "-",
        "ide",
        "project",
        "org",
        "project",
        "edit",
        "main",
        "-",
        "src",
        "app.py",
    ]
    assert (ide.namespace, ide.repository) == (("zqg",), "zqr")
    nested = identity(
        ["-", "ide", "project", "zqg", "zqs", "zqr.git", "blob", "main", "-", "x", ""]
    )
    assert nested.segments == [
        "-",
        "ide",
        "project",
        "org",
        "project.git",
        "blob",
        "main",
        "-",
        "x",
        "",
    ]
    assert (nested.namespace, nested.repository) == (("zqg", "zqs"), "zqr")
    assert {"edit", "blob", "tree", "merge_requests"} == recording._IDE_ROUTES
    for word in sorted(recording._IDE_ROUTES):
        out = identity(["-", "ide", "project", "zqg", "zqr", word, "x"])
        assert out.segments == ["-", "ide", "project", "org", "project", word, "x"], word
        assert (out.namespace, out.repository) == (("zqg",), "zqr"), word
        assert (
            identity(["-", "ide", "project", "zqg", "zqr", word.upper(), "x"]).repository == "zqr"
        )
    bare = identity(["-", "ide", "project", "zqg", "zqr"])
    assert bare == recording.PathIdentity(
        ["-", "ide", "project", "org", "project"], ("zqg",), "zqr"
    )
    lone = identity(["-", "ide", "project", "zqg"])
    assert lone == recording.PathIdentity(["-", "ide", "project", "org"], ("zqg",))
    assert identity(["-", "ide", "project", "zqg", "edit", "main", ""]) == recording.PathIdentity(
        ["-", "ide", "project", "org", "edit", "main", ""], ("zqg",)
    )
    assert identity(["-", "ide", "project", "edit", "zqr", "edit", "main"]).namespace == ("edit",)
    assert identity(["-", "IDE", "PROJECT", "zqg", "zqr"]).repository == "zqr"
    for path in (
        ["-", "ide", "x", "zqg"],
        ["-", "ide", "project"],
        ["-", "x", "project", "zqg"],
        ["-", "ide"],
    ):
        assert identity(path) == recording.PathIdentity(path), path
        assert not recording._api_route(path), path
    assert identity(["x", "ide", "project", "zqg"]).segments == ["org", "project"]
    assert recording._api_route(["-", "ide", "project", "zqg"])
    assert recording._api_route(["", "-", "ide", "project", "zqg"])
    for body, segments in (
        (
            "open https://code.kvncloud.io/-/ide/project/kvnteam/kvnbilling/edit/main/-/src/app.py in the IDE",
            ["kvnteam", "kvnbilling"],
        ),
        (
            "open //code.kvncloud.io/-/ide/project/kvnteam/kvnsub/kvnbilling/blob/main/-/x.py now",
            ["kvnteam", "kvnsub", "kvnbilling"],
        ),
        ("open https://code.kvncloud.io/-/ide/project/kvnteam now", ["kvnteam"]),
        ("open https://gitlab.com/-/ide/project/kvnteam/kvnbilling/edit/main now", []),
    ):
        found = needles(_one_call({"body": body}), roles={})
        assert _kinds(found, "segment") == segments, body
    text = recording.redact_urls_in_text
    assert text(
        "open https://code.kvncloud.io/-/ide/project/kvnteam/kvnbilling/edit/main/-/src/app.py in the IDE"
    ) == (
        "open https://forge.example.com/-/ide/project/org/project/edit/main/-/src/app.py in the IDE"
    )
    assert text(
        "open https://gitlab.com/-/ide/project/kvnteam/kvnbilling/merge_requests/3 now"
    ) == ("open https://forge.example.com/-/ide/project/org/project/merge_requests/3 now")
    instance = needles(
        _one_call(
            {"body": "open https://git.zqcorp.io/-/ide/project/zqother/zqrepo/tree/main/-/src now"}
        ),
        roles={},
        remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
    )
    assert {"zqother", "zqrepo"} <= set(_kinds(instance, "segment"))


def test_an_owner_root_reads_the_identity_slots_of_its_grammar() -> None:
    """D1b, D7 source 3 (0.22): ``users/<u>/repos/<r>`` and ``projects/<KEY>/repos/<r>`` name a repository, ``orgs/<o>/teams/<t>`` a team."""
    identity = recording.path_identity
    assert recording._IDENTITY_SLOTS == {
        "users": ("repos", "project"),
        "projects": ("repos", "project"),
        "orgs": ("teams", "org"),
    }
    personal = identity(["users", "zqu", "repos", "zqr.git", "browse", ""])
    assert personal.segments == ["users", "org", "repos", "project.git", "browse", ""]
    assert (personal.namespace, personal.repository) == (("zqu",), "zqr")
    assert identity(["projects", "ZQKEY", "repos", "zqr"]) == recording.PathIdentity(
        ["projects", "org", "repos", "project"], ("ZQKEY",), "zqr"
    )
    project = identity(["projects", "ZQKEY", "repos", "zqr", "pull-requests", "5", "overview"])
    assert project.segments == [
        "projects",
        "org",
        "repos",
        "project",
        "pull-requests",
        "5",
        "overview",
    ]
    assert (project.namespace, project.repository) == (("ZQKEY",), "zqr")
    assert identity(["Projects", "ZQKEY", "REPOS", "zqr"]) == recording.PathIdentity(
        ["Projects", "org", "REPOS", "project"], ("ZQKEY",), "zqr"
    )
    assert identity(["users", "zqu", "REPOS", "zqr"]).repository == "zqr"
    team = identity(["orgs", "zqo", "teams", "zqt", "members"])
    assert team == recording.PathIdentity(
        ["orgs", "org", "teams", "org", "members"], ("zqo", "zqt")
    )
    api_team = identity(["api", "v3", "orgs", "zqo", "teams", "zqt"])
    assert api_team.segments == ["api", "v3", "orgs", "org", "teams", "org"]
    assert api_team.namespace == ("zqo", "zqt")
    assert identity(["users", "zqu", "repos"]) == recording.PathIdentity(
        ["users", "org", "repos"], ("zqu",)
    )
    assert identity(["orgs", "zqo", "teams"]) == recording.PathIdentity(
        ["orgs", "org", "teams"], ("zqo",)
    )
    assert identity(["users", "zqu", "teams", "zqt"]) == recording.PathIdentity(
        ["users", "org", "teams", "zqt"], ("zqu",)
    )
    assert identity(["orgs", "zqo", "repos", "zqr"]) == recording.PathIdentity(
        ["orgs", "org", "repos", "zqr"], ("zqo",)
    )
    assert identity(["apps", "zqa", "repos", "zqr"]) == recording.PathIdentity(
        ["apps", "org", "repos", "zqr"], ("zqa",)
    )
    assert identity(["users", "zqu", "-", "repos", "zqr"]) == recording.PathIdentity(
        ["users", "org", "-", "repos", "zqr"], ("zqu",)
    )
    assert identity(["projects", "ZQKEY", "repos"]).segments == ["org", "project"]
    assert identity(["projects", "ZQKEY", "x", "zqr"]).segments == ["org", "project"]
    text = recording.redact_urls_in_text
    assert text("see https://bb.kvncorp.net/users/kvnperson/repos/kvnbilling/browse now") == (
        "see https://forge.example.com/users/org/repos/project/browse now"
    )
    assert text(
        "see https://bb.kvncorp.net/projects/KVNKEY/repos/kvnbilling/pull-requests/5/overview now"
    ) == ("see https://forge.example.com/projects/org/repos/project/pull-requests/5/overview now")
    assert text("see https://github.com/orgs/kvnteam/teams/kvnsub now") == (
        "see https://forge.example.com/orgs/org/teams/org now"
    )
    for body, segments in (
        (
            "see https://bb.kvncorp.net/users/kvnperson/repos/kvnbilling/browse now",
            ["kvnperson", "kvnbilling"],
        ),
        (
            "see https://bb.kvncorp.net/projects/KVNKEY/repos/kvnbilling/pull-requests/5 now",
            ["kvnkey", "kvnbilling"],
        ),
        (
            "see https://ghe.kvncorp.net/orgs/kvnteam/teams/kvnsub/members now",
            ["kvnteam", "kvnsub"],
        ),
        ("see https://ghe.kvncorp.net/api/v3/orgs/kvnteam/teams/kvnsub now", ["kvnteam", "kvnsub"]),
        ("see https://ghe.kvncorp.net/orgs/kvnteam/teams now", ["kvnteam"]),
    ):
        found = needles(_one_call({"body": body}), roles={})
        assert _kinds(found, "segment") == segments, body
    body = "see https://ghe.kvncorp.net/orgs/kvnteam/teams/kvnsub and ping kvnsub"
    found = needles(_one_call({"body": body}), roles={})
    assert recording.replace_known(body, found) == (
        "see https://forge.example.com/orgs/org/teams/org and ping org"
    )


def test_the_owner_root_stops_at_the_first_dash() -> None:
    """D1b (0.22, the 0.21 verifier's survivor N14): after an owner root the owner ends at the FIRST ``-``; a second ``-`` deeper in the route is part of the route."""
    identity = recording.path_identity
    assert identity(["groups", "zqg", "-", "epics", "-", "x"]) == recording.PathIdentity(
        ["groups", "org", "-", "epics", "-", "x"], ("zqg",)
    )
    assert identity(["users", "zqu", "-", "snippets", "-", "raw"]) == recording.PathIdentity(
        ["users", "org", "-", "snippets", "-", "raw"], ("zqu",)
    )
    assert identity(["groups", "zqg", "zqs", "-", "-", ""]) == recording.PathIdentity(
        ["groups", "org", "-", "-", ""], ("zqg", "zqs")
    )
    assert redact_url("https://code.kvncloud.io/groups/zqg/-/epics/-/x") == (
        "https://forge.example.com/groups/org/-/epics/-/x"
    )


def test_a_package_tarball_before_a_dash_names_no_one() -> None:
    """D1b, D7 source 3, D8 (0.22): ``<pkg>/-/<pkg>-<version>.tgz`` is a registry grammar on every host, the package neither namespace nor repository; yarnpkg.com and npmmirror.com join the allowlist."""
    identity = recording.path_identity
    for path in (
        ["lodash", "-", "lodash-4.17.21.tgz"],
        ["@babel", "core", "-", "core-7.24.0.tgz"],
        ["repository", "npm-all", "lodash", "-", "lodash-4.17.21.tgz"],
        ["lodash", "-", "lodash-4.17.21-beta.1.tgz"],
        ["lodash", "-", "lodash-4.17.21-RC1.tgz"],
        ["lodash", "-", "lodash-1.0.0+build.5.tgz"],
        ["lodash", "-", "lodash-1.tgz"],
        ["lodash", "-", "lodash-4.17.21.tgz", ""],
        ["lodash", "-", "lodash-4.17.21.tgz", "x"],
    ):
        assert identity(path) == recording.PathIdentity(path), path
        assert recording._package_tarball([s for s in path if s], path.index("-")) is True, path
    for path in (
        ["lodash", "-", "other-4.17.21.tgz"],
        ["lodash", "-", "lodash-4.17.21.zip"],
        ["lodash", "-", "lodash-x.tgz"],
        ["lodash", "-", "lodash-.tgz"],
        ["lodash", "-", "lodash4.17.21.tgz"],
        ["lodash", "-", "lodash_4.17.21.tgz"],
        ["lodash", "-", "lodasx-4.17.21.tgz"],
        ["lodash", "-", "lodash-4.17.21.tgz.sig"],
        ["lodash", "-", "lodash-4.17 21.tgz"],
        ["lodash", "-"],
    ):
        assert identity(path).namespace == ("lodash",), path
        assert recording._package_tarball(path, 1) is False, path
    assert recording._package_tarball(["-", "x-1.tgz", "x"], 0) is False
    assert recording._package_tarball(["x", "-", "x-1.tgz"], 2) is False
    assert closure.is_public_host("registry.yarnpkg.com")
    assert closure.is_public_host("registry.npmmirror.com")
    assert recording._kept_host("registry.yarnpkg.com")
    assert not recording._kept_host("npm.kvncorp.net")
    text = recording.redact_urls_in_text
    for body in (
        'resolved "https://registry.yarnpkg.com/lodash/-/lodash-4.17.21.tgz#abc" and lodash is fine',
        "resolved https://registry.npmmirror.com/@babel/core/-/core-7.24.0.tgz now",
        "resolved https://registry.npmjs.org/lodash/-/lodash-4.17.21.tgz and lodash is fine",
    ):
        assert text(body) == body, body
        assert _kinds(needles(_one_call({"body": body}), roles={}), "segment") == [], body
    for body, expected, segments in (
        (
            "resolved https://npm.kvncorp.net/lodash/-/lodash-4.17.21.tgz and lodash is fine",
            "resolved https://forge.example.com/lodash/-/lodash-4.17.21.tgz and lodash is fine",
            [],
        ),
        (
            "resolved https://nexus.kvncorp.net/repository/npm-all/@babel/core/-/core-7.24.0.tgz now",
            "resolved https://forge.example.com/repository/npm-all/@babel/core/-/core-7.24.0.tgz now",
            [],
        ),
        (
            "resolved https://10.1.2.3/lodash/-/lodash-4.17.21.tgz and lodash is fine",
            "resolved https://forge.example.com/lodash/-/lodash-4.17.21.tgz and lodash is fine",
            [],
        ),
        (
            "resolved https://code.kvncloud.io/lodash/-/other-4.17.21.tgz now",
            "resolved https://forge.example.com/org/-/other-4.17.21.tgz now",
            ["lodash"],
        ),
    ):
        found = needles(_one_call({"body": body}), roles={})
        assert _kinds(found, "segment") == segments, body
        assert text(body) == expected, body
        assert recording.replace_known(body, found) == expected, body


def test_a_remote_path_names_a_repository_by_construction() -> None:
    """D7 source 1 (0.23, B1): the recorded remote reads ``<ns>/…/<repo>`` whatever its first word; the reserved-word rule is a URL path's, so a remote namespace that is a reserved word (``assets``, ``jwt``: real GitHub accounts) still yields its identity, live and offline alike."""
    identity = recording.path_identity
    for word in sorted(recording_tables.RESERVED_ROUTE_WORDS):
        assert identity([word, "zqr"]) == recording.PathIdentity([word, "zqr"]), word
        assert identity([word, "zqr.git"], remote=True) == recording.PathIdentity(
            ["org", "project.git"], (word,), "zqr"
        ), word
        assert identity([word, "zqs", "zqr"], remote=True) == recording.PathIdentity(
            ["org", "project"], (word, "zqs"), "zqr"
        ), word
    for path in (
        ["repos", "zqr"],
        ["users", "zqr"],
        ["groups", "zqr"],
        ["projects", "zqr"],
        ["api", "zqr"],
    ):
        assert identity(path, remote=True) == recording.PathIdentity(
            ["org", "project"], (path[0],), "zqr"
        ), path
    assert identity(["zqr.git"], remote=True) == recording.PathIdentity(["org"], ("zqr.git",))
    assert identity(["zqr", ""], remote=True) == recording.PathIdentity(["org", ""], ("zqr",))
    assert identity(["", "zqg", "", "zqr", ""], remote=True) == recording.PathIdentity(
        ["org", "project", ""], ("zqg",), "zqr"
    )
    assert identity([], remote=True) == recording.PathIdentity([])
    assert identity(["zqg", "zqr", "pull", "5"], remote=True).namespace == ("zqg", "zqr", "pull")
    assert identity(["zqg", "zqr", "pull", "5"]).namespace == ("zqg",)
    for remote, namespace, body, expected in (
        (
            "git@github.com:assets/zqmainrepo.git",
            "assets",
            "see https://github.com/assets/zqmainrepo/pull/5 and zqmainrepo in assets",
            "see https://forge.example.com/org/project/pull/5 and project in org",
        ),
        (
            "git@git.zqcorp.io:snippets/zqmainrepo.git",
            "snippets",
            "see https://git.zqcorp.io/snippets/zqmainrepo/-/merge_requests/1 and the snippets",
            "see https://forge.example.com/org/project/-/merge_requests/1 and the org",
        ),
        (
            "https://git.zqcorp.io/help/zqmainrepo.git",
            "help",
            "see https://git.zqcorp.io/help/zqmainrepo/-/issues/1 and help",
            "see https://forge.example.com/org/project/-/issues/1 and org",
        ),
        (
            "ssh://git@git.zqcorp.io:2222/uploads/zqsub/zqmainrepo.git",
            "uploads",
            "img https://git.zqcorp.io/uploads/zqsub/zqmainrepo/-/raw/main/a.png now",
            "img https://forge.example.com/org/project/-/raw/main/a.png now",
        ),
    ):
        found = needles(_one_call({"body": body}), roles={}, remote=remote)
        assert set(_kinds(found, "segment")) >= {namespace, "zqmainrepo"}, remote
        assert dict(found.tokens)[namespace.casefold()] == "org", remote
        assert recording.replace_known(recording.redact_urls_in_text(body), found) == expected
    body = "see https://git.zqcorp.io/uploads/-/system/user/avatar/42/a.png and zqmainrepo"
    found = needles(
        _one_call({"body": body, "web_url": "https://git.zqcorp.io/uploads/-/system/x/a.png"}),
        roles={},
        remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
    )
    assert set(_kinds(found, "segment")) == {"zqgroup", "zqmainrepo"}
    for remote in ("git@github.com:jwt/zqmainrepo.git", "git@git.zqcorp.io:s/zqmainrepo.git"):
        with pytest.raises(recording.NeedleError, match="needle segment 1: too short"):
            needles(_one_call({"body": "x"}), roles={}, remote=remote)


def test_every_hard_identity_path_reads_a_repository_path_by_construction() -> None:
    """D7 sources 1 and 2 (0.24, B1-a, B1-b, N13): the recorded remote and an argv API path (``repos/<o>/<r>/…``, ``projects/<ns>%2F<r>/…``) name a repository by construction, the namespace every segment but the last whatever the words; a namespace of two segments or more is a value as a whole path too, so a text path led by a reserved word that is that namespace is written ``org/project`` live and offline alike; a lone remote segment is the namespace, a reserved word included; a structured URL field keeps the route grammar."""
    identity = recording.path_identity
    assert identity(["assets"], remote=True) == recording.PathIdentity(["org"], ("assets",))
    assert identity(["uploads", ""], remote=True) == recording.PathIdentity(
        ["org", ""], ("uploads",)
    )
    found = needles(
        _one_call({"body": "see assets now"}), roles={}, remote="https://git.zqcorp.io/assets"
    )
    assert _kinds(found, "segment") == ["assets"]
    assert recording.replace_known("see assets now", found) == "see org now"
    for word in ("marketplace", "uploads", "settings", "assets"):
        remote = f"git@git.zqcorp.io:{word}/kvnsub/zqmainrepo.git"
        found = needles(_one_call({"body": "x"}), roles={}, remote=remote)
        assert _kinds(found, "segment") == [word, "kvnsub", f"{word}/kvnsub", "zqmainrepo"], word
        assert dict(found.tokens)[f"{word}/kvnsub"] == "org", word
        for body, expected in (
            (
                f"see https://git.zqcorp.io/{word}/kvnsub/zqmainrepo/-/merge_requests/1 and kvnsub",
                "see https://forge.example.com/org/project/-/merge_requests/1 and org",
            ),
            (
                f"see https://git.zqcorp.io/{word}/kvnsub/zqmainrepo and https://git.zqcorp.io/{word}/kvnsub",
                "see https://forge.example.com/org/project and https://forge.example.com/org",
            ),
            (
                f"clone git@git.zqcorp.io:{word}/kvnsub/zqmainrepo.git now",
                "clone git@forge.example.com:org/project.git now",
            ),
        ):
            written = recording.replace_known(recording.redact_urls_in_text(body), found)
            assert written == expected, body
            assert recording.redact_urls_in_text(written) == written, body
    deep = needles(
        _one_call({"body": "x"}),
        roles={},
        remote="git@git.zqcorp.io:help/kvnsub/kvnleaf/zqmainrepo.git",
    )
    assert _kinds(deep, "segment") == [
        "help",
        "kvnsub",
        "kvnleaf",
        "help/kvnsub",
        "help/kvnsub/kvnleaf",
        "zqmainrepo",
    ]
    body = "see https://git.zqcorp.io/help/kvnsub/-/epics/1 and https://git.zqcorp.io/help/kvnsub/kvnleaf/zqmainrepo/-/issues/2"
    written = recording.replace_known(recording.redact_urls_in_text(body), deep)
    assert (
        written
        == "see https://forge.example.com/org/-/epics/1 and https://forge.example.com/org/project/-/issues/2"
    )
    assert recording.redact_urls_in_text(written) == written
    flat = needles(
        _one_call({"body": "x"}), roles={}, remote="git@github.com:zqgroup/zqmainrepo.git"
    )
    assert _kinds(flat, "segment") == ["zqgroup", "zqmainrepo"]
    for word in ("assets", "help", "uploads", "settings", "repos", "users", "groups"):
        for args, segments in (
            (["api", f"repos/{word}/kvnbilling/pulls/5/comments"], [word, "kvnbilling"]),
            (["api", f"projects/{word}%2Fkvnbilling/merge_requests/1/notes"], [word, "kvnbilling"]),
            (
                ["api", f"api/v4/projects/{word}%2Fkvnsub%2Fkvnbilling/issues"],
                [word, "kvnsub", f"{word}/kvnsub", "kvnbilling"],
            ),
        ):
            found = needles(_one_call({"body": "ok"}, args), roles={})
            assert _kinds(found, "segment") == segments, args
            written = recording.replace_known(args[1], found)
            assert word not in written and "kvnbilling" not in written, args
    for args in (["api", "repos/jwt/kvnbilling/pulls"], ["api", "projects/s%2Fkvnbilling/notes"]):
        with pytest.raises(recording.NeedleError, match="needle segment 1: too short"):
            needles(_one_call({"body": "ok"}, args), roles={})
    found = needles(
        _one_call({"body": "x", "web_url": "https://git.zqcorp.io/assets/kvnsub/-/epics/1"}),
        roles={},
        remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
    )
    assert _kinds(found, "segment") == ["zqgroup", "zqmainrepo"]


def test_a_url_field_path_learns_no_joined_namespace() -> None:
    """D7 source 2 (0.25, V09): only a path read by construction (the remote, an argv API path) makes its namespace of two segments or more a value as a whole path; a structured URL field names its segments one by one, so a text path sharing its first segments keeps its own boundaries."""
    found = needles(
        _one_call(
            {
                "body": "see kvnteam/kvnsub-old and kvnteam/kvnsub now",
                "web_url": "https://git.zqcorp.io/kvnteam/kvnsub/kvnbilling/-/merge_requests/42",
            }
        ),
        roles={},
        remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
    )
    segments = _kinds(found, "segment")
    assert segments == ["zqgroup", "zqmainrepo", "kvnteam", "kvnsub", "kvnbilling"]
    assert not [value for value in segments if "/" in value]
    written = recording.replace_known("see kvnteam/kvnsub-old and kvnteam/kvnsub now", found)
    assert written == "see org/org-old and org/org now"


def test_only_an_argv_string_is_read_as_an_api_path() -> None:
    """D7 source 1 (0.25): ``_api_project`` reads the argv of a recorded call and no other string; a body, a field or a review comment's ``path`` led by ``repos/<word>/…`` or ``projects/<word>%2F…`` is text, so neither a reserved word nor a plain directory name is learnt from it, while the same path in argv is still read by construction."""
    texts = (
        "repos/public/main.py should stay public",
        "repos/settings/defaults.yaml holds the settings",
        "projects/help%2Fwiki is where help lives",
        "repos/frontend/main.py should stay frontend",
    )
    for text in texts:
        found = needles(_one_call({"body": text}), roles={})
        assert _kinds(found, "segment") == [], text
        assert recording.replace_known(text, found) == text
    field = needles(
        _one_call({"body": "move the assets folder", "path": "repos/assets/logo.png"}), roles={}
    )
    assert _kinds(field, "segment") == []
    assert recording._argv_strings(_one_call({"body": "x"}, ["api", "repos/a/b"])) == [
        "api",
        "repos/a/b",
    ]
    assert recording._argv_strings([{"args": ["api", "repos/a/b"]}, ["repos/c/d"]]) == []
    assert recording._argv_strings({"calls": [{"args": ["api", 5], "stdout": ""}]}) == ["api"]
    assert recording._argv_strings([{"args": "repos/a/b", "stdout": ""}]) == []
    stdout = json.dumps([{"args": ["repos/settings/kvnbilling"], "stdout": ""}])
    assert recording._argv_strings(_one_call(stdout)) == ["api", "x"]
    for args, segments in (
        (["api", "repos/settings/kvnbilling/pulls/5/comments"], ["settings", "kvnbilling"]),
        (["api", "projects/help%2Fkvnbilling/merge_requests/1/notes"], ["help", "kvnbilling"]),
    ):
        found = needles(_one_call({"body": "ok"}, args), roles={})
        assert _kinds(found, "segment") == segments, args


def test_the_provenance_table_is_the_one_rule_of_what_names_an_identity() -> None:
    """D7 (0.26, 0.27): :data:`recording.PROVENANCE` maps each source to one reading, in learning order, and :func:`known_values` learns a path's namespace and repository through it alone: every ``_segments`` call and every ``_add("segment", …)`` stands in a reader the table dispatches (or in ``_segments``, which only they call), and the argv, structured and API path readers run once, as sources and readings of the table."""
    assert recording.PROVENANCE == (
        ("remote", "repository"),
        ("url_field", "route"),
        ("argv", "repository"),
        ("text", "text"),
        ("structured", "api_path"),
    )
    tree = ast.parse(textwrap.dedent(inspect.getsource(recording.known_values)))
    function = tree.body[0]
    assert isinstance(function, ast.FunctionDef)
    names = ("_repository", "_route", "_text", "_api_path")
    defs = {node.name: node for node in function.body if isinstance(node, ast.FunctionDef)}
    readers = {name: defs[name] for name in names if name in defs}
    assert set(readers) == set(names)

    def _ids(nodes: list[ast.FunctionDef]) -> set[int]:
        return {id(call) for node in nodes for call in ast.walk(node) if isinstance(call, ast.Call)}

    inside = _ids(list(readers.values()))
    learning = inside | _ids([defs["_segments"]])

    def _calls(name: str) -> list[ast.Call]:
        return [
            node
            for node in ast.walk(function)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == name
        ]

    segments = _calls("_segments")
    assert segments and all(id(call) in inside for call in segments)
    adds = [
        call
        for call in _calls("_add")
        if call.args and isinstance(call.args[0], ast.Constant) and call.args[0].value == "segment"
    ]
    assert adds and all(id(call) in learning for call in adds)
    assert all(
        isinstance(call.args[0], ast.Constant) and isinstance(call.args[0].value, str)
        for call in _calls("_add")
    )
    assert len(_calls("_api_project")) == 1 and id(_calls("_api_project")[0]) not in inside
    assert len(_calls("_structured_strings")) == 1
    assert id(_calls("_structured_strings")[0]) not in inside
    assert len(_calls("_api_path_projects")) == 1
    assert id(_calls("_api_path_projects")[0]) in _ids([readers["_api_path"]])
    dicts = [node for node in ast.walk(function) if isinstance(node, ast.Dict)]
    keys = [
        {k.value for k in node.keys if isinstance(k, ast.Constant)}
        for node in dicts
        if node.keys and all(isinstance(k, ast.Constant) for k in node.keys)
    ]
    assert {source for source, _ in recording.PROVENANCE} in keys
    assert {reading for _, reading in recording.PROVENANCE} in keys


def test_a_github_api_path_names_a_repository_only_through_a_rest_route() -> None:
    """D7 (0.26, 0.27): ``[/][api/v<N>/]repos/<o>/<r>/<word>`` of a structured string names a repository only when ``<word>`` is a sub-resource of GitHub's REST repository endpoints; a bare ``repos/<o>/<r>``, a file path or a directory under ``repos/`` is ordinary text, a reserved, literal or numeric owner is not learnt and its repository is, and a path inside a longer path or a URL is not this reader's."""
    read = recording._api_path_projects
    assert read("repos/kvnteam/kvnbilling/pulls/5/comments returns 404") == [
        ("kvnteam", "kvnbilling")
    ]
    assert read("see /repos/kvnteam/kvnbilling/branches/main/protection.") == [
        ("kvnteam", "kvnbilling")
    ]
    assert read('{"endpoint": "api/v3/repos/kvnteam/kvnbilling.git/hooks"}') == [
        ("kvnteam", "kvnbilling")
    ]
    assert read("repos//kvnteam//kvnbilling//Issues?state=open") == [("kvnteam", "kvnbilling")]
    assert read("repos/kvnteam/kvnbilling/pulls, then repos/zqother/kvnsub/hooks") == [
        ("kvnteam", "kvnbilling"),
        ("zqother", "kvnsub"),
    ]
    assert read("see repos/kvnteam/kvnbilling/pulls.") == [("kvnteam", "kvnbilling")]
    assert read("gitea: /api/v1/repos/kvnteam/kvnbilling/pulls/3") == [("kvnteam", "kvnbilling")]
    assert read("Repos/kvnteam/kvnbilling/Pulls and API/V3/REPOS/zqother/kvnsub/hooks") == [
        ("kvnteam", "kvnbilling"),
        ("zqother", "kvnsub"),
    ]
    assert read("repos/settings/kvnbilling/pulls/5") == [("", "kvnbilling")]
    assert read("repos/12345/kvnbilling/issues") == [("", "kvnbilling")]
    assert read("repos/org/kvnbilling/issues") == [("", "kvnbilling")]
    assert read("repos/Docs.GitHub.com/kvnbilling/issues") == [("", "kvnbilling")]
    for text in (
        "repos/kvnteam/kvnbilling is the endpoint",
        "repos/kvnteam/kvnbilling",
        "repos/kvnteam/kvnbilling/",
        "repos/frontend/main.py should stay frontend",
        "repos/public/index.html",
        "repos/kvnteam/kvnbilling/pullsx/5",
        "repos/kvnteam/kvnbilling/pulls.py",
        "repos/kvnteam/kvnbilling/readme.md",
        "src/repos/kvnteam/kvnbilling/pulls",
        "https://ghe.kvncorp.net/api/v3/repos/kvnteam/kvnbilling/pulls",
        "xrepos/kvnteam/kvnbilling/pulls",
        "repos/:owner/:repo/pulls",
        "repos/{owner}/{repo}/pulls",
        "repos/kvnteam/project/pulls",
        "repos/kvnteam/1234/pulls",
        "repos/kvnteam/Project/pulls",
        "repos/kvnteam/.git/pulls",
        "repos/kvnteam/kvnbilling:pulls",
        "repos/kvnteam/kvnbilling%2Fpulls",
    ):
        assert read(text) == [], text
    assert len(recording_tables.GITHUB_REPO_API_ROUTES) == 74
    assert {"pulls", "issues", "hooks", "branches", "commits", "contents", "git"} <= (
        recording_tables.GITHUB_REPO_API_ROUTES
    )
    assert all(word == word.casefold() for word in recording_tables.GITHUB_REPO_API_ROUTES)
    found = needles(
        _stderr_call("repos/settings/kvnbilling/pulls/5 and the settings page"), roles={}
    )
    assert _kinds(found, "segment") == ["kvnbilling"]
    found = needles(_stderr_call("repos/zq/kvnbilling/pulls/1 is short"), roles={})
    assert _kinds(found, "segment") == ["kvnbilling"]
    escaped = "see repos\\/kvnteam\\/kvnbilling\\/pulls\\/5"
    found = needles(_stderr_call(escaped), roles={})
    assert _kinds(found, "segment") == ["kvnteam", "kvnbilling"]
    assert recording.replace_known(escaped, found) == "see repos\\/org\\/project\\/pulls\\/5"
    for text in ("repos/kvnteam/kvnbilling/main.py stays", "repos/kvnteam/kvnbilling stays"):
        found = needles(_stderr_call(text), roles={})
        assert _kinds(found, "segment") == [], text


def test_an_api_path_is_read_in_the_structured_sources_of_a_call_only() -> None:
    """D7 (0.27, the owner's structure/prose decision): a GitHub API path names a repository in the argv, the stdin (raw or JSON), the stderr, the field values of a JSON stdout and the method's positional and keyword arguments, nested or JSON-encoded; never in prose, a body, a merge request description, a review comment's ``path``/``new_path``/``old_path``, a code block or a raw stdout (NG4-16)."""
    remote = "git@github.com:zqgroup/zqmainrepo.git"
    path = "repos/kvnteam/kvnbilling/pulls/5/comments"
    exchange = _one_call([{"body": "ok"}])[0]
    structured = (
        [[{**exchange, "args": ["api", f"--input={path}"]}], [], {}],
        [[exchange], [42], {"endpoint": path}],
        [[exchange], [42, path], {}],
        [[exchange], [42, {"api": [path]}], {}],
        [[exchange], [42, json.dumps({"api": path})], {}],
        _stderr_call("ok", stdin=f"GET {path}"),
        _stderr_call("ok", stdin=json.dumps({"endpoint": path, "x": 1})),
        _stderr_call(f"HTTP 404: Not Found ({path})"),
        _one_call([{"body": "ok", "endpoint": path}]),
        _one_call([{"body": "ok", "Title": f"fix {path} paging"}]),
        _one_call({"data": {"pr": {"body": "ok", "resource": f"/{path}"}}}),
    )
    for raw in structured:
        found = needles(raw, roles={}, remote=remote)
        assert _kinds(found, "segment") == ["zqgroup", "zqmainrepo", "kvnteam", "kvnbilling"], raw
        written = recording.replace_known(f"see {path} now", found)
        assert written == "see repos/org/project/pulls/5/comments now"
    prose = (
        _one_call([{"body": f"{path} returns 404 since monday"}]),
        _one_call([{"body": f"```\n$ gh api {path}\n```"}]),
        _one_call([{"body": json.dumps({"req": {"endpoint": path}})}]),
        _one_call([{"body": "ok", "path": path}]),
        _one_call([{"description": f"calling {path} fails"}]),
        _one_call([{"body": "ok", "position": {"new_path": path, "old_path": path}}]),
        _one_call(f"error: {path}\n"),
        [[exchange], [42, {"body": path}], {"path": path}],
        _one_call([{"body": "ok", "title": f"fix {path} paging"}]),
        _one_call([{"body": "ok", "message": f"fix {path}", "messageHeadline": path}]),
        _one_call([{"body": "ok", "messageBody": path, "diff": f"+{path}\n"}]),
    )
    for raw in prose:
        found = needles(raw, roles={}, remote=remote)
        assert _kinds(found, "segment") == ["zqgroup", "zqmainrepo"], raw
    assert recording._structured_strings(
        [
            [{**exchange, "stdout": json.dumps([{"body": "b", "k": "v"}]), "stderr": "e"}],
            [42, {"path": "p", "x": ["y"]}],
            {"z": '{"w": 1, "body": "q"}'},
        ]
    ) == [
        "args",
        "api",
        "x",
        "returncode",
        "stdin",
        "stderr",
        "e",
        "stdout",
        "k",
        "v",
        "x",
        "y",
        "z",
        "w",
    ]
    assert recording._structured_strings([{"args": ["a"], "stdout": "diff --git a/x"}]) == [
        "args",
        "a",
        "stdout",
    ]
    assert recording._structured_strings([{"stdout": "raw"}]) == ["stdout", "raw"]
    assert recording._structured_strings([{"args": "a", "stdout": "raw"}]) == [
        "args",
        "a",
        "stdout",
        "raw",
    ]
    assert recording._structured_strings([{"args": [], "stdout": 7}, 8, None]) == [
        "args",
        "stdout",
    ]


def test_an_api_path_cited_in_prose_is_the_named_residual_ng4_16() -> None:
    """NG4-16 (0.27, 0.28): an API path cited in prose names no one and is written as it stands: a body, a review path, a raw stdout; inside a structured string the wording after the path decides nothing (0.28, the sentence rule withdrawn): a file followed by a sentence is read as surely as a call."""
    path = "repos/kvnteam/kvnbilling/pulls/5/comments"
    for raw, text in (
        (_one_call([{"body": f"{path} returns 404"}]), f"{path} returns 404"),
        (_one_call([{"body": "see", "path": path}]), path),
        (_one_call(f"{path}\n+++ b/x\n"), path),
    ):
        found = needles(raw, roles={})
        assert _kinds(found, "segment") == [], raw
        assert recording.replace_known(text, found) == text
    read = recording._api_path_projects
    owner = [("kvnpay", "kvnledger")]
    for text in (
        "repos/kvnpay/kvnledger/releases/v1.md documents the release",
        "repos/kvnpay/kvnledger/tags/index.ts lists the tags",
        "repos/kvnpay/kvnledger/contents/main.tf, then more",
        "repos/kvnpay/kvnledger/contents/main.tf: the file",
        "repos/kvnpay/kvnledger/contents/main.tf? Yes, the file",
        "repos/kvnpay/kvnledger/contents/main.tf_ holds it",
        "repos/kvnpay/kvnledger/contents/x.md 404 Not Found",
        "repos/kvnpay/kvnledger/contents/x.md\nexit 1",
        "repos/kvnpay/kvnledger/contents/x.md, a b",
        "repos/kvnpay/kvnledger/contents/x.md?: retry",
        "GET repos/kvnpay/kvnledger/contents/README.md#L3",
        "HTTP 404 (repos/kvnpay/kvnledger/contents/README.md), retrying",
        "repos/kvnpay/kvnledger/pulls/5 returned 404",
    ):
        assert read(text) == owner, text
    for text in (
        "failed to get repos/kvnpay/kvnledger/contents/README.md: HTTP 404",
        "repos/kvnpay/kvnledger/releases/v1.md documents the ledger release",
    ):
        found = needles(_stderr_call(text), roles={})
        assert _kinds(found, "segment") == ["kvnpay", "kvnledger"], text


def test_prose_is_declared_by_the_call_never_by_its_wording() -> None:
    """D7 (0.28, the owner's decision of 2026-11-24): an argv value of a prose field (``-f body=``, ``-F path=``, ``--field``, ``--raw-field``, joined ``-fbody=``/``--field=title=``), the argument of ``--body``/``--title``/``--message``/``--description`` (next or joined) and a stdin declared by ``--body-file -`` or ``-F body=@-`` are prose: neither the argv reader nor the structured reader reads them. The flag itself, the argument after the prose one, a field whose key is not a prose key, a stdin no flag declares and a dict that is not an exchange stay structured."""
    path = "repos/kvnteam/kvnbilling/pulls/5/comments"
    declared = recording._declared_prose
    for argv, prose, stdin in (
        (["api", "-f", f"body={path}"], {2}, False),
        (["api", "-f", f"body=set retries=3 in {path}"], {2}, False),
        (["api", "-F", f"path={path}", "-F", "line=3"], {2}, False),
        (["api", "--field", f"title={path}"], {2}, False),
        (["api", "--raw-field", f"message={path}"], {2}, False),
        (["api", f"-fbody={path}", f"-Fpath={path}"], {1, 2}, False),
        (["api", f"--field=title={path}", f"--raw-field=body={path}"], {1, 2}, False),
        (["pr", "comment", "42", "--body", path], {4}, False),
        (["pr", "create", "--title", "t", "--body", "b"], {3, 5}, False),
        (["mr", "create", "--description", path, "--yes"], {3}, False),
        (["x", "--message", path], {2}, False),
        (["pr", "comment", f"--body={path}", f"--title={path}"], {2, 3}, False),
        (["pr", "merge", "42", "--squash", "--body-file", "-"], set(), True),
        (["pr", "merge", "42", "--body-file=-"], set(), True),
        (["pr", "merge", "42", "--body-file", "notes.md"], set(), False),
        (["api", "-F", "body=@-"], set(), True),
        (["api", "--field=body=@-"], set(), True),
        (["api", "-F", "line=@-"], set(), False),
        (["api", "-f", f"context={path}", "-f", "body", "-f"], set(), False),
        (["api", "--body"], {2}, False),
        (["api", "--input", "-"], set(), False),
        (["api", "--input", f"body={path}", "-b", path], set(), False),
        (["api", "-f", f"Body={path}", "-F", f"PATH={path}"], set(), False),
        (["api", "-F", "body=@notes.md", "-F", "body=@"], {2, 4}, False),
        (["api", 5, "--body", 6, "-f", 7, "-f"], {3}, False),
        (["api", "--bodyx", path, "-x", f"body={path}", f"-gbody={path}"], set(), False),
        (["api", f"--fields=body={path}", f"-x=body={path}"], set(), False),
        (["api", f"-f=body={path}", f"-F=path={path}", f"-fx=body={path}"], {1, 2}, False),
        (["pr", "merge", "--body-file", "-", "--body-file", "notes.md"], set(), True),
        (["x", "--body-file=notes.md", "--body-file=-"], set(), True),
    ):
        assert declared(argv) == (frozenset(prose), stdin), argv
    remote = "git@github.com:zqgroup/zqmainrepo.git"
    exchange = _one_call([{"body": "ok"}])[0]
    for argv, stdin in (
        (["api", "repos/:owner/:repo/pulls/5/comments", "-f", f"body={path}"], None),
        (["api", "x", "-f", f"path={path}", "-f", f"body={path}"], None),
        (["pr", "comment", "5", "--body", path], None),
        (["pr", "comment", "5", f"--body={path}"], None),
        (["api", "x", f"--raw-field=title={path}"], None),
        (["pr", "merge", "5", "--body-file", "-"], f"see {path}"),
        (["api", "x", "-F", "body=@-"], f"see {path}"),
    ):
        raw = [[{**exchange, "args": argv, "stdin": stdin}], [], {}]
        found = needles(raw, roles={}, remote=remote)
        assert _kinds(found, "segment") == ["zqgroup", "zqmainrepo"], argv
        assert path not in recording._structured_strings(raw)
        assert stdin is None or stdin not in recording._structured_strings(raw)
    for argv, stdin in (
        (["api", "x", "-f", f"context={path}"], None),
        (["pr", "comment", "5", "--body", "ok", path], None),
        (["api", path, "--body", "ok"], None),
        (["pr", "merge", "5", "--body-file", "notes.md"], f"see {path}"),
        (["api", "x", "-F", "line=@-"], f"see {path}"),
        (["api", "x"], f"see {path}"),
    ):
        raw = [[{**exchange, "args": argv, "stdin": stdin}], [], {}]
        found = needles(raw, roles={}, remote=remote)
        assert _kinds(found, "segment") == ["zqgroup", "zqmainrepo", "kvnteam", "kvnbilling"], argv
    for raw in (
        [[exchange], [42, {"args": ["--body", path], "stdin": path}], {}],
        [[exchange], [42], {"args": ["--body", path], "stdin": path}],
    ):
        found = needles(raw, roles={}, remote=remote)
        assert _kinds(found, "segment") == ["zqgroup", "zqmainrepo", "kvnteam", "kvnbilling"], raw
    assert recording._argv_strings(
        [{**exchange, "args": ["pr", "comment", "--body", path, "-f", f"body={path}", path]}]
    ) == ["pr", "comment", "--body", "-f", path]
    assert recording._structured_strings(
        [{"args": ["--body", "p", "-F", "body=@-", "q"], "stdin": "s", "stdout": "", "stderr": "e"}]
    ) == ["args", "--body", "-F", "body=@-", "q", "stdin", "stdout", "stderr", "e"]
    assert recording._structured_strings(
        [{"args": '{"k": "v"}'}, {"args": 5, "stdin": "s"}, {"args": ["--body", "b"], "stdin": "t"}]
    ) == ["args", "k", "v", "args", "stdin", "s", "args", "--body", "b", "stdin", "t"]


def test_a_prose_positional_argument_is_named_by_the_method_signature() -> None:
    """D7 (0.28): a positional argument is prose when the protocol method's signature names it as a prose key (``post_comment``'s ``body``, ``reply``'s and ``upsert_marked_comment``'s ``body``); a keyword argument is judged by its key, an argument no signature names and every argument of an unknown method stay structured. The offline transform of a posted inline comment keeps its body and review path in the argv, the arguments and the answer."""
    params = recording._prose_parameters
    assert params("post_comment") == frozenset({1})
    assert params("reply") == frozenset({2})
    assert params("upsert_marked_comment") == frozenset({2})
    for method in (
        "conversation_comments",
        "create_pull_request",
        "post_review",
        "find_marked_comment",
    ):
        assert params(method) == frozenset(), method
    for method in ("", "barrier", "no_such_method", "__class__", "a.b", "post_comment "):
        assert params(method) == frozenset(), method
    path = "repos/kvnteam/kvnbilling/pulls/5/comments"
    remote = "git@github.com:zqgroup/zqmainrepo.git"
    exchange = _one_call([{"body": "ok"}])[0]
    for method, args in (("post_comment", [42, path]), ("reply", [42, 7, path])):
        raw = [[exchange], args, {}]
        found = recording.known_values(
            raw, roles={}, remote=remote, method=method, denylist=NO_DENYLIST
        )
        assert _kinds(found, "segment") == ["zqgroup", "zqmainrepo"], method
        found = recording.known_values(raw, roles={}, remote=remote, denylist=NO_DENYLIST)
        assert _kinds(found, "segment") == ["zqgroup", "zqmainrepo", "kvnteam", "kvnbilling"]
    found = recording.known_values(
        [[exchange], [42, "x", path], {}],
        roles={},
        remote=remote,
        method="post_comment",
        denylist=NO_DENYLIST,
    )
    assert _kinds(found, "segment") == ["zqgroup", "zqmainrepo", "kvnteam", "kvnbilling"]
    found = recording.known_values(
        [[exchange], [42, "ok"], {"endpoint": path}],
        roles={},
        remote=remote,
        method="post_comment",
        denylist=NO_DENYLIST,
    )
    assert _kinds(found, "segment") == ["zqgroup", "zqmainrepo", "kvnteam", "kvnbilling"]
    assert recording._without_prose_arguments("raw", "post_comment") == "raw"
    assert recording._without_prose_arguments([[]], "post_comment") == [[]]
    assert recording._without_prose_arguments([[], "a"], "post_comment") == [[], "a"]
    assert recording._without_prose_arguments([[], [1, 2, 3], {}], "post_comment") == [
        [],
        [1, None, 3],
        {},
    ]
    fixture = json.loads((FIXTURES / "github" / "post_comment_inline.json").read_text())
    body = "the payments ledger release notes moved to repos/payments/ledger/releases"
    review = "repos/payments/ledger/releases/notes.md"
    fixture["args"] = [42, body]
    fixture["kwargs"]["path"] = review
    call = fixture["calls"][1]
    call["args"] = [
        a.replace("body=fix", f"body={body}").replace("path=a.py", f"path={review}")
        for a in call["args"]
    ]
    answer = json.loads(call["stdout"])
    answer["body"], answer["path"] = body, review
    call["stdout"] = json.dumps(answer)
    written = fixture_pipeline.redact_fixture(
        fixture, forge="github", remote=remote, denylist=NO_DENYLIST
    )
    posted = written["calls"][1]
    assert f"body={body}" in posted["args"] and f"path={review}" in posted["args"]
    assert written["args"] == [42, body] and written["kwargs"]["path"] == review
    assert json.loads(posted["stdout"])["body"] == body
