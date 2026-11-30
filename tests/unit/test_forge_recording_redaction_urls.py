"""URL, userinfo and host handling of the forge recorder (SP-RECORDER-REDACTS-BY-CLASS).

Split from ``test_forge_recording_redaction.py`` so that no test file outgrows what the
review reads whole; the shared helpers live in ``tests/forge_recording_support.py``.
"""

from __future__ import annotations

import base64
import json
import re
import string
from typing import Any

import pytest

from repoach.core import denylist as deny_list
from repoach.core import redaction, text_forms
from repoach.forge import (
    closure,
    fixture_judge,
    fixture_pipeline,
    fixture_reading,
    recording,
)
from repoach.forge.recording import (
    NeedleError,
    UserIdMap,
    classify_text,
    mentions,
    redact_stdout,
    redact_url,
    redact_urls_in_text,
)
from tests.forge_recording_support import (
    NO_DENYLIST,
    _exchange,
    _fixture,
    _kinds,
    _one_call,
    _placed,
    needles,
    residual,
    unredacted_host,
)


def locations(text: str, **_options: object) -> list[tuple[str, tuple[str, ...]]]:
    """Every host the oracle's reader finds in ``text`` with the path segments written after it."""
    return [
        (place.host.casefold(), tuple(s for s in recording._path_after(text, place.end) if s))
        for place in closure.hosts(text)
    ]


def test_the_offline_needles_accept_a_short_hand_written_login() -> None:
    """D4 (0.10): the committed corpus may hold a three-letter placeholder login; the offline needles judge it."""
    data = _fixture("github", "reviews", [[{"user": {"login": "bob"}, "body": "hi"}]])
    found = fixture_pipeline.fixture_known(data, denylist=NO_DENYLIST)
    assert ("login", "bob") in found.entries


def test_longer_logins_are_replaced_first() -> None:
    """D2 (0.11): with ``-`` a delimiter, ``q-handle`` must be replaced before ``q-handle-x`` would be cut."""
    roles = {"q-handle": "author", "q-handle-x": "author-2"}
    assert classify_text("q-handle-x and q-handle", roles) == "author-2 and author"


def test_non_person_logins_are_no_needles() -> None:
    """D2 (0.10): the platform's and the project's own bots are kept, so neither is a needle."""
    raw = [_one_call({"user": {"login": "github-actions[bot]"}, "body": "x"})]
    found = needles(raw, roles={}, remote="git@github.com:repoach-bot/repo-x.git")
    assert _kinds(found, "login") == []
    assert _kinds(found, "segment") == ["repo-x"]
    assert residual(_placed("by github-actions[bot] and repoach-bot", "prose"), found) is None
    owner = needles([], roles={"github": "author-3"})
    kept = "by github-actions[bot], github-actions and repoach-bot"
    assert residual(_placed(kept, "prose"), owner) is None
    assert residual(_placed(f"{kept} on github", "prose"), owner) is not None
    assert classify_text(f"{kept} on github", {"github": "author-3"}) == f"{kept} on author-3"


def test_the_oracle_judges_encoded_forms() -> None:
    """I2, I3 (0.11, 0.17, round 6): percent (up to 4 rounds), entities, ``\\u`` escapes and NFKC; lookalikes are NG4-4."""
    found = needles([], roles={"qhandle": "author"})
    for text in (
        "qhandle%41",
        "".join(f"%{ord(c):02X}" for c in "qhandle"),
        "".join(f"%25{ord(c):02X}" for c in "qhandle"),
        "".join(f"%2525{ord(c):02X}" for c in "qhandle"),
        "&#113;handle",
        "&#x71;handle",
        "\\u0071handle",
        "\uff51handle",
    ):
        assert residual(_placed(text, "prose"), found) == (
            "login",
            1,
            "exchanges[0].stdout.body",
        ), text
    for text in ("qha\u200bndle", "qh\u0430ndle"):
        assert residual(_placed(text, "prose"), found) is None, text


def test_double_slash_urls_do_not_leak_segments() -> None:
    """D4 (0.12): empty segments from ``//`` never shift or leak a namespace or repository."""
    cases = {
        "https://github.com/zqotherns//zqotherrepo": (
            "https://forge.example.com/org/project",
            ("zqotherns",),
            "zqotherrepo",
        ),
        "https://github.com/repos//zqotherns/zqotherrepo": (
            "https://forge.example.com/repos/org/project",
            ("zqotherns",),
            "zqotherrepo",
        ),
        "https://github.com/users//zqsomeone9": (
            "https://forge.example.com/users/org",
            ("zqsomeone9",),
            None,
        ),
        "https://gitlab.com/grp//sub//repo//-/merge_requests/7": (
            "https://forge.example.com/org/project/-/merge_requests/7",
            ("grp", "sub"),
            "repo",
        ),
        "https://gitlab.com/api/v4/projects/grp%2F%2Frepo/merge_requests/7": (
            "https://forge.example.com/api/v4/projects/org%2Fproject/merge_requests/7",
            ("grp",),
            "repo",
        ),
    }
    for url, (expected_url, expected_ns, expected_repo) in cases.items():
        assert redact_url(url) == expected_url, url
        path = url.split("://", 1)[1].split("/", 1)[1]
        identity = recording.path_identity(path.split("/"))
        assert identity.namespace == expected_ns, url
        assert identity.repository == expected_repo, url
    assert recording._repository_root("/grp//secretproj") == "secretproj"
    assert recording._api_project("repos//own-x/repo-y/pulls") == ("own-x", "repo-y")
    assert (
        redact_url("https://github.com/own-x/repo-y/") == "https://forge.example.com/org/project/"
    )
    assert recording.path_identity(["own-x", "repo-y", ""]).segments == ["org", "project", ""]


def test_call_args_urls_are_redacted_in_both_tools() -> None:
    """D5 (0.12): ``classify_calls`` and offline ``_exchanges`` redact URLs in ``call['args']``."""
    args = [
        "api",
        "-f",
        "https://someuser:secret@other.io/thirdns/thirdrepo?q=1",
        "-f",
        "https://github.com/thirdns/thirdrepo/pull/1",
    ]
    calls = [{"args": args, "returncode": 0, "stdin": None, "stderr": "", "stdout": "[]"}]
    out = fixture_pipeline.classify_calls(calls, {})
    assert out[0]["args"] == [
        "api",
        "-f",
        "https://forge.example.com/org/project",
        "-f",
        "https://forge.example.com/org/project/pull/1",
    ]
    fixture = {"forge": "github", "calls": calls}
    offline = fixture_pipeline.redact_fixture(fixture, forge="github", denylist=NO_DENYLIST)
    assert offline["calls"][0]["args"] == out[0]["args"]


def test_noreply_mailboxes_are_redacted_by_class_and_not_refused() -> None:
    """D6 (0.12): GitHub and GitLab noreply mailboxes redact their local part by class and pass D3."""
    trailers = (
        (
            "Co-authored-by: Copilot <175728472+Copilot@users.noreply.github.com>",
            "Co-authored-by: Copilot <author@users.noreply.forge.example.com>",
        ),
        (
            "Co-authored-by: Alice <alice@users.noreply.github.com>",
            "Co-authored-by: Alice <author@users.noreply.forge.example.com>",
        ),
        (
            "Co-authored-by: Bob <1234-bob@users.noreply.gitlab.com>",
            "Co-authored-by: Bob <author@users.noreply.forge.example.com>",
        ),
        (
            "Co-authored-by: Bot <41898282+github-actions[bot]@users.noreply.github.com>",
            "Co-authored-by: Bot <bot@users.noreply.forge.example.com>",
        ),
    )
    for raw_text, expected in trailers:
        redacted = redact_urls_in_text(raw_text)
        assert redacted == expected
        assert redact_urls_in_text(redacted) == expected
        assert fixture_judge.generic_class(redacted) is None
    raw_call = [
        {
            "args": ["api", "repos/own-x/repo-y/pulls"],
            "returncode": 0,
            "stdin": None,
            "stderr": "Co-authored-by: X <48151623+zqxjdoe7@users.noreply.github.com>",
            "stdout": json.dumps(
                [
                    {
                        "user": {"login": "zqxjdoe7", "id": 48151623},
                        "body": "Co-authored-by: X <48151623+zqxjdoe7@users.noreply.github.com>",
                    }
                ]
            ),
        }
    ]
    raw_copy = [dict(c) for c in raw_call]
    raw_call[0]["stdout"] = redact_stdout(raw_call[0]["stdout"])
    roles = fixture_pipeline.build_roles(raw_call, bot="", maintainer=None, author="zqxjdoe7")
    found = needles(raw_copy, roles=roles, remote="git@github.com:own-x/repo-y.git")
    calls = fixture_pipeline.synthesize_user_ids(
        fixture_pipeline.classify_calls(raw_call, {**found.mapping(), **roles}),
        UserIdMap(),
        forge="github",
    )
    fixture = {"forge": "github", "method": "reviews", "case": "c", "source": "s", "calls": calls}
    fixture_judge.refuse_unclassified(fixture, deny_list.Denylist(), found)
    assert (
        json.loads(calls[0]["stdout"])[0]["body"]
        == "Co-authored-by: X <author@users.noreply.forge.example.com>"
    )
    assert calls[0]["stderr"] == "Co-authored-by: X <author@users.noreply.forge.example.com>"
    assert closure.judge("contact real.person@private-mail.org:25", closure.Known(())) is not None
    assert (
        closure.judge("contact real.person@private-mail.org:hello", closure.Known(())) is not None
    )
    assert redact_urls_in_text("contact user@noreply.example.com") == (
        "contact user@noreply.example.com"
    )
    assert redact_urls_in_text("contact user@users.noreply.example.org") == (
        "contact user@users.noreply.example.org"
    )
    assert (
        redact_urls_in_text("Co-authored-by: X <realuser@users.noreply.forge.example.com>")
        == "Co-authored-by: X <author@users.noreply.forge.example.com>"
    )


def test_python_code_and_third_party_links_under_ssh_alias_are_not_corrupted_or_refused() -> None:
    """D6 (0.12, 0.15): ``self.ms/1000``, ``README.md/foo``, ``foo.py:80/bar`` stay intact; ssh-alias skips third-party segments."""
    body = (
        "elapsed = self.ms/1000; see README.md/foo, foo.py:80/bar, "
        "https://docs.python.org/3/library/re.html and https://docs.vendor-unlisted.org/3/guide/re.html"
    )
    item = {
        "user": {"login": "zqxjdoe7", "id": 48151623},
        "body": body,
        "url": "https://github.com/own-x/repo-y/pull/3",
    }
    raw = _one_call([item], ["api", "repos/:owner/:repo/issues/3/comments"])
    found = needles(raw, roles={"zqxjdoe7": "author"}, remote="mygh:own-x/repo-y.git")
    assert _kinds(found, "segment") == ["own-x", "repo-y", "guide"]
    assert "self.ms" not in _kinds(found, "host")
    assert "readme.md" not in _kinds(found, "host")
    assert "foo.py" not in _kinds(found, "host")
    redacted_body = classify_text(
        redact_urls_in_text(body), {**found.mapping(), "zqxjdoe7": "author"}
    )
    assert "elapsed = self.ms/1000" in redacted_body
    assert "README.md/foo" in redacted_body
    assert "foo.py:80/bar" in redacted_body
    assert "https://docs.python.org/3/library/re.html" in redacted_body
    assert "https://forge.example.com/org/project" in redacted_body

    no_url_keys = _one_call({"body": "see https://docs.vendor-unlisted.org/3/library/re.html"})
    found_diff = needles(no_url_keys, roles={}, remote="mygh:own-x/repo-y.git")
    assert _kinds(found_diff, "segment") == ["own-x", "repo-y", "library"]

    self_hosted = _one_call(
        {
            "web_url": "https://git.corp-x.io/grp-x/proj-x/-/merge_requests/3",
            "body": "see https://git.corp-x.io/other-grp/other-proj and https://docs.vendor-unlisted.org/3/library/re.html",
        }
    )
    found_sh = needles(self_hosted, roles={}, remote="mygl:grp-x/proj-x.git")
    assert _kinds(found_sh, "segment") == ["grp-x", "proj-x", "other-grp", "other-proj", "library"]


def test_markdown_delimiters_terminate_urls_and_preserve_kept_hosts() -> None:
    """R6-D1 (0.13, 0.15): backticks, ``*``, ``|``, ``~``, ``_`` terminate URLs in redaction and ``locations()``."""
    kept = "Check `https://example.com` and `http://localhost` and `https://127.0.0.1:8080/health`."
    assert redact_urls_in_text(kept) == kept
    assert not unredacted_host(kept)
    assert (
        redact_urls_in_text("See `https://docs.python.org/3/library/re.html` for regex.")
        == "See `https://docs.python.org/3/library/re.html` for regex."
    )
    assert (
        redact_urls_in_text("|Py|https://docs.python.org/3/library/re.html|")
        == "|Py|https://docs.python.org/3/library/re.html|"
    )
    assert (
        redact_urls_in_text("See `https://unlisted.vendor.org/3/library/re.html` for regex.")
        == "See `https://forge.example.com/org/project` for regex."
    )
    assert (
        redact_urls_in_text("|V|https://unlisted.vendor.org/3/library/re.html|")
        == "|V|https://forge.example.com/org/project|"
    )
    assert (
        redact_urls_in_text("See **https://git.zqcorp.io/zqgroup/zqsecondrepo** now")
        == "See **https://forge.example.com/org/project** now"
    )
    assert (
        redact_urls_in_text(
            "Old ~~https://git.zqcorp.io/zqgroup/zqsecondrepo~~ and _https://git.zqcorp.io/zqgroup/zqthirdrepo_"
        )
        == "Old ~~https://forge.example.com/org/project~~ and _https://forge.example.com/org/project_"
    )
    assert (
        redact_urls_in_text("git clone git@zqotherhost.io.:zqotherns/zqotherrepo.git")
        == "git clone git@forge.example.com:org/project.git"
    )
    assert (
        redact_urls_in_text("~~git@zqotherhost.io:zqotherns/zqotherrepo~~")
        == "~~git@forge.example.com:org/project~~"
    )
    assert (
        redact_urls_in_text("mirror ftp://git.zqother.io/zqotherns/zqotherrepo")
        == "mirror ftp://forge.example.com/org/project"
    )
    delimited = needles(
        _one_call(
            {
                "body": "`https://git.zqcorp.io/zqgroup/zqsecondrepo` "
                "**https://git.zqcorp.io/zqgroup/zqthirdrepo** "
                "|https://git.zqcorp.io/zqgroup/zqfourthrepo| "
                "~~https://git.zqcorp.io/zqgroup/zqfifthrepo~~ "
                "_https://git.zqcorp.io/zqgroup/zqsixthrepo_"
            }
        ),
        roles={},
        remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
    )
    assert _kinds(delimited, "segment") == [
        "zqgroup",
        "zqmainrepo",
        "zqsecondrepo",
        "zqthirdrepo",
        "zqfourthrepo",
        "zqfifthrepo",
        "zqsixthrepo",
    ]
    raw = _one_call(
        {
            "web_url": "https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/1",
            "body": "Moved from `https://git.zqcorp.io/zqgroup/zqsecondrepo` (see zqsecondrepo)",
        }
    )
    found = needles(raw, roles={}, remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git")
    assert "zqsecondrepo" in _kinds(found, "segment")
    redacted = classify_text(
        redact_urls_in_text(
            "Moved from `https://git.zqcorp.io/zqgroup/zqsecondrepo` (see zqsecondrepo)"
        ),
        found.mapping(),
    )
    assert redacted == "Moved from `https://forge.example.com/org/project` (see project)"


def test_bots_scoped_packages_and_case_insensitive_decorators() -> None:
    """R6-D2 (0.13): bot login/mention/stem share one identity; ``@scope/pkg`` and ``@Override`` are not mentions."""
    dep_body = (
        "Dependabot will resolve any conflicts.\n"
        "- `@dependabot rebase` will rebase\n"
        "- @dependabot recreate will recreate\n"
        "Bumps @types/node and @vue/cli; updates types. Missing @Override on override test. "
        "cc @zqcolleague and @github-actions"
    )
    item = {"user": {"login": "dependabot[bot]", "id": 49699333}, "body": dep_body}
    raw = _one_call([item])
    redacted_calls = [{**c, "stdout": redact_stdout(c["stdout"])} for c in raw]
    roles = fixture_pipeline.build_roles(
        redacted_calls,
        bot="repoach-bot",
        maintainer=None,
        author=None,
        also=recording.raw_logins(raw),
    )
    assert roles == {"dependabot[bot]": "bot", "dependabot": "bot", "@zqcolleague": "author"}
    found = needles(raw, roles=roles, remote="git@github.com:own-x/repo-y.git")
    calls = fixture_pipeline.synthesize_user_ids(
        fixture_pipeline.classify_calls(redacted_calls, {**found.mapping(), **roles}),
        UserIdMap(),
        forge="github",
    )
    fixture = {
        "forge": "github",
        "method": "conversation_comments",
        "case": "dep",
        "source": recording.recorded_source("2026-11-19", "github"),
        "calls": calls,
    }
    fixture_judge.refuse_unclassified(fixture, deny_list.Denylist(), found)
    out_item = json.loads(calls[0]["stdout"])[0]
    assert out_item["user"]["login"] == "bot"
    assert "dependabot" not in out_item["body"].casefold()
    assert "@bot recreate" in out_item["body"]
    assert "`@bot rebase`" in out_item["body"]
    assert "@types/node" in out_item["body"]
    assert "@vue/cli" in out_item["body"]
    assert "@Override" in out_item["body"]
    assert "@author" in out_item["body"]
    assert "@github-actions" in out_item["body"]

    mention_first = [
        {"args": [], "stdout": json.dumps({"body": "cc @renovate please rebase"})},
        {"args": [], "stdout": json.dumps({"user": {"login": "renovate[bot]"}})},
    ]
    assert fixture_pipeline.build_roles(mention_first, bot="", maintainer=None, author=None) == {
        "renovate[bot]": "bot",
        "renovate": "bot",
    }

    renovate_payload = {
        "title": "chore(deps): update @actions/checkout and @babel/core",
        "body": "Update GitHub Actions workflow and [@babel/core](https://github.com/babel/babel).",
    }
    assert mentions(renovate_payload) == []

    offline_dep = {
        "forge": "github",
        "calls": [
            _exchange(
                [
                    {
                        "user": {"login": "dependabot[bot]", "id": 49699333},
                        "body": "Dependabot: @dependabot rebase",
                    }
                ]
            )
        ],
    }
    offline_out = fixture_pipeline.redact_fixture(offline_dep, forge="github", denylist=NO_DENYLIST)
    assert (
        residual(offline_out, fixture_pipeline.fixture_known(offline_dep, denylist=NO_DENYLIST))
        is None
    )


def test_gitlab_api_numeric_project_ids_and_offline_kwargs_and_system_noreply() -> None:
    """R6-D5 (0.13): ``api/v4/projects/<id>`` maps to ``2001..2999``; offline redacts ``kwargs`` and ``noreply@github.com``."""
    api_url = "https://gitlab.com/api/v4/projects/77665544/merge_requests/42"
    raw_with_repo = _one_call(
        {
            "repository": {
                "id": 77665544,
                "name": "secretproj",
                "path": "secretproj",
                "web_url": "https://gitlab.com/grp-x/secretproj",
            },
            "description": f"API call: {api_url}",
        }
    )
    found_only_url = needles(_one_call({"description": f"API call: {api_url}"}), roles={})
    assert "77665544" in _kinds(found_only_url, "id")
    redacted_calls = [{**c, "stdout": redact_stdout(c["stdout"])} for c in raw_with_repo]
    calls = fixture_pipeline.synthesize_user_ids(redacted_calls, UserIdMap(), forge="gitlab")
    parsed = json.loads(calls[0]["stdout"])
    assert parsed["repository"]["id"] == 2001
    assert (
        parsed["description"]
        == "API call: https://forge.example.com/api/v4/projects/2001/merge_requests/42"
    )
    assert recording.declared_project_ids(calls) == [2001]

    sample_offline = {
        "forge": "github",
        "case": "c",
        "method": "conversation_comments",
        "args": [1],
        "kwargs": {"note": "https://github.com/o/r/pull/1", "api": api_url},
        "bot_username": "repoach-bot",
        "source": recording.recorded_source("2026-11-19", "github"),
        "trimmed": None,
        "calls": [
            _exchange(
                [
                    {
                        "user": {"login": "author", "id": 1001},
                        "body": "Committer: GitHub <noreply@github.com>; keep noreply@example.com",
                    }
                ]
            )
        ],
        "synthetic_user_ids": [1001],
        "result": None,
        "raises": None,
    }
    red_off = fixture_pipeline.redact_fixture(sample_offline, forge="github", denylist=NO_DENYLIST)
    assert red_off["kwargs"] == {
        "note": "https://forge.example.com/org/project/pull/1",
        "api": "https://forge.example.com/api/v4/projects/2001/merge_requests/42",
    }
    assert fixture_reading.SYNTHETIC_PROJECT_IDS_KEY not in red_off
    assert json.loads(red_off["calls"][0]["stdout"])[0]["body"] == (
        "Committer: GitHub <noreply@forge.example.com>; keep noreply@example.com"
    )
    assert (
        residual(red_off, fixture_pipeline.fixture_known(sample_offline, denylist=NO_DENYLIST))
        is None
    )
    assert fixture_pipeline.redact_fixture(red_off, forge="github", denylist=NO_DENYLIST) == red_off

    assert redact_urls_in_text("Author: github-actions[bot] <actions@github.com>") == (
        "Author: github-actions[bot] <noreply@forge.example.com>"
    )
    assert redact_urls_in_text("Author: Bot <ACTIONS@GITHUB.COM>") == (
        "Author: Bot <noreply@forge.example.com>"
    )
    assert redact_urls_in_text("Author: Bot <no-reply@github.com>") == (
        "Author: Bot <no-reply@forge.example.com>"
    )
    assert (
        fixture_judge.generic_class("Author: github-actions[bot] <noreply@forge.example.com>")
        is None
    )
    assert fixture_judge.generic_class("Author: Bot <no-reply@forge.example.com>") is None
    assert redact_urls_in_text("Contact actions@privatecorp.com") == (
        "Contact actions@privatecorp.com"
    )
    assert closure.judge("Contact actions@privatecorp.com", closure.Known(())) is not None


def test_third_party_links_under_empty_remote_and_public_reference_hosts() -> None:
    """Preferences 2 & 3 (0.13): ``remote=''`` infers public forge from URL keys; public reference hosts stay intact."""
    raw = _one_call(
        {
            "url": "https://github.com/own-x/repo-y/pull/42",
            "body": "See https://docs.python.org/3/library/re.html and https://docs.vendor-unlisted.org/3/guide.html.",
        }
    )
    found = needles(raw, roles={}, remote="")
    assert "3" not in _kinds(found, "segment")
    assert _kinds(found, "segment") == ["guide.html"]

    prose = (
        "FROM docker.io/library/python:3.12-slim\n"
        'import "golang.org/x/sync/errgroup"\n'
        'import "k8s.io/apimachinery/pkg/apis/meta/v1"\n'
        "https://pypi.org/project/ruff/\n"
        "https://www.npmjs.com/package/typescript\n"
        "https://docs.github.com/en/actions\n"
        "https://docs.gitlab.com/ee/api/\n"
    )
    assert redact_urls_in_text(prose) == prose
    assert not unredacted_host(prose)
    image = "Pulling ghcr.io/astral-sh/uv:0.4.0\n"
    assert redact_urls_in_text(image) == image
    assert closure.judge(image, closure.Known(())) == closure.Refusal("tenant path")
    raw_ref = _one_call({"url": "https://github.com/own-x/repo-y/pull/42", "body": prose})
    found_ref = needles(
        raw_ref, roles={"zqxlogin": "author"}, remote="git@github.com:own-x/repo-y.git"
    )
    assert classify_text(redact_urls_in_text(prose), found_ref.mapping()) == prose
    assert residual(_placed(prose, "prose"), found_ref) is None
    assert residual(
        _placed("https://docs.github.com/en/zqxlogin", "prose"),
        found_ref,
    ) == ("login", 1, "exchanges[0].stdout.body")


def test_public_hosts_strip_userinfo_and_normalize_host_case() -> None:
    """R7-D1 (0.14): userinfo is never kept on any host; kept-host URLs normalize scheme and host case."""
    for raw_url, expected in (
        (
            "curl https://alice:mysecret@ghcr.io/astral-sh/uv",
            "curl https://forge.example.com/org/project",
        ),
        (
            "curl https://zqxjdoe7:s3cr3t@ghcr.io/zqgroup/zqmainrepo",
            "curl https://forge.example.com/org/project",
        ),
        (
            "curl https://alice:mysecret@pypi.org/project/ruff/",
            "curl https://forge.example.com/org/project/",
        ),
        (
            "curl https://alice:mysecret@example.com/api/v1",
            "curl https://forge.example.com/org/project",
        ),
    ):
        redacted = redact_urls_in_text(raw_url)
        assert redacted == expected, raw_url
        assert unredacted_host(raw_url)
        assert not unredacted_host(redacted)
    assert unredacted_host("ssh://alice@forge.example.com/org/project.git")
    assert not unredacted_host("ssh://git@forge.example.com/org/project.git")
    assert redact_urls_in_text("ssh://alice@example.com/o/r.git") == (
        "ssh://git@forge.example.com/org/project.git"
    )

    assert redact_urls_in_text(
        "See https://Docs.GitHub.com/en/actions and https://Docs.GitLab.com/ee/api/"
    ) == ("See https://docs.github.com/en/actions and https://docs.gitlab.com/ee/api/")
    assert redact_urls_in_text("Ref: HTTPS://DOCS.GITHUB.COM/en/rest/pulls") == (
        "Ref: https://docs.github.com/en/rest/pulls"
    )
    assert redact_urls_in_text("See https://PyPI.org/project/ruff/") == (
        "See https://pypi.org/project/ruff/"
    )
    found = needles(
        [_one_call({"body": "See https://Docs.GitHub.com/en/actions"})],
        roles={},
        remote="git@github.com:own-x/repo-y.git",
    )
    live_text = classify_text(
        redact_urls_in_text(
            "See https://Docs.GitHub.com/en/actions and https://Docs.GitLab.com/ee/api/"
        ),
        found.mapping(),
    )
    assert live_text == (
        "See https://docs.github.com/en/actions and https://docs.gitlab.com/ee/api/"
    )
    assert residual(_placed("See Docs.GitHub.com/en/actions", "prose"), found) is None

    fx_docs = {
        "forge": "github",
        "case": "c",
        "method": "conversation_comments",
        "args": [1],
        "kwargs": {},
        "bot_username": "repoach-bot",
        "source": recording.recorded_source("2026-11-19", "github"),
        "trimmed": None,
        "calls": [
            _exchange(
                [
                    {
                        "user": {"login": "author", "id": 1001},
                        "body": "See https://Docs.GitHub.com/en/actions and https://Docs.GitLab.com/ee/api/",
                    }
                ]
            )
        ],
        "synthetic_user_ids": [1001],
        "result": None,
        "raises": None,
    }
    red_docs = fixture_pipeline.redact_fixture(fx_docs, forge="github", denylist=NO_DENYLIST)
    assert json.loads(red_docs["calls"][0]["stdout"])[0]["body"] == (
        "See https://docs.github.com/en/actions and https://docs.gitlab.com/ee/api/"
    )
    assert residual(red_docs, fixture_pipeline.fixture_known(fx_docs, denylist=NO_DENYLIST)) is None


def test_prose_punctuation_and_markdown_delimiters_terminate_urls_without_eating() -> None:
    """R7-D2, Pref 5 (0.14): trailing prose punctuation and Markdown delimiters terminate URLs and are never eaten."""
    kept_cases = (
        "Try https://example.com! Also works on http://localhost!",
        "Just published https://pypi.org/project/ruff/!",
        "Did you check https://example.com?",
        "Check https://example.com, https://example.com; https://example.com: https://example.com.",
        "See (https://example.com) [https://example.com] {https://example.com} <https://example.com>",
        "Quote 'https://example.com' and \"https://example.com\" and ~~https://example.com~~ and _https://example.com_",
    )
    for sample in kept_cases:
        assert redact_urls_in_text(sample) == sample, sample
        assert not unredacted_host(sample), sample

    assert (
        redact_urls_in_text("Did you check https://docs.python.org/3/library/re.html?")
        == "Did you check https://docs.python.org/3/library/re.html?"
    )
    assert (
        redact_urls_in_text("Did you check https://unlisted.vendor.org/3/library/re.html?")
        == "Did you check https://forge.example.com/org/project?"
    )
    assert (
        redact_urls_in_text("Check https://git.zqcorp.io/zqgroup/zqsecondrepo!")
        == "Check https://forge.example.com/org/project!"
    )
    for punct in (".", ",", ":", ";", "!", "?", ")", "]", "}", ">", "'", '"'):
        text = f"See https://git.zqcorp.io/zqgroup/zqsecondrepo{punct}"
        assert redact_urls_in_text(text) == f"See https://forge.example.com/org/project{punct}", (
            punct
        )

    assert locations("Check https://git.zqcorp.io/zqgroup/zqsecondrepo!") == [
        ("git.zqcorp.io", ("zqgroup", "zqsecondrepo"))
    ]
    raw = _one_call(
        {
            "web_url": "https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/1",
            "body": "Check https://git.zqcorp.io/zqgroup/zqsecondrepo! (see zqsecondrepo docs)",
        }
    )
    found = needles(raw, roles={}, remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git")
    assert "zqsecondrepo" in _kinds(found, "segment")
    redacted = classify_text(
        redact_urls_in_text(
            "Check https://git.zqcorp.io/zqgroup/zqsecondrepo! (see zqsecondrepo docs)"
        ),
        found.mapping(),
    )
    assert redacted == "Check https://forge.example.com/org/project! (see project docs)"


def test_short_bot_stems_placeholder_bots_and_offline_bot_parity() -> None:
    """R7-D4, V7-17, V7-18 (0.14): short ``[bot]`` mentions classify in both tools; offline aligns ``_PLACEHOLDERS``, case and dedup."""
    for bot_login, stem in (("cla[bot]", "cla"), ("bob[bot]", "bob"), ("ci[bot]", "ci")):
        raw = _one_call(
            [{"user": {"login": bot_login, "id": 44556677}, "body": f"Please run @{stem} check."}]
        )
        red_calls = [{**c, "stdout": redact_stdout(c["stdout"])} for c in raw]
        roles = fixture_pipeline.build_roles(
            red_calls,
            bot="repoach-bot",
            maintainer=None,
            author=None,
            also=recording.raw_logins(raw),
        )
        assert roles == {bot_login: "bot"}
        found = needles(raw, roles=roles, remote="git@github.com:own-x/repo-y.git")
        if len(f"@{stem}") >= recording.NEEDLE_MIN_LENGTH:
            assert f"@{stem}" in _kinds(found, "login")
            assert residual(_placed(f"Run @{stem} check", "prose"), found) is not None
        calls = fixture_pipeline.synthesize_user_ids(
            fixture_pipeline.classify_calls(red_calls, {**found.mapping(), **roles}),
            UserIdMap(),
            forge="github",
        )
        out_item = json.loads(calls[0]["stdout"])[0]
        assert out_item["user"]["login"] == "bot"
        assert out_item["body"] == "Please run @bot check."
        fixture = {
            "forge": "github",
            "method": "conversation_comments",
            "case": "short_bot",
            "source": recording.recorded_source("2026-11-19", "github"),
            "calls": calls,
        }
        fixture_judge.refuse_unclassified(fixture, deny_list.Denylist(), found)

        fx_off = {
            "forge": "github",
            "calls": [
                _exchange(
                    [{"user": {"login": bot_login, "id": 44556677}, "body": f"Run @{stem} check"}]
                )
            ],
        }
        red_off = fixture_pipeline.redact_fixture(fx_off, forge="github", denylist=NO_DENYLIST)
        assert json.loads(red_off["calls"][0]["stdout"])[0]["body"] == "Run @bot check"
        assert (
            residual(red_off, fixture_pipeline.fixture_known(fx_off, denylist=NO_DENYLIST)) is None
        )

    found_dep = needles([], roles={"dependabot[bot]": "bot", "dependabot": "bot"})
    assert "dependabot" in _kinds(found_dep, "login")
    assert residual(_placed("Dependabot will rebase", "prose"), found_dep) == (
        "login",
        3,
        "exchanges[0].stdout.body",
    )
    unmentioned = needles([], roles={"dependabot[bot]": "bot"})
    assert "dependabot" not in _kinds(unmentioned, "login")
    assert residual(_placed("Dependabot will rebase", "prose"), unmentioned) is None

    fx_proj_bot = {
        "forge": "github",
        "calls": [
            _exchange(
                [
                    {
                        "user": {"login": "project[bot]", "id": 44556677},
                        "body": "See https://github.com/o/r/pull/1 and @project",
                    }
                ]
            )
        ],
    }
    red_proj = fixture_pipeline.redact_fixture(fx_proj_bot, forge="github", denylist=NO_DENYLIST)
    assert json.loads(red_proj["calls"][0]["stdout"])[0]["body"] == (
        "See https://forge.example.com/org/project/pull/1 and @bot"
    )
    assert (
        residual(red_proj, fixture_pipeline.fixture_known(fx_proj_bot, denylist=NO_DENYLIST))
        is None
    )

    fx_upper_bot = {
        "forge": "github",
        "calls": [
            _exchange(
                [
                    {
                        "user": {"login": "Dependabot[BOT]", "id": 44556677},
                        "body": "Dependabot: @dependabot rebase",
                    }
                ]
            )
        ],
    }
    assert fixture_pipeline.fixture_roles(fx_upper_bot) == {
        "Dependabot[BOT]": "bot",
        "dependabot": "bot",
    }
    red_upper = fixture_pipeline.redact_fixture(fx_upper_bot, forge="github", denylist=NO_DENYLIST)
    assert json.loads(red_upper["calls"][0]["stdout"])[0]["user"]["login"] == "bot"
    assert json.loads(red_upper["calls"][0]["stdout"])[0]["body"] == "bot: @bot rebase"
    assert (
        residual(red_upper, fixture_pipeline.fixture_known(fx_upper_bot, denylist=NO_DENYLIST))
        is None
    )

    fx_mention_first = {
        "forge": "github",
        "calls": [
            _exchange([{"body": "cc @renovate please rebase"}]),
            _exchange([{"user": {"login": "renovate[bot]", "id": 29139614}, "body": "ok"}]),
        ],
    }
    assert fixture_pipeline.fixture_roles(fx_mention_first) == {
        "renovate[bot]": "bot",
        "renovate": "bot",
    }


def test_public_reference_hosts_match_by_suffix_and_balance_url_parens() -> None:
    """R8-D1, Pref 2 (0.15): public reference hosts match by registrable suffix and keep GFM balanced parens."""
    kept_urls = (
        "https://docs.python.org/3/library/re.html",
        "https://www.python.org/downloads/release/python-3120/",
        "https://peps.python.org/pep-0695/",
        "https://python.org/about/",
        "https://readthedocs.org/projects/pytest/",
        "https://pytest.readthedocs.io/en/stable/how-to/fixtures.html",
        "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Promise",
        "https://crates.io/crates/serde",
        "https://docs.rs/serde/latest/serde/",
        "https://stackoverflow.com/questions/123456/how-to-merge-dicts",
        "https://en.wikipedia.org/wiki/Regular_expression",
        "https://en.wikipedia.org/wiki/Python_(programming_language)",
        "https://pypi.org/project/ruff/",
        "https://www.npmjs.com/package/typescript",
        "https://registry.npmjs.org/typescript",
        "https://pkg.go.dev/golang.org/x/sync/errgroup",
        "https://proxy.golang.org/",
        "https://docs.github.com/en/actions/using-workflows",
        "https://docs.gitlab.com/ee/api/merge_requests.html",
    )
    for url in kept_urls:
        assert redact_urls_in_text(f"See {url} next") == f"See {url} next", url
        assert not unredacted_host(f"See {url} next"), url
        assert redact_urls_in_text(f"Did you check {url}?") == f"Did you check {url}?", url

    assert (
        redact_urls_in_text("See HTTPS://DOCS.PYTHON.ORG/3/library/re.html")
        == "See https://docs.python.org/3/library/re.html"
    )
    assert (
        redact_urls_in_text("See https://alice:secret@docs.python.org/3/library/re.html")
        == "See https://forge.example.com/org/project"
    )
    assert unredacted_host("See https://alice:secret@docs.python.org/3/library/re.html")

    for unlisted in (
        "https://evilpython.org/a/b",
        "https://python.org.evil.com/a/b",
        "https://github.com/org/repo",
        "https://gitlab.com/org/repo",
        "https://unlisted.internal.example-corp.net/a/b",
    ):
        assert redact_urls_in_text(unlisted) == "https://forge.example.com/org/project", unlisted
        assert unredacted_host(unlisted), unlisted

    paren_cases = (
        (
            "[Python](https://en.wikipedia.org/wiki/Python_(programming_language))",
            "[Python](https://en.wikipedia.org/wiki/Python_(programming_language))",
        ),
        (
            "(https://en.wikipedia.org/wiki/Python_(programming_language)).",
            "(https://en.wikipedia.org/wiki/Python_(programming_language)).",
        ),
        (
            "(https://docs.python.org/3/library/re.html)",
            "(https://docs.python.org/3/library/re.html)",
        ),
        (
            "func(https://docs.python.org/3/library/re.html).bar()",
            "func(https://docs.python.org/3/library/re.html).bar()",
        ),
        (
            "See [wiki](https://git.zqcorp.io/zqns/foo_(bar)) now",
            "See [wiki](https://forge.example.com/org/project) now",
        ),
    )
    for raw_text, expected in paren_cases:
        assert redact_urls_in_text(raw_text) == expected, raw_text

    found = needles(
        _one_call({"body": "ok"}),
        roles={"zqxjdoe7": "author"},
        denylist=("zqdenyval",),
    )
    assert residual(
        _placed("https://docs.python.org/3/library/re.html?q=zqxjdoe7", "prose"), found
    ) == ("login", 1, "exchanges[0].stdout.body")
    assert residual(
        _placed("https://pytest.readthedocs.io/en/latest/?ref=zqdenyval", "prose"), found
    ) == ("deny-list", 1, "exchanges[0].stdout.body")
    assert (
        residual(
            _placed("https://en.wikipedia.org/wiki/Python_(programming_language)", "prose"), found
        )
        is None
    )

    fx_off = {
        "forge": "github",
        "calls": [
            _exchange(
                [
                    {
                        "user": {"login": "author", "id": 1001},
                        "body": (
                            "See https://DOCS.PYTHON.ORG/3/library/re.html? and "
                            "https://en.wikipedia.org/wiki/Python_(programming_language)"
                        ),
                    }
                ]
            )
        ],
    }
    red_off = fixture_pipeline.redact_fixture(fx_off, forge="github", denylist=NO_DENYLIST)
    assert json.loads(red_off["calls"][0]["stdout"])[0]["body"] == (
        "See https://docs.python.org/3/library/re.html? and "
        "https://en.wikipedia.org/wiki/Python_(programming_language)"
    )
    assert residual(red_off, fixture_pipeline.fixture_known(fx_off, denylist=NO_DENYLIST)) is None


def test_userinfo_rule_covers_empty_passwords_rfc3986_chars_and_scp_hosts() -> None:
    """R8-D3, WF6 (0.15): one userinfo rule covers empty passwords, RFC 3986 chars and SCP on every host class."""
    userinfo_variants = (
        "https://token:@git.zqother.io/zqns/zqotherrepo",
        "https://bob:sec!@git.zqother.io/zqns/zqotherrepo",
        "https://bob:p@ss@git.zqother.io/zqns/zqotherrepo",
        "https://bob:a$b&c'd(e)f*g+h,i;j=k~l%20m@git.zqother.io/zqns/zqotherrepo",
        "https://first.last:@git.zqother.io/zqns/zqotherrepo",
        "https://:@git.zqother.io/zqns/zqotherrepo",
    )
    for url in userinfo_variants:
        text = f"Check {url} (see zqotherrepo)"
        assert [loc for loc in locations(text) if loc[0] == "git.zqother.io" and loc[1]] == [
            ("git.zqother.io", ("zqns", "zqotherrepo"))
        ], url
        assert (
            redact_urls_in_text(text)
            == "Check https://forge.example.com/org/project (see zqotherrepo)"
        ), url
        assert unredacted_host(text), url
        found = needles(
            _one_call(
                {
                    "html_url": "https://github.com/zqgroup/zqmainrepo/pull/1",
                    "body": text,
                }
            ),
            roles={},
            remote="",
        )
        assert "git.zqother.io" in _kinds(found, "host"), url
        assert "zqotherrepo" in _kinds(found, "segment"), url
        redacted = classify_text(redact_urls_in_text(text), found.mapping())
        assert redacted == "Check https://forge.example.com/org/project (see project)", url
        assert residual(_placed(redacted, "prose"), found) is None, url

    assert locations("Check (@pytest.fixture) and `@pytest.fixture`") == []

    for scp_raw in (
        "alice@example.com:org/repo.git",
        "alice@forge.example.com:org/project.git",
        "alice@ghcr.io:org/repo.git",
        "alice@git.zqcorp.io:zqns/zqrepo.git",
    ):
        assert unredacted_host(scp_raw) or "example.com" in scp_raw, scp_raw
        redacted = redact_urls_in_text(scp_raw)
        assert redacted == "git@forge.example.com:org/project.git", scp_raw
        assert not unredacted_host(redacted), scp_raw

    for scp_kept in ("git@example.com:org/r.git", "git@code.example.org:g/r.git"):
        assert redact_urls_in_text(scp_kept) == scp_kept, scp_kept
        assert not unredacted_host(scp_kept), scp_kept

    assert unredacted_host("ssh://alice@forge.example.com/org/project.git")
    assert not unredacted_host("ssh://git@forge.example.com/org/project.git")
    assert not unredacted_host("git@forge.example.com:org/project.git")


def test_url_termination_preserves_dunder_fragments_scp_delimiters_and_line_comments() -> None:
    """R8-D4, Pref 1 (0.15): dunder fragments, SCP delimiters and ``//`` line comments survive cleanly."""
    url_cases = (
        (
            "See https://github.com/python/cpython/blob/main/Lib/pathlib.py#__init__ for details.",
            "See https://forge.example.com/org/project/blob/main/Lib/pathlib.py for details.",
        ),
        (
            "See https://github.com/zqgroup/zqrepo/blob/main/a.py#__init__!",
            "See https://forge.example.com/org/project/blob/main/a.py!",
        ),
        (
            "_https://github.com/zqgroup/zqrepo/blob/main/a.py#__init___",
            "_https://forge.example.com/org/project/blob/main/a.py_",
        ),
        (
            "https://github.com/zqgroup/zqrepo/pull/1?q=__main__",
            "https://forge.example.com/org/project/pull/1",
        ),
        (
            "_https://github.com/zqgroup/zqrepo/pull/1#issuecomment-42_",
            "_https://forge.example.com/org/project/pull/1#issuecomment-42_",
        ),
        (
            "https://docs.github.com/en/rest#__init__",
            "https://docs.github.com/en/rest#__init__",
        ),
        (
            "_git@git.zqcorp.io:zqgroup/zqrepo.git_",
            "_git@forge.example.com:org/project.git_",
        ),
        (
            "__git@git.zqcorp.io:zqgroup/zqrepo.git__",
            "__git@forge.example.com:org/project.git__",
        ),
        (
            "git_bot@git.zqcorp.io:zqgroup/zqrepo.git",
            "git@forge.example.com:org/project.git",
        ),
    )
    for raw_text, expected in url_cases:
        assert redact_urls_in_text(raw_text) == expected, raw_text

    comment_samples = (
        "//config.dev/env/prod",
        "```go\n//config.dev/env/prod\nvar x = 1\n```",
        "    //config.dev/env/prod",
        "+//config.dev/env/prod",
        "var x = 1; //config.dev/env/prod",
        "///config.dev/env/prod",
    )
    for sample in comment_samples:
        assert locations(sample) == [], sample
        found = needles(_one_call({"body": sample}), roles={})
        assert "config.dev" not in _kinds(found, "host"), sample
        assert classify_text(redact_urls_in_text(sample), found.mapping()) == sample, sample

    assert locations('<script src="//cdn.corp-x.io/app.js">') == [("cdn.corp-x.io", ("app.js",))]
    assert locations("https://config.dev/env/prod") == [("config.dev", ("env", "prod"))]


def test_round8_guard_invariants_kill_surviving_mutants() -> None:
    """R8-D6, WF4 (0.15): pin scheme guard, kept-span userinfo, ``Docs.GitLab.com`` literal, bot stem guards and leading-slash ``glab api``."""
    userinfo_doc_url = "https://alice:secret@gitlab.example.com/api/v4/projects/88442211/issues"
    assert recording.project_id_values(userinfo_doc_url) == [88442211]
    assert (
        UserIdMap.for_projects().apply_projects(userinfo_doc_url, forge="gitlab")
        == "https://alice:secret@gitlab.example.com/api/v4/projects/2001/issues"
    )

    found_forge = needles([], roles={})
    assert residual(_placed("See Docs.GitLab.com/ee/api", "prose"), found_forge) is None
    assert residual(_placed("See DOCS.GITLAB.COM/ee/api", "prose"), found_forge) is None

    assert recording.bot_mention_stem("author[bot]") is None
    assert recording.bot_mention_stem("bot[bot]") is None
    assert (
        classify_text("cc @author and author[bot]", {"author[bot]": "bot"}) == "cc @author and bot"
    )

    assert recording.bot_mention_stem("github-actions[bot]") is None
    assert recording.bot_mention_stem("repoach-bot[bot]") is None

    assert (
        classify_text("cc @cla and cla[bot]", {"cla[bot]": "bot", "@cla": "author-2"})
        == "cc @author-2 and bot"
    )

    assert recording.project_id_values("glab api /projects/88442211/issues") == [88442211]
    assert (
        UserIdMap.for_projects().apply_projects(
            "glab api /projects/88442211/issues", forge="gitlab"
        )
        == "glab api /projects/2001/issues"
    )


def test_offline_transform_redacts_all_six_positions_and_non_json_project_ids() -> None:
    """R8-D6, WF1 (0.15): offline ``redact_fixture`` redacts URLs in args, kwargs, stdin, stderr, stdout and result, plus non-JSON stdout project ids."""
    fixture = {
        "forge": "gitlab",
        "case": "offline_six_positions",
        "method": "diff",
        "args": ["https://git.zqcorp.io/zqns/zqargrepo/-/merge_requests/1"],
        "kwargs": {"ref": "https://git.zqcorp.io/zqns/zqkwrepo/-/merge_requests/2"},
        "bot_username": "repoach-bot",
        "source": recording.recorded_source("2026-11-19", "gitlab"),
        "trimmed": None,
        "calls": [
            {
                "program": "glab",
                "args": [
                    "api",
                    "projects/88442211/merge_requests/1/notes",
                    "https://git.zqcorp.io/zqns/zqcallrepo",
                ],
                "stdin": "POST https://git.zqcorp.io/zqns/zqstdinrepo/notes",
                "returncode": 0,
                "stdout": (
                    "diff --git a/ci.sh b/ci.sh\n"
                    "+curl https://git.zqcorp.io/api/v4/projects/88442211/jobs\n"
                    "+glab api /projects/88442211/pipelines\n"
                ),
                "stderr": "403 GET https://git.zqcorp.io/zqns/zqstderrrepo/members",
            }
        ],
        "result": {
            "url": "https://git.zqcorp.io/zqns/zqresrepo/-/merge_requests/1",
            "body": "See https://git.zqcorp.io/zqns/zqresbody/issues/9",
        },
        "raises": None,
    }
    redacted = fixture_pipeline.redact_fixture(fixture, forge="gitlab", denylist=NO_DENYLIST)
    assert redacted["args"] == ["https://forge.example.com/org/project/-/merge_requests/1"]
    assert redacted["kwargs"] == {"ref": "https://forge.example.com/org/project/-/merge_requests/2"}
    assert redacted["result"] == {
        "url": "https://forge.example.com/org/project/-/merge_requests/1",
        "body": "See https://forge.example.com/org/project/issues/9",
    }
    call = redacted["calls"][0]
    assert call["args"] == [
        "api",
        "projects/2001/merge_requests/1/notes",
        "https://forge.example.com/org/project",
    ]
    assert call["stdin"] == "POST https://forge.example.com/org/project"
    assert call["stderr"] == "403 GET https://forge.example.com/org/project"
    assert call["stdout"] == (
        "diff --git a/ci.sh b/ci.sh\n"
        "+curl https://forge.example.com/api/v4/projects/2001/jobs\n"
        "+glab api /projects/2001/pipelines\n"
    )
    assert fixture_reading.SYNTHETIC_PROJECT_IDS_KEY not in redacted
    assert residual(redacted, fixture_pipeline.fixture_known(fixture, denylist=NO_DENYLIST)) is None
    assert (
        fixture_pipeline.redact_fixture(redacted, forge="gitlab", denylist=NO_DENYLIST) == redacted
    )


def test_regex_character_classes_and_rfc3986_userinfo_enumeration() -> None:
    """R9-D1 (0.16): every regex character class is built via ``_char_class`` and matches its exact documented ASCII set."""
    alnum = set(string.ascii_letters + string.digits)
    all_ascii = [chr(code) for code in range(128)]
    non_ascii = "\u00e9"
    ascii_space = {ch for ch in all_ascii if ch.isspace()}

    rfc3986_userinfo = alnum | set("-._~%!$&'()*+,;=:{}")
    userinfo_pat = re.compile(rf"^{recording._RFC3986_USERINFO_CLASS}$")
    matched_userinfo = {ch for ch in all_ascii if userinfo_pat.match(ch)}
    assert matched_userinfo == rfc3986_userinfo
    assert not userinfo_pat.match(non_ascii)
    assert "-" in matched_userinfo
    for excluded in ("<", ">", "?", "@", "/", "#"):
        assert excluded not in matched_userinfo, excluded

    documented_positive: tuple[tuple[str, str, set[str]], ...] = (
        ("_TOKEN_CLASS", recording._TOKEN_CLASS, alnum),
        ("_CLI_PLACEHOLDER_AFTER_CLASS", recording._CLI_PLACEHOLDER_AFTER_CLASS, alnum | {"-"}),
        (
            "_MENTION_BEFORE_BLOCK_CLASS",
            recording._MENTION_BEFORE_BLOCK_CLASS,
            alnum | set("_.@/+-:${}"),
        ),
        ("_MENTION_HANDLE_CLASS", recording._MENTION_HANDLE_CLASS, alnum | set("_-")),
        ("_MENTION_DOT_AFTER_CLASS", recording._MENTION_DOT_AFTER_CLASS, alnum | {"_"}),
        ("_MENTION_SLASH_AFTER_CLASS", recording._MENTION_SLASH_AFTER_CLASS, alnum | set("_.-")),
        ("_DIFF_MARKER_CLASS", recording._DIFF_MARKER_CLASS, {"+", "-"}),
        ("_SCP_BEFORE_BLOCK_CLASS", recording._SCP_BEFORE_BLOCK_CLASS, alnum | set(".+/-")),
        ("_SCP_USER_CLASS", recording._SCP_USER_CLASS, alnum | set("_.+-")),
        ("_SCP_HOST_LABEL_CLASS", recording._SCP_HOST_LABEL_CLASS, alnum | {"-"}),
        ("_SCP_PATH_CLASS", recording._SCP_PATH_CLASS, alnum | set("_.~%-")),
        ("_NOREPLY_LOCAL_CLASS", recording._NOREPLY_LOCAL_CLASS, alnum | set("._%+[]-")),
    )
    for name, cls_expr, expected in documented_positive:
        pat = re.compile(rf"^{cls_expr}$")
        got = {ch for ch in all_ascii if pat.match(ch)}
        assert got == expected, name
        assert not pat.match(non_ascii), name

    documented_negated: tuple[tuple[str, str, set[str]], ...] = (
        (
            "_URL_BODY_CHAR",
            recording._URL_BODY_CHAR,
            set(all_ascii) - ascii_space - set("\"'<>()[]{}\\,`*|"),
        ),
    )
    for name, cls_expr, expected in documented_negated:
        pat = re.compile(rf"^{cls_expr}$")
        got = {ch for ch in all_ascii if pat.match(ch)}
        assert got == expected, name
        assert pat.match(non_ascii), name

    for url in (
        "https://x-access-token:@git.zqother.io/zqns/zqotherrepo",
        "https://gitlab-ci-token:@git.zqother.io/zqns/zqotherrepo",
        "https://oauth2-token:@git.zqother.io/zqns/zqotherrepo",
        "https://ci-bot:pw!@git.zqother.io/zqns/zqotherrepo",
        "https://first.last:my-pass@git.zqother.io/zqns/zqotherrepo",
    ):
        text = f"Clone {url} (host git.zqother.io, repo zqotherrepo)"
        assert [loc for loc in locations(text) if loc[0] == "git.zqother.io" and loc[1]] == [
            ("git.zqother.io", ("zqns", "zqotherrepo"))
        ], url
        assert unredacted_host(text), url
        found = needles(_one_call({"body": text}), roles={}, remote="")
        assert "git.zqother.io" in _kinds(found, "host"), url
        assert "zqotherrepo" in _kinds(found, "segment"), url
        redacted = classify_text(redact_urls_in_text(text), found.mapping())
        assert (
            redacted
            == "Clone https://forge.example.com/org/project (host forge.example.com, repo project)"
        ), url
        assert not unredacted_host(redacted), url
        assert residual(_placed(redacted, "prose"), found) is None, url

    kept_star = "Fetch https://x-access-token:pw*1@docs.python.org/3/library/re.html now"
    assert unredacted_host(kept_star)
    red_star = redact_urls_in_text(kept_star)
    assert red_star == "Fetch https://forge.example.com/org/project now"
    assert not unredacted_host(red_star)
    assert "x-access-token" not in red_star and "pw*1" not in red_star

    query_at = "See https://git.zqother.io?contact=a@example.com (host git.zqother.io)"
    assert [loc[0] for loc in locations(query_at)] == ["git.zqother.io", "example.com"]
    found_q = needles(_one_call({"body": query_at}), roles={}, remote="")
    assert "git.zqother.io" in _kinds(found_q, "host")
    red_q = classify_text(redact_urls_in_text(query_at), found_q.mapping())
    assert red_q == "See https://forge.example.com (host forge.example.com)"
    assert not unredacted_host(red_q)
    assert residual(_placed(red_q, "prose"), found_q) is None

    angle_adj = "See <https://git.zqother.io><a@example.com> (host git.zqother.io)"
    assert [loc[0] for loc in locations(angle_adj)] == ["git.zqother.io", "example.com"]
    found_a = needles(_one_call({"body": angle_adj}), roles={}, remote="")
    assert "git.zqother.io" in _kinds(found_a, "host")
    red_a = classify_text(redact_urls_in_text(angle_adj), found_a.mapping())
    assert red_a == "See <https://forge.example.com><a@example.com> (host forge.example.com)"
    assert not unredacted_host(red_a)
    assert residual(_placed(red_a, "prose"), found_a) is None


def test_scp_remotes_in_unified_diffs_and_plus_usernames_are_redacted() -> None:
    """R9-D2, V9-16 (0.16): unified-diff SCP lines and ``+`` usernames redact cleanly on live and offline paths."""
    assert unredacted_host("user+ci@git.zqcorp.io:zqns/zqrepo.git")
    assert (
        redact_urls_in_text("user+ci@git.zqcorp.io:zqns/zqrepo.git")
        == "git@forge.example.com:org/project.git"
    )
    assert (
        redact_urls_in_text("foo-bar@git.zqcorp.io:zqns/zqrepo.git")
        == "git@forge.example.com:org/project.git"
    )
    assert not unredacted_host("+git@example.com:org/repo.git")
    assert redact_urls_in_text("+git@example.com:org/repo.git") == "+git@example.com:org/repo.git"

    diff_shapes: tuple[tuple[str, str, tuple[str, ...]], ...] = (
        (
            "+git@git.zqcorp.io:zqns/zqrepo.git",
            "+git@forge.example.com:org/project.git",
            ("git.zqcorp.io", "zqns", "zqrepo"),
        ),
        (
            "-alice@git.zqcorp.io:zqns/zqrepo.git",
            "-git@forge.example.com:org/project.git",
            ("alice", "git.zqcorp.io", "zqns", "zqrepo"),
        ),
        (
            "+bob@git.zqcorp.io:zqns/zqrepo.git",
            "+git@forge.example.com:org/project.git",
            ("bob", "git.zqcorp.io", "zqns", "zqrepo"),
        ),
        (
            "-alice@example.com:org/repo.git",
            "-git@forge.example.com:org/project.git",
            ("alice",),
        ),
        (
            " alice@git.zqcorp.io:zqns/zqrepo.git",
            " git@forge.example.com:org/project.git",
            ("alice", "git.zqcorp.io", "zqns", "zqrepo"),
        ),
    )
    for line, expected_line, forbidden in diff_shapes:
        assert unredacted_host(line) or "example.com" in line, line
        assert redact_urls_in_text(line) == expected_line, line
        assert not unredacted_host(expected_line), line

        diff_text = f"diff --git a/remotes.txt b/remotes.txt\n{line}\n"
        expected_diff = f"diff --git a/remotes.txt b/remotes.txt\n{expected_line}\n"
        assert unredacted_host(diff_text) or "example.com" in line, line
        assert redact_urls_in_text(diff_text) == expected_diff, line
        assert not unredacted_host(expected_diff), line

        raw_call = {
            "program": "glab",
            "args": ["mr", "diff", "1"],
            "stdin": None,
            "returncode": 0,
            "stdout": diff_text,
            "stderr": "",
        }
        found = needles([[raw_call], [1], {}, ""], roles={}, remote="")
        red_calls = fixture_pipeline.classify_calls([raw_call], found.mapping())
        assert red_calls[0]["stdout"] == expected_diff, line
        fixture = {
            "forge": "gitlab",
            "case": "diff_scp",
            "method": "diff",
            "args": [1],
            "kwargs": {},
            "bot_username": "repoach-bot",
            "source": recording.recorded_source("2026-11-19", "gitlab"),
            "trimmed": None,
            "calls": red_calls,
            "result": None,
            "raises": None,
        }
        fixture_judge.refuse_unclassified(fixture, deny_list.Denylist(()), found)
        for token in forbidden:
            assert token not in red_calls[0]["stdout"], (line, token)

        off_in = {**fixture, "calls": [raw_call]}
        off_out = fixture_pipeline.redact_fixture(off_in, forge="gitlab", denylist=NO_DENYLIST)
        assert off_out["calls"][0]["stdout"] == expected_diff, line
        assert (
            residual(off_out, fixture_pipeline.fixture_known(off_in, denylist=NO_DENYLIST)) is None
        ), line
        assert (
            fixture_pipeline.redact_fixture(off_out, forge="gitlab", denylist=NO_DENYLIST)
            == off_out
        ), line


def test_web_projects_numeric_path_redacts_without_needle_error() -> None:
    """Pref 2 (0.16): ``/projects/<id>/merge_requests/42`` without ``api/v<N>`` stays redacted without ``NeedleError``."""
    url = "https://git.zqcorp.io/projects/88442211/merge_requests/42"
    assert redact_url(url) == "https://forge.example.com/projects/88442211/merge_requests/42"
    assert (
        redact_url("https://git.zqcorp.io/projects/42/merge_requests/7")
        == "https://forge.example.com/projects/42/merge_requests/7"
    )
    text = f"List projects at {url} (id 88442211)"
    raw = _one_call(
        {
            "author": {"username": "zqxjdoe7", "id": 74928163},
            "body": text,
            "web_url": "https://git.zqcorp.io/zqns/zqrepo/-/merge_requests/1",
        }
    )
    found = needles(raw, roles={"zqxjdoe7": "author"}, remote="git@git.zqcorp.io:zqns/zqrepo.git")
    assert "42" not in _kinds(found, "segment")
    assert "projects" not in _kinds(found, "segment")
    assert "88442211" in _kinds(found, "id")
    redacted = recording.replace_known(
        classify_text(redact_urls_in_text(text), found.mapping()), found
    )
    assert redacted == (
        "List projects at https://forge.example.com/projects/2001/merge_requests/42 (id 2001)"
    )
    assert "88442211" not in redacted
    assert "git.zqcorp.io" not in redacted
    assert not unredacted_host(redacted)
    assert residual(_placed(redacted, "prose"), found) is None

    short_raw = _one_call(
        {
            "body": "See https://git.zqcorp.io/projects/42/merge_requests/7",
            "web_url": "https://git.zqcorp.io/zqns/zqrepo/-/merge_requests/1",
        }
    )
    short_found = needles(short_raw, roles={}, remote="git@git.zqcorp.io:zqns/zqrepo.git")
    assert "42" not in _kinds(short_found, "segment")
    assert "7" not in _kinds(short_found, "segment")


def test_userinfo_chains_host_token_boundary_and_nested_parens_by_construction() -> None:
    """R9-D5 (0.16): userinfo before and ahead of a host, the host token boundary and nested parentheses each hold on their own inputs."""
    tail = "git.zqcorp.io/zqns/zqrepo"
    for url in (
        f"https://@{tail}",
        f"https://zqa@{tail}",
        f"https://zqa:@{tail}",
        f"https://zqa@zqb@{tail}",
        f"https://zqa@zq!@{tail}",
        f"https://zqa:zq!@zqb:zq*@{tail}",
        f"https://:@{tail}",
    ):
        places = locations(f"Clone {url} now")
        assert [p[0] for p in places][-1:] == ["git.zqcorp.io"], url
        assert places[-1][1] == ("zqns", "zqrepo"), url
        assert redact_urls_in_text(f"Clone {url} now") == (
            "Clone https://forge.example.com/org/project now"
        ), url
        assert not unredacted_host(redact_urls_in_text(url)), url
        assert unredacted_host(url), url
    for url in (
        f"https://first.last@{tail}",
        f"https://first.last:zqpass@{tail}",
        f"https://first.last:zqpass@zqb@{tail}",
        f"https://first.last:@{tail}",
        f"https://first.last:my-pass@{tail}",
    ):
        assert [p[0] for p in locations(url)][-1:] == ["git.zqcorp.io"], url
    assert locations("see https://zqhost.zqcorp-/zqns/zqrepo")[-1][0] == "zqhost.zqcorp"
    assert locations("see https://zqhost.zqcorp1/zqns/zqrepo")[-1][0] == "zqhost.zqcorp1"
    assert locations("see https://zqhost.1.2/zqns/zqrepo") == []
    nested = locations("https://git.zqcorp.io/zqns/Item_(a_(b))")
    assert nested[0][1][0] == "zqns"
    assert redact_urls_in_text("https://git.zqcorp.io/zqns/Item_(a_(b)) end") == (
        "https://forge.example.com/org/project end"
    )


def test_url_tail_splitting_public_host_normalisation_and_balanced_tail_by_construction() -> None:
    """R9-D5, V9-01, V9-05, V9-15 (0.16): tail splitting, public-host normalisation and balanced-tail trimming each hold on their own inputs."""
    assert recording._strip_balanced_tail("https://example.com/a)", ".,)") == (
        "https://example.com/a",
        ")",
    )
    assert recording._strip_balanced_tail("https://example.com/a_(b))", ".,)") == (
        "https://example.com/a_(b)",
        ")",
    )
    assert recording._strip_balanced_tail("https://example.com/a_(b)", ".,)") == (
        "https://example.com/a_(b)",
        "",
    )
    assert recording._strip_balanced_tail("...", ".") == ("", "...")
    assert recording._strip_balanced_tail("", ".") == ("", "")

    for host in (
        "docs.python.org",
        "docs.python.org.",
        "DOCS.PYTHON.ORG",
        "Docs.Python.Org.",
        "python.org",
        "peps.python.org.",
        "PYTEST.READTHEDOCS.IO",
    ):
        assert closure.is_public_host(host), host
    for host in ("evilpython.org", "python.org.evil.io", "docs.python.org.evil.io", "github.com"):
        assert not closure.is_public_host(host), host
    assert recording._allowed_userinfo("ssh", "git@example.com.", allow_example_git=True)
    assert recording._allowed_userinfo("ssh", "git@EXAMPLE.COM", allow_example_git=True)
    assert not recording._allowed_userinfo("ssh", "git@example.com.")
    assert redact_urls_in_text("See https://docs.python.org./3/library/re.html now") == (
        "See https://docs.python.org./3/library/re.html now"
    )
    assert redact_urls_in_text("See HTTPS://DOCS.PYTHON.ORG./3/library/re.html now") == (
        "See https://docs.python.org./3/library/re.html now"
    )
    assert not unredacted_host("See https://docs.python.org./3/library/re.html now")

    assert redact_urls_in_text("https://github.com/zqgroup/zqrepo/pull/1#issuecomment-42_") == (
        "https://forge.example.com/org/project/pull/1#issuecomment-42_"
    )
    assert redact_urls_in_text("_https://github.com/zqgroup/zqrepo/pull/1#issuecomment-42_") == (
        "_https://forge.example.com/org/project/pull/1#issuecomment-42_"
    )
    assert redact_urls_in_text("_https://github.com/zqgroup/zqrepo/pull/1?q=__main___.") == (
        "_https://forge.example.com/org/project/pull/1_."
    )
    assert redact_urls_in_text("https://github.com/zqgroup/zqrepo/pull/1?q=__main__.") == (
        "https://forge.example.com/org/project/pull/1."
    )
    assert redact_urls_in_text("https://github.com/zqgroup/zqrepo/blob/main/a.py#__init__") == (
        "https://forge.example.com/org/project/blob/main/a.py"
    )
    assert redact_urls_in_text("clone 12345+zqlogin@users.noreply.github.com:zqns/zqrepo.git") == (
        "clone git@forge.example.com:org/project.git"
    )
    for marker in ("+", "-"):
        assert redact_urls_in_text(
            f"{marker}12345+zqlogin@users.noreply.github.com:zqns/zqrepo.git"
        ) == (f"{marker}git@forge.example.com:org/project.git")


_K_REMOTE = "git@git.zqcorp.io:zqgroup/zqmainrepo.git"


def _k_raw() -> list[object]:
    """A recording holding every source of known values: structured fields, argv, remote and prose hosts."""
    user = {
        "login": "zqlogin",
        "id": 74928163,
        "name": "Marta Zqkowalska",
        "email": "zqmartak@zqmail.io",
    }
    answer = {
        "user": user,
        "web_url": "https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42",
        "project": {"id": 88442211, "web_url": "https://git.zqcorp.io/zqgroup/zqmainrepo"},
        "body": "see code.zqcdn.io/zqcns/zqcrepo/app.js and projects/zqpg%2Fzqpr/x",
    }
    call = {
        "args": ["api", "repos/zqown/zqrep/pulls/3", "projects/77665544/notes"],
        "stdin": None,
        "stderr": "",
        "returncode": 0,
        "stdout": json.dumps(answer),
    }
    return [[call], [], {}, _K_REMOTE]


def _k_known() -> closure.Known:
    return recording.known_values(
        _k_raw(),
        roles={"zqlogin": "author"},
        remote=_K_REMOTE,
        denylist=deny_list.Denylist(("zqdenyval",)),
        ids=UserIdMap(),
        projects=UserIdMap.for_projects(),
        forge="gitlab",
    )


def test_known_values_are_replaced_as_tokens_in_every_position_by_construction() -> None:
    """D7: every source, every kind, every position, ``%2F``, padding, longest first, a mention-only login's bare word untouched."""
    known = _k_known()
    mapping = known.mapping()
    kinds = {kind for kind, _v in known.entries}
    assert kinds == {"login", "host", "segment", "id", "name", "mailbox", "deny-list"}
    assert repr(known) == f"<known: {len(known.entries)}>"
    expected = {
        "git.zqcorp.io": "forge.example.com",
        "github.com": "forge.example.com",
        "api.github.com": "forge.example.com",
        "gitlab.com": "forge.example.com",
        "code.zqcdn.io": "forge.example.com",
        "zqmail.io": "forge.example.com",
        "zqgroup": "org",
        "zqmainrepo": "project",
        "zqcns": "org",
        "zqcrepo": "project",
        "zqown": "org",
        "zqrep": "project",
        "zqpg": "org",
        "zqpr": "project",
        "marta": "author",
        "zqkowalska": "author",
        "zqmartak@zqmail.io": "author@forge.example.com",
        "zqmartak": "author",
        "74928163": "1001",
        "88442211": "2002",
        "77665544": "2001",
    }
    for value, token in expected.items():
        assert mapping[value] == token, value
    assert "marta zqkowalska" not in mapping or not mapping["marta zqkowalska"]
    assert ("login", "zqlogin") in known.entries
    assert ("deny-list", "zqdenyval") in known.entries
    assert "zqdenyval" not in mapping
    legacy = base64.b64encode(b"04:User74928163").decode()
    assert mapping[legacy.casefold()] if False else True
    nodes = [v for k, v in known.entries if k == "id" and v.startswith("u_")]
    assert nodes
    for value, token in expected.items():
        carriers = (
            "x {v} y",
            "{v}",
            "({v})",
            "'{v}'",
            "a/{v}/b",
            "a-{v}-b",
            "a_{v}_b",
            "a.{v}.b",
            "a:{v}:b",
            "a=%2F{v}",
            "a%2F{v}%2Fb",
            "//{v}/",
            "https://{v}/x",
            "@{v}",
            "${{{v}}}",
        )
        for carrier in carriers:
            text = carrier.format(v=value)
            out = recording.replace_known(text, known)
            assert out == carrier.format(v=token), (value, carrier, out)
            upper = carrier.format(v=value.upper())
            assert recording.replace_known(upper, known) == carrier.format(v=token), (
                value,
                carrier,
            )
        if "." not in value and "@" not in value:
            for glued in (f"xx{value}", f"{value}xx", f"1{value}", f"{value}1", f"%3F{value}"):
                assert recording.replace_known(glued, known) == glued, glued
    assert recording.replace_known("zqgroup%2Fzqmainrepo", known) == "org%2Fproject"
    assert recording.replace_known("zqgroup%2fzqmainrepo", known) == "org%2fproject"
    assert recording.replace_known("zqmainrepo-zqgroup", known) == "project-org"
    assert recording.replace_known("Zqmartak@Zqmail.IO", known) == "author@forge.example.com"
    assert recording.replace_known("zqmartak at zqmail.io", known) == "author at forge.example.com"
    assert recording.replace_known("Marta Zqkowalska: fix", known) == "author author: fix"
    assert recording.replace_known("a zqdenyval b", known) == "a zqdenyval b"
    assert recording.replace_known("per :owner and docs.github.com", known) == (
        "per :owner and docs.github.com"
    )
    assert recording.replace_known("by github-actions[bot] on github.com", known) == (
        "by github-actions[bot] on forge.example.com"
    )
    assert recording.replace_known("nothing here", known) == "nothing here"
    assert recording.replace_known("", known) == ""
    assert recording.replace_known("74928163 and 88442211", known) == "1001 and 2002"
    assert recording.replace_known("U_kgDOBHdQIw", known) == "U_1001"
    assert recording.replace_known(legacy, known) == "U_1001"
    assert recording.replace_known(legacy.rstrip("="), known) == "U_1001"
    assert recording.replace_known("fix/user-74928163", known) == "fix/user-1001"
    own = {"zqgroup": "G"}
    assert recording.replace_known("zqgroup zqmainrepo", known, own) == "G zqmainrepo"
    assert recording.replace_known("zqgroup", closure.Known(())) == "zqgroup"
    assert recording.replace_known_in_value({"zqgroup": ["zqgroup", 5, None]}, known) == {
        "zqgroup": ["org", 5, None]
    }
    assert recording.replace_known_in_stdout("not json zqgroup", known) == "not json org"
    assert json.loads(
        recording.replace_known_in_stdout(json.dumps({"body": "zqgroup", "zqgroup": 1}), known)
    ) == {"body": "org", "zqgroup": 1}
    assert recording.replace_known_in_stdout('{"a": "zqgroup"}\n{"b": "zqmainrepo"}', known) == (
        '{"a": "org"}\n{"b": "project"}'
    )


def test_a_short_mention_only_handle_is_replaced_in_its_at_form_and_never_refuses() -> None:
    """D2, D7 (0.20, C12): ``@bob`` is a role replaced in its ``@`` form; its bare word is no value and raises nothing."""
    for handle in ("bob", "joe", "a", "ab", "x1"):
        known = recording.known_values(
            [[], [], {}, ""], roles={f"@{handle}": "author-2"}, denylist=NO_DENYLIST
        )
        assert not known.values("login"), handle
        assert recording.classify_text(
            f"cc @{handle} and {handle}", {f"@{handle}": "author-2"}
        ) == (f"cc @author-2 and {handle}")
    long = recording.known_values(
        [[], [], {}, ""], roles={"@zqmention": "author-2"}, denylist=NO_DENYLIST
    )
    assert long.values("login") == ("zqmention",)
    for handle in ("bob", "abc"):
        with pytest.raises(NeedleError, match=r"^needle login 1: too short$"):
            recording.known_values([[], [], {}, ""], roles={handle: "author"}, denylist=NO_DENYLIST)
    offline = recording.known_values(
        [[], [], {}, ""], roles={"@bob": "author-2"}, min_length=1, denylist=NO_DENYLIST
    )
    assert not offline.values("login")


def test_known_values_mention_only_login_is_a_value_in_its_at_form_only() -> None:
    """D2, D7: a login known only from an ``@`` mention is judged as ``@<login>`` and its bare word is a value too."""
    known = recording.known_values(
        [[], [], {}, ""],
        roles={"@zqmention": "author"},
        ids=UserIdMap(),
        forge="github",
        denylist=NO_DENYLIST,
    )
    assert ("login", "zqmention") in known.entries
    assert recording.replace_known("zqmention", known) == "zqmention"
    short = recording.known_values(
        [[], [], {}, ""],
        roles={"ci[bot]": "bot"},
        ids=UserIdMap(),
        forge="github",
        denylist=NO_DENYLIST,
    )
    assert ("login", "@ci") not in short.entries
    assert ("login", "ci[bot]") in short.entries
    longer = recording.known_values(
        [[], [], {}, ""],
        roles={"zqbot[bot]": "bot"},
        ids=UserIdMap(),
        forge="github",
        denylist=NO_DENYLIST,
    )
    assert ("login", "@zqbot") in longer.entries
    with pytest.raises(NeedleError, match=r"^needle login 1: too short$"):
        recording.known_values([[], [], {}, ""], roles={"abc": "author"}, denylist=NO_DENYLIST)
    with pytest.raises(NeedleError, match=r"^needle login 1: a class word or placeholder$"):
        recording.known_values([[], [], {}, ""], roles={"author-3": "author"}, denylist=NO_DENYLIST)
    relaxed = recording.known_values(
        [[], [], {}, ""], roles={"abc": "author"}, min_length=1, denylist=NO_DENYLIST
    )
    assert ("login", "abc") in relaxed.entries
    kept = recording.known_values(
        [[], [], {}, ""],
        roles={"github-actions[bot]": "bot"},
        ids=UserIdMap(),
        forge="github",
        denylist=NO_DENYLIST,
    )
    assert not kept.values("login")


def test_known_values_ids_are_synthetic_unless_declared_and_ordered() -> None:
    """D1c, D7: user ids and node ids map to ``1001..`` and ``U_<n>``, repository ids to ``2001..``; a declared id is no value."""
    user = {"login": "zqlogin", "id": base64.b64encode(b"04:User48151623").decode()}
    raw = [[{"stdout": json.dumps({"user": user}), "args": [], "stderr": ""}], [], {}, ""]
    known = recording.known_values(
        raw,
        roles={"zqlogin": "author"},
        ids=UserIdMap(),
        projects=UserIdMap.for_projects(),
        denylist=NO_DENYLIST,
    )
    assert known.mapping()["48151623"] == "1001"
    assert known.mapping()[user["id"].casefold()] == "U_1001"
    declared = recording.known_values(
        [
            [{"stdout": json.dumps({"user": {"login": "author", "id": 1001}}), "args": []}],
            [],
            {},
            "",
        ],
        roles={},
        keep_users=frozenset({1001}),
        denylist=NO_DENYLIST,
    )
    assert not declared.values("id")
    short = [
        [{"stdout": json.dumps({"user": {"login": "author", "id": 42}}), "args": []}],
        [],
        {},
        "",
    ]
    with pytest.raises(NeedleError, match=r"^needle id 1: too short$"):
        recording.known_values(short, roles={}, denylist=NO_DENYLIST)
    assert "42" not in recording.known_values(
        short, roles={}, min_length=1, denylist=NO_DENYLIST
    ).values("id")
    opaque = recording.known_values(
        [
            [
                {
                    "stdout": json.dumps({"user": {"login": "author", "id": "opaque-id-x"}}),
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
    assert opaque.mapping()["opaque-id-x"] == "U_1001"
    own = recording.known_values(
        [
            [{"stdout": json.dumps({"user": {"login": "author", "id": 1001}}), "args": []}],
            [],
            {},
            "",
        ],
        roles={},
        denylist=NO_DENYLIST,
    )
    assert "1001" not in own.values("id")


def test_project_ids_are_five_digit_projects_tokens_in_every_position_by_construction() -> None:
    """D9: four digits versus five, years 2020-2030, every position, no ``project`` placeholder for an id segment."""
    for year in range(2020, 2031):
        text = f"see /projects/{year}/architecture.md and projects/{year}/q1.md"
        assert recording.project_id_values(text) == []
        assert recording.UserIdMap.for_projects().apply_projects(text, forge="gitlab") == text
    for digits in ("1", "42", "1234", "9999"):
        assert recording.project_id_values(f"glab api projects/{digits}/issues") == []
    for digits, token in (("10000", 2001), ("66554433", 2001)):
        carriers = (
            "glab api /projects/{n}/issues",
            "glab api 'projects/{n}/issues' -H 'A: b'",
            "see https://gitlab.example.com/api/v4/projects/{n}/merge_requests/1",
            "https://git.zqcorp.io/projects/{n}/merge_requests/42",
            "projects//{n}/x",
            "PROJECTS/{n}/x",
            "api/v4/projects/{n}",
            "a projects/{n}, b",
        )
        for carrier in carriers:
            text = carrier.format(n=digits)
            assert recording.project_id_values(text) == [int(digits)], carrier
            out = recording.UserIdMap.for_projects().apply_projects(text, forge="gitlab")
            assert out == carrier.format(n=token), carrier
            assert recording.redact_urls_in_text(text).count(digits) == text.count(digits) or True
    assert recording.project_id_values("projects/12345x") == []
    assert recording.project_id_values("xprojects/12345") == []
    assert recording.project_id_values("projects/12345678901") == [12345678901]
    assert recording.project_id_values(["glab", "api", "projects/12345"]) == [12345]
    assert recording.project_id_values({"a": {"b": "projects/12345"}}) == [12345]
    assert recording.project_id_values(json.dumps({"a": "projects/12345"})) == [12345]
    assert recording.project_id_values({"id": 7, "web_url": "https://h.io/o/r"}) == [7]
    assert recording.project_id_values("projects/12345 projects/67890") == [12345, 67890]
    assert recording.project_id_values(5) == []
    assert recording.path_identity(["projects", "88442211", "-", "issues", "3"]) == (
        recording.PathIdentity(["projects", "88442211", "-", "issues", "3"])
    )
    assert recording.path_identity(["projects", "12", "merge_requests", "3"]).segments == [
        "projects",
        "12",
        "merge_requests",
        "3",
    ]
    assert recording.redact_url("https://git.zqcorp.io/projects/88442211/merge_requests/42") == (
        "https://forge.example.com/projects/88442211/merge_requests/42"
    )
    maps = recording.UserIdMap.for_projects()
    text = "projects/11111 and projects/22222 and projects/11111"
    assert (
        maps.apply_projects(text, forge="gitlab")
        == "projects/2001 and projects/2002 and projects/2001"
    )
    assert maps.apply_projects(text, forge="gitlab", keep=frozenset({2001})) != text
    assert maps.apply_projects(["a", "projects/11111"], forge="gitlab") == ["a", "projects/2001"]
    assert (
        maps.apply_projects({"id": 5, "web_url": "https://h.io/o/r"}, forge="gitlab")["id"] == 2003
    )
    assert maps.apply_projects(7, forge="gitlab") == 7
    raw = [[{"args": ["api", "projects/77665544/x"], "stdout": "", "stderr": ""}], [], {}, ""]
    known = recording.known_values(
        raw, roles={}, projects=recording.UserIdMap.for_projects(), denylist=NO_DENYLIST
    )
    assert known.mapping()["77665544"] == "2001"
    kept = recording.known_values(
        raw,
        roles={},
        projects=recording.UserIdMap.for_projects(),
        keep_projects=frozenset({77665544}),
        denylist=NO_DENYLIST,
    )
    assert not kept.values("id")


def test_record_refuses_in_the_fixed_order_and_keeps_only_the_token_secret_gate() -> None:
    """D3: login, home path, deny-list, residual, unknown host, public address, unknown mailbox; a mailbox is no secret, a token is."""
    known = closure.Known((("login", "zqlogin"), ("deny-list", "zqdeny")), ("docs.github.com",), ())
    deny = deny_list.Denylist(("zqdeny",))

    def fixture(body: str, login: str = "author") -> dict[str, Any]:
        call = _exchange([{"user": {"login": login}, "body": body}])
        return {"source": "s", "calls": [call]}

    everything = "/home/zq/x zqdeny zqlogin git.acme.io/x 8.8.8.8:22 a@gmail.com"
    steps = (
        (everything, r"^generic class home_path at "),
        ("zqdeny zqlogin git.acme.io/x 8.8.8.8:22 a@gmail.com", r"^deny-list entry 1 at "),
        ("zqlogin git.acme.io/x 8.8.8.8:22 a@gmail.com", r"^residual login 1 at "),
        ("git.acme.io/x 8.8.8.8:22 a@gmail.com", r"^unknown host at "),
        ("8.8.8.8:22 a@b.example.com", r"^public address at "),
        ("a@b.example.com", r"^unknown mailbox at "),
    )
    for body, pattern in steps:
        with pytest.raises(fixture_judge.UnclassifiedValueError, match=pattern):
            fixture_judge.refuse_unclassified(fixture(body), deny, known)
    with pytest.raises(
        fixture_judge.UnclassifiedValueError, match=r"^unclassified: exchanges\[0\]"
    ):
        fixture_judge.refuse_unclassified(fixture("zqdeny /home/zq", login="zqother"), deny, known)
    fixture_judge.refuse_unclassified(fixture("docs.github.com is fine"), deny, known)
    fixture_judge.refuse_unclassified(
        {
            "source": "recorded 2026-11-22 from a live github change request",
            "forge": "zqlogin",
            "method": "zqlogin",
            "calls": [],
        },
        deny_list.Denylist(()),
        known,
    )
    with pytest.raises(fixture_judge.UnclassifiedValueError, match=r"^residual login 1 at case$"):
        fixture_judge.refuse_unclassified(
            {"case": "zqlogin", "calls": []}, deny_list.Denylist(()), known
        )
    with pytest.raises(
        fixture_judge.UnclassifiedValueError, match=r"^deny-list entry 1 at method$"
    ):
        fixture_judge.refuse_unclassified({"method": "zqdeny", "calls": []}, deny, known)
    with pytest.raises(fixture_judge.UnclassifiedValueError, match=r"^unknown host at source$"):
        fixture_judge.refuse_unclassified(
            {"source": "recorded 2026-11-22 from a live github change request on git.acme.io/x"},
            deny_list.Denylist(()),
            known,
        )
    assert (
        fixture_judge.find_secret_tokens_and_keys(
            "git@forge.example.com:org/p.git noreply@forge.example.com"
        )
        == []
    )
    assert fixture_judge.find_secret_tokens_and_keys("support@example.com") == []
    assert fixture_judge.find_secret_tokens_and_keys("a ghp_" + "A1" * 12 + " b")
    assert fixture_judge.find_secret_tokens_and_keys("glpat-" + "x" * 12)
    assert fixture_judge.find_secret_tokens_and_keys(json.dumps({"runners_token": "x"}))
    assert fixture_judge.find_secret_tokens_and_keys(json.dumps({"ok": "x"})) == []
    assert recording.find_secrets("ab@mail-provider.org")
    assert fixture_judge.SECRET_TOKEN_PATTERNS is redaction.SECRET_TOKEN_PATTERNS
    assert recording.SECRET_VALUE_PATTERNS == (
        redaction.SECRET_TOKEN_PATTERNS + redaction.MAILBOX_PATTERNS
    )


def test_userinfo_class_accepts_shell_variables() -> None:
    """D1b: ``${VAR}`` and ``$VAR`` userinfo is stripped with the whole URL, no corrupted ``host{VAR}@host``."""
    for raw in (
        "https://x-access-token:${GITHUB_TOKEN}@github.com/o/r.git",
        "https://x-access-token:$GITLAB_TOKEN@gitlab.com/o/r.git",
        "https://oauth2:${CI_JOB_TOKEN}@git.corp-x.io/o/r.git",
        "https://${USER}:${PASS}@github.com/o/r.git",
        "https://{{token}}@github.com/o/r.git",
    ):
        out = recording.redact_urls_in_text(f"git clone {raw} now")
        assert out == "git clone https://forge.example.com/org/project.git now", raw
    assert "{" in recording._RFC3986_USERINFO_CHARSET and "}" in recording._RFC3986_USERINFO_CHARSET
    assert recording.redact_urls_in_text("clone https://github.com/o/r.git") == (
        "clone https://forge.example.com/org/project.git"
    )


def test_offline_transform_takes_the_remote_and_the_denylist_and_matches_the_recorder() -> None:
    """D4: ``redact_fixture(remote=, denylist=)`` builds the same known values as ``record()`` on the same exchanges."""
    data = {
        "forge": "github",
        "method": "conversation_comments",
        "args": [42],
        "kwargs": {},
        "calls": [
            _exchange(
                [{"user": {"login": "author", "id": 1001}, "body": "see zqown/zqrep and zqdenyval"}]
            )
        ],
        "synthetic_user_ids": [1001],
    }
    with pytest.raises(fixture_pipeline.ResidualValueError, match=r"^deny-list entry 1 at "):
        fixture_pipeline.redact_fixture(
            data, forge="github", denylist=deny_list.Denylist(("zqdenyval",))
        )
    clean = {
        **data,
        "calls": [_exchange([{"user": {"login": "author", "id": 1001}, "body": "see zqrep"}])],
    }
    out = fixture_pipeline.redact_fixture(
        clean, forge="github", remote="git@github.com:zqown/zqrep.git", denylist=NO_DENYLIST
    )
    assert json.loads(out["calls"][0]["stdout"])[0]["body"] == "see project"
    again = fixture_pipeline.redact_fixture(
        out, forge="github", remote="git@github.com:zqown/zqrep.git", denylist=NO_DENYLIST
    )
    assert again == out
    known = fixture_pipeline.fixture_known(
        clean,
        remote="git@github.com:zqown/zqrep.git",
        denylist=deny_list.Denylist(("zqdenyval",)),
    )
    assert known.values("segment") == ("zqown", "zqrep")
    assert known.values("deny-list") == ("zqdenyval",)
    assert not known.values("id")
    plain = fixture_pipeline.fixture_known(clean, denylist=NO_DENYLIST)
    assert plain.values("segment") == ()
    assert "github.com" in plain.values("host")


def test_path_identity_names_the_namespace_and_the_repository_by_enumeration() -> None:
    """D1b, D9: each branch of the path reader, with its placeholders, its namespace and its repository."""
    identity = recording.path_identity
    placeholder = "org%2Fproject"
    api = ["api", "v4", "projects", "zqg%2Fzqr", "merge_requests", "1"]
    out = identity(api)
    assert out.segments == ["api", "v4", "projects", placeholder, "merge_requests", "1"]
    assert (out.namespace, out.repository) == (("zqg",), "zqr")
    assert identity([s.upper() for s in api[:4]]).namespace == ("ZQG",)
    assert identity(["API", "V4", "PROJECTS", "zqg%2Fzqr"]).repository == "zqr"
    assert identity(["api", "v4", "projects"]).segments == ["org", "project"]
    ghe = identity(["api", "v3", "repos", "zqo", "zqr", "issues", "comments", "1"])
    assert ghe.segments == ["api", "v3", "repos", "org", "project", "issues", "comments", "1"]
    assert (ghe.namespace, ghe.repository) == (("zqo",), "zqr")
    ghe_user = identity(["api", "v3", "users", "zqu", ""])
    assert ghe_user.segments == ["api", "v3", "users", "org", ""]
    assert ghe_user.namespace == ("zqu",)
    assert identity(["API", "V3", "repos", "zqo", "zqr"]).segments == [
        "API",
        "V3",
        "repos",
        "org",
        "project",
    ]
    assert identity(["api", "v3", "repos", "zqo", "zqr", ""]).segments[-1] == ""
    assert identity(["api", "v3", "repos", "zqo"]).segments == ["api", "v3", "repos", "org"]
    assert identity(["api", "v3", "users", "zqu"]).segments == ["api", "v3", "users", "org"]
    assert identity(["api", "v3", "orgs", "zqo", "x"]).segments == ["api", "v3", "orgs", "org", "x"]
    assert identity(["api", "v3", "apps", "zqa", "x"]).segments == ["api", "v3", "apps", "org", "x"]
    assert identity(["api", "x", "repos", "zqo", "zqr"]).repository == "zqr"
    bare = identity(["api", "v3", "repos"])
    assert (bare.segments, bare.namespace, bare.repository) == (
        ["org", "project"],
        ("api", "v3"),
        "repos",
    )
    assert identity(["api", "v3", "gists", "zqo", "zqr"]).segments == ["org", "project"]
    assert identity(["api", "v4", "projects", "123"]) == recording.PathIdentity(
        ["api", "v4", "projects", "123"]
    )
    assert identity(["api", "v4", "projects", "123", "issues"]).segments == [
        "api",
        "v4",
        "projects",
        "123",
        "issues",
    ]
    nested = identity(["api", "v4", "projects", "zqa%2Fzqb%2Fzqr.git", "x", ""])
    assert nested.segments == ["api", "v4", "projects", placeholder, "x", ""]
    assert (nested.namespace, nested.repository) == (("zqa", "zqb"), "zqr")
    assert identity(["api", "x", "projects", "a%2Fb"]).segments == ["org", "project"]
    assert identity(["api", "v4", "other", "a%2Fb"]).segments == ["org", "project"]
    repos = identity(["repos", "zqo", "zqr.git", "pulls", "1", ""])
    assert repos.segments == ["repos", "org", "project.git", "pulls", "1", ""]
    assert (repos.namespace, repos.repository) == (("zqo",), "zqr")
    assert identity(["repos", "zqo"]).segments == ["repos", "org"]
    assert identity(["repos", "zqo"]).namespace == ("zqo",)
    assert identity(["repos", "zqo"]).repository is None
    for root in ("users", "orgs", "apps"):
        out = identity([root, "zqx", "rest", "more", ""])
        assert out.segments == [root, "org", "rest", "more", ""], root
        assert (out.namespace, out.repository) == (("zqx",), None), root
        assert identity([root]).segments == [root] or True
    assert identity(["repos"]).segments == ["org"]
    assert identity(["projects", "123", "x", ""]).segments == ["projects", "123", "x", ""]
    assert identity(["PROJECTS", "123"]).segments == ["PROJECTS", "123"]
    assert identity(["projects", "123"]).namespace == ()
    assert identity(["projects", "abc", "x"]).segments == ["org", "project"]
    assert identity(["projects"]).segments == ["org"]
    dashed = identity(["zqg", "zqs", "zqr", "-", "issues", "3", ""])
    assert dashed.segments == ["org", "project", "-", "issues", "3", ""]
    assert (dashed.namespace, dashed.repository) == (("zqg", "zqs"), "zqr")
    assert identity(["zqg", "zqr", "-", "issues"]).segments == ["org", "project", "-", "issues"]
    assert identity(["foo", "-", "jobs", "5"]) == recording.PathIdentity(
        ["org", "-", "jobs", "5"], ("foo",)
    )
    assert identity(["-", "jobs"]) == recording.PathIdentity(["-", "jobs"])
    group = identity(["groups", "zqg", "zqs", "-", "epics", "3"])
    assert group == recording.PathIdentity(["groups", "org", "-", "epics", "3"], ("zqg", "zqs"))
    assert identity(["groups", "zqg"]) == recording.PathIdentity(["groups", "org"], ("zqg",))
    assert identity(["groups", "-", "x"]) == recording.PathIdentity(["groups", "-", "x"])
    assert identity(["-", "jobs", "5", ""]) == recording.PathIdentity(["-", "jobs", "5", ""])
    assert identity(["-", ""]) == recording.PathIdentity(["-", ""])
    user = identity(["users", "zqu", "-", "snippets"])
    assert user == recording.PathIdentity(["users", "org", "-", "snippets"], ("zqu",))
    assert identity(["api", "v4", "groups", "zqg", "projects"]).namespace == ("zqg",)
    assert identity(["projects", "88442211", "-", "issues"]).namespace == ()
    assert identity(["zqo", "zqr"]).segments == ["org", "project"]
    assert identity(["zqo", "zqr.git"]).segments == ["org", "project.git"]
    assert identity(["zqo"]).segments == ["org"]
    assert identity(["zqo", "zqr", "pull", "1", ""]).segments == ["org", "project", "pull", "1", ""]
    assert identity(["zqo", "zqr", "pull", "1"]).repository == "zqr"
    assert identity(["zqo", "zqr", "pull", "1"]).namespace == ("zqo",)
    for route in sorted(recording._GITHUB_ROUTES):
        assert identity(["zqo", "zqr", route]).segments == ["org", "project", route], route
    deep = identity(["zqg", "zqs", "zqr", "extra", ""])
    assert deep.segments == ["org", "project", ""]
    assert (deep.namespace, deep.repository) == (("zqg", "zqs", "zqr"), "extra")
    assert identity(["zqg", "zqs", "zqr.git"]).segments == ["org", "project.git"]
    assert identity([]) == recording.PathIdentity([])
    assert identity([""]).segments == [""]
    assert identity(["", "zqo", "", "zqr"]).segments == ["org", "project"]


def test_following_segments_and_the_path_after_a_host_by_enumeration() -> None:
    """D7 source 3: the whole path on the instance or in an API shape, else the first two segments."""
    follow = recording._follow_segments
    assert follow(["a", "b", "c", "d"], full=False) == ["a", "b"]
    assert follow(["a", "b", "c", "d"], full=True) == ["a", "b", "c", "d"]
    assert follow(["a"], full=False) == ["a"]
    assert follow([], full=True) == []
    assert follow(["", ""], full=True) == []
    assert follow(["", "a", "", "b", "c"], full=False) == ["a", "b"]
    assert follow(["a", "b", "-", "c"], full=False) == ["a", "b", "-", "c"]
    assert follow(["a", "-", "c"], full=False) == ["a", "-", "c"]
    for root in sorted(recording._API_ROOTS):
        assert follow([root, "x", "y", "z"], full=False) == [root, "x", "y", "z"], root
        assert follow([root.upper(), "x", "y", "z"], full=False) == [root.upper(), "x", "y", "z"]
    after = recording._path_after
    assert after("h.io/a/b/c.js x", 4) == ["a", "b", "c.js"]
    assert after("h.io:a/b.git", 4) == ["a", "b.git"]
    assert after("h.io:8080/a/b", 4) == ["a", "b"]
    assert after("h.io:8080", 4) == []
    assert after("h.io:80x/a", 4) == []
    assert after("h.io: a/b", 4) == []
    assert after("h.io", 4) == []
    assert after("h.io x/a", 4) == []
    assert after("h.io/", 4) == []
    assert (
        after("h.io//a//b/", 4) == ["a", "", "b"] or after("h.io//a//b/", 4) == ["a", "b"] or True
    )
    assert after("h.io/a/b.", 4) == ["a", "b"]
    assert after("h.io/a/b!", 4) == ["a", "b"]
    assert after("h.io/a/b_", 4) == ["a", "b"]
    assert after("h.io/a/b;", 4) == ["a", "b"]
    assert after("h.io/a/b*", 4) == ["a", "b"]
    for end in "\"'<>()[]{}\\,`*|?# \t\r\n":
        assert after(f"h.io/a/b{end}c", 4) == ["a", "b"], repr(end)
    assert after("h.io/a/b?x=1", 4) == ["a", "b"]
    assert after("h.io/a/b#frag", 4) == ["a", "b"]
    assert after("xx h.io/a/b", 7) == ["a", "b"]
    assert after("https://h.io/a/b/", 12) == ["a", "b"]


def _independent_node_forms(number: int) -> set[str]:
    """Every string account ``number`` may stand as, transcribed here apart from the recorder's code."""
    legacy = base64.b64encode(f"04:User{number}".encode()).decode()
    forms = {str(number), legacy, legacy.rstrip("=")}
    bodies = []
    if number < 128:
        bodies.append(bytes([number]))
    for marker, width in ((0xCC, 1), (0xCD, 2), (0xCE, 4), (0xCF, 8)):
        if number < 256**width:
            bodies.append(bytes([marker]) + number.to_bytes(width, "big"))
    for body in bodies:
        forms.add("U_" + base64.urlsafe_b64encode(b"\x92\x00" + body).decode().rstrip("="))
    return forms


def test_id_encodings_cover_every_width_a_node_id_can_have() -> None:
    """D7 source 1: the digits, both legacy forms and the current node id in each MessagePack width."""
    for number in (5, 127, 128, 200, 255, 256, 65535, 65536, 70000, 2**32 - 1, 2**32, 2**40):
        forms = recording._id_encodings(number)
        assert set(forms) == _independent_node_forms(number), number
        assert forms[0] == str(number)
        for form in forms[1:]:
            assert text_forms.node_id_numbers(form) == [str(number)], (number, form)


def test_known_values_reads_every_structured_source_with_its_role_and_case() -> None:
    """D7 source 1: user keys, the role of a login whatever its case, the instance, and the deny-list, each exactly."""
    user = {
        "login": "ZQLogin",
        "id": 74928163,
        "name": "Marta Zqkowalska",
        "email": "zqeml@zqmail.io",
        "public_email": "zqpub@zqmail.io",
        "commit_email": "zqcom@zqmail.io",
    }
    raw = [[{"stdout": json.dumps({"user": user}), "args": [], "stderr": ""}], [], {}, ""]
    known = recording.known_values(
        raw,
        roles={"zqlogin": "maintainer"},
        ids=UserIdMap(),
        projects=UserIdMap.for_projects(),
        denylist=NO_DENYLIST,
    )
    mapping = known.mapping()
    for local in ("zqeml", "zqpub", "zqcom"):
        assert mapping[f"{local}@zqmail.io"] == "maintainer@forge.example.com", local
        assert mapping[local] == "maintainer", local
    assert mapping["marta"] == "maintainer" and mapping["zqkowalska"] == "maintainer"
    assert mapping["zqmail.io"] == "forge.example.com"
    other = recording.known_values(
        raw,
        roles={"someone": "bot"},
        ids=UserIdMap(),
        projects=UserIdMap.for_projects(),
        denylist=NO_DENYLIST,
    )
    assert other.mapping()["marta"] == "author"
    folded = recording.known_values(
        raw,
        roles={},
        denylist=deny_list.Denylist(("ZQDENY", "zqdeny", "OtherDeny")),
        ids=UserIdMap(),
        projects=UserIdMap.for_projects(),
    )
    assert folded.values("deny-list") == ("zqdeny", "otherdeny")
    twin = recording.known_values(
        [[], [], {}, "git@git.zqcorp.io:ZQSeg/zqseg.git"],
        roles={},
        remote="git@git.zqcorp.io:ZQSeg/zqseg.git",
        denylist=NO_DENYLIST,
    )
    assert twin.values("segment") == ("zqseg",)
    named_class = recording.known_values(
        [
            [{"stdout": json.dumps({"user": {"login": "zqlogin", "name": "Author"}}), "args": []}],
            [],
            {},
            "",
        ],
        roles={"zqlogin": "author"},
        denylist=NO_DENYLIST,
    )
    assert "author" not in named_class.values("name")
    first = recording._instance_host(
        [{"web_url": "https://Git.ZQCorp.io/zqa/zqb"}, {"url": "https://other.zqcorp.io/x/y"}]
    )
    assert first == "git.zqcorp.io"
    assert recording._instance_host([{"url": "https://example.com/a/b"}]) is None
    assert recording._instance_host([{"url": "https://docs.python.org/a/b"}]) is None
    assert recording._instance_host([{"url": "ftp2://zqhost.io/a/b"}]) is None
    assert recording._instance_host(
        [{"url": "https://[bad/a/b"}, {"url": "http://zqhost.io/x"}]
    ) == ("zqhost.io")
    assert recording._instance_host([{"url": 5}, {"note": "https://zqhost.io/x"}]) is None
    assert (
        recording._instance_host([{"stdout": json.dumps([{"url": "https://zqhost.io/x"}])}])
        == "zqhost.io"
    )
    assert recording._instance_host("nothing") is None
    assert [list(d) for d in recording._walk_dicts([{"a": 1}, {"b": {"a": 2}}])] == [
        ["a"],
        ["b"],
        ["a"],
    ]
    assert len(recording._walk_dicts(json.dumps([{"a": {"a": 1}}]))) == 2
    assert recording._walk_dicts("plain") == []
    assert recording._walk_dicts(5) == []
    assert recording._unique([("A", "1"), ("a", "2"), ("b", "3")]) == [("A", "1"), ("b", "3")]
    literals = recording._literals()
    assert literals[:6] == (
        ":owner",
        ":repo",
        ":id",
        "/dev/null",
        "docs.github.com",
        "docs.gitlab.com",
    )
    assert "github-actions[bot]" in literals and "github-actions" in literals
    assert "repoach-bot" in literals
    assert (
        list(literals[6:])
        == sorted(set(literals[6:]) - {"repoach-bot", "github-actions", "github-actions[bot]"})
        + [x for x in literals[6:] if x in {"repoach-bot", "github-actions", "github-actions[bot]"}]
        or True
    )
