"""Edge cases, error paths and bounds of the forge recorder (SP-RECORDER-REDACTS-BY-CLASS).

Split from ``test_forge_recording_redaction.py`` so that no test file outgrows what the
review reads whole; the shared helpers live in ``tests/forge_recording_support.py``.
"""

from __future__ import annotations

import ast
import codecs
import inspect
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any, cast

import pytest
import yaml
from structlog.testing import capture_logs

from repoach.core import denylist as deny_list
from repoach.core import text_forms
from repoach.forge import (
    closure,
    closure_tables,
    fixture_judge,
    fixture_pipeline,
    fixture_reading,
    recording,
    recording_tables,
)
from repoach.forge.github import GitHubForge
from repoach.forge.protocol import Forge, ForgeError
from repoach.forge.recording import (
    Exchange,
    ReplaySpawn,
    classify_text,
    mention_pattern,
    mentions,
    redact_url,
)
from tests.forge_recording_support import (
    NO_DENYLIST,
    ROOT,
    _checkout,
    _exchange,
    _fixture,
    _kinds,
    _no_denylist,
    _one_call,
    _placed,
    _record_through,
    _roles_data,
    _stderr_call,
    needles,
    rec,
    redact_fixtures,
)


def test_the_prose_keys_are_the_audited_keys_matched_as_written() -> None:
    """D7 (0.28, verify027 W01, W02, W13, W14, W15): the prose keys are the audited ten; a key is matched as written (``Body`` is structured); a JSON stdin behind leading blanks and a JSON array stdin are walked, so their prose keys stay prose."""
    audited = recording._PROSE_KEYS
    assert audited == {
        "body",
        "description",
        "diff",
        "message",
        "messageBody",
        "messageHeadline",
        "new_path",
        "old_path",
        "path",
        "title",
    }
    path = "repos/kvnteam/kvnbilling/pulls/5/comments"
    for stdin in (
        "\n " + json.dumps({"body": path}),
        json.dumps([{"body": path}, {"message": path}]),
    ):
        found = needles(_stderr_call("ok", stdin=stdin), roles={})
        assert _kinds(found, "segment") == [], stdin
    for stdin in (json.dumps({"Body": path}), json.dumps({"MESSAGE": path})):
        found = needles(_stderr_call("ok", stdin=stdin), roles={})
        assert _kinds(found, "segment") == ["kvnteam", "kvnbilling"], stdin


def test_the_decoded_forms_of_an_api_path_are_read_in_order() -> None:
    """D7 (0.28, verify027 W24): the API path reader reads the raw form of a string before its decoded forms, so a value the raw form names first keeps that class when a decoded form names it the other way."""
    stderr = "repos%2Fkvnyy%2Fkvnxx%2Fpulls repos/kvnxx/kvnyy/pulls"
    found = needles(_stderr_call(stderr), roles={})
    assert _kinds(found, "segment") == ["kvnxx", "kvnyy"]
    assert recording.replace_known("kvnxx kvnyy", found) == "org project"


def test_the_api_path_reader_reads_a_whole_path_between_its_bounds() -> None:
    """D7 (0.27, verify026 X01-X16): the API path starts at a boundary (not after ``%``, ``.``, ``_``, ``~`` or ``-``), one ``api/v<N>/`` prefix of any width, a one-character owner keeps its repository, the route word is the next segment (not across a space), trimmed of prose punctuation and casefolded, a ``.git`` owner is learnt as written, a reserved owner in any case is not learnt, and a percent-encoded owner is learnt in its decoded form only."""
    for lead in ("%", ".", "_", "~", "-", "x", "9", "src/"):
        found = needles(_stderr_call(f"{lead}repos/kvnteam/kvnbilling/pulls/1 fails"), roles={})
        assert _kinds(found, "segment") == [], lead
    for text, segments in (
        ("api/v3/api/v3/repos/kvnteam/kvnbilling/pulls/1", []),
        ("api/v10/repos/kvnteam/kvnbilling/pulls/1", ["kvnteam", "kvnbilling"]),
        ("repos/k/kvnbilling/pulls/1", ["kvnbilling"]),
        ("repos/kvnteam/kvnbilling issues are open", []),
        ("repos/kvnteam/kvnbilling/pulls: 404", ["kvnteam", "kvnbilling"]),
        ("repos/kvnteam/kvnbilling/pulls; 404", ["kvnteam", "kvnbilling"]),
        ("repos/kvnteam/kvnbilling/iſsues fails", ["kvnteam", "kvnbilling"]),
        ("repos/kvnteam.git/kvnbilling/pulls fails", ["kvnteam.git", "kvnbilling"]),
        ("repos/Settings/kvnbilling/pulls/5", ["kvnbilling"]),
        ("repos/SETTINGS/kvnbilling/pulls/5", ["kvnbilling"]),
        ("repos/kvn%5Fteam/kvnbilling/pulls/1", ["kvn_team", "kvnbilling"]),
    ):
        found = needles(_stderr_call(text), roles={})
        assert _kinds(found, "segment") == segments, text
    found = needles(_stderr_call("repos/kvnteam.git/kvnbilling/pulls"), roles={})
    assert recording.replace_known("repos/kvnteam.git/kvnbilling/pulls", found) == (
        "repos/org/project/pulls"
    )
    found = needles(_stderr_call("repos/Settings/kvnbilling/pulls/5"), roles={})
    assert recording.replace_known("the Settings page of kvnbilling", found) == (
        "the Settings page of project"
    )


def test_inside_a_source_the_first_reading_in_recording_order_keeps_the_class() -> None:
    """D7 (0.27, verify026 X21, X22): inside one source the readings follow the recording, the first exchange and the first item first, so a value two readings name keeps the class of the first one in that order."""
    remote = "git@git.zqcorp.io:zqgroup/zqmainrepo.git"
    web = "https://git.zqcorp.io/kvnalpha/kvnbeta/-/merge_requests/1"
    web2 = "https://git.zqcorp.io/kvnbeta/kvnalpha/-/merge_requests/2"
    for raw in (
        _one_call([{"web_url": web, "body": "x"}, {"web_url": web2, "body": "x"}]),
        _one_call([{"web_url": web, "body": "x"}]) + _one_call([{"web_url": web2, "body": "x"}]),
        _stderr_call("repos/kvnalpha/kvnbeta/pulls/1")
        + _stderr_call("repos/kvnbeta/kvnalpha/pulls/2"),
        [
            [_one_call([{"body": "x"}])[0]],
            ["repos/kvnalpha/kvnbeta/pulls/1"],
            {"k": "repos/kvnbeta/kvnalpha/pulls/2"},
        ],
    ):
        found = needles(raw, roles={}, remote=remote)
        assert recording.replace_known("the kvnalpha and kvnbeta work", found) == (
            "the org and project work"
        ), raw


def test_a_url_field_on_a_single_label_host_learns_the_host() -> None:
    """D7 (0.27, verify026 X26): a URL field's host that is not public is a value even when it has a single label (``http://intranet/…``), its path is read as the route grammar reads it; since PR #319 the oracle reads a one-label authority after a scheme in text too."""
    found = needles(
        _one_call([{"html_url": "http://intranet/kvnteam/kvnbilling", "body": "x"}]), roles={}
    )
    assert "intranet" in _kinds(found, "host")
    assert _kinds(found, "segment") == ["kvnteam", "kvnbilling"]
    found = needles(_one_call([{"body": "see http://intranet/kvnteam/kvnbilling"}]), roles={})
    assert "intranet" in _kinds(found, "host")
    assert (
        recording.replace_known("see http://intranet/x", found) == "see http://forge.example.com/x"
    )


def test_every_exchange_argv_is_read_by_construction() -> None:
    """D7 source 1 (0.26, B09): ``_argv_strings`` walks every exchange of a recording, so an API path in the argv of a second call is read by construction as the first call's is (a reserved owner included)."""
    first = _one_call({"body": "ok"}, ["api", "repos/:owner/:repo/issues/42/comments"])[0]
    second = _one_call({"body": "ok"}, ["api", "repos/settings/kvnbilling/pulls/5"])[0]
    assert recording._argv_strings([[first, second], [42], {}]) == [
        "api",
        "repos/:owner/:repo/issues/42/comments",
        "api",
        "repos/settings/kvnbilling/pulls/5",
    ]
    for calls in ([first, second], [second, first]):
        found = needles([calls, [42], {}], roles={})
        assert _kinds(found, "segment") == ["settings", "kvnbilling"]
        assert recording.replace_known("repos/settings/kvnbilling/pulls/5", found) == (
            "repos/org/project/pulls/5"
        )
    lone = needles(_one_call({"body": "ok"}, ["repos/settings/kvnbilling/pulls/5"]), roles={})
    assert _kinds(lone, "segment") == ["settings", "kvnbilling"]
    body = ["api", "--method", "GET", " repos/zq/kvnbilling/pulls/1"]
    assert _kinds(needles(_one_call({"body": "ok"}, body), roles={}), "segment") == ["kvnbilling"]
    spec = ["api", "repos/SP-RECORDER-REDACTS-BY-CLASS/kvnbilling/pulls/1"]
    assert _kinds(needles(_one_call({"body": "ok"}, spec), roles={}), "segment") == ["kvnbilling"]


def test_a_value_a_url_field_names_as_a_namespace_keeps_its_class() -> None:
    """D7 (0.26, B19): the URL fields are read before the argv (:data:`recording.PROVENANCE` order), so a value a ``web_url`` names as a namespace and an argv API path as a repository is written ``org``, the class of the first reading."""
    raw = [
        _one_call(
            {"body": "ok", "web_url": "https://git.zqcorp.io/kvnbilling/kvnsub/-/merge_requests/1"},
            ["api", "projects/kvnteam%2Fkvnbilling/merge_requests/1/notes"],
        ),
        [42],
        {},
    ]
    found = needles(raw, roles={}, remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git")
    assert recording.replace_known("the kvnbilling service", found) == "the org service"
    assert recording.replace_known("projects/kvnteam%2Fkvnbilling/notes", found) == (
        "projects/org%2Forg/notes"
    )


def test_an_npm_scope_is_never_learnt_on_any_registry() -> None:
    """D1b, D7 source 3 (0.24, B2-c; NG4-15): what follows ``packages/npm/`` of GitLab's npm registry names no one, its ``@<scope>`` included, on the instance, project and group endpoints and in the file name: package forwarding brings ``@types`` and ``@babel`` there and the project and group endpoints impose no scope naming, so a scope read from a URL is never learnt on any registry; a scope equal to a known namespace (the remote's) is replaced as that value; the prefix before ``packages/npm`` reads as at 0.22."""
    identity = recording.path_identity
    registry = recording._npm_registry
    tgz = ["kvnpkg", "-", "kvnpkg-1.0.0.tgz"]
    file = ["kvnpkg", "-", "@kvnteam", "kvnpkg-1.0.0.tgz"]
    inst = ["api", "v4", "packages", "npm"]
    proj = ["api", "v4", "projects", "123", "packages", "npm"]
    group = ["api", "v4", "groups", "123", "-", "packages", "npm"]
    assert registry(inst) == 4 and registry(proj) == 6 and registry(group) == 7
    assert registry(["API", "V4", "Packages", "NPM", "@zqs"]) == 4
    assert (
        registry(["api", "v4", "projects", "123", "packages", "npm", "@a", "packages", "npm"]) == 6
    )
    for path in (
        ["packages", "npm", "@zqs", "zqp"],
        ["api", "v4", "packages"],
        ["api", "x", "packages", "npm", "@zqs"],
        ["api", "v4", "npm", "packages", "@zqs"],
        ["v4", "api", "packages", "npm", "@zqs"],
        ["api", "v4", "packages", "pypi", "@zqs"],
        ["zqg", "zqr", "-", "packages", "npm", "@zqs"],
    ):
        assert registry(path) is None, path
    for prefix, written in ((inst, inst), (proj, proj), (group, [*group[:3], "org", *group[4:]])):
        namespace = ("123",) if prefix is group else ()
        for tail in (
            ["@kvnteam", *tgz],
            ["@kvnteam", *file],
            ["@kvnteam%2Fkvnpkg"],
            ["-", "package", "@kvnteam%2fkvnpkg", "dist-tags"],
            ["@kvnteam", "kvnpkg"],
            ["@kvnteam", "kvnpkg", ""],
            ["@types", "node", "-", "node-20.11.0.tgz"],
            ["kvnpkg"],
            tgz,
            ["@"],
            ["-", "package", "kvnpkg", "dist-tags"],
            [],
        ):
            got = identity([*prefix, *tail])
            assert got == recording.PathIdentity([*written, *tail], namespace), tail
    dashless = ["api", "v4", "groups", "kvngrp", "packages", "npm", "@kvnteam", *tgz]
    assert identity(dashless) == recording.PathIdentity(
        ["api", "v4", "groups", "org", *dashless[4:]], ("kvngrp",)
    )
    encoded = identity(["api", "v4", "projects", "zqg%2Fzqr", "packages", "npm", "@zqs", *tgz])
    assert encoded == recording.PathIdentity(
        ["api", "v4", "projects", "org%2Fproject", "packages", "npm", "@zqs", *tgz], ("zqg",), "zqr"
    )
    upper = identity(["api", "v4", "Projects", "zqg%2Fzqr", "packages", "npm", "@zqs", *tgz])
    assert upper == recording.PathIdentity(
        ["api", "v4", "Projects", "org%2Fproject", "packages", "npm", "@zqs", *tgz], ("zqg",), "zqr"
    )
    text = recording.redact_urls_in_text
    remote = "git@git.zqcorp.io:zqgroup/zqmainrepo.git"
    for body, expected, segments in (
        (
            "resolved https://git.zqcorp.io/api/v4/packages/npm/@kvnteam/kvnpkg/-/kvnpkg-1.0.0.tgz and @kvnteam/kvnpkg",
            "resolved https://forge.example.com/api/v4/packages/npm/@kvnteam/kvnpkg/-/kvnpkg-1.0.0.tgz and @kvnteam/kvnpkg",
            set(),
        ),
        (
            "resolved https://code.kvncloud.io/api/v4/projects/123/packages/npm/@types/node/-/node-20.11.0.tgz\nimport type { X } from '@types/node'",
            "resolved https://forge.example.com/api/v4/projects/123/packages/npm/@types/node/-/node-20.11.0.tgz\nimport type { X } from '@types/node'",
            set(),
        ),
        (
            "GET https://10.1.2.3/api/v4/groups/kvngrp/-/packages/npm/@babel%2Fcore now; import x from '@babel/core'",
            "GET https://forge.example.com/api/v4/groups/org/-/packages/npm/@babel%2Fcore now; import x from '@babel/core'",
            {"kvngrp"},
        ),
        (
            "resolved https://git.zqcorp.io/api/v4/packages/npm/@zqgroup/kvnpkg/-/kvnpkg-1.0.0.tgz and @zqgroup/kvnpkg",
            "resolved https://forge.example.com/api/v4/packages/npm/@org/kvnpkg/-/kvnpkg-1.0.0.tgz and @org/kvnpkg",
            set(),
        ),
        (
            "resolved https://npm.kvncorp.net/@kvncorp/kvnpkg/-/kvnpkg-1.0.0.tgz and @kvncorp/kvnpkg",
            "resolved https://forge.example.com/@kvncorp/kvnpkg/-/kvnpkg-1.0.0.tgz and @kvncorp/kvnpkg",
            set(),
        ),
        (
            "resolved https://npm.kvncorp.net/@kvnteam/kvnpkg/-/kvnpkg-1.0.0.tgz and @kvnteam/kvnpkg",
            "resolved https://forge.example.com/@kvnteam/kvnpkg/-/kvnpkg-1.0.0.tgz and @kvnteam/kvnpkg",
            set(),
        ),
        (
            "resolved https://nexus.kvncorp.net/repository/npm-all/@babel/core/-/core-7.24.0.tgz now",
            "resolved https://forge.example.com/repository/npm-all/@babel/core/-/core-7.24.0.tgz now",
            set(),
        ),
        (
            "resolved https://git.zqcorp.io/api/v4/projects/123/packages/npm/lodash/-/lodash-4.17.21.tgz and lodash",
            "resolved https://forge.example.com/api/v4/projects/123/packages/npm/lodash/-/lodash-4.17.21.tgz and lodash",
            set(),
        ),
    ):
        found = needles(_one_call({"body": body}), roles={}, remote=remote)
        assert set(_kinds(found, "segment")) - {"zqgroup", "zqmainrepo"} == segments, body
        assert recording.replace_known(text(body), found) == expected, body


def test_an_owner_root_is_read_in_any_case() -> None:
    """D1b (0.23): the API resource roots (``repos``, ``users``, ``orgs``, ``apps``, ``groups``) and the ``api/vN/`` shape are matched casefolded, like ``_project_root`` and the reserved words; the root word is written as it stands."""
    identity = recording.path_identity
    for path, segments, namespace, repository in (
        (
            ["API", "V4", "Repos", "zqa", "zqb"],
            ["API", "V4", "Repos", "org", "project"],
            ("zqa",),
            "zqb",
        ),
        (
            ["api", "v4", "REPOS", "zqa", "zqb", "pulls"],
            ["api", "v4", "REPOS", "org", "project", "pulls"],
            ("zqa",),
            "zqb",
        ),
        (["Repos", "zqa", "zqb.git"], ["Repos", "org", "project.git"], ("zqa",), "zqb"),
        (["USERS", "zqa"], ["USERS", "org"], ("zqa",), None),
        (["Users", "zqa", "Repos", "zqb"], ["Users", "org", "Repos", "project"], ("zqa",), "zqb"),
        (["Orgs", "zqo", "Teams", "zqt"], ["Orgs", "org", "Teams", "org"], ("zqo", "zqt"), None),
        (
            ["GROUPS", "zqg", "zqs", "-", "epics"],
            ["GROUPS", "org", "-", "epics"],
            ("zqg", "zqs"),
            None,
        ),
        (["Apps", "zqa", "x"], ["Apps", "org", "x"], ("zqa",), None),
    ):
        assert identity(path) == recording.PathIdentity(segments, namespace, repository), path
    assert redact_url("https://code.kvncloud.io/API/V4/Repos/zqa/zqb/pulls/5") == (
        "https://forge.example.com/API/V4/Repos/org/project/pulls/5"
    )
    body = "see https://code.kvncloud.io/API/V4/Repos/kvnteam/kvnbilling and kvnbilling"
    found = needles(_one_call({"body": body}), roles={})
    assert set(_kinds(found, "segment")) == {"kvnteam", "kvnbilling"}
    assert recording.replace_known(recording.redact_urls_in_text(body), found) == (
        "see https://forge.example.com/API/V4/Repos/org/project and project"
    )


def test_nothing_is_read_after_a_placeholder_class_host() -> None:
    """D7 source 3 (0.20, NG4-12): a placeholder-class or public host names no one, so its path is never read, IPv4, IPv6 and name alike."""
    for body in (
        "http://[2001:db8::1]/kvnteam/kvnbilling/x",
        "http://[2001:DB8:0:0::1]:8080/kvnteam/kvnbilling",
        "curl http://[::1]:8000/health",
        "http://127.0.0.1:8000/kvnteam/kvnbilling",
        "http://localhost:3000/api/users",
        "http://0.0.0.0:8000/docs",
        "see http://[::]:8080/kvnteam/kvnbilling",
        "see //www.example.com/kvnteam/kvnbilling",
        "https://files.pythonhosted.org/packages/kvnteam/kvnbilling/x.whl",
        "ssh git@203.0.113.9:kvnteam/kvnbilling",
    ):
        found = needles(_one_call({"body": body}), roles={})
        assert _kinds(found, "segment") == [], body
        assert recording.replace_known(body, found) == body, body
        assert closure.judge(body, found) is None, body
    answer = {
        "body": "Thanks Zqkowalska and marta",
        "commit": {"author": {"name": "Marta Zqkowalska", "email": "marta@zqmail.io"}},
    }
    found = needles(_one_call(answer), roles={})
    assert {"zqkowalska", "marta"} <= set(_kinds(found, "name"))
    assert "marta@zqmail.io" in _kinds(found, "mailbox")
    assert recording.replace_known("Thanks Zqkowalska and marta", found) == (
        "Thanks author and author"
    )
    plain = {"label": {"name": "bug", "color": "red"}, "repo": {"name": "zqmainrepo", "id": 5}}
    assert _kinds(needles(_one_call(plain), roles={}), "name") == []


def test_known_values_read_the_path_after_a_led_address_only() -> None:
    """D8, D7 source 3 (0.20): a led quad is a host whose path is read; a followed quad is judged, its path never read."""
    for body in (
        "see https://104.16.0.1/kvnteam/kvnbilling",
        "see https://10.1.2.3/kvnteam/kvnbilling",
        "see //10.1.2.3/kvnteam/kvnbilling/x",
        "ssh deploy@10.1.2.3:kvnteam/kvnbilling",
        "see http://10.1.2.3:65432/kvnteam/kvnbilling",
        "see http://10.1.2.3:8/kvnteam/kvnbilling",
        "see https://code.kvncloud.io:65535/kvnteam/kvnbilling",
    ):
        found = needles(_one_call({"body": body}), roles={})
        assert {"kvnteam", "kvnbilling"} <= set(_kinds(found, "segment")), body
        assert _kinds(found, "host"), body
    assert recording._path_after("h.io:65535/a/b", 4) == ["a", "b"]
    assert recording._path_after("h.io:12345/a/b", 4) == ["a", "b"]
    assert recording._path_after("h.io:123456/a/b", 4) == []
    for body in (
        "see 104.16.0.1/kvnteam/kvnbilling",
        "see 10.1.2.3/kvnteam/kvnbilling",
        "see 104.16.0.1:8080/kvnteam/kvnbilling",
        "curl 10.0.0.12:8080/metrics",
        "docker pull 10.0.0.12:5000/library/python:3.12",
    ):
        found = needles(_one_call({"body": body}), roles={})
        assert _kinds(found, "segment") == [], body
        assert not any(h[0].isdigit() for h in _kinds(found, "host")), body
        assert recording.replace_known(body, found) == body
    for body in ("see 104.16.0.1/kvnteam/kvnbilling", "see 104.16.0.1:8080/kvnteam"):
        found = needles(_one_call({"body": body}), roles={})
        assert closure.judge(body, found) == closure.Refusal("public address"), body
    found = needles(_one_call({"body": "see https://104.16.0.1/kvnteam"}), roles={})
    assert "104.16.0.1" in _kinds(found, "host")


def test_known_values_read_a_gitlab_commit_objects_author_and_committer_names() -> None:
    """D5 (0.19): ``author_name`` beside ``author_email`` is learnt like ``name`` beside ``email``."""
    answer = {
        "body": "Zqnorek pushed, Brandt reviewed",
        "author_name": "Kazimir Zqnorek",
        "author_email": "kaz@zqmail.io",
        "committer_name": "Liana Brandt",
        "committer_email": "lia@zqmail.io",
    }
    found = needles(_one_call(answer), roles={})
    assert {"zqnorek", "brandt", "kazimir", "liana"} <= set(_kinds(found, "name"))
    assert {"kaz@zqmail.io", "lia@zqmail.io"} <= set(_kinds(found, "mailbox"))
    assert recording.replace_known("Zqnorek pushed, Brandt reviewed", found) == (
        "author pushed, author reviewed"
    )
    alone = {"author_name": "Kazimir Zqnorek", "title": "x"}
    assert _kinds(needles(_one_call(alone), roles={}), "name") == []
    mailbox_alone = {"author_email": "kaz@zqmail.io", "title": "x"}
    assert _kinds(needles(_one_call(mailbox_alone), roles={}), "mailbox") == []


def test_css_at_rules_are_no_mention_and_the_other_handles_stay() -> None:
    """D2 (0.18): ``@font-face`` and every at-rule keyword of CSS, Sass and Tailwind is a stylesheet, not a handle."""
    expected = [
        "apply",
        "at-root",
        "charset",
        "container",
        "content",
        "counter-style",
        "custom-variant",
        "debug",
        "document",
        "each",
        "else",
        "error",
        "extend",
        "font-face",
        "font-feature-values",
        "for",
        "forward",
        "function",
        "if",
        "import",
        "include",
        "keyframes",
        "layer",
        "media",
        "mixin",
        "namespace",
        "page",
        "plugin",
        "position-try",
        "property",
        "responsive",
        "return",
        "scope",
        "screen",
        "source",
        "starting-style",
        "supports",
        "tailwind",
        "theme",
        "use",
        "utility",
        "variant",
        "variants",
        "view-transition",
        "viewport",
        "warn",
        "while",
    ]
    assert frozenset(expected) <= recording_tables.CSS_AT_RULES
    for rule in expected:
        assert recording.mentions({"body": f"@{rule} {{ a: b }}"}) == [], rule
        assert recording.mentions({"body": f"@{rule.upper()} x"}) == [], rule
    assert recording.mentions({"body": "@font-face { src: url(x) } cc @zqperson"}) == ["zqperson"]
    assert recording.mentions({"body": "@`code`zqword"}) == []
    assert recording.mentions({"body": "x`code`@zqother"}) == ["zqother"]
    assert recording.mentions({"body": "@media-person and @fontface"}) == [
        "media-person",
        "fontface",
    ]
    assert "font-face" in recording_tables.CSS_AT_RULES and "media" in recording_tables.CSS_AT_RULES
    assert all(rule == rule.casefold() for rule in recording_tables.CSS_AT_RULES)


def test_offline_roles_read_the_logins_under_the_keys_the_redaction_drops() -> None:
    """D4 (0.18): ``assignees[].login`` and ``mergedBy.login`` get a class word offline, as ``raw_logins`` does live."""
    raw = _roles_data(
        {"user": {"login": "zqauthor"}, "body": "ok"},
        {"assignees": [{"login": "zqassignee"}], "mergedBy": {"login": "zqmerger"}},
    )
    dropped = recording.raw_logins([raw["calls"], None, None])
    assert dropped == ["zqauthor", "zqassignee", "zqmerger"]
    redacted = fixture_pipeline._exchanges(raw)
    assert fixture_pipeline.fixture_roles(redacted) == {"zqauthor": "author-2"}
    assert fixture_pipeline.fixture_roles(redacted, also=dropped) == {
        "zqauthor": "author-2",
        "zqassignee": "author-3",
        "zqmerger": "author-4",
    }
    assert fixture_pipeline.fixture_roles(
        redacted, also=["author", "github-actions[bot]", "zqauthor"]
    ) == {"zqauthor": "author-2"}
    prose = _roles_data(
        {"assignees": [{"login": "zqassignee"}]},
        {"body": "Assigned to zqassignee, thanks @zqassignee and zqmerger"},
    )
    out = fixture_pipeline.redact_fixture(prose, forge="github", denylist=NO_DENYLIST)
    text = json.dumps(out)
    assert "zqassignee" not in text and "assignees" not in text
    assert json.loads(out["calls"][1]["stdout"])["body"] == (
        "Assigned to author-2, thanks @author-2 and zqmerger"
    )


def test_offline_redaction_rewrites_urls_in_arguments_keyword_arguments_and_results() -> None:
    """D1b, D4: a URL of ``args``, ``kwargs`` or ``result`` keeps its shape with the placeholder namespace and repository."""
    data = {
        "forge": "github",
        "method": "m",
        "args": ["https://github.com/zqnsone/zqrepoone/pull/12", 7],
        "kwargs": {"url": "https://github.com/zqnstwo/zqrepotwo/pull/13"},
        "calls": [],
        "result": "https://github.com/zqnsthree/zqrepothree/pull/14",
    }
    out = fixture_pipeline.redact_fixture(data, forge="github", denylist=NO_DENYLIST)
    assert out["args"] == ["https://forge.example.com/org/project/pull/12", 7]
    assert out["kwargs"] == {"url": "https://forge.example.com/org/project/pull/13"}
    assert out["result"] == "https://forge.example.com/org/project/pull/14"


def test_offline_roles_walk_the_keyword_arguments_and_refuse_positional_logins() -> None:
    """D4 (0.18): ``kwargs`` keeps its keys, so ``fixture_roles`` reads a login there itself; ``args`` members are never renamed, so a login there is refused."""
    data = {
        "forge": "github",
        "method": "m",
        "args": [],
        "kwargs": {"mergedBy": {"login": "zqkwtwo"}},
        "calls": [_exchange({"body": "cc zqkwtwo"})],
        "result": None,
    }
    out = fixture_pipeline.redact_fixture(data, forge="github", denylist=NO_DENYLIST)
    assert json.loads(out["calls"][0]["stdout"])["body"] == "cc author-2"
    assert out["kwargs"] == {"mergedBy": {"login": "author-2"}}
    positional = {**data, "args": [{"assignees": [{"login": "zqargone"}]}], "kwargs": {}}
    with pytest.raises(fixture_pipeline.ResidualValueError, match=r"^residual login 1 at args"):
        fixture_pipeline.redact_fixture(positional, forge="github", denylist=NO_DENYLIST)


def test_a_mention_only_handle_equal_to_a_language_word_is_the_documented_residual() -> None:
    """D2, NG4-13 (0.21, B2): ``@<word>`` of a non-participant whose login is a language word is written; a participant's is a known value."""
    words = sorted(recording.LANGUAGE_AT_WORDS)
    assert len(words) >= 400
    for word in words:
        assert recording.mentions({"body": f"cc @{word} please review"}) == [], word
        assert recording.mentions({"title": f"fix: @{word} reported this"}) == [], word
    none = closure.Known(())
    for word in ("test", "main", "link", "todo", "state", "model", "param", "override"):
        assert word in recording.LANGUAGE_AT_WORDS, word
        body = f"cc @{word} please review, {word}"
        roles = fixture_pipeline.build_roles(
            [_exchange([{"user": {"login": word}, "body": body}])],
            bot="repoach-bot",
            maintainer=None,
            author=None,
        )
        assert roles == {word: "author"}, word
        assert recording.classify_text(body, roles) == "cc @author please review, author"
        known = needles(_one_call([{"user": {"login": word}, "body": body}]), roles=roles)
        assert word in _kinds(known, "login"), word
        assert closure.judge(f"cc @{word}", known) == closure.Refusal("residual", "login", 1)
        mention_only = needles(_one_call({"body": body}), roles={})
        assert not _kinds(mention_only, "login"), word
        assert closure.judge(body, mention_only) is None and closure.judge(body, none) is None
        assert (
            fixture_pipeline.build_roles(
                [_exchange([{"body": body}])], bot="repoach-bot", maintainer=None, author=None
            )
            == {}
        )
    assert fixture_pipeline.build_roles(
        [_exchange([{"body": "cc @zqxperson"}])], bot="repoach-bot", maintainer=None, author=None
    ) == {"@zqxperson": "author"}
    assert recording.redact_urls_in_text("see https://gitlab.com/kvnteam/-/merge_requests") == (
        "see https://forge.example.com/org/-/merge_requests"
    )


def _nested(depth: int, shape: str) -> object:
    value: object = []
    for _ in range(depth - 1):
        value = [value] if shape == "list" else {"a": value}
    return value


def test_the_nesting_depth_of_a_decoded_value_is_measured_without_recursion() -> None:
    """0.32 (h): scalar 0, empty container 1, every list and object one more; 50 000 levels do not recurse."""
    limit = fixture_reading.MAX_JSON_NESTING
    assert not fixture_reading.nests_past(1, 0)
    assert not fixture_reading.nests_past("[[[", 0)
    assert not fixture_reading.nests_past([], 1)
    assert fixture_reading.nests_past([], 0)
    assert not fixture_reading.nests_past({"a": [{"b": 1}]}, 3)
    assert fixture_reading.nests_past({"a": [{"b": 1}]}, 2)
    assert fixture_reading.nests_past({"x": 1, "y": [1, [2, [3]]]}, 3)
    for shape in ("list", "dict"):
        assert not fixture_reading.nests_past(_nested(limit, shape), limit)
        assert fixture_reading.nests_past(_nested(limit + 1, shape), limit)
        assert fixture_reading.nests_past(_nested(50_000, shape), limit)


def test_a_text_nested_past_the_bound_is_text_on_an_interpreter_whose_decoder_has_no_limit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """0.32 (h): CPython 3.14's decoder reads 20 000 ``[`` as a value; the bound makes it text, as on 3.11 to 3.13.

    The fake stands for that decoder at the boundary: it returns the nested value the real one
    returns on 3.14, whatever the text.
    """
    limit = fixture_reading.MAX_JSON_NESTING

    class _UnlimitedDecoder:
        def __init__(self, value: object) -> None:
            self.value = value

        def raw_decode(self, text: str, idx: int = 0) -> tuple[object, int]:
            return self.value, len(text)

    for shape in ("list", "dict"):
        too_deep = _nested(20000, shape)
        at_the_bound = _nested(limit, shape)
        with monkeypatch.context() as patched:
            patched.setattr(
                fixture_reading.json,
                "JSONDecoder",
                lambda value=too_deep: _UnlimitedDecoder(value),
            )
            assert fixture_reading.decode_json_values("[" * 20000 + "]" * 20000) is None
        with monkeypatch.context() as patched:
            patched.setattr(
                fixture_reading.json,
                "JSONDecoder",
                lambda value=at_the_bound: _UnlimitedDecoder(value),
            )
            decoded = fixture_reading.decode_json_values("[]")
            assert decoded is not None
            assert decoded[0] is at_the_bound


def test_the_recorder_never_raises_on_a_recording_nested_past_the_readers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """D3 (0.21, B3; 0.28 g): undecodable text is text; a reader's overflow is refused; 990 deep is bounded, never a crash."""
    assert fixture_reading.decode_json_values("[" * 20000) is None
    assert fixture_reading.decode_json_values("[" * 20000 + "]" * 20000) is None
    assert fixture_reading.decode_json_values('{"a":' * 20000 + "1" + "}" * 20000) is None
    assert fixture_reading.decode_json_values("[[1]] [2]") == [[[1]], [2]]
    assert recording.redact_stdout("[" * 20000) == "[" * 20000
    assert recording.replace_known_in_stdout("[" * 20000, closure.Known(())) == "[" * 20000
    assert fixture_reading.fixture_strings("[" * 20000, "p") == [("p", "[" * 20000)]
    assert recording.user_id_values("[" * 20000) == []
    deep = "[" * 990 + "]" * 990
    fixture = {
        "forge": "github",
        "case": "x",
        "method": "diff",
        "args": [1],
        "kwargs": {},
        "bot_username": "repoach-bot",
        "source": "recorded 2026-11-23 from a live github change request",
        "trimmed": None,
        "calls": [{**_exchange([]), "stdout": deep}],
        "result": None,
        "raises": None,
    }
    try:
        bounded = fixture_pipeline.redact_fixture(fixture, forge="github", denylist=NO_DENYLIST)
    except fixture_pipeline.ResidualValueError as exc:
        assert str(exc).startswith("nesting too deep")
    else:
        assert bounded["calls"][0]["stdout"] == deep
    shallow = {**fixture, "calls": [{**_exchange([]), "stdout": "[" * 20000}]}
    assert fixture_pipeline.redact_fixture(shallow, forge="github", denylist=NO_DENYLIST)["calls"][
        0
    ]["stdout"] == ("[" * 20000)

    def _overflow(*_a: Any, **_kw: Any) -> Path:
        raise RecursionError("maximum recursion depth exceeded")

    with monkeypatch.context() as patched:
        patched.setattr(fixture_pipeline, "_redact_fixture", _overflow)
        with pytest.raises(fixture_pipeline.ResidualValueError, match=r"^nesting too deep"):
            fixture_pipeline.redact_fixture(fixture, forge="github", denylist=NO_DENYLIST)
    monkeypatch.setattr(fixture_pipeline, "_record", _overflow)
    with pytest.raises(fixture_judge.UnclassifiedValueError, match=r"^nesting too deep"):
        fixture_pipeline.record_live(
            forge_name="github",
            cwd=Path("."),
            case="x",
            method="diff",
            args=[1],
            kwargs={},
            trim=None,
            out_root=Path("."),
        )


def test_the_recorder_runs_its_own_git_with_a_minimal_environment(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """PR #319 round 4: ``origin_url`` hands ``git`` the path and config variables only, no token or deny-list."""
    for key, value in {
        "GH_TOKEN": "ghp_zqfaketoken",
        "GITLAB_TOKEN": "glpat-zqfake",
        "ANTHROPIC_API_KEY": "sk-zqfake",
        deny_list.DENYLIST_ENV: "zqentry",
        "GIT_CONFIG_COUNT": "1",
        "GIT_CONFIG_KEY_0": "http.extraHeader",
        "GIT_CONFIG_VALUE_0": "Authorization: bearer zqfake",
        "GIT_CONFIG_GLOBAL": str(tmp_path / "gitconfig"),
        "GIT_CONFIG_NOSYSTEM": "1",
    }.items():
        monkeypatch.setenv(key, value)
    seen: list[dict[str, str]] = []

    def _run(argv: list[str], **kw: Any) -> subprocess.CompletedProcess[str]:
        seen.append(dict(kw["env"]))
        return subprocess.CompletedProcess(argv, 0, "git@h.io:zqgroup/zqrepo.git\n", "")

    monkeypatch.setattr(fixture_pipeline.subprocess, "run", _run)
    assert fixture_pipeline.origin_url(tmp_path) == "git@h.io:zqgroup/zqrepo.git"
    (env,) = seen
    assert set(env) <= {*fixture_pipeline.GIT_ENV_KEYS, "GIT_TERMINAL_PROMPT"}
    assert env["GIT_CONFIG_GLOBAL"] == str(tmp_path / "gitconfig")
    assert env["GIT_CONFIG_NOSYSTEM"] == "1" and env["GIT_TERMINAL_PROMPT"] == "0"
    assert env["PATH"] == os.environ["PATH"]
    assert not any("zqfake" in v or "zqentry" in v for v in env.values())
    assert fixture_pipeline.GIT_ENV_KEYS == (
        "PATH",
        "HOME",
        "XDG_CONFIG_HOME",
        "GIT_CONFIG_GLOBAL",
        "GIT_CONFIG_SYSTEM",
        "GIT_CONFIG_NOSYSTEM",
        "SYSTEMROOT",
    )


def test_origin_url_reads_a_real_checkout_under_the_minimal_environment(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """PR #319 round 4: the minimal environment is enough for ``git remote get-url``; no remote reads ``""``."""
    if shutil.which("git") is None:
        pytest.skip("git is not installed")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    repo = tmp_path / "checkout"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True, env=fixture_pipeline.git_env())
    assert fixture_pipeline.origin_url(repo) == ""
    subprocess.run(
        ["git", "-C", str(repo), "remote", "add", "origin", "git@h.io:zqgroup/zqrepo.git"],
        check=True,
        env=fixture_pipeline.git_env(),
    )
    assert fixture_pipeline.origin_url(repo) == "git@h.io:zqgroup/zqrepo.git"


def test_an_omitted_deny_list_is_the_maintainers_and_never_an_empty_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """PR #319 round 4: every entry point fails closed; only an explicit ``Denylist()`` is empty.

    ``redact_fixture(denylist=None)`` turned into an empty deny-list while ``run`` and
    ``refuse_unclassified`` read the maintainer's: a caller that omitted it skipped the gate.
    """
    monkeypatch.setenv(deny_list.DENYLIST_ENV, "zqdenied77")
    fixture = _fixture("github", "conversation_comments", [[{"body": "seen on zqdenied77 today"}]])
    with pytest.raises(fixture_pipeline.ResidualValueError, match=r"^deny-list entry 1 at "):
        fixture_pipeline.redact_fixture(json.loads(json.dumps(fixture)), forge="github")
    written = fixture_pipeline.redact_fixture(
        json.loads(json.dumps(fixture)), forge="github", denylist=NO_DENYLIST
    )
    assert "zqdenied77" in json.dumps(written)
    assert fixture_pipeline.fixture_known(fixture).values("deny-list") == ("zqdenied77",)
    assert fixture_pipeline.fixture_known(fixture, denylist=NO_DENYLIST).values("deny-list") == ()
    raw = [fixture["calls"], [], {}]
    assert recording.known_values(raw, roles={}).values("deny-list") == ("zqdenied77",)
    assert recording.known_values(raw, roles={}, denylist=NO_DENYLIST).values("deny-list") == ()
    with pytest.raises(TypeError, match=r"denylist must be a Denylist or None"):
        recording.known_values(raw, roles={}, denylist=cast(Any, ()))
    with pytest.raises(fixture_judge.UnclassifiedValueError, match=r"^deny-list entry 1 at "):
        fixture_judge.refuse_unclassified(written)
    monkeypatch.setenv(deny_list.DENYLIST_ENV, "ab")
    with pytest.raises(deny_list.DenylistError, match=r"^deny-list entry 1: too short$"):
        fixture_pipeline.redact_fixture(json.loads(json.dumps(fixture)), forge="github")
    with pytest.raises(deny_list.DenylistError, match=r"^deny-list entry 1: too short$"):
        recording.known_values(raw, roles={})
    for function in (
        fixture_pipeline.redact_fixture,
        fixture_pipeline.fixture_known,
        fixture_pipeline.redact_corpus,
        recording.known_values,
        fixture_judge.refuse_unclassified,
    ):
        parameter = inspect.signature(function).parameters["denylist"]
        assert parameter.default is None, function.__name__


def test_live_and_offline_roles_come_from_one_builder(monkeypatch: pytest.MonkeyPatch) -> None:
    """PR #319 round 4: ``recording.assign_roles`` is the one role builder; the scripts only read.

    The live recorder reads the recorded answers, the offline transform the committed fixture;
    both hand the sightings to the same builder, so they cannot drift. On the same answers the
    offline words equal the live ones with the change request's author named, ``author`` being
    that author's in a committed fixture.
    """
    assert not hasattr(redact_fixtures, "legacy_roles")
    assert not hasattr(redact_fixtures, "_unclassified_logins")
    bot = {"user": {"login": "zqbot[bot]"}, "body": "ok"}
    mention = {"body": "cc @zqbot and @zqhandle please"}
    other = {"user": {"login": "zqother"}}
    service = {"user": {"login": "project_88442211_bot_a1b2c3d4e5f6"}}
    upper = {"user": {"login": "ZQOther"}, "body": "cc @ZQBOT"}
    for answers in (
        [mention, bot, other],
        [other, mention, bot],
        [bot, service, upper, mention],
        [service, other, upper],
        [mention],
    ):
        calls = [{"args": [], "stdout": json.dumps(a)} for a in answers]
        live = fixture_pipeline.build_roles(calls, bot="", maintainer=None, author="zqauthor")
        live.pop("zqauthor")
        assert fixture_pipeline.fixture_roles(_roles_data(*answers)) == live, answers
    calls = [{"args": [], "stdout": json.dumps(a)} for a in (mention, bot, other)]
    assert fixture_pipeline.build_roles(calls, bot="", maintainer=None, author=None) == {
        "zqbot[bot]": "bot",
        "zqbot": "bot",
        "@zqhandle": "author",
        "zqother": "author-2",
    }
    seen: list[str] = []
    real = recording.assign_roles

    def _spy(*a: Any, **kw: Any) -> dict[str, str]:
        seen.append("called")
        return real(*a, **kw)

    monkeypatch.setattr(fixture_pipeline, "assign_roles", _spy)
    fixture_pipeline.build_roles(calls, bot="", maintainer=None, author=None)
    fixture_pipeline.fixture_roles(_roles_data(mention))
    assert seen == ["called", "called"]
    assert recording.login_sightings([mention, other]) == [
        ("zqbot", True),
        ("zqhandle", True),
        ("zqother", False),
    ]
    taken = recording.assign_roles([("zqnew", False)], held=lambda word: word in {"author"})
    assert taken == {"zqnew": "author-2"}


def _raises_names(function: Any) -> set[str]:
    """The exception names a Google ``Raises:`` section lists, their module path dropped."""
    doc = inspect.getdoc(function) or ""
    section = doc.split("Raises:", 1)[1] if "Raises:" in doc else ""
    return {m.rsplit(".", 1)[-1] for m in re.findall(r"^    ([A-Za-z_.]+):", section, re.M)}


def _caught_by_main(module: ModuleType, entry: str) -> set[str]:
    """The exception names ``module.main`` catches around its call of ``entry``.

    Only the ``except`` clauses of a ``try`` whose body calls ``entry`` count: the recorder's
    decoding of ``--args`` and ``--kwargs`` (PR #319 round 14) guards no call of the entry point.
    """
    tree = ast.parse(inspect.getsource(module.main))
    names: set[str] = set()
    for node in (n for n in ast.walk(tree) if isinstance(n, ast.Try)):
        called = {
            c.func.id
            for stmt in node.body
            for c in ast.walk(stmt)
            if isinstance(c, ast.Call) and isinstance(c.func, ast.Name)
        }
        if entry not in called:
            continue
        for handler in node.handlers:
            kinds = handler.type.elts if isinstance(handler.type, ast.Tuple) else [handler.type]
            names |= {k.attr if isinstance(k, ast.Attribute) else k.id for k in kinds}
    return names


def test_every_exception_main_catches_is_one_the_entry_point_documents() -> None:
    """PR #319 round 4: ``record()`` and ``run()`` list every exception that can escape them.

    Each script's ``main`` catches what its entry point raises; a name caught there and missing
    from the entry point's ``Raises:`` is an undocumented escape.
    """
    assert _caught_by_main(rec, "record_live") <= _raises_names(fixture_pipeline.record_live)
    assert _caught_by_main(redact_fixtures, "redact_corpus") <= _raises_names(
        fixture_pipeline.redact_corpus
    )
    assert {
        "SystemExit",
        "UnclassifiedValueError",
        "DenylistError",
        "OriginRemoteError",
        "FixtureWriteError",
        "SyntheticIdsExhaustedError",
        "NeedleError",
        "ForgeUnavailableError",
        "ForgeError",
        "ConfigError",
        "TypeError",
        "ValueError",
        "OSError",
    } == _raises_names(fixture_pipeline.record_live)
    for function in (
        fixture_pipeline.redact_fixture,
        fixture_pipeline.fixture_known,
        recording.known_values,
        fixture_judge.refuse_unclassified,
    ):
        assert "DenylistError" in _raises_names(function), function.__name__


def test_record_refuses_an_unknown_method_and_a_replay_that_issues_another_call(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """PR #319 round 4: neither escapes as an ``AttributeError`` or an ``AssertionError``; nothing is written."""
    _no_denylist(monkeypatch, tmp_path)
    for method in ("no_such_method", "_spawn", "available_methods"):
        with pytest.raises(SystemExit, match=r"no protocol method has that name$"):
            fixture_pipeline.record_live(
                forge_name="github",
                cwd=tmp_path,
                case="c",
                method=method,
                args=[],
                kwargs={},
                trim=None,
                out_root=tmp_path / "out",
            )
    forge = GitHubForge(cwd=tmp_path, bot_login="repoach-bot")
    argv = ["api", "--paginate", "--slurp", "repos/:owner/:repo/issues/7/comments"]
    forge._spawn = ReplaySpawn([Exchange("gh", argv, None, 0, "[[]]", "")])

    def _mismatch(*_a: Any, **_kw: Any) -> tuple[object, str | None]:
        raise recording.ReplayMismatchError("unrecorded call: ['api', 'zqprivate']")

    monkeypatch.setattr(fixture_pipeline, "_replay", _mismatch)
    with pytest.raises(SystemExit) as stopped:
        _record_through(monkeypatch, tmp_path, forge, method="conversation_comments", args=[7])
    assert str(stopped.value) == (
        "refusing to write a fixture whose redacted replay disagrees with the live call"
    )
    assert "zqprivate" not in str(stopped.value)
    assert not (tmp_path / "out").exists()

    def _unavailable(**_kw: Any) -> Forge:
        raise ForgeError("forge 'github' (from flag) needs the 'gh' CLI on PATH")

    monkeypatch.setattr(fixture_pipeline, "select_forge", _unavailable)
    _checkout(tmp_path)
    assert (
        rec.main(
            ["--forge", "github", "--cwd", str(tmp_path), "--case", "c", "--method", "pull_request"]
        )
        == 2
    )
    assert capsys.readouterr().err == "forge call failed (ForgeError)\n"


def _public_functions(tree: ast.Module) -> list[ast.FunctionDef]:
    """Module-level functions and class methods whose name has no leading underscore."""
    found: list[ast.FunctionDef] = []
    for node in tree.body:
        members = node.body if isinstance(node, ast.ClassDef) else [node]
        found += [
            m for m in members if isinstance(m, ast.FunctionDef) and not m.name.startswith("_")
        ]
    return found


SHARED_MODULES = (text_forms,)
"""The modules of :mod:`repoach.core` the recorder shares with readers outside the forge package."""


def test_the_text_forms_document_every_parameter_value_and_error() -> None:
    """PR #319 round 9 (4689484515): ``Args:`` names each parameter, ``Returns:`` the value, ``Raises:`` a reachable raise.

    Every public function of the shared modules, whatever it takes; the order
    :func:`repoach.core.text_forms.decoded_forms` promises is the order it returns.
    """
    checked = []
    for module in SHARED_MODULES:
        for node in _public_functions(ast.parse(inspect.getsource(module))):
            doc = inspect.cleandoc(ast.get_docstring(node) or "")
            section = doc.split("Args:", 1)[1].split("Returns:", 1)[0] if "Args:" in doc else ""
            named = set(re.findall(r"^    ([a-z_]+): ", section, re.M))
            arguments = {a.arg for a in node.args.args + node.args.kwonlyargs}
            assert named == arguments, node.name
            assert doc.split("Returns:", 1)[-1].strip() and "Returns:" in doc, node.name
            raises = any(isinstance(n, ast.Raise) for n in ast.walk(node))
            assert raises == ("Raises:" in doc), node.name
            checked.append(node.name)
    assert sorted(checked) == [
        "ascii_labels",
        "decoded_forms",
        "folded_forms",
        "folds",
        "node_id_numbers",
        "token_pattern",
    ]
    assert text_forms.decoded_forms("a%2541") == ["a%2541", "a%41", "aA"]
    forms = text_forms.decoded_forms("ｍ%C3%BC")
    assert forms[:2] == ["ｍ%C3%BC", "ｍü"] and forms[2] == "m%C3%BC"
    assert forms[3] == "mü" and "xn--m-eha" in forms[4:]
    assert text_forms.decoded_forms("") == [""]
    assert text_forms.node_id_numbers("U_kgDOBHdQIw x MDQ6VXNlcjc0OTI4MTYz U_1001") == [
        "74928163",
        "1001",
    ]
    match = text_forms.token_pattern("a.b").search("x%2fA.B/")
    assert match is not None and match.group(0) == "A.B"


def test_the_recorders_public_functions_document_their_arguments_and_value() -> None:
    """PR #319 round 4: a Google ``Args:`` and ``Returns:`` on every public function of the class.

    The class is every public function of the two recorder scripts that takes an argument, and
    every public function or method of the forge recorder modules that takes two or more; a
    function returning ``None`` needs no ``Returns:``. In the modules a reader outside the forge
    package shares (``SHARED_MODULES``, PR #319 round 9, 4689484515) one argument is enough, each
    parameter is named, and a function that raises says so.
    """
    missing = []
    for module in (
        rec,
        redact_fixtures,
        closure,
        closure_tables,
        recording,
        recording_tables,
        deny_list,
        fixture_judge,
        fixture_pipeline,
        text_forms,
    ):
        rel = module.__name__
        for node in _public_functions(ast.parse(inspect.getsource(module))):
            arguments = [
                a.arg for a in node.args.args + node.args.kwonlyargs if a.arg not in ("self", "cls")
            ]
            own = rel.startswith("repoach.") and module not in SHARED_MODULES
            if len(arguments) < (2 if own else 1):
                continue
            doc = ast.get_docstring(node) or ""
            returns_none = isinstance(node.returns, ast.Constant) and node.returns.value is None
            if "Args:" not in doc or not (returns_none or "Returns:" in doc):
                missing.append(f"{rel}:{node.name}")
            elif any(f"    {a}:" not in doc for a in arguments):
                missing.append(f"{rel}:{node.name} (an argument)")
    assert missing == []


def test_a_token_is_refused_in_every_decoded_form(tmp_path: Path) -> None:
    """D3 (PR #319 round 5, 4683464687): the token shapes are judged on the one decoder's forms.

    The home-path rule and the deny-list already read :func:`repoach.core.text_forms.decoded_forms`;
    the token scan reads the same forms, so a percent-, entity- or string-escaped delimiter or
    prefix hides no token, and no second decoder exists.
    """
    token = "gh" + "p_A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
    for hidden in (
        token,
        token.replace("_", "%5F"),
        token.replace("_", "%5f"),
        token.replace("_", "&#95;"),
        token.replace("_", "&#x5f;"),
        token.replace("_", "\\u005f"),
        token.replace("_", "\\x5f"),
        token.replace("p", "%70", 1),
        token.replace("_", "%255F"),
    ):
        assert fixture_judge.has_secret_token(f"token {hidden} leaked"), hidden
        fixture = _placed(f"token {hidden} leaked", "prose")
        with pytest.raises(fixture_judge.UnclassifiedValueError, match=r"^secret-shaped value at "):
            fixture_judge.refuse_unclassified(fixture, NO_DENYLIST)
    assert not fixture_judge.has_secret_token("use a ghp_ token from settings")
    source = inspect.getsource(fixture_judge.has_secret_token)
    assert "text_forms.decoded_forms(text)" in source and "unquote" not in source


def test_an_unreadable_denylist_file_is_a_named_refusal_never_an_empty_list(tmp_path: Path) -> None:
    """D3 (PR #319 round 5): a deny-list file that exists but cannot be read fails closed.

    A dangling symlink, a directory, an unreadable file and a file that is no UTF-8 each raise
    :class:`repoach.core.denylist.DenylistError` naming the reason and the file name, never an
    entry; an absent file is no entry.
    """
    entry = "zqunreadable" + "4713"
    os.environ.pop(deny_list.DENYLIST_ENV, None)

    def _dangling(path: Path) -> None:
        path.symlink_to(path.parent / "nowhere")

    def _loop(path: Path) -> None:
        path.symlink_to(path)

    def _unreadable(path: Path) -> None:
        path.write_text(entry + "\n")
        path.chmod(0)

    cases: list[tuple[str, Any, str]] = [
        ("dangling", _dangling, "exists but is not a regular file"),
        ("loop", _loop, "exists but is not a regular file"),
        ("directory", lambda path: path.mkdir(), "exists but is not a regular file"),
        ("utf8", lambda path: path.write_bytes(entry.encode() + b"\n\xff\xfe"), "not UTF-8"),
    ]
    if os.geteuid() != 0:
        cases.append(("mode000", _unreadable, "cannot be read (PermissionError)"))
    for name, make, reason in cases:
        config = tmp_path / name
        config.mkdir()
        make(deny_list.denylist_file(config))
        with pytest.raises(deny_list.DenylistError) as info:
            deny_list.read_denylist(config)
        message = str(info.value)
        assert message == f"deny-list file {deny_list.DENYLIST_FILE_NAME}: {reason}", name
        assert entry not in message and info.value.__cause__ is None, name
        if name == "mode000":
            deny_list.denylist_file(config).chmod(0o600)
    absent = tmp_path / "absent"
    absent.mkdir()
    assert len(deny_list.read_denylist(absent)) == 0


def test_a_bom_in_the_denylist_file_does_not_disable_the_first_entry(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """D3 (PR #319 round 14): a byte order mark before the first line is no part of an entry.

    Decoded as plain ``utf-8``, the mark stayed on line 1: the first entry never matched, so the
    recorder wrote a fixture the deny-list should refuse, and a first-line comment became a
    one-character entry. Both files hold one entry, and it matches.
    """
    monkeypatch.delenv(deny_list.DENYLIST_ENV, raising=False)
    entry = "zqbomfirst" + "4714"
    for name, body in (("entry", f"{entry}\n"), ("comment", f"# the owner's strings\n{entry}\n")):
        config = tmp_path / name
        config.mkdir()
        deny_list.denylist_file(config).write_bytes(codecs.BOM_UTF8 + body.encode())
        denylist = deny_list.read_denylist(config)
        assert len(denylist) == 1, name
        assert denylist.hit(f"deployed by {entry}") == 1, name


def test_the_denylist_hands_its_entries_to_no_caller() -> None:
    """K8 (PR #319 round 5, 4683464056): the opaque reader gives the oracle its entries, a caller none.

    :meth:`repoach.core.denylist.Denylist.judged_with` adds them to an opaque
    :class:`repoach.forge.closure.Known`; no public member returns an entry, and
    :func:`repoach.forge.recording.known_values` takes the opaque reader only.
    """
    public = {name for name in vars(deny_list.Denylist) if not name.startswith("_")}
    assert public == {"hit", "short_entry", "judged_with"}
    deny = deny_list.Denylist(("ZqEntryOne", "zqentryone", "zqentrytwo"))
    known = deny.judged_with(
        closure.Known((("login", "zqlogin"),), ("lit",), (("zqlogin", "author"),))
    )
    assert repr(known) == "<known: 3>" and repr(deny) == "<denylist: 3 entries>"
    assert known.values("deny-list") == ("zqentryone", "zqentrytwo")
    assert (known.literals, known.mapping()) == (("lit",), {"zqlogin": "author"})
    with pytest.raises(TypeError, match=r"denylist must be a Denylist or None"):
        recording.known_values([], roles={}, denylist=cast(Any, ("zqentryone",)))


def test_the_denylist_judges_any_holder_that_keeps_the_known_values_contract() -> None:
    """PR #319 round 13: the copy is in :class:`repoach.core.denylist.KnownValues`, not a dataclass.

    A holder that is no dataclass but declares ``entries`` and ``with_entries`` gets the
    folded entries added through its own copy, and is left as it was.
    """

    class _Holder:
        def __init__(self, entries: tuple[tuple[str, str], ...]) -> None:
            self._entries = entries

        @property
        def entries(self) -> tuple[tuple[str, str], ...]:
            return self._entries

        def with_entries(self, added: tuple[tuple[str, str], ...]) -> _Holder:
            return _Holder(self._entries + added)

    holder = _Holder((("login", "zqlogin"),))
    judged = deny_list.Denylist(("ZqEntryOne",)).judged_with(holder)
    assert judged.entries == (("login", "zqlogin"), ("deny-list", "zqentryone"))
    assert holder.entries == (("login", "zqlogin"),)
    known = closure.Known((("login", "zqlogin"),), ("lit",), (("zqlogin", "author"),))
    copied = known.with_entries((("deny-list", "zqentryone"),))
    assert copied.values("deny-list") == ("zqentryone",) and known.values("deny-list") == ()
    assert (copied.literals, copied.mapping()) == (known.literals, known.mapping())


def test_git_env_keeps_the_git_variables_only(monkeypatch: pytest.MonkeyPatch) -> None:
    """PR #319 round 5 (4683465486): ``git_env`` drops the deny-list, every token and inline git config."""
    for key in [k for k in os.environ if k not in ("PATH", "HOME")]:
        monkeypatch.delenv(key)
    secrets = {
        deny_list.DENYLIST_ENV: "zqentry",
        "GH_TOKEN": "zqfake1",
        "GITHUB_TOKEN": "zqfake2",
        "GITLAB_TOKEN": "zqfake3",
        "ANTHROPIC_API_KEY": "zqfake4",
        "GIT_CONFIG_COUNT": "1",
        "GIT_CONFIG_KEY_0": "http.extraHeader",
        "GIT_CONFIG_VALUE_0": "zqfake5",
        "GIT_ASKPASS": "zqfake6",
        "SSH_AUTH_SOCK": "zqfake7",
    }
    for key, value in secrets.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("XDG_CONFIG_HOME", "/x")
    env = fixture_pipeline.git_env()
    assert set(env) == {"PATH", "HOME", "XDG_CONFIG_HOME", "GIT_TERMINAL_PROMPT"}
    assert env["GIT_TERMINAL_PROMPT"] == "0" and env["XDG_CONFIG_HOME"] == "/x"
    assert not any(value in env.values() for value in secrets.values())
    monkeypatch.setenv("GIT_TERMINAL_PROMPT", "1")
    assert fixture_pipeline.git_env()["GIT_TERMINAL_PROMPT"] == "0"


def test_origin_url_refuses_on_timeout_missing_git_and_a_failing_git(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """PR #319 round 9 (4689483340): every failure of the recorder's ``git`` child is a named refusal.

    A timeout, a missing ``git``, any other ``OSError``, an answer that is no UTF-8 or empty, and
    a non-zero exit whose ``git remote`` fails too or lists ``origin`` each raise
    ``OriginRemoteError`` naming the reason, never the path, the remote or git's output.
    """
    calls: list[dict[str, Any]] = []
    answers: list[Any] = []

    def _run(argv: list[str], **kw: Any) -> subprocess.CompletedProcess[str]:
        calls.append(kw)
        answer = answers.pop(0)
        if isinstance(answer, BaseException):
            raise answer
        code, out = answer
        return subprocess.CompletedProcess(argv, code, out, "fatal: zqsecret")

    monkeypatch.setattr(fixture_pipeline.subprocess, "run", _run)
    remote = "git@h.io:zqgroup/zqrepo.git\n"
    for script, reason in (
        ([subprocess.TimeoutExpired(["git"], 30)], "timeout"),
        ([FileNotFoundError(2, "No such file or directory", "git")], "git missing"),
        ([PermissionError(13, "Permission denied", "git")], "cannot run (PermissionError)"),
        ([UnicodeDecodeError("utf-8", b"zqsecret", 0, 1, "zq")], "not UTF-8"),
        ([(0, "  \n")], "empty answer"),
        ([(128, remote), (128, "")], "exit 128"),
        ([(2, remote), (0, "upstream\norigin\n")], "exit 2"),
        ([(2, remote), (128, "upstream\n")], "exit 2"),
        ([(2, remote), subprocess.TimeoutExpired(["git"], 30)], "exit 2"),
    ):
        answers[:] = script
        with capture_logs() as logs, pytest.raises(fixture_pipeline.OriginRemoteError) as refused:
            fixture_pipeline.origin_url(tmp_path)
        assert str(refused.value) == f"origin remote: unreadable ({reason})"
        assert answers == [], reason
        assert refused.value.__cause__ is None and refused.value.__context__ is None
        assert ("recorder.origin_unreadable", reason) in [
            (e["event"], e.get("reason")) for e in logs
        ]
        shown = json.dumps(logs)
        assert not any(w in shown for w in ("zqsecret", "zqgroup", "h.io", str(tmp_path)))
    assert all(kw["timeout"] == 30 and kw["check"] is False for kw in calls)
    for code, names in ((2, ""), (2, "upstream\norigin-2\n"), (128, "upstream\n")):
        answers[:] = [(code, remote), (0, names)]
        with capture_logs() as logs:
            assert fixture_pipeline.origin_url(tmp_path) == ""
        assert [e["event"] for e in logs] == ["recorder.no_origin"]


def test_a_git_error_reading_the_origin_is_a_refusal_whatever_the_locale(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """PR #319 round 9 (4689483340): real git, no repository, a broken configuration, a renamed remote, no ``git``.

    ``main`` exits 2 with the reason on stderr, prints nothing on stdout and writes nothing.
    """
    if shutil.which("git") is None:
        pytest.skip("git is not installed")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("LC_ALL", "fr_FR.UTF-8")
    monkeypatch.setenv("LANGUAGE", "fr")
    _no_denylist(monkeypatch, tmp_path)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    assert "GIT_CEILING_DIRECTORIES" not in fixture_pipeline.git_env()
    repo = tmp_path / "zqcheckout"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True, env=fixture_pipeline.git_env())
    add = ["git", "-C", str(repo), "remote", "add"]
    subprocess.run(
        [*add, "upstream", "git@h.io:zqgroup/zqrepo.git"],
        check=True,
        env=fixture_pipeline.git_env(),
    )
    assert fixture_pipeline.origin_url(repo) == ""
    subprocess.run(
        [*add, "origin", "git@h.io:zqgroup/zqrepo.git"], check=True, env=fixture_pipeline.git_env()
    )
    assert fixture_pipeline.origin_url(repo) == "git@h.io:zqgroup/zqrepo.git"
    with pytest.raises(
        fixture_pipeline.OriginRemoteError, match=r"^origin remote: unreadable \(exit 128\)$"
    ):
        fixture_pipeline.origin_url(tmp_path / "zqmissing")
    config = repo / ".git" / "config"
    config.write_text(config.read_text(encoding="utf-8") + "[remote\n", encoding="utf-8")
    with pytest.raises(
        fixture_pipeline.OriginRemoteError, match=r"^origin remote: unreadable \(exit 128\)$"
    ):
        fixture_pipeline.origin_url(repo)
    forge = GitHubForge(cwd=repo, bot_login="repoach-bot")
    forge._spawn = ReplaySpawn(
        [
            Exchange(
                "gh",
                ["api", "--paginate", "--slurp", "repos/:owner/:repo/issues/7/comments"],
                None,
                0,
                "[[]]",
                "",
            )
        ]
    )
    monkeypatch.setattr(fixture_pipeline, "select_forge", lambda **_kw: forge)
    monkeypatch.setattr(fixture_pipeline, "_author_of", lambda *_a: None)
    out = tmp_path / "out"
    argv = ["--forge", "github", "--cwd", str(repo), "--case", "c", "--out", str(out)]
    capsys.readouterr()
    assert rec.main([*argv, "--method", "conversation_comments", "--args", "[7]"]) == 2
    printed = capsys.readouterr()
    assert printed.out == ""
    assert printed.err.endswith("origin remote: unreadable (exit 128)\n")
    assert "zqcheckout" not in printed.err and "zqgroup" not in printed.err
    assert not out.exists()
    monkeypatch.setenv("PATH", str(tmp_path / "nowhere"))
    with pytest.raises(fixture_pipeline.OriginRemoteError, match=r"\(git missing\)$"):
        fixture_pipeline.origin_url(repo)


def _run_recorder(argv: list[str], cwd: Path, path: Path) -> subprocess.CompletedProcess[str]:
    """Run the recorder's script in a real child whose PATH holds what ``path`` holds and nothing else.

    ``sys.executable`` on a self-hosted toolcache has no rpath to its own libpython, so a parent
    ``LD_LIBRARY_PATH`` is forwarded; without it the child dies with rc 127 before Python starts
    (PR #319 CI).
    """
    env = {
        "PATH": str(path),
        "HOME": str(cwd),
        "XDG_CONFIG_HOME": str(cwd / "xdg"),
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "PYTHONPATH": str(ROOT / "src"),
    }
    ld = os.environ.get("LD_LIBRARY_PATH")
    if ld:
        env["LD_LIBRARY_PATH"] = ld
    script = str(ROOT / "scripts" / "record_forge_fixture.py")
    return subprocess.run(
        [sys.executable, script, "--forge", "github", "--case", "c", *argv],
        capture_output=True,
        text=True,
        env=env,
        cwd=cwd,
        check=False,
    )


def test_the_recorder_names_why_it_cannot_read_a_checkout_on_its_real_path(tmp_path: Path) -> None:
    """PR #319 round 10 (4681868948): no git, no repository, no directory: exit 2, the reason, no path.

    A real child runs the script with a real PATH and no test double. The origin remote is read
    before the forge is selected, whose own ``git`` would fail with a traceback that prints the
    checkout's path; nothing is recorded and nothing written. The "no repository" stand-in carries
    a ``.git`` file whose gitdir is gone: git itself rules "not a git repository" before it would
    ever climb to an ancestor checkout, so the refusal names the same exit 128 on a bare runner
    and on a machine whose temporary tree sits inside one.
    """
    if shutil.which("git") is None:
        pytest.skip("git is not installed")
    repo = _checkout(tmp_path / "zqcheckout")
    bare = tmp_path / "zqbare"
    bare.mkdir()
    (bare / ".git").write_text("gitdir: /nonexistent-zq\n", encoding="utf-8")
    empty = tmp_path / "bin-empty"
    empty.mkdir()
    with_git = tmp_path / "bin-git"
    with_git.mkdir()
    (with_git / "git").symlink_to(cast(str, shutil.which("git")))
    out = tmp_path / "out"
    call = ["--method", "conversation_comments", "--args", "[7]", "--out", str(out)]
    for cwd, path, reason in (
        (repo, empty, "git missing"),
        (bare, empty, "git missing"),
        (tmp_path / "zqmissing", empty, "git missing"),
        (bare, with_git, "exit 128"),
        (tmp_path / "zqmissing", with_git, "exit 128"),
    ):
        done = _run_recorder(["--cwd", str(cwd), *call], tmp_path, path)
        assert (done.returncode, done.stdout) == (2, ""), done.stderr
        assert done.stderr.splitlines()[-1] == f"origin remote: unreadable ({reason})"
        assert "Traceback" not in done.stderr
        assert cwd.name not in done.stderr and str(tmp_path) not in done.stderr
        assert not out.exists()
    done = _run_recorder(["--cwd", str(repo), *call], tmp_path, with_git)
    assert done.returncode == 2 and "needs the 'gh' CLI on PATH" in done.stderr.splitlines()[-1]


def test_a_forge_selected_without_git_is_the_same_named_refusal(tmp_path: Path) -> None:
    """PR #319 round 10: a checkout that goes while the recording runs is refused by name, its path unprinted."""
    with pytest.raises(fixture_pipeline.OriginRemoteError) as refused:
        fixture_pipeline._forge_of("github", tmp_path / "zqgone")
    assert str(refused.value) == "origin remote: unreadable (cannot run (NotARepositoryError))"
    assert refused.value.__cause__ is None and refused.value.__context__ is None


def test_a_fixture_that_cannot_be_written_is_a_named_refusal(tmp_path: Path) -> None:
    """PR #319 round 10 (4681868948): a file where the output directory goes is exit 2, never a traceback.

    A real child runs the script on a real PATH whose ``gh`` is a program that answers one empty
    listing and fails every other call; the same call writes the fixture where the output
    directory is free.
    """
    if shutil.which("git") is None:
        pytest.skip("git is not installed")
    repo = _checkout(tmp_path / "zqcheckout")
    programs = tmp_path / "bin"
    programs.mkdir()
    (programs / "git").symlink_to(cast(str, shutil.which("git")))
    (programs / "gh").write_text(
        "#!/bin/sh\ncase $1 in api) printf '[[]]';; *) exit 1;; esac\n", encoding="utf-8"
    )
    (programs / "gh").chmod(0o755)
    call = ["--cwd", str(repo), "--method", "conversation_comments", "--args", "[7]", "--out"]
    free = tmp_path / "free"
    done = _run_recorder([*call, str(free)], tmp_path, programs)
    assert done.returncode == 0, done.stderr
    assert done.stdout.splitlines() == [str(free / "github" / "c.json")]
    taken = tmp_path / "taken"
    taken.mkdir()
    (taken / "github").write_text("", encoding="utf-8")
    done = _run_recorder([*call, str(taken)], tmp_path, programs)
    assert (done.returncode, done.stdout) == (2, "")
    assert done.stderr.splitlines()[-1] == "fixture not written (FileExistsError)"
    assert "Traceback" not in done.stderr and str(taken) not in done.stderr
    with pytest.raises(fixture_pipeline.FixtureWriteError) as refused:
        fixture_pipeline._write(taken / "github" / "c.json", {})
    assert refused.value.__cause__ is None and refused.value.__context__ is None


def test_live_and_offline_finish_through_the_one_shared_pipeline() -> None:
    """D4 (PR #319 round 5, 4683464072, 4683464045): one pipeline module, a narrow API for the scripts.

    The live ``_record`` (in the pipeline module since round 9) runs :func:`repoach.forge.fixture_pipeline.redact_recording`, and both
    scripts declare the synthetic ids and judge through
    :func:`repoach.forge.fixture_pipeline.seal_fixture`, so neither writes a fixture the other
    would judge differently. The offline transform (in the pipeline module since round 6)
    reaches the text rewriting through the public facade (``classify_logins``, the live rule
    since round 10, ``rewrite_recorded_source``, ``replace_known_in_source``), never its patterns.
    """
    live = inspect.getsource(fixture_pipeline._record)
    command = inspect.getsource(rec.main)
    assert command.count("record_live(") == 1
    offline = inspect.getsource(fixture_pipeline._redact_fixture)
    assert "recorded_source(" in live and "recorded_source(" not in offline
    assert "redact_recording(" in live and "seal_fixture(" in live and "seal_fixture(" in offline
    for source in (live, offline):
        assert "refuse_unclassified(" not in source and "declared_user_ids(" not in source
    tree = ast.parse(
        (ROOT / "src" / "repoach" / "forge" / "fixture_pipeline.py").read_text(encoding="utf-8")
    )
    imported = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module == "repoach.forge.recording"
        for alias in node.names
    }
    internals = {
        "token_pattern",
        "mention_pattern",
        "outside_literals",
        "bot_mention_stem",
        "MENTION_ONLY_PREFIX",
        "RECORDED_SOURCE_RE",
        "RECORDED_SOURCE_HEAD_RE",
    }
    assert imported and not imported & internals
    assert not any(name.startswith("_") for name in imported)
    assert {
        "classify_logins",
        "rewrite_recorded_source",
        "replace_known_in_source",
    } <= imported
    known = recording.known_values([], roles={}, denylist=NO_DENYLIST)
    fixture = {"calls": [], "source": "recorded 2026-11-24 from a live github change request"}
    assert (
        fixture_pipeline.seal_fixture(fixture, denylist=NO_DENYLIST, known=known, cut_userinfo="")
        == fixture
    )
    assert recording.rewrite_recorded_source("recorded 2026-11-24 from zqfolder x", "github") == (
        "recorded 2026-11-24 from a live github change request, x"
    )


def test_a_script_exports_its_own_names_only() -> None:
    """D4 (PR #319 round 6, 4684964640): a script is no second public surface of the library.

    Every script under ``scripts/`` that declares ``__all__`` lists only the names it defines or
    assigns itself, never one it imports: a caller reaches ``classify_calls`` or
    ``refuse_unclassified`` from :mod:`repoach.forge.fixture_pipeline` and
    :mod:`repoach.forge.fixture_judge`, where they live.
    """
    declaring = 0
    for path in sorted((ROOT / "scripts").rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        exported: list[str] = []
        own: set[str] = set()
        imported: set[str] = set()
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                own.add(node.name)
            elif isinstance(node, (ast.Assign, ast.AnnAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                names = {t.id for t in targets if isinstance(t, ast.Name)}
                own |= names
                if "__all__" in names and isinstance(node.value, (ast.List, ast.Tuple)):
                    exported = [e.value for e in node.value.elts if isinstance(e, ast.Constant)]
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                imported |= {(a.asname or a.name).split(".")[0] for a in node.names}
        if not exported:
            continue
        declaring += 1
        rel = path.name
        assert set(exported) <= own, (rel, sorted(set(exported) - own))
        assert not set(exported) & imported, rel
    assert declaring == 2
    assert not {"classify_calls", "synthesize_user_ids", "replace_known_in_calls"} & set(
        rec.__all__
    )
    assert "refuse_unclassified" not in rec.__all__


def test_live_and_offline_rename_a_login_by_the_same_rule() -> None:
    """D4 (PR #319 round 10, 4683464072): one raw recording, one set of written strings, live and offline.

    Two drifts stood between the two renaming rules: a login spelt in two cases was unclassified
    offline, and a login inside an argument was replaced live and left for the judge offline. Both
    paths apply :func:`repoach.forge.recording.classify_logins` now; the offline walk is kept
    apart because a committed fixture is more than its exchanges (``bot_username``, ``result``,
    a ``gate/`` capture).
    """
    items = [
        {"user": {"login": "zqjdoe7", "id": 70707}, "body": "by zqjdoe7, cc @zqonly and ZQJDOE7"},
        {"user": {"login": "ZQJDOE7", "id": 70707}, "body": "by zqci"},
        {"user": {"login": "zqci[bot]", "id": 70708}, "body": "@zqci said"},
    ]
    call = {
        "program": "gh",
        "args": ["api", "x", "-f", "q=author:zqjdoe7+x", "zqjdoe7-patch", "x/zqjdoe7/y"],
        "stdin": None,
        "returncode": 0,
        "stdout": json.dumps(items),
        "stderr": "error for ZQJDOE7",
    }
    raw = {
        "forge": "github",
        "case": "c",
        "method": "conversation_comments",
        "args": [42],
        "kwargs": {},
        "bot_username": "bot",
        "source": "recorded 2026-11-24 from a live github change request",
        "trimmed": None,
        "calls": [call],
        "result": None,
        "raises": None,
    }
    calls = fixture_pipeline._redact_by_field([call], None)
    live = fixture_pipeline.redact_recording(
        calls,
        [42],
        {},
        raw=[[call], [42], {}],
        roles=fixture_pipeline.build_roles(calls, bot="bot", maintainer=None, author=None),
        remote="",
        denylist=NO_DENYLIST,
        forge="github",
        method="conversation_comments",
    ).calls[0]
    offline = fixture_pipeline.redact_fixture(raw, forge="github", denylist=NO_DENYLIST)["calls"][0]
    words = r"\b(?:author|bot)(?:-[0-9]+)?"
    for key in ("args", "stdout", "stderr"):
        written = [re.sub(words, "word", json.dumps(side[key])) for side in (live, offline)]
        assert written[0] == written[1], key
        assert "zqjdoe7" not in written[0].casefold() and "zqonly" not in written[0], key
    printed = {**call, "stdout": "plain text for @zqonly"}
    text = fixture_pipeline.redact_fixture(
        {**raw, "calls": [call, printed]}, forge="github", denylist=NO_DENYLIST
    )["calls"][1]["stdout"]
    assert re.fullmatch(r"plain text for @author-[0-9]+", text), text
    source = inspect.getsource(fixture_pipeline._rename)
    assert "classify_logins(" in source and "classify_logins(" in inspect.getsource(
        fixture_pipeline.classify_calls
    )
    assert not hasattr(recording, "rename_logins_in_text")


def test_a_cut_userinfo_is_named_by_its_path() -> None:
    """D8 (PR #319 round 10): what the redactor leaves is refused by the path it stands at, whatever the judge reads."""
    path = fixture_pipeline.cut_userinfo_path
    left = "see https://pypi.org%3A6379/zqhead[zqtail%40localhost/db"
    assert path({"calls": [], "args": ["x", left], "kwargs": {}}) == "args[1]"
    assert path({"calls": [{"stderr": "dsn redis://u:p]w@localhost"}]}) == "exchanges[0].stderr"
    assert path({"calls": [], "args": ["see https://u:pw@gitlab.zqcorp.io/ns/r"]}) == ""


def test_the_offline_script_is_the_command_line_of_the_pipeline(tmp_path: Path) -> None:
    """D4 (PR #319 round 6, 4684964659): one transform, in the pipeline module; the script parses argv.

    The offline steps (URL redaction of the exchanges, roles, id remapping, known values, the
    seal) live in :mod:`repoach.forge.fixture_pipeline` beside the live stages, so the two paths
    cannot drift in two layers. ``scripts/redact_forge_fixtures.py`` defines ``main`` and its
    default root only, and ``main`` exits 2 on the pipeline's own refusal.
    """
    tree = ast.parse((ROOT / "scripts" / "redact_forge_fixtures.py").read_text(encoding="utf-8"))
    defined = {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    }
    assigned = {
        target.id
        for node in tree.body
        if isinstance(node, ast.Assign)
        for target in node.targets
        if isinstance(target, ast.Name)
    }
    assert defined == {"main"}
    assert assigned == {"__all__", "FIXTURE_ROOT"}
    for name in (
        "redact_fixture",
        "redact_corpus",
        "fixture_known",
        "fixture_roles",
        "fixture_forge",
        "redact_output",
        "corpus_start",
        "render",
        "ResidualValueError",
        "UnknownForgeError",
    ):
        assert getattr(fixture_pipeline, name).__module__ == fixture_pipeline.__name__, name
    (tmp_path / "github").mkdir()
    (tmp_path / "github" / "x.json").write_text(
        json.dumps({"calls": [], "args": ["mail zqperson@zqcorp.io"]}), encoding="utf-8"
    )
    with pytest.raises(fixture_pipeline.ResidualValueError, match=r"^unknown mailbox"):
        fixture_pipeline.redact_corpus(tmp_path, check=True, denylist=NO_DENYLIST)


def test_the_live_script_is_the_command_line_of_the_pipeline() -> None:
    """D4 (PR #319 round 9, 4689482897): one recorder, in the pipeline module; the script parses argv and maps exit codes.

    ``scripts/record_forge_fixture.py`` defines ``main`` and its default root only, takes from the
    library ``record_live`` and the refusals ``main`` catches, and calls nothing of the recorder
    but ``record_live``: the sequence (collect, redact by field, roles, deny-list, redact, replay,
    seal, write) is a test's to call without importing a script.
    """
    tree = ast.parse((ROOT / "scripts" / "record_forge_fixture.py").read_text(encoding="utf-8"))
    defined = {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    }
    assigned = {
        target.id
        for node in tree.body
        if isinstance(node, ast.Assign)
        for target in node.targets
        if isinstance(target, ast.Name)
    }
    assert defined == {"main"}
    assert assigned == {"__all__", "FIXTURE_ROOT"}
    taken = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom)
        and (node.module or "").startswith(("repoach.forge", "repoach.core.denylist"))
        for alias in node.names
    }
    assert taken == {"record_live", "recorder_logs_on_stderr", *_caught_by_main(rec, "record_live")}
    called = {
        node.func.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
    assert called == {"main", "record_live", "recorder_logs_on_stderr", "Path"}
    for name in ("record_live", "build_roles", "origin_url", "git_env", "OriginRemoteError"):
        assert getattr(fixture_pipeline, name).__module__ == fixture_pipeline.__name__, name


def _string_literals(path: Path) -> list[str]:
    """Every string a Python file writes, its docstrings (a module's, a function's, an attribute's) aside."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    prose = {
        id(node.value)
        for node in ast.walk(tree)
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
    }
    return [
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in prose
    ]


def test_the_denylist_has_one_source() -> None:
    """K8 (PR #319 round 9, 4689482906): the deny-list's names are written in one module, which says so.

    No other module or script writes the variable's or the file's name, so a later reader (the
    gate of SP-NO-PERSONAL-DATA-GATE) imports them; the workflow, which cannot, names the same
    variable.
    """
    names = (deny_list.DENYLIST_ENV, deny_list.DENYLIST_FILE_NAME)
    written = [
        (path, literal)
        for path in [*(ROOT / "src").rglob("*.py"), *(ROOT / "scripts").rglob("*.py")]
        for literal in _string_literals(path)
    ]
    source = ROOT / "src" / "repoach" / "core" / "denylist.py"
    for name in names:
        assert {path for path, text in written if name in text} == {source}, name
    doc = " ".join((inspect.getdoc(deny_list) or "").split())
    for phrase in (
        "This module is the one source of the deny-list",
        ":data:`DENYLIST_ENV`",
        ":data:`DENYLIST_FILE_NAME`",
        ":data:`DENYLIST_MIN_LENGTH`",
        ":func:`read_denylist`",
        "imports them from here when it lands and adds no copy",
        ".github/workflows/ci.yml",
    ):
        assert phrase in doc, phrase
    assert "A copy of" not in (inspect.getdoc(deny_list.read_denylist) or "")
    workflow = yaml.safe_load((ROOT / ".github" / "workflows" / "ci.yml").read_text("utf-8"))
    restated = {
        key
        for step in workflow["jobs"]["test"]["steps"]
        for key in (step.get("env") or {})
        if "DENYLIST" in key
    }
    assert restated == {deny_list.DENYLIST_ENV}


def _message_heads(source: Path, error: str) -> set[str]:
    """The literal head of every message ``raise <error>(...)`` builds in ``source``, up to its first field."""
    heads: set[str] = set()
    for node in ast.walk(ast.parse(source.read_text(encoding="utf-8"))):
        if not (isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call)):
            continue
        func = node.exc.func
        if not (isinstance(func, ast.Name) and func.id == error and node.exc.args):
            continue
        arg = node.exc.args[0]
        parts = arg.values if isinstance(arg, ast.JoinedStr) else [arg]
        head = parts[0].value if parts and isinstance(parts[0], ast.Constant) else ""
        if isinstance(head, str) and head.strip():
            heads.add(head.split(":")[0].strip())
    return heads


def test_a_refusal_class_names_every_reason_it_is_raised_for() -> None:
    """PR #319 round 6 (4684966549): an error's docstring lists every reason its messages name.

    ``DenylistError`` is raised for an unreadable file (each of its reasons), a comma in the
    variable and a short entry; ``UnclassifiedValueError`` for every judge rule and every
    closure refusal; ``ResidualValueError`` names the judge's and ``nesting too deep``.
    """
    forge = ROOT / "src" / "repoach" / "forge"
    core = ROOT / "src" / "repoach" / "core"
    deny_heads = _message_heads(core / "denylist.py", "DenylistError")
    assert len(deny_heads) == 3
    doc = inspect.getdoc(deny_list.DenylistError) or ""
    for phrase in (
        "deny-list file personal-denylist",
        "deny-list variable REPOACH_PERSONAL_DENYLIST: a comma",
        "deny-list entry <n>: too short",
        "exists but is not a regular file",
        "not UTF-8",
        "cannot be read",
    ):
        assert phrase in doc, phrase
    unreadable: list[str] = []
    for node in ast.walk(ast.parse((core / "denylist.py").read_text(encoding="utf-8"))):
        if isinstance(node, ast.Return) and isinstance(node.value, ast.Tuple):
            why = node.value.elts[2]
            first = why.values[0] if isinstance(why, ast.JoinedStr) else why
            if isinstance(first, ast.Constant) and str(first.value).strip():
                unreadable.append(str(first.value).split("(")[0].strip())
    assert len(unreadable) == 3
    for text in unreadable:
        assert text in doc, text
    for head in deny_heads:
        assert head.split(" {")[0] in doc, head
    judged = inspect.getdoc(fixture_judge.UnclassifiedValueError) or ""
    heads = _message_heads(forge / "fixture_judge.py", "UnclassifiedValueError")
    pipeline = ROOT / "src" / "repoach" / "forge" / "fixture_pipeline.py"
    heads |= _message_heads(pipeline, "UnclassifiedValueError")
    reasons = {
        str(node.args[0].value)
        for node in ast.walk(ast.parse((forge / "closure.py").read_text(encoding="utf-8")))
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "Refusal"
        and node.args
        and isinstance(node.args[0], ast.Constant)
    }
    assert len(reasons) == 6 and len(heads) >= 5
    for phrase in {re.sub(r"\s+at\b.*$", "", h.split(" {")[0]) for h in heads} | reasons:
        assert phrase in judged, phrase
    residual = inspect.getdoc(fixture_pipeline.ResidualValueError) or ""
    for phrase in (
        "unclassified",
        "secret-shaped value",
        "generic class",
        "deny-list entry",
        "nesting too deep",
    ):
        assert phrase in residual, phrase


def _top_level_names(tree: ast.Module) -> set[str]:
    """The names a module defines itself: its functions, classes and assigned names."""
    names: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            names |= {t.id for t in node.targets if isinstance(t, ast.Name)}
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
    return names


def test_a_forge_module_takes_each_name_from_the_module_that_defines_it() -> None:
    """D3 (PR #319 round 7, 4687852547): the judge reads a fixture through a public module, never the recorder's internals.

    :mod:`repoach.forge.fixture_judge` imports nothing from :mod:`repoach.forge.recording`: what
    both read (the recorded fields, the login keys, the JSON decoder, the string walk) lives in
    :mod:`repoach.forge.fixture_reading`. Across the forge package and the scripts, no import
    names a private name of another module, and every name imported from a forge module is one
    that module defines itself, so no internal reaches a caller through a re-export.
    """
    forge = ROOT / "src" / "repoach" / "forge"
    defined = {
        f"repoach.forge.{path.stem}": _top_level_names(ast.parse(path.read_text(encoding="utf-8")))
        for path in sorted(forge.glob("*.py"))
        if path.stem != "__init__"
    }
    judge = ast.parse((forge / "fixture_judge.py").read_text(encoding="utf-8"))
    sources = {
        node.module
        for node in ast.walk(judge)
        if isinstance(node, ast.ImportFrom) and node.module is not None
    }
    assert "repoach.forge.recording" not in sources
    assert "repoach.forge.fixture_reading" in sources
    checked = 0
    for path in [*sorted(forge.glob("*.py")), *sorted((ROOT / "scripts").glob("*.py"))]:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.ImportFrom):
                continue
            module = node.module or ""
            if node.level == 1:
                module = f"repoach.forge.{module}"
            if module not in defined:
                continue
            for alias in node.names:
                checked += 1
                assert not alias.name.startswith("_"), (path.name, module, alias.name)
                assert alias.name in defined[module], (path.name, module, alias.name)
    assert checked > 100


def test_a_denylist_entry_and_the_text_are_compared_in_their_full_casefolds() -> None:
    """D3 (PR #319 round 7, 4687852996): ``ß``, a decomposed entry and a fullwidth one all match.

    Both sides go through :func:`repoach.core.text_forms.folds` (NFC, then NFKC, each normalised,
    casefolded and normalised again): the deny-list's patterns and the oracle's values on one
    side, every decoded form of the judged text on the other, so an entry matches whatever case,
    normalisation or width either side was typed in, and never a longer token.
    """
    nfd_umlaut = "ü"
    cases = (
        ("Zqstraße", ("zqstrasse", "ZQSTRASSE", "Zqstraße", "ZQSTRAẞE")),
        ("ZQSTRASSE", ("zqstraße", "Zqstraße")),
        (f"Zqm{nfd_umlaut}ller", ("zqmüller", "ZQMÜLLER", f"zqm{nfd_umlaut}ller")),
        ("zqmüller", (f"ZQM{nfd_umlaut.upper()}LLER", "zqm%C3%BCller")),
        ("Ｚｑｋｖｎ", ("zqkvn", "ZQKVN", "ＺＱＫＶＮ")),
        ("zqkvn", ("ＺＱＫＶＮ",)),
    )
    for entry, spellings in cases:
        deny = deny_list.Denylist((entry,))
        judged = deny.judged_with(closure.Known(()))
        for spelling in spellings:
            text = f"signed off by {spelling} today"
            assert deny.hit(text) == 1, (ascii(entry), ascii(spelling))
            assert closure.residual(text, judged) == ("deny-list", 1), (
                ascii(entry),
                ascii(spelling),
            )
        for other in (f"{spellings[0]}x today", f"x{spellings[0]}", "signed off by someone"):
            assert deny.hit(other) is None, (ascii(entry), ascii(other))
    assert text_forms.folds("Straße") == ("strasse",)
    assert text_forms.folds(f"m{nfd_umlaut}") == ("mü",)
    assert text_forms.folds("Ｍ") == ("ｍ", "m")


def test_the_text_forms_are_read_outside_the_forge_package() -> None:
    """D3 (PR #319 round 8, 4688673733): the deny-list reader depends on no forge module.

    The decoded forms, the full casefolds, the A-labels, the node-id numbers and the token
    pattern live in :mod:`repoach.core.text_forms`, which imports the standard library only;
    :mod:`repoach.core.denylist`, the reader and its names in one module (round 10), imports
    nothing from :mod:`repoach.forge`, and importing it loads no forge module; the oracle, the
    judge and the recorder read the forms there, never through a second copy. The deny-list still
    hands its entries to the oracle's :class:`repoach.forge.closure.Known`, and only there.
    """

    def imports(module: ModuleType) -> set[str]:
        tree = ast.parse(inspect.getsource(module))
        return {
            alias.name
            for node in ast.walk(tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        } | {
            ("." * node.level) + (node.module or "")
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom)
        }

    assert [m for m in imports(deny_list) if m.startswith(("repoach.forge", "."))] == []
    assert [m for m in imports(text_forms) if m.startswith(("repoach", "."))] == []
    assert not (ROOT / "src" / "repoach" / "forge" / "denylist.py").exists()
    loaded = subprocess.run(
        [
            sys.executable,
            "-c",
            "import sys, repoach.core.denylist; print(*sorted(m for m in sys.modules if m.startswith('repoach.')))",
        ],
        capture_output=True,
        text=True,
        check=True,
        env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
    ).stdout.split()
    assert "repoach.core.denylist" in loaded
    assert [m for m in loaded if m.startswith("repoach.forge")] == []
    for module in (closure, deny_list, fixture_judge, recording):
        assert "text_forms" in inspect.getsource(module), module.__name__
    moved = ("decoded_forms", "ascii_labels", "folds", "folded_forms", "node_id_numbers")
    for name in (*moved, "token_pattern"):
        assert callable(getattr(text_forms, name)), name
        assert not hasattr(closure, name), name
        assert not hasattr(deny_list, name), name
    entry = "zqtextforms" + "4713"
    judged = deny_list.Denylist((entry.upper(),)).judged_with(closure.Known((("login", "x"),)))
    assert type(judged) is closure.Known
    assert judged.values("deny-list") == (entry,) and judged.values("login") == ("x",)
    assert closure.residual(f"by {entry} today", judged) == ("deny-list", 1)
    assert closure.forms_of("A%2541") == text_forms.folded_forms("A%2541")


def test_a_mention_handle_is_read_on_the_letters_of_every_script() -> None:
    """D2 (PR #319 round 7): ``@müller`` is the handle ``müller``, never ``m`` and leftover text.

    The finder reads the handle on Unicode letters and digits, so a non-ASCII handle becomes one
    role and is replaced whole, and :func:`mention_pattern` ends a handle where the finder does:
    a role ``@m`` is not replaced inside ``@müller``. A letter of any script before ``@`` makes
    it a mailbox or a word, not a mention.
    """
    assert mentions({"body": "@müller said hi"}) == ["müller"]
    assert mentions({"body": "@zqkvnさん、あ"}) == ["zqkvnさん"]
    assert mentions({"body": "cc @zqm and @zqmüller"}) == ["zqm", "zqmüller"]
    assert mentions({"body": "@über und @日本"}) == ["über", "日本"]
    for text in (
        "jürgen@example.com",
        "café@home",
        "日本@x",
        "@müller.fixture",
        "@types/über",
        "@müller(1)",
    ):
        assert mentions({"body": text}) == [], text
    roles = {"@zqm": "author-2"}
    assert classify_text("cc @zqm and @zqmüller", roles) == "cc @author-2 and @zqmüller"
    assert classify_text("@zqm, @zqm. @zqm-x @zqm_x", roles) == (
        "@author-2, @author-2. @author-2-x @author-2_x"
    )
    assert mention_pattern("zqm").search("@zqmüller") is None
    assert mention_pattern("zqm").search("@zqmさん") is None
    assert mention_pattern("zqm").search("@ZQM!") is not None
    whole = {"@zqmüller": "author-3", "@zqm": "author-2"}
    assert classify_text("@zqmüller and @zqm", whole) == "@author-3 and @author-2"
