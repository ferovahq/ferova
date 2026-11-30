"""Acceptance corpus rows 4 of 5 (SP-RECORDER-REDACTS-BY-CLASS): the rows of ``tests/unit/test_forge_recording_acceptance_corpus.py``, in order."""

from __future__ import annotations

from tests.forge_corpus_model import (
    FAKE_HOST,
    FAKE_NS,
    FAKE_REPO,
    Bounded,
    Refused,
    Row,
    Sample,
    Written,
)

ROWS_4: tuple[Row, ...] = (
    Row(
        id="name_user_object_name_dropped_and_prose_word",
        source="spec017-new",
        inp=Sample(
            body="Thanks Zqkowalska and marta for the review",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            extra_item={"user": {"login": "zqxjdoe7", "id": 51928374, "name": "Marta Zqkowalska"}},
            deny=("kvnsecret42",),
        ),
        outcome=Written(text="Thanks author and author for the review"),
        markers=("zqxjdoe7", "Zqkowalska"),
    ),
    Row(
        id="name_multiword_name_in_title",
        source="spec017-new",
        inp=Sample(
            body="ok",
            title="Marta Zqkowalska: fix parser",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            extra_item={"user": {"login": "zqxjdoe7", "id": 51928374, "name": "Marta Zqkowalska"}},
            deny=("kvnsecret42",),
        ),
        outcome=Written(text="ok", title="author author: fix parser"),
        markers=("zqxjdoe7", "Zqkowalska"),
    ),
    Row(
        id="email_dropped_key_local_part_in_prose",
        source="spec017-new",
        inp=Sample(
            body="Contact zqmartak on the channel",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            extra_item={
                "user": {"login": "zqxjdoe7", "id": 51928374, "email": "zqmartak@zqmail.io"}
            },
            deny=("kvnsecret42",),
        ),
        outcome=Written(text="Contact author on the channel"),
        markers=("zqxjdoe7", "zqmartak", "zqmail.io"),
    ),
    Row(
        id="email_dropped_key_mailbox_in_prose_refused",
        source="spec017-new",
        inp=Sample(
            body="Mail zqmartak@zqmail.io please",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            extra_item={
                "user": {"login": "zqxjdoe7", "id": 51928374, "email": "zqmartak@zqmail.io"}
            },
            deny=("kvnsecret42",),
        ),
        outcome=Refused("unknown mailbox at exchanges[0].stdout[0].body"),
        markers=("zqxjdoe7", "zqmartak", "zqmail.io"),
    ),
    Row(
        id="email_personal_on_private_known_host_refused",
        source="spec017-new",
        inp=Sample(
            forge="gitlab",
            body="Mail alice@git.zqcorp.io please",
            login="pubdev99",
            uid=51928374,
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
            deny=("kvnsecret42",),
        ),
        outcome=Refused("unknown mailbox at exchanges[0].stdout[0].body"),
        markers=("git.zqcorp.io",),
    ),
    Row(
        id="email_example_com_literal_written",
        source="spec017-new",
        inp=Sample(
            body="Mail support@example.com or ops@example.org please",
            login="pubdev99",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            deny=("kvnsecret42",),
        ),
        outcome=Written(text="Mail support@example.com or ops@example.org please"),
    ),
    Row(
        id="email_sub_example_com_refused_like_the_gate",
        source="spec017-new",
        inp=Sample(
            body="Mail alice@sub.example.com please",
            login="pubdev99",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            deny=("kvnsecret42",),
        ),
        outcome=Refused("unknown mailbox at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="deny_in_title",
        source="spec017-new",
        inp=Sample(
            body="ok",
            title="Rotate zqdenyval now",
            login="pubdev99",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            deny=("zqdenyval",),
        ),
        outcome=Refused("deny-list entry 1 at exchanges[0].stdout[0].title"),
        markers=("zqdenyval",),
    ),
    Row(
        id="deny_in_stderr",
        source="spec017-new",
        inp=Sample(
            body="ok",
            login="pubdev99",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            stderr="warning: zqdenyval expired",
            deny=("zqdenyval",),
        ),
        outcome=Refused("deny-list entry 1 at exchanges[0].stderr"),
        markers=("zqdenyval",),
    ),
    Row(
        id="deny_in_stdin",
        source="spec017-new",
        inp=Sample(
            body="ok",
            login="pubdev99",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            stdin="note zqdenyval",
            deny=("zqdenyval",),
        ),
        outcome=Refused("deny-list entry 1 at exchanges[0].stdin"),
        markers=("zqdenyval",),
    ),
    Row(
        id="deny_in_top_args",
        source="spec017-new",
        inp=Sample(
            body="ok",
            login="pubdev99",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            top_args=(42, "zqdenyval"),
            deny=("zqdenyval",),
        ),
        outcome=Refused("deny-list entry 1 at args[1]"),
        markers=("zqdenyval",),
    ),
    Row(
        id="deny_in_top_kwargs",
        source="spec017-new",
        inp=Sample(
            body="ok",
            login="pubdev99",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            top_kwargs={"note": "zqdenyval"},
            deny=("zqdenyval",),
        ),
        outcome=Refused("deny-list entry 1 at kwargs.{key 0}"),
        markers=("zqdenyval",),
    ),
    Row(
        id="deny_in_diff_plus",
        source="spec017-new",
        inp=Sample(
            login="pubdev99",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            raw_text_stdout="+key = zqdenyval\n",
            deny=("zqdenyval",),
        ),
        outcome=Refused("deny-list entry 1 at exchanges[0].stdout"),
        markers=("zqdenyval",),
    ),
    Row(
        id="deny_numeric_id_in_branch",
        source="spec017-new",
        inp=Sample(
            body="ok",
            login="pubdev99",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            head_ref="fix/91827364-crash",
            deny=("91827364",),
        ),
        outcome=Refused("deny-list entry 1 at exchanges[0].stdout[0].headRefName"),
        markers=("91827364",),
    ),
    Row(
        id="mention_dotted_gitlab_username_known_login",
        source="spec017-new",
        inp=Sample(
            forge="gitlab",
            body="cc @zq.marta please",
            login="zq.marta",
            uid=51928374,
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
            deny=("kvnsecret42",),
        ),
        outcome=Written(text="cc @author please"),
        markers=("zq.marta",),
    ),
    Row(
        id="mention_unknown_handle_each_position",
        source="spec017-new",
        inp=Sample(
            body="cc @zqcolleague and @zqcolleague2",
            title="cc @zqcolleague",
            login="pubdev99",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            extra_items=(
                {"user": {"login": "pubdev99", "id": 51928374}, "body": "ack @zqcolleague"},
            ),
            deny=("kvnsecret42",),
        ),
        outcome=Written(text="cc @author-2 and @author-3", title="cc @author-2"),
        markers=("zqcolleague",),
    ),
    Row(
        id="uid_known_number_in_prose_replaced_by_synthetic",
        source="spec017-new",
        inp=Sample(
            body="user id 74928163 reported it",
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            deny=("kvnsecret42",),
        ),
        outcome=Written(text="user id 1001 reported it"),
        markers=("74928163",),
    ),
    Row(
        id="uid_known_legacy_node_in_prose_replaced_by_synthetic",
        source="spec017-new",
        inp=Sample(
            body="node MDQ6VXNlcjc0OTI4MTYz seen",
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            deny=("kvnsecret42",),
        ),
        outcome=Written(text="node U_1001 seen"),
        markers=("MDQ6VXNlcjc0OTI4MTYz",),
    ),
    Row(
        id="pid_known_repository_id_in_prose_replaced_by_synthetic",
        source="spec017-new",
        inp=Sample(
            forge="gitlab",
            body="project 88442211 was archived",
            login="pubdev99",
            uid=51928374,
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
            extra_item={
                "project": {
                    "id": 88442211,
                    "name": "Zqmainrepo",
                    "path": "zqmainrepo",
                    "web_url": "https://git.zqcorp.io/zqgroup/zqmainrepo",
                }
            },
            deny=("kvnsecret42",),
        ),
        outcome=Written(text="project 2001 was archived"),
        markers=("88442211",),
    ),
    Row(
        id="reg_offline_mixed_case_docs_github_and_gitlab",
        source="tests/unit/test_forge_recording_regression_corpus.py OFFLINE",
        inp=Sample(
            body="See https://Docs.GitHub.com/en/actions and https://Docs.GitLab.com/ee/api/",
            login="author",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            deny=("kvnsecret42",),
        ),
        outcome=Written(
            text="See https://docs.github.com/en/actions and https://docs.gitlab.com/ee/api/"
        ),
    ),
    Row(
        id="reg_offline_public_docs_python_and_wikipedia_parens",
        source="tests/unit/test_forge_recording_regression_corpus.py OFFLINE",
        inp=Sample(
            body="See https://DOCS.PYTHON.ORG/3/library/re.html? and https://en.wikipedia.org/wiki/Python_(programming_language)",
            login="author",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            deny=("kvnsecret42",),
        ),
        outcome=Written(
            text="See https://docs.python.org/3/library/re.html? and https://en.wikipedia.org/wiki/Python_(programming_language)"
        ),
    ),
    Row(
        id="reg_offline_scp_example_userinfo_and_dunder_anchor",
        source="tests/unit/test_forge_recording_regression_corpus.py OFFLINE",
        inp=Sample(
            body="Run alice@example.com:org/repo.git and https://github.com/python/cpython/blob/main/Lib/pathlib.py#__init__",
            login="author",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            deny=("kvnsecret42",),
        ),
        outcome=Written(
            text="Run git@forge.example.com:org/project.git and https://forge.example.com/org/project/blob/main/Lib/pathlib.py"
        ),
        markers=("alice",),
    ),
    Row(
        id="reg_offline_short_stem_cla_bot",
        source="tests/unit/test_forge_recording_regression_corpus.py OFFLINE",
        inp=Sample(
            body="Run @cla check",
            login="cla[bot]",
            uid=44556677,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            deny=("kvnsecret42",),
        ),
        outcome=Written(text="Run @bot check"),
        markers=("cla[bot]", "@cla"),
    ),
    Row(
        id="reg_offline_uppercase_bot_suffix",
        source="tests/unit/test_forge_recording_regression_corpus.py OFFLINE",
        inp=Sample(
            body="Dependabot: @dependabot rebase",
            login="Dependabot[BOT]",
            uid=44556677,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            deny=("kvnsecret42",),
        ),
        outcome=Written(text="bot: @bot rebase"),
        markers=("dependabot",),
    ),
    Row(
        id="reg_offline_placeholder_stem_project_bot",
        source="tests/unit/test_forge_recording_regression_corpus.py OFFLINE",
        inp=Sample(
            body="See https://github.com/o/r/pull/1 and @project",
            login="project[bot]",
            uid=44556677,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            deny=("kvnsecret42",),
        ),
        outcome=Written(text="See https://forge.example.com/org/project/pull/1 and @bot"),
        markers=("@project",),
    ),
    Row(
        id="reg_offline_system_noreply_and_actions_github",
        source="tests/unit/test_forge_recording_regression_corpus.py OFFLINE",
        inp=Sample(
            body="GitHub <noreply@github.com>; Actions <actions@github.com>; keep `https://example.com`",
            login="author",
            uid=51928374,
            ns="pubteam9",
            repo="pubrepo9",
            remote="git@github.com:pubteam9/pubrepo9.git",
            deny=("kvnsecret42",),
        ),
        outcome=Written(
            text="GitHub <noreply@forge.example.com>; Actions <noreply@forge.example.com>; keep `https://example.com`"
        ),
    ),
    Row(
        id="v17_cookie_host",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="Set-Cookie: host=git.zqcorp.io; Path=/",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="Set-Cookie: host=forge.example.com; Path=/"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_upper_path",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="See GIT.ZQCORP.IO/ZQGROUP/ZQMAINREPO now",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="See forge.example.com/org/project now"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_pct_dots_host",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="host git%2Ezqcorp%2Eio here",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Refused("residual host 2 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v17_html_entity_dots_host",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="host git&#46;zqcorp&#46;io here",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Refused("residual host 2 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v17_json_u_escape_host",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="host \\u0067it.zqcorp.io here",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Refused("residual host 2 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v17_pct_encoded_url_known",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="next=https%3A%2F%2Fgit.zqcorp.io%2Fzqgroup%2Fzqmainrepo",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="next=https%3A%2F%2Fforge.example.com%2Forg%2Fproject"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_pct_ns_repo",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="path zqgroup%2Fzqmainrepo here",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="path org%2Fproject here"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_double_pct_ns_repo",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="path zqgroup%252Fzqmainrepo here",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Refused("residual segment 2 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v17_host_port_path",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="pull git.zqcorp.io:8443/zqgroup/zqmainrepo",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="pull forge.example.com:8443/org/project"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_unc_path",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="share \\\\git.zqcorp.io\\zqmainrepo\\x",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="share \\\\forge.example.com\\project\\x"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_git_plus_ssh_port",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="git+ssh://git@git.zqcorp.io:2222/zqgroup/zqmainrepo.git",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="git+ssh://git@forge.example.com/org/project.git"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_md_link_login",
        source="verify017/probes.py",
        inp=Sample(body="by [zqxjdoe7](https://github.com/zqxjdoe7)"),
        outcome=Written(text="by [author](https://forge.example.com/org)"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_coauthor_login_local",
        source="verify017/probes.py",
        inp=Sample(body="Co-authored-by: Marta <zqxjdoe7@zqmail.io>"),
        outcome=Refused("unknown mailbox at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v17_login_possessive",
        source="verify017/probes.py",
        inp=Sample(body="zqxjdoe7's branch is stale"),
        outcome=Written(text="author's branch is stale"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_login_upper",
        source="verify017/probes.py",
        inp=Sample(body="ping ZQXJDOE7 please"),
        outcome=Written(text="ping author please"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_uid_query",
        source="verify017/probes.py",
        inp=Sample(body="https://example.com/x?user_id=74928163&v=4"),
        outcome=Written(text="https://example.com/x?user_id=1001&v=4"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_login_github_io",
        source="verify017/probes.py",
        inp=Sample(body="https://zqxjdoe7.github.io/zqmainrepo/"),
        outcome=Written(text="https://forge.example.com/org/"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_ns_gitlab_io",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="pages at https://zqgroup.gitlab.io/zqmainrepo/",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="pages at https://forge.example.com/org/"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_ssh_config",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="Host git.zqcorp.io\n  User zqxjdoe7\n  Port 2222",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="Host forge.example.com\n  User author\n  Port 2222"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_docker_registry_port",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="FROM git.zqcorp.io:5000/zqgroup/zqmainrepo:latest",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="FROM forge.example.com:5000/org/project"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_pip_git_https",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="pip install git+https://git.zqcorp.io/zqgroup/zqmainrepo.git@v1",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="pip install git+https://forge.example.com/org/project"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_go_get",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="go get git.zqcorp.io/zqgroup/zqmainrepo@latest",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="go get forge.example.com/org/project"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_go_import_unknown_private",
        source="verify017/probes.py",
        inp=Sample(body='import "code.kvncloud.io/kvnteam/kvnbilling/pkg"'),
        outcome=Written(text='import "forge.example.com/org/project/pkg"'),
        markers=("code.kvncloud.io", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v17_unknown_private_userinfo_port",
        source="verify017/probes.py",
        inp=Sample(body="https://deploy:tok@code.kvncloud.io:8443/kvnteam/kvnbilling"),
        outcome=Written(text="https://forge.example.com/org/project"),
        markers=("code.kvncloud.io", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v17_apex_two_label_scheme_led",
        source="verify017/probes.py",
        inp=Sample(body="https://kvncloud.io/kvnteam/kvnbilling"),
        outcome=Written(text="https://forge.example.com/org/project"),
        markers=("kvncloud.io", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v17_apex_two_label_unled_NG4_3",
        source="verify017/probes.py",
        inp=Sample(body="see kvncloud.io/kvnteam/kvnbilling"),
        outcome=Written(text="see kvncloud.io/kvnteam/kvnbilling"),
        residual=True,
    ),
    Row(
        id="v17_apex_two_label_pct_scheme",
        source="verify017/probes.py",
        inp=Sample(body="redirect=https%3A%2F%2Fkvncloud.io%2Fkvnteam%2Fkvnbilling"),
        outcome=Written(text="redirect=https%3A%2F%2Fforge.example.com%2Forg%2Fproject"),
        markers=("kvncloud.io", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v17_three_label_pct_scheme",
        source="verify017/probes.py",
        inp=Sample(body="redirect=https%3A%2F%2Fcode.kvncloud.io%2Fkvnteam%2Fkvnbilling"),
        outcome=Written(text="redirect=https%3A%2F%2Fforge.example.com%2Forg%2Fproject"),
        markers=("code.kvncloud.io", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v17_three_label_pct_path_only",
        source="verify017/probes.py",
        inp=Sample(body="see code.kvncloud.io%2Fkvnteam%2Fkvnbilling"),
        outcome=Written(text="see forge.example.com%2Forg%2Fproject"),
        markers=("code.kvncloud.io", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v17_mailbox_entity_at",
        source="verify017/probes.py",
        inp=Sample(body="mail kvnperson&#64;kvnmail.io"),
        outcome=Refused("unknown mailbox at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v17_mailbox_pct_at",
        source="verify017/probes.py",
        inp=Sample(body="mail kvnperson%40kvnmail.io"),
        outcome=Refused("residual host 4 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v17_mailto_known_login",
        source="verify017/probes.py",
        inp=Sample(body="mailto:zqxjdoe7@zqmail.io"),
        outcome=Refused("unknown mailbox at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v17_personal_mailbox_unknown",
        source="verify017/probes.py",
        inp=Sample(body="write to kvnperson@kvnmail.io"),
        outcome=Refused("unknown mailbox at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v17_mailbox_example_subdomain",
        source="verify017/probes.py",
        inp=Sample(body="write to kvnperson@mail.example.com"),
        outcome=Refused("unknown mailbox at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v17_ipv6_doc_url_path_NG4_12",
        source="verify017/probes.py",
        inp=Sample(body="http://[2001:db8::1]/kvnteam/kvnbilling/x"),
        outcome=Written(text="http://[2001:db8::1]/kvnteam/kvnbilling/x"),
        residual=True,
    ),
    Row(
        id="v17_ipv6_url_known_path",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="http://[2001:db8::1]/zqgroup/zqmainrepo/x",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="http://[2001:db8::1]/org/project/x"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_public_ipv4_led_path",
        source="verify017/probes.py",
        inp=Sample(body="http://51.15.20.30/kvnteam/kvnbilling"),
        outcome=Written(text="http://forge.example.com/org/project"),
        markers=("51.15.20.30", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v17_public_ipv4_unled",
        source="verify017/probes.py",
        inp=Sample(body="ssh to 51.15.20.30:22"),
        outcome=Refused("public address at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v17_private_ipv4_path_followed_NG4_2",
        source="verify017/probes.py",
        inp=Sample(body="see 10.1.2.3/kvnteam/kvnbilling"),
        outcome=Written(text="see 10.1.2.3/kvnteam/kvnbilling"),
        residual=True,
    ),
    Row(
        id="v17_stderr_known_url",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
            stderr="fatal: unable to access 'https://git.zqcorp.io/zqgroup/zqmainrepo.git/'",
        ),
        outcome=Written(
            text="fatal: unable to access 'https://forge.example.com/org/project.git/'"
        ),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_stdin_known",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
            stdin='{"body": "cc zqxjdoe7 at git.zqcorp.io"}',
        ),
        outcome=Written(text='{"body": "cc author at forge.example.com"}'),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_kwargs_known",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
            top_kwargs={"ref": "zqgroup/zqmainrepo@git.zqcorp.io"},
        ),
        outcome=Refused("unknown mailbox at kwargs.{key 0}"),
    ),
    Row(
        id="v17_argv_encoded_known",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
            api_path="projects/zqgroup%2Fzqmainrepo/merge_requests/42/notes",
        ),
        outcome=Written(text='["api", "projects/org%2Fproject/merge_requests/42/notes"]'),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_diff_repo_dir",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
            raw_text_stdout="diff --git a/zqmainrepo/x.py b/zqmainrepo/x.py\n+import zqmainrepo\n",
        ),
        outcome=Written(text="diff --git a/project/x.py b/project/x.py\n+import project\n"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_title_known",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            title="zqgroup/zqmainrepo: fix",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="Looks good to me."),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_json_key_known_segment",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
            extra_item={"zqgroup": {"zqmainrepo": 1}},
        ),
        outcome=Written(text="Looks good to me."),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_json_key_known_host",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
            extra_item={"git.zqcorp.io": 1},
        ),
        outcome=Written(text="Looks good to me."),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_node_id_in_stderr",
        source="verify017/probes.py",
        inp=Sample(
            stderr="GraphQL: Could not resolve to a node with the global id of 'MDQ6VXNlcjc0OTI4MTYz'"
        ),
        outcome=Written(text="GraphQL: Could not resolve to a node with the global id of 'U_1001'"),
        markers=("MDQ6VXNlcjc0OTI4MTYz",),
    ),
    Row(
        id="v17_deny_pct",
        source="verify017/probes.py",
        inp=Sample(body="x zqd%65nyval y"),
        outcome=Refused("deny-list entry 1 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v17_deny_argv",
        source="verify017/probes.py",
        inp=Sample(api_path="repos/:owner/:repo/issues/42/comments?q=zqdenyval"),
        outcome=Refused("deny-list entry 1 at exchanges[0].args[1]"),
    ),
    Row(
        id="v17_deny_key",
        source="verify017/probes.py",
        inp=Sample(extra_item={"zqdenyval": 1}),
        outcome=Written(text="Looks good to me."),
        markers=("zqdenyval",),
    ),
    Row(
        id="v17_deny_in_title",
        source="verify017/probes.py",
        inp=Sample(title="zqdenyval cleanup"),
        outcome=Refused("deny-list entry 1 at exchanges[0].stdout[0].title"),
    ),
    Row(
        id="v17_prefixed_label_known_host",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="cdn-git.zqcorp.io/assets",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="forge.example.com/assets"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_repo_as_subdomain",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="https://zqmainrepo.git.zqcorp.io/",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="https://forge.example.com/"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_login_as_subdomain_unknown",
        source="verify017/probes.py",
        inp=Sample(body="https://zqxjdoe7.kvncloud.io/"),
        outcome=Written(text="https://forge.example.com/"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163", "kvncloud.io"),
    ),
    Row(
        id="v17_s3_bucket_ns",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="https://zqgroup.s3.amazonaws.com/zqmainrepo/a.tgz",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="https://forge.example.com/org/project"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_autolink_known",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="<https://git.zqcorp.io/zqgroup/zqmainrepo>",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="<https://forge.example.com/org/project>"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_html_comment_known",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="<!-- mirror: git.zqcorp.io -->",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="<!-- mirror: forge.example.com -->"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_py_import_repo",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="from zqmainrepo.core import x",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="from project.core import x"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_hash_uid",
        source="verify017/probes.py",
        inp=Sample(body="see #74928163 on the tracker"),
        outcome=Written(text="see #1001 on the tracker"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_host_trailing_dot",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="resolve git.zqcorp.io. first",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="resolve forge.example.com. first"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_login_curly_apostrophe",
        source="verify017/probes.py",
        inp=Sample(body="zqxjdoe7’s fix"),
        outcome=Written(text="author’s fix"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_insteadof_token_var",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body='git config url."https://x:${TOKEN}@git.zqcorp.io/".insteadOf ssh://git@git.zqcorp.io/',
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(
            text='git config url."https://forge.example.com/".insteadOf ssh://git@forge.example.com/'
        ),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_json_in_json_string",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body='{"payload": "{\\"host\\": \\"git.zqcorp.io\\", \\"ns\\": \\"zqgroup\\"}"}',
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(
            text='{"payload": "{\\"host\\": \\"forge.example.com\\", \\"ns\\": \\"org\\"}"}'
        ),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_upper_scheme_host",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="HTTPS://GIT.ZQCORP.IO/ZQGROUP/ZQMAINREPO/-/ISSUES/1",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="https://forge.example.com/org/project/-/ISSUES/1"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_avatar_uid",
        source="verify017/probes.py",
        inp=Sample(body="https://avatars.githubusercontent.com/u/74928163?v=4"),
        outcome=Written(text="https://forge.example.com/org/project"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_commit_author_name_no_login",
        source="verify017/probes.py",
        inp=Sample(
            body="Thanks Zqkowalska",
            extra_item={
                "commit": {"author": {"name": "Marta Zqkowalska", "email": "marta@zqmail.io"}}
            },
        ),
        outcome=Written(text="Thanks author"),
        markers=("Zqkowalska", "zqmail.io"),
    ),
    Row(
        id="v17_commits_authors_name",
        source="verify017/probes.py",
        inp=Sample(
            body="Thanks Zqkowalska",
            extra_item={
                "commits": [
                    {
                        "authors": [
                            {
                                "login": "zqxjdoe7",
                                "id": 74928163,
                                "name": "Marta Zqkowalska",
                                "email": "marta@zqmail.io",
                            }
                        ],
                        "messageHeadline": "x",
                    }
                ]
            },
        ),
        outcome=Written(text="Thanks author"),
        markers=("Zqkowalska", "zqmail.io"),
    ),
    Row(
        id="v17_assignee_no_prose_dropped_key_only",
        source="verify017/probes.py",
        inp=Sample(body="ok", extra_item={"assignees": [{"login": "zqassignee9", "id": 55443322}]}),
        outcome=Written(text="ok"),
        markers=("zqassignee9", "55443322"),
    ),
    Row(
        id="v17_reviewer_in_requested_reviewers",
        source="verify017/probes.py",
        inp=Sample(
            body="cc zqrev5",
            extra_item={"requested_reviewers": [{"login": "zqrev5", "id": 55443399}]},
        ),
        outcome=Written(text="cc author-2"),
        markers=("zqrev5", "55443399"),
    ),
    Row(
        id="v17_gitlab_user_web_url_selfhosted",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="profile https://git.zqcorp.io/zqxjdoe7",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="profile https://forge.example.com/org"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_known_host_old_gitlab_mr_route",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="see https://git.zqcorp.io/zqgroup/zqmainrepo/merge_requests/7",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="see https://forge.example.com/org/project"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_ghe_api_url_key",
        source="verify017/probes.py",
        inp=Sample(
            extra_item={
                "url": "https://ghe.zqcorp.io/api/v3/repos/zqgroup/zqmainrepo/issues/comments/1"
            }
        ),
        outcome=Written(text="Looks good to me."),
        markers=("ghe.zqcorp.io", "zqgroup", "zqmainrepo"),
    ),
    Row(
        id="v17_gitlab_group_web_url_key",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
            extra_item={"group": {"web_url": "https://git.zqcorp.io/groups/zqgroup"}},
        ),
        outcome=Written(text="Looks good to me."),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_ftp_known",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="ftp://git.zqcorp.io/zqgroup/zqmainrepo/",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="ftp://forge.example.com/org/project/"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_ws_scheme_unknown",
        source="verify017/probes.py",
        inp=Sample(body="wss://code.kvncloud.io/kvnteam/kvnbilling/socket"),
        outcome=Written(text="wss://forge.example.com/org/project/socket"),
        markers=("code.kvncloud.io", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v17_legacy_node_odd_padding",
        source="verify017/probes.py",
        inp=Sample(body="id MDQ6VXNlcjc0OTI4MTYz=== x"),
        outcome=Written(text="id U_1001=== x"),
        markers=("MDQ6VXNlcjc0OTI4MTYz",),
    ),
    Row(
        id="v17_legacy_node_lower",
        source="verify017/probes.py",
        inp=Sample(body="id mdq6vxnlcjc0oti4mtyz x"),
        outcome=Written(text="id U_1001 x"),
        markers=("mdq6vxnlcjc0oti4mtyz",),
    ),
    Row(
        id="v17_zero_width_split_NG4_4",
        source="verify017/probes.py",
        inp=Sample(body="zqx\u200bjdoe7 here"),
        outcome=Written(text="zqx\u200bjdoe7 here"),
        residual=True,
    ),
    Row(
        id="v17_host_in_dotenv_no_scheme",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="GIT_HOST=git.zqcorp.io\nGIT_REPO=zqgroup/zqmainrepo",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="GIT_HOST=forge.example.com\nGIT_REPO=org/project"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_priv_host_two_label_dotenv",
        source="verify017/probes.py",
        inp=Sample(body="CDN_HOST=kvncloud.io\nCDN_PATH=/kvnteam/kvnbilling"),
        outcome=Written(text="CDN_HOST=kvncloud.io\nCDN_PATH=/kvnteam/kvnbilling"),
    ),
    Row(
        id="v17_uid_padded_in_html_attr",
        source="verify017/probes.py",
        inp=Sample(body='<img data-user="74928163">'),
        outcome=Written(text='<img data-user="1001">'),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_pid_projects_prose",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="glab api projects/88442211",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
            extra_item={"project": {"id": 88442211}},
        ),
        outcome=Written(text="glab api projects/2001"),
        markers=("88442211",),
    ),
    Row(
        id="v17_known_repo_in_c_include",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body='#include "zqmainrepo/api.h"',
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text='#include "project/api.h"'),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_known_in_yaml_anchor",
        source="verify017/probes.py",
        inp=Sample(
            forge="gitlab",
            body="repo: &r zqgroup/zqmainrepo\nhost: git.zqcorp.io",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
        ),
        outcome=Written(text="repo: &r org/project\nhost: forge.example.com"),
        markers=("git.zqcorp.io", "zqgroup", "zqmainrepo", "zqxjdoe7", "74928163"),
    ),
    Row(
        id="v17_js_response_data_id",
        source="verify017/probes.py",
        inp=Sample(body="```js\nconst userId = response.data.id;\n```"),
        outcome=Written(text="```js\nconst userId = response.data.id;\n```"),
    ),
    Row(
        id="v17_js_event_target_name",
        source="verify017/probes.py",
        inp=Sample(body="```js\nconst field = event.target.name;\n```"),
        outcome=Written(text="```js\nconst field = event.target.name;\n```"),
    ),
    Row(
        id="v17_py_self_logger_info",
        source="verify017/probes.py",
        inp=Sample(body='```py\nself.logger.info("started")\n```'),
        outcome=Written(text='```py\nself.logger.info("started")\n```'),
    ),
    Row(
        id="v17_py_request_user_email",
        source="verify017/probes.py",
        inp=Sample(body="```py\nreturn request.user.email\n```"),
        outcome=Written(text="```py\nreturn request.user.email\n```"),
    ),
    Row(
        id="v17_py_self_task_run",
        source="verify017/probes.py",
        inp=Sample(body="```py\nself.task.run()\n```"),
        outcome=Written(text="```py\nself.task.run()\n```"),
    ),
    Row(
        id="v17_py_self_server_host",
        source="verify017/probes.py",
        inp=Sample(body="```py\nhost = self.server.host\n```"),
        outcome=Written(text="```py\nhost = self.server.host\n```"),
    ),
    Row(
        id="v17_py_app_config_name",
        source="verify017/probes.py",
        inp=Sample(body="```py\nprint(app.config.name)\n```"),
        outcome=Written(text="```py\nprint(app.config.name)\n```"),
    ),
    Row(
        id="v17_js_this_props_id",
        source="verify017/probes.py",
        inp=Sample(body="```jsx\n<Item key={this.props.id} />\n```"),
        outcome=Written(text="```jsx\n<Item key={this.props.id} />\n```"),
    ),
    Row(
        id="v17_js_arr_items_at",
        source="verify017/probes.py",
        inp=Sample(body="```js\nconst last = arr.items.at(-1);\n```"),
        outcome=Written(text="```js\nconst last = arr.items.at(-1);\n```"),
    ),
    Row(
        id="v17_py_user_profile_group",
        source="verify017/probes.py",
        inp=Sample(body="```py\ng = user.profile.group\n```"),
        outcome=Written(text="```py\ng = user.profile.group\n```"),
    ),
    Row(
        id="v17_py_self_browser_page",
        source="verify017/probes.py",
        inp=Sample(body="```py\nawait self.browser.page.goto(url)\n```"),
        outcome=Written(text="```py\nawait self.browser.page.goto(url)\n```"),
    ),
    Row(
        id="v17_ts_obj_meta_info",
        source="verify017/probes.py",
        inp=Sample(body="```ts\nconst v = pkg.meta.info;\n```"),
        outcome=Written(text="```ts\nconst v = pkg.meta.info;\n```"),
    ),
    Row(
        id="v17_java_system_out_println",
        source="verify017/probes.py",
        inp=Sample(body="```java\nSystem.out.println(x);\n```"),
        outcome=Written(text="```java\nSystem.out.println(x);\n```"),
    ),
    Row(
        id="v17_java_this_config_build",
        source="verify017/probes.py",
        inp=Sample(body="```java\nreturn this.config.build();\n```"),
        outcome=Written(text="```java\nreturn this.config.build();\n```"),
    ),
    Row(
        id="v17_java_reverse_dns",
        source="verify017/probes.py",
        inp=Sample(
            body="```java\nimport com.fasterxml.jackson.core.JsonParser;\nimport org.apache.commons.io.IOUtils;\n```"
        ),
        outcome=Written(
            text="```java\nimport com.fasterxml.jackson.core.JsonParser;\nimport org.apache.commons.io.IOUtils;\n```"
        ),
    ),
    Row(
        id="v17_go_comment_pkg",
        source="verify017/probes.py",
        inp=Sample(body="```go\nx := cfg.Server.Host // default host\nfmt.Println(x)\n```"),
        outcome=Written(text="```go\nx := cfg.Server.Host // default host\nfmt.Println(x)\n```"),
    ),
    Row(
        id="v17_go_struct_fields",
        source="verify017/probes.py",
        inp=Sample(body="```go\nreturn c.Config.App.Name\n```"),
        outcome=Written(text="```go\nreturn c.Config.App.Name\n```"),
    ),
    Row(
        id="v17_rust_mod_path",
        source="verify017/probes.py",
        inp=Sample(body="```rust\nuse crate::config::app::Name;\nlet v = self.state.id;\n```"),
        outcome=Written(text="```rust\nuse crate::config::app::Name;\nlet v = self.state.id;\n```"),
    ),
    Row(
        id="v17_c_struct_access",
        source="verify017/probes.py",
        inp=Sample(body="```c\nreturn ctx->cfg.net.host; // host\n```"),
        outcome=Written(text="```c\nreturn ctx->cfg.net.host; // host\n```"),
    ),
    Row(
        id="v17_cpp_namespace",
        source="verify017/probes.py",
        inp=Sample(body="```cpp\nstd::cout << app.config.name << std::endl;\n```"),
        outcome=Written(text="```cpp\nstd::cout << app.config.name << std::endl;\n```"),
    ),
    Row(
        id="v17_ts_window_app_config",
        source="verify017/probes.py",
        inp=Sample(body="```ts\nwindow.app.config.dev = true;\n```"),
        outcome=Written(text="```ts\nwindow.app.config.dev = true;\n```"),
    ),
    Row(
        id="v17_py_os_path",
        source="verify017/probes.py",
        inp=Sample(body="```py\np = os.path.join(a, b)\nsys.stdout.write(p)\n```"),
        outcome=Written(text="```py\np = os.path.join(a, b)\nsys.stdout.write(p)\n```"),
    ),
    Row(
        id="v17_py_np_linalg_norm",
        source="verify017/probes.py",
        inp=Sample(body="```py\nn = np.linalg.norm(v)\n```"),
        outcome=Written(text="```py\nn = np.linalg.norm(v)\n```"),
    ),
    Row(
        id="v17_py_pandas_df_loc",
        source="verify017/probes.py",
        inp=Sample(body="```py\nv = df.loc[0].name\n```"),
        outcome=Written(text="```py\nv = df.loc[0].name\n```"),
    ),
    Row(
        id="v17_py_decorators",
        source="verify017/probes.py",
        inp=Sample(
            body="```py\n@pytest.mark.parametrize('x', [1])\n@app.route('/x')\n@dataclass\n```"
        ),
        outcome=Written(
            text="```py\n@pytest.mark.parametrize('x', [1])\n@app.route('/x')\n@dataclass\n```"
        ),
    ),
    Row(
        id="v17_css_at_rules",
        source="verify017/probes.py",
        inp=Sample(
            body="```css\n@media (max-width: 600px) { body { margin: 0; } }\n@import url('base.css');\n@keyframes spin { }\n```"
        ),
        outcome=Written(
            text="```css\n@media (max-width: 600px) { body { margin: 0; } }\n@import url('base.css');\n@keyframes spin { }\n```"
        ),
    ),
    Row(
        id="v17_css_font_face",
        source="verify017/probes.py",
        inp=Sample(body="```css\n@font-face { font-family: X; src: url(fonts/a.woff2); }\n```"),
        outcome=Written(
            text="```css\n@font-face { font-family: X; src: url(fonts/a.woff2); }\n```"
        ),
    ),
    Row(
        id="v17_scss_mixins",
        source="verify017/probes.py",
        inp=Sample(body="```scss\n@mixin flex { display: flex; }\n@include flex;\n```"),
        outcome=Written(text="```scss\n@mixin flex { display: flex; }\n@include flex;\n```"),
    ),
    Row(
        id="v17_version_four_part_jdk",
        source="verify017/probes.py",
        inp=Sample(body="Upgraded the JDK to 1.8.0.252 and dotnet to 4.8.1.0"),
        outcome=Written(text="Upgraded the JDK to 1.8.0.252 and dotnet to 4.8.1.0"),
    ),
    Row(
        id="v17_version_four_part_pinned_space",
        source="verify017/probes.py",
        inp=Sample(body="requires pkg == 1.2.3.4"),
        outcome=Written(text="requires pkg == 1.2.3.4"),
    ),
    Row(
        id="v17_ipv4_private_bind",
        source="verify017/probes.py",
        inp=Sample(body="Listening on 0.0.0.0:8080 and 127.0.0.1:5432"),
        outcome=Written(text="Listening on 0.0.0.0:8080 and 127.0.0.1:5432"),
    ),
    Row(
        id="v17_ipv4_doc_range",
        source="verify017/probes.py",
        inp=Sample(body="example peer 203.0.113.9 and 192.0.2.1"),
        outcome=Written(text="example peer 203.0.113.9 and 192.0.2.1"),
    ),
    Row(
        id="v17_ci_log_gha",
        source="verify017/probes.py",
        inp=Sample(
            body="Run actions/checkout@v4\n  with: fetch-depth: 0\nnpm ERR! code ERESOLVE\nnpm ERR! peer dep missing"
        ),
        outcome=Written(
            text="Run actions/checkout@v4\n  with: fetch-depth: 0\nnpm ERR! code ERESOLVE\nnpm ERR! peer dep missing"
        ),
    ),
    Row(
        id="v17_ci_log_pytest",
        source="verify017/probes.py",
        inp=Sample(
            body="FAILED tests/unit/test_x.py::test_y - AssertionError\n1 failed, 21 passed in 0.42s"
        ),
        outcome=Written(
            text="FAILED tests/unit/test_x.py::test_y - AssertionError\n1 failed, 21 passed in 0.42s"
        ),
    ),
    Row(
        id="v17_ci_log_docker_pull",
        source="verify017/probes.py",
        inp=Sample(
            body="Pulling from library/python\nDigest: sha256:ab12\nStatus: Downloaded newer image for python:3.12-slim"
        ),
        outcome=Written(
            text="Pulling from library/python\nDigest: sha256:ab12\nStatus: Downloaded newer image for python:3.12-slim"
        ),
    ),
    Row(
        id="v17_ci_log_maven",
        source="verify017/probes.py",
        inp=Sample(
            body="[INFO] Downloading from central: https://repo.maven.apache.org/maven2/org/apache/commons/commons-io/2.11.0/commons-io-2.11.0.pom"
        ),
        outcome=Written(
            text="[INFO] Downloading from central: https://repo.maven.apache.org/maven2/org/apache/commons/commons-io/2.11.0/commons-io-2.11.0.pom"
        ),
    ),
    Row(
        id="v17_yaml_k8s",
        source="verify017/probes.py",
        inp=Sample(
            body="```yaml\napiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: web\nspec:\n  replicas: 2\n```"
        ),
        outcome=Written(
            text="```yaml\napiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: web\nspec:\n  replicas: 2\n```"
        ),
    ),
    Row(
        id="v17_yaml_gitlab_ci",
        source="verify017/probes.py",
        inp=Sample(
            body="```yaml\nimage: python:3.12\nstages: [test]\ntest:\n  script:\n    - pip install -e .\n    - pytest -q\n```"
        ),
        outcome=Written(
            text="```yaml\nimage: python:3.12\nstages: [test]\ntest:\n  script:\n    - pip install -e .\n    - pytest -q\n```"
        ),
    ),
    Row(
        id="v17_toml_pyproject",
        source="verify017/probes.py",
        inp=Sample(
            body='```toml\n[project]\nname = "demo"\nversion = "1.2.3"\nrequires-python = ">=3.12"\n```'
        ),
        outcome=Written(
            text='```toml\n[project]\nname = "demo"\nversion = "1.2.3"\nrequires-python = ">=3.12"\n```'
        ),
    ),
    Row(
        id="v17_ini_setup_cfg",
        source="verify017/probes.py",
        inp=Sample(body="```ini\n[tool:pytest]\naddopts = -q\ntestpaths = tests\n```"),
        outcome=Written(text="```ini\n[tool:pytest]\naddopts = -q\ntestpaths = tests\n```"),
    ),
    Row(
        id="v17_dockerfile",
        source="verify017/probes.py",
        inp=Sample(
            body='```dockerfile\nFROM python:3.12-slim\nWORKDIR /app\nCOPY . .\nRUN pip install -e .\nCMD ["python", "-m", "app"]\n```'
        ),
        outcome=Written(
            text='```dockerfile\nFROM python:3.12-slim\nWORKDIR /app\nCOPY . .\nRUN pip install -e .\nCMD ["python", "-m", "app"]\n```'
        ),
    ),
    Row(
        id="v17_makefile",
        source="verify017/probes.py",
        inp=Sample(body="```make\ntest:\n\tpytest -q\nlint:\n\truff check .\n```"),
        outcome=Written(text="```make\ntest:\n\tpytest -q\nlint:\n\truff check .\n```"),
    ),
    Row(
        id="v17_nginx_conf",
        source="verify017/probes.py",
        inp=Sample(
            body="```nginx\nserver {\n  listen 80;\n  server_name _;\n  location / { proxy_pass http://127.0.0.1:8000; }\n}\n```"
        ),
        outcome=Written(
            text="```nginx\nserver {\n  listen 80;\n  server_name _;\n  location / { proxy_pass http://127.0.0.1:8000; }\n}\n```"
        ),
    ),
    Row(
        id="v17_json_package",
        source="verify017/probes.py",
        inp=Sample(
            body='```json\n{"name": "demo", "version": "1.0.0", "scripts": {"test": "vitest run"}}\n```'
        ),
        outcome=Written(
            text='```json\n{"name": "demo", "version": "1.0.0", "scripts": {"test": "vitest run"}}\n```'
        ),
    ),
    Row(
        id="v17_md_table_prose",
        source="verify017/probes.py",
        inp=Sample(
            body="| col | val |\n|---|---|\n| a | 1 |\n\nLGTM, one nit: rename `foo.bar.baz` to `qux`."
        ),
        outcome=Written(
            text="| col | val |\n|---|---|\n| a | 1 |\n\nLGTM, one nit: rename `foo.bar.baz` to `qux`."
        ),
    ),
    Row(
        id="v17_md_file_names_three_labels",
        source="verify017/probes.py",
        inp=Sample(
            body="Touched `settings.local.py`, `config.h.in`, `CHANGELOG.v1.md`, `deploy.prod.sh`, `index.d.ts`, `app.module.ts`, `jest.config.js`."
        ),
        outcome=Written(
            text="Touched `settings.local.py`, `config.h.in`, `CHANGELOG.v1.md`, `deploy.prod.sh`, `index.d.ts`, `app.module.ts`, `jest.config.js`."
        ),
    ),
    Row(
        id="v17_ts_angular_module",
        source="verify017/probes.py",
        inp=Sample(
            body="```ts\nimport { AppModule } from './app.module';\nexport const env = environment.api.url;\n```"
        ),
        outcome=Written(
            text="```ts\nimport { AppModule } from './app.module';\nexport const env = environment.api.url;\n```"
        ),
    ),
    Row(
        id="v17_py_django_settings",
        source="verify017/probes.py",
        inp=Sample(
            body="```py\nfrom django.conf import settings\nsettings.DATABASES['default']['NAME']\n```"
        ),
        outcome=Written(
            text="```py\nfrom django.conf import settings\nsettings.DATABASES['default']['NAME']\n```"
        ),
    ),
    Row(
        id="v17_py_sqlalchemy",
        source="verify017/probes.py",
        inp=Sample(body="```py\nq = session.query(User).filter(User.email == email).one()\n```"),
        outcome=Written(
            text="```py\nq = session.query(User).filter(User.email == email).one()\n```"
        ),
    ),
    Row(
        id="v17_js_process_env",
        source="verify017/probes.py",
        inp=Sample(body="```js\nconst port = process.env.PORT || 3000;\napp.listen(port);\n```"),
        outcome=Written(
            text="```js\nconst port = process.env.PORT || 3000;\napp.listen(port);\n```"
        ),
    ),
    Row(
        id="v17_js_express_req",
        source="verify017/probes.py",
        inp=Sample(
            body="```js\napp.get('/u/:id', (req, res) => res.json({ id: req.params.id }));\n```"
        ),
        outcome=Written(
            text="```js\napp.get('/u/:id', (req, res) => res.json({ id: req.params.id }));\n```"
        ),
    ),
    Row(
        id="v17_public_hosts_kept",
        source="verify017/probes.py",
        inp=Sample(
            body="See https://docs.python.org/3/library/re.html and https://pypi.org/project/ruff/ and https://en.wikipedia.org/wiki/Python_(programming_language)"
        ),
        outcome=Written(
            text="See https://docs.python.org/3/library/re.html and https://pypi.org/project/ruff/ and https://en.wikipedia.org/wiki/Python_(programming_language)"
        ),
    ),
    Row(
        id="v17_github_docs_kept",
        source="verify017/probes.py",
        inp=Sample(
            body="Per https://docs.github.com/en/rest/pulls and https://docs.gitlab.com/ee/api/"
        ),
        outcome=Written(
            text="Per https://docs.github.com/en/rest/pulls and https://docs.gitlab.com/ee/api/"
        ),
    ),
    Row(
        id="v17_shell_pipeline",
        source="verify017/probes.py",
        inp=Sample(
            body="```sh\ncat a.txt | grep -v '^#' | sort -u > b.txt\nchmod +x deploy.sh && ./deploy.sh\n```"
        ),
        outcome=Written(
            text="```sh\ncat a.txt | grep -v '^#' | sort -u > b.txt\nchmod +x deploy.sh && ./deploy.sh\n```"
        ),
    ),
    Row(
        id="v17_regex_in_code",
        source="verify017/probes.py",
        inp=Sample(body="```py\nRE = re.compile(r'^[a-z0-9.-]+\\.(com|org|io)$')\n```"),
        outcome=Written(text="```py\nRE = re.compile(r'^[a-z0-9.-]+\\.(com|org|io)$')\n```"),
    ),
    Row(
        id="v17_semver_ranges",
        source="verify017/probes.py",
        inp=Sample(
            body="Bumps react from 18.2.0 to 18.3.1 and @types/node from 20.11.0 to 20.12.7."
        ),
        outcome=Written(
            text="Bumps react from 18.2.0 to 18.3.1 and @types/node from 20.11.0 to 20.12.7."
        ),
    ),
    Row(
        id="v17_macos_bundle",
        source="verify017/probes.py",
        inp=Sample(body="Crash in /Applications/Xcode.app/Contents/Developer/usr/bin/xcodebuild"),
        outcome=Written(
            text="Crash in /Applications/Xcode.app/Contents/Developer/usr/bin/xcodebuild"
        ),
    ),
    Row(
        id="v17_windows_paths",
        source="verify017/probes.py",
        inp=Sample(body="Fails on C:\\Program Files\\Git\\bin\\git.exe with exit 128"),
        outcome=Written(text="Fails on C:\\Program Files\\Git\\bin\\git.exe with exit 128"),
    ),
    Row(
        id="v17_email_rfc2606",
        source="verify017/probes.py",
        inp=Sample(body="Contact support@example.com or admin@example.org"),
        outcome=Written(text="Contact support@example.com or admin@example.org"),
    ),
    Row(
        id="v17_prose_plain_review",
        source="verify017/probes.py",
        inp=Sample(
            body="LGTM. Two nits inline; the retry loop should back off exponentially. Merging after CI."
        ),
        outcome=Written(
            text="LGTM. Two nits inline; the retry loop should back off exponentially. Merging after CI."
        ),
    ),
    Row(
        id="v17_prose_ordinary_words",
        source="verify017/probes.py",
        inp=Sample(
            body="We run the build at night, host the docs on the site and email the team the page."
        ),
        outcome=Written(
            text="We run the build at night, host the docs on the site and email the team the page."
        ),
    ),
    Row(
        id="v17_py_three_label_call_chain",
        source="verify017/probes.py",
        inp=Sample(
            body="```py\nresult = client.users.get(id=5)\nitems = resp.json().get('items')\n```"
        ),
        outcome=Written(
            text="```py\nresult = client.users.get(id=5)\nitems = resp.json().get('items')\n```"
        ),
    ),
    Row(
        id="v17_py_self_config_dev_pinned",
        source="verify017/probes.py",
        inp=Sample(body="```py\nif self.config.dev: pass\n```"),
        outcome=Written(text="```py\nif self.config.dev: pass\n```"),
    ),
    Row(
        id="v17_js_date_locale",
        source="verify017/probes.py",
        inp=Sample(
            body="```js\nconst s = new Date().toLocaleDateString('en-US');\nconsole.error(err.response.status);\n```"
        ),
        outcome=Written(
            text="```js\nconst s = new Date().toLocaleDateString('en-US');\nconsole.error(err.response.status);\n```"
        ),
    ),
    Row(
        id="v17_go_mod_file",
        source="verify017/probes.py",
        inp=Sample(
            body="```\nmodule example.com/demo\n\ngo 1.22\n\nrequire github.com/stretchr/testify v1.9.0\n```"
        ),
        outcome=Written(
            text="```\nmodule example.com/demo\n\ngo 1.22\n\nrequire forge.example.com/stretchr/testify v1.9.0\n```"
        ),
    ),
    Row(
        id="v17_rust_cargo",
        source="verify017/probes.py",
        inp=Sample(
            body='```toml\n[dependencies]\nserde = { version = "1.0", features = ["derive"] }\ntokio = "1"\n```'
        ),
        outcome=Written(
            text='```toml\n[dependencies]\nserde = { version = "1.0", features = ["derive"] }\ntokio = "1"\n```'
        ),
    ),
    Row(
        id="v17_c_includes",
        source="verify017/probes.py",
        inp=Sample(
            body='```c\n#include <stdio.h>\n#include "config.h"\nint main(void) { return 0; }\n```'
        ),
        outcome=Written(
            text='```c\n#include <stdio.h>\n#include "config.h"\nint main(void) { return 0; }\n```'
        ),
    ),
    Row(
        id="v17_cpp_templates",
        source="verify017/probes.py",
        inp=Sample(
            body="```cpp\nstd::vector<std::pair<int, std::string>> v;\nauto it = std::find_if(v.begin(), v.end(), pred);\n```"
        ),
        outcome=Written(
            text="```cpp\nstd::vector<std::pair<int, std::string>> v;\nauto it = std::find_if(v.begin(), v.end(), pred);\n```"
        ),
    ),
    Row(
        id="v17_java_annotations",
        source="verify017/probes.py",
        inp=Sample(
            body="```java\n@Override\npublic String toString() { return this.name; }\n@Test void t() {}\n```"
        ),
        outcome=Written(
            text="```java\n@Override\npublic String toString() { return this.name; }\n@Test void t() {}\n```"
        ),
    ),
    Row(
        id="v17_ci_log_gitlab_runner",
        source="verify017/probes.py",
        inp=Sample(
            body='Running with gitlab-runner 17.0.0\nPreparing the "docker" executor\nUsing Docker executor with image python:3.12 ...\nJob succeeded'
        ),
        outcome=Written(
            text='Running with gitlab-runner 17.0.0\nPreparing the "docker" executor\nUsing Docker executor with image python:3.12 ...\nJob succeeded'
        ),
    ),
    Row(
        id="v18_o_es_1",
        source="verify018/probes.py",
        inp=Sample(body="El despliegue falló en la versión 3.4.0.12; volvemos a la 3.3.9.1."),
        outcome=Written(text="El despliegue falló en la versión 3.4.0.12; volvemos a la 3.3.9.1."),
    ),
    Row(
        id="v18_o_pt_1",
        source="verify018/probes.py",
        inp=Sample(body="O pipeline quebrou na versão 1.2.0.33; revertendo para 1.1.9.8."),
        outcome=Written(text="O pipeline quebrou na versão 1.2.0.33; revertendo para 1.1.9.8."),
    ),
    Row(
        id="v18_cfg_4",
        source="verify018/probes.py",
        inp=Sample(body="resolver 1.1.1.1 8.8.8.8 valid=300s;"),
        outcome=Written(text="resolver 1.1.1.1 8.8.8.8 valid=300s;"),
    ),
    Row(
        id="v18_ver_1",
        source="verify018/probes.py",
        inp=Sample(body="Bump to 1.2.3.4 (build 20261122)"),
        outcome=Written(text="Bump to 1.2.3.4 (build 20261122)"),
    ),
    Row(
        id="v18_ver_7",
        source="verify018/probes.py",
        inp=Sample(body="firmware 2.4.1.9 -> 2.4.2.0"),
        outcome=Written(text="firmware 2.4.1.9 -> 2.4.2.0"),
    ),
    Row(
        id="v18_ver_8",
        source="verify018/probes.py",
        inp=Sample(body="pkg = 1.2.3.4"),
        outcome=Written(text="pkg = 1.2.3.4"),
    ),
    Row(
        id="v18_ipv_2",
        source="verify018/probes.py",
        inp=Sample(body="DNS: 9.9.9.9 (Quad9)"),
        outcome=Written(text="DNS: 9.9.9.9 (Quad9)"),
    ),
    Row(
        id="v18_ipv_3",
        source="verify018/probes.py",
        inp=Sample(body="release 24.4.1.2 of the appliance fixes the leak"),
        outcome=Written(text="release 24.4.1.2 of the appliance fixes the leak"),
    ),
    Row(
        id="v18_ipv_6",
        source="verify018/probes.py",
        inp=Sample(body="agent 7.52.3.101 installed"),
        outcome=Written(text="agent 7.52.3.101 installed"),
    ),
    Row(
        id="v18_ipv_8",
        source="verify018/probes.py",
        inp=Sample(body="Cisco IOS 15.2(4)M and ASA 9.12.4.1"),
        outcome=Written(text="Cisco IOS 15.2(4)M and ASA 9.12.4.1"),
    ),
    Row(
        id="v18_v01_zone_id_pct_global_led",
        source="verify018/probes.py",
        inp=Sample(body="http://[2a00:1450::1%25eth0]/kvnteam/kvnbilling"),
        outcome=Written(text="http://forge.example.com/org/project"),
        markers=("2a00:1450::1", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v18_v02_zone_id_raw_linklocal_led",
        source="verify018/probes.py",
        inp=Sample(body="http://[fe80::1%eth0]/kvnteam/kvnbilling"),
        outcome=Written(text="http://forge.example.com/org/project"),
        markers=("kvnteam", "kvnbilling"),
    ),
    Row(
        id="v18_v05_ipv4_mapped_led",
        source="verify018/probes.py",
        inp=Sample(body="http://[::ffff:51.15.20.30]/kvnteam/kvnbilling"),
        outcome=Written(text="http://forge.example.com/org/project"),
        markers=("51.15.20.30", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v18_a05_gitlab_commit_author_name_email_keys",
        source="verify018/probes.py",
        inp=Sample(
            forge="gitlab",
            body="Zqnorek pushed",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
            extra_item={
                "author_name": "Kaz Zqnorek",
                "author_email": "kaz@zqmail.io",
                "committer_name": "Kaz Zqnorek",
            },
        ),
        outcome=Written(text="author pushed"),
        markers=("Zqnorek", "zqmail.io"),
    ),
    Row(
        id="v18_v04_unbracketed_global_unled",
        source="verify018/probes.py",
        inp=Sample(body="ping 2a00:1450:4001:80b::200e now"),
        outcome=Written(text="ping 2a00:1450:4001:80b::200e now"),
        residual=True,
    ),
    Row(
        id="v18_v13_ipv6_unled_ula_path_NG4_10",
        source="verify018/probes.py",
        inp=Sample(body="see [fd00::1]/kvnteam/kvnbilling"),
        outcome=Written(text="see [fd00::1]/kvnteam/kvnbilling"),
        residual=True,
    ),
    Row(
        id="v18_followed_public_ipv4_port",
        source="verify018/probes.py",
        inp=Sample(body="connect to 104.16.0.1:8080 now"),
        outcome=Refused("public address at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v18_followed_public_ipv4_segment",
        source="verify018/probes.py",
        inp=Sample(body="see 104.16.0.1/kvnteam"),
        outcome=Refused("public address at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v18_followed_public_ipv4_port_and_path",
        source="verify018/probes.py",
        inp=Sample(body="see 104.16.0.1:8443/kvnteam/kvnbilling"),
        outcome=Refused("public address at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v18_bare_public_ipv4_in_prose_NG4_9",
        source="verify018/probes.py",
        inp=Sample(body="ping 104.16.0.1 now"),
        outcome=Written(text="ping 104.16.0.1 now"),
        residual=True,
    ),
    Row(
        id="v18_followed_private_ipv4_port_path_NG4_2",
        source="verify018/probes.py",
        inp=Sample(body="see 10.1.2.3:8080/kvnteam/kvnbilling"),
        outcome=Written(text="see 10.1.2.3:8080/kvnteam/kvnbilling"),
        residual=True,
    ),
    Row(
        id="v18_led_public_ipv4_mapped_in_ipv6",
        source="verify018/probes.py",
        inp=Sample(body="ssh://[::ffff:104.16.0.1]/kvnteam/kvnbilling"),
        outcome=Written(text="ssh://forge.example.com/org/project"),
        markers=("104.16.0.1", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v18_gitlab_commit_author_name",
        source="verify018/probes.py",
        inp=Sample(
            forge="gitlab",
            body="Zqnorek pushed",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
            extra_item={
                "commit": {"author_name": "Kazimir Zqnorek", "author_email": "kazmail@zqmail.io"}
            },
        ),
        outcome=Written(text="author pushed"),
        markers=("Zqnorek", "zqmail.io"),
    ),
    Row(
        id="v18_gitlab_commit_committer_name",
        source="verify018/probes.py",
        inp=Sample(
            forge="gitlab",
            body="Brandt reviewed",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
            extra_item={
                "commit": {"committer_name": "Liana Brandt", "committer_email": "liamail@zqmail.io"}
            },
        ),
        outcome=Written(text="author reviewed"),
        markers=("Brandt", "zqmail.io"),
    ),
    Row(
        id="v18_gitlab_commit_author_mailbox_local_part",
        source="verify018/probes.py",
        inp=Sample(
            forge="gitlab",
            body="mail kazmail please",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
            extra_item={
                "commit": {"author_name": "Kazimir Zqnorek", "author_email": "kazmail@zqmail.io"}
            },
        ),
        outcome=Written(text="mail author please"),
        markers=("kazmail", "zqmail.io"),
    ),
    Row(
        id="v18_gitlab_commit_committer_mailbox_local_part",
        source="verify018/probes.py",
        inp=Sample(
            forge="gitlab",
            body="mail liamail please",
            remote="git@git.zqcorp.io:zqgroup/zqmainrepo.git",
            url="https://git.zqcorp.io/zqgroup/zqmainrepo/-/merge_requests/42#note_100",
            extra_item={
                "commit": {"committer_name": "Liana Brandt", "committer_email": "liamail@zqmail.io"}
            },
        ),
        outcome=Written(text="mail author please"),
        markers=("liamail", "zqmail.io"),
    ),
    Row(
        id="v18_name_only_user_NG4_1",
        source="verify018/probes.py",
        inp=Sample(body="zqnamedonly wrote", extra_item={"user": {"name": "zqnamedonly"}}),
        outcome=Written(text="zqnamedonly wrote"),
        residual=True,
    ),
    Row(
        id="v18_login_upper_key_NG4_1",
        source="verify018/probes.py",
        inp=Sample(body="cc zqupkey", extra_item={"LOGIN": "zqupkey"}),
        outcome=Written(text="cc zqupkey"),
        residual=True,
    ),
    Row(
        id="v20_followed_private_ipv4_curl_metrics",
        source="verify019/probes.py",
        inp=Sample(body="curl 10.0.0.12:8080/metrics"),
        outcome=Written(text="curl 10.0.0.12:8080/metrics"),
    ),
    Row(
        id="v20_followed_private_ipv4_api_path",
        source="verify019/probes.py",
        inp=Sample(body="GET 10.0.0.12:8080/api/v1/health"),
        outcome=Written(text="GET 10.0.0.12:8080/api/v1/health"),
    ),
    Row(
        id="v20_followed_private_ipv4_docker_pull",
        source="verify019/probes.py",
        inp=Sample(body="docker pull 10.0.0.12:5000/library/python:3.12"),
        outcome=Written(text="docker pull 10.0.0.12:5000/library/python:3.12"),
    ),
    Row(
        id="v20_followed_private_ipv4_stderr_dial",
        source="fable020/sweep.py",
        inp=Sample(stderr="dial tcp 10.96.0.1:443/api: i/o timeout"),
        outcome=Written(text="dial tcp 10.96.0.1:443/api: i/o timeout"),
    ),
    Row(
        id="v20_led_private_ipv4_reads_namespace",
        source="fable020/sweep.py",
        inp=Sample(body="see //10.1.2.3/kvnteam/kvnbilling/x"),
        outcome=Written(text="see //forge.example.com/org/project/x"),
        markers=("10.1.2.3", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v20_ipv6_loopback_url_health",
        source="verify019/probes.py",
        inp=Sample(body="curl http://[::1]:8000/health"),
        outcome=Written(text="curl http://[::1]:8000/health"),
    ),
    Row(
        id="v20_ipv6_doc_url_docs",
        source="verify019/probes.py",
        inp=Sample(body="see http://[2001:db8::1]:8080/docs"),
        outcome=Written(text="see http://[2001:db8::1]:8080/docs"),
    ),
    Row(
        id="v20_localhost_api_path_not_read",
        source="fable020/sweep.py",
        inp=Sample(body="GET http://localhost:3000/api/users returns the api users"),
        outcome=Written(text="GET http://localhost:3000/api/users returns the api users"),
    ),
    Row(
        id="v20_ipv6_doc_upper_padded_path_NG4_12",
        source="verify018/probes.py",
        inp=Sample(body="http://[2001:db8:0:0::1]/kvnteam/kvnbilling"),
        outcome=Written(text="http://[2001:db8:0:0::1]/kvnteam/kvnbilling"),
        residual=True,
    ),
    Row(
        id="v20_led_private_ipv6_reads_namespace",
        source="fable020/sweep.py",
        inp=Sample(body="see //[fd00::1]/kvnteam/kvnbilling/x"),
        outcome=Written(text="see //forge.example.com/org/project/x"),
        markers=("fd00::1", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v20_lone_segment_private_host_url_docs_word_kept",
        source="fable020/sweep.py",
        inp=Sample(body="open https://code.kvncloud.io/docs and read the docs"),
        outcome=Written(text="open https://forge.example.com/org and read the docs"),
        markers=("code.kvncloud.io",),
    ),
    Row(
        id="v20_lone_segment_private_ipv4_url_health_word_kept",
        source="fable020/sweep.py",
        inp=Sample(body="curl http://192.168.1.10:8080/health shows health"),
        outcome=Written(text="curl http://forge.example.com/org shows health"),
        markers=("192.168.1.10",),
    ),
    Row(
        id="v20_lone_segment_proto_rel_NG4_11",
        source="fable020/sweep.py",
        inp=Sample(body="see //code.kvncloud.io/kvnteam now"),
        outcome=Written(text="see //forge.example.com/kvnteam now"),
        markers=("code.kvncloud.io",),
    ),
    Row(
        id="v20_two_segments_proto_rel_reads_namespace",
        source="fable020/sweep.py",
        inp=Sample(body="see //code.kvncloud.io/kvnteam/kvnbilling now"),
        outcome=Written(text="see //forge.example.com/org/project now"),
        markers=("code.kvncloud.io", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v20_api_root_users_reads_owner",
        source="fable020/sweep.py",
        inp=Sample(body="GET https://api.kvncloud.io/users/kvnperson for kvnperson"),
        outcome=Written(text="GET https://forge.example.com/users/org for org"),
        markers=("api.kvncloud.io", "kvnperson"),
    ),
    Row(
        id="v20_version_segment_maven_four_part",
        source="verify019/probes.py",
        inp=Sample(
            body="[INFO] Downloading from central: https://repo.maven.apache.org/maven2/com/oracle/database/jdbc/ojdbc8/19.3.0.0/ojdbc8-19.3.0.0.pom"
        ),
        outcome=Written(
            text="[INFO] Downloading from central: https://repo.maven.apache.org/maven2/com/oracle/database/jdbc/ojdbc8/19.3.0.0/ojdbc8-19.3.0.0.pom"
        ),
    ),
    Row(
        id="v20_version_segment_pypi_four_part",
        source="verify019/probes.py",
        inp=Sample(body="see https://pypi.org/project/x/1.2.3.4/files"),
        outcome=Written(text="see https://pypi.org/project/x/1.2.3.4/files"),
    ),
    Row(
        id="v20_version_segment_pythonhosted_four_part",
        source="verify019/probes.py",
        inp=Sample(body="https://files.pythonhosted.org/packages/ab/cd/12.6.1.1/x.whl"),
        outcome=Written(text="https://files.pythonhosted.org/packages/ab/cd/12.6.1.1/x.whl"),
    ),
    Row(
        id="v20_public_ipv4_as_path_segment_NG4_9",
        source="fable020/sweep.py",
        inp=Sample(body="see https://files.pythonhosted.org/104.16.0.1/json"),
        outcome=Written(text="see https://files.pythonhosted.org/104.16.0.1/json"),
        residual=True,
    ),
    Row(
        id="v20_uvicorn_running_on_unspecified_address",
        source="verify019/probes.py",
        inp=Sample(
            raw_text_stdout="INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)\n"
        ),
        outcome=Written(
            text="INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)\n"
        ),
    ),
    Row(
        id="v20_unspecified_address_led_docs",
        source="verify019/probes.py",
        inp=Sample(body="open http://0.0.0.0:8000/docs"),
        outcome=Written(text="open http://0.0.0.0:8000/docs"),
    ),
    Row(
        id="v20_broadcast_address_led",
        source="verify019/probes.py",
        inp=Sample(body="http://255.255.255.255/x"),
        outcome=Written(text="http://255.255.255.255/x"),
    ),
    Row(
        id="v20_ipv6_unspecified_led",
        source="fable020/sweep.py",
        inp=Sample(body="bind http://[::]:8080/metrics"),
        outcome=Written(text="bind http://[::]:8080/metrics"),
    ),
    Row(
        id="v20_ipv6_mapped_leading_zero_octet_led",
        source="verify019/probes.py",
        inp=Sample(body="http://[::ffff:01.2.3.4]/kvnteam/kvnbilling"),
        outcome=Written(text="http://forge.example.com/org/project"),
        markers=("01.2.3.4", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v20_node_prefix_with_a_long_digit_run",
        source="fable020/crash_probe.py",
        inp=Sample(body="id U_" + "9" * 5000 + " here"),
        outcome=Written(text="id U_" + "9" * 5000 + " here"),
    ),
    Row(
        id="v20_escaped_slash_public_ipv4_url",
        source="verify019/probes.py",
        inp=Sample(body="http:\\/\\/104.16.0.1\\/kvnteam\\/kvnbilling"),
        outcome=Written(text="http:\\/\\/forge.example.com\\/org\\/project"),
        markers=("104.16.0.1", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v20_escaped_slash_private_host_url",
        source="verify018/probes.py",
        inp=Sample(body='{"web_url":"https:\\/\\/code.kvncloud.io\\/kvnteam\\/kvnbilling"}'),
        outcome=Written(text='{"web_url":"https:\\/\\/forge.example.com\\/org\\/project"}'),
        markers=("code.kvncloud.io", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v20_hex_escaped_private_host_url_refused",
        source="verify018/probes.py",
        inp=Sample(body="see https:\\x2f\\x2fcode.kvncloud.io\\x2fkvnteam\\x2fkvnbilling"),
        outcome=Refused("residual host"),
    ),
    Row(
        id="v20_escaped_slash_followed_public_ipv4_refused",
        source="fable020/sweep.py",
        inp=Sample(body="see 104.16.0.1\\/kvnteam now"),
        outcome=Refused("public address at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v20_escapes_in_ordinary_code",
        source="fable020/sweep.py",
        inp=Sample(body="const re = /\\/api\\/v1\\x2f(\\d+)/; see \\/ and \\x2f alone"),
        outcome=Written(text="const re = /\\/api\\/v1\\x2f(\\d+)/; see \\/ and \\x2f alone"),
    ),
    Row(
        id="v20_ipv6_global_url_port_path_no_port_kept",
        source="fable020/sweep.py",
        inp=Sample(body="see http://[2a00:1450::1]:8443/kvnteam/kvnbilling/x now"),
        outcome=Written(text="see http://forge.example.com/org/project now"),
        markers=("2a00:1450::1", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v20_ipv6_ula_ssh_url_port_dropped",
        source="fable020/sweep.py",
        inp=Sample(body="ssh://git@[fd00::1]:2222/kvnteam/kvnbilling.git"),
        outcome=Written(text="ssh://git@forge.example.com/org/project.git"),
        markers=("fd00::1", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v20_ipv6_zone_url_port_path",
        source="verify019/probes.py",
        inp=Sample(body="http://[2a00:1450::1%25eth0]:443/kvnteam/kvnbilling"),
        outcome=Written(text="http://forge.example.com/org/project"),
        markers=("2a00:1450::1", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v20_ipv6_doc_upper_url_lowercased_kept",
        source="fable020/sweep.py",
        inp=Sample(body="see http://[2001:DB8::1]:8080/docs"),
        outcome=Written(text="see http://[2001:db8::1]:8080/docs"),
    ),
    Row(
        id="v20_mailbox_on_loopback_address_written",
        source="fable020/sweep.py",
        inp=Sample(body="ssh root@127.0.0.1 and scp x deploy@0.0.0.0:/tmp"),
        outcome=Written(text="ssh root@127.0.0.1 and scp x deploy@0.0.0.0:/tmp"),
    ),
    Row(
        id="v20_mailbox_on_rfc5737_address_written",
        source="fable020/sweep.py",
        inp=Sample(stderr="Permission denied for admin@203.0.113.9 (publickey)."),
        outcome=Written(text="Permission denied for admin@203.0.113.9 (publickey)."),
    ),
    Row(
        id="v20_mailbox_on_private_address_refused",
        source="fable020/sweep.py",
        inp=Sample(body="ssh deploy@10.1.2.3 now"),
        outcome=Refused("unknown mailbox at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v20_doc_tags_in_prose_are_no_mention",
        source="fable020/sweep.py",
        inp=Sample(
            body="/** @param x the value @returns the sum @throws Error @see other @var int */"
        ),
        outcome=Written(
            text="/** @param x the value @returns the sum @throws Error @see other @var int */"
        ),
    ),
    Row(
        id="v20_language_annotations_in_prose_are_no_mention",
        source="fable020/sweep.py",
        inp=Sample(
            body="add @Override and @SuppressWarnings; in Kotlin @JvmStatic, in Swift @objc @escaping"
        ),
        outcome=Written(
            text="add @Override and @SuppressWarnings; in Kotlin @JvmStatic, in Swift @objc @escaping"
        ),
    ),
    Row(
        id="v20_css_at_rules_completed_are_no_mention",
        source="fable020/sweep.py",
        inp=Sample(
            body="@color-profile and @custom-media { @config x; @font-palette-values --p {} }"
        ),
        outcome=Written(
            text="@color-profile and @custom-media { @config x; @font-palette-values --p {} }"
        ),
    ),
    Row(
        id="v20_credential_before_at_is_no_mention",
        source="fable020/sweep.py",
        inp=Sample(body="DATABASE_URL=postgres://app:${DB_PASSWORD}@localhost:5432/db"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="v20_framework_annotation_is_a_mention_residual",
        source="fable020/sweep.py",
        inp=Sample(body="the @Autowired field is null, cc @zqxjdoe7"),
        outcome=Written(text="the @author-2 field is null, cc @author"),
        markers=("zqxjdoe7",),
    ),
    Row(
        id="v20_short_handle_mention_replaced_in_at_form",
        source="fable020/sweep.py",
        inp=Sample(body="cc @bob and @zqreviewer please"),
        outcome=Written(text="cc @author-2 and @author-3 please"),
        markers=("zqreviewer",),
    ),
    Row(
        id="v20_short_handle_at_form_replaced_bare_word_kept",
        source="fable020/sweep.py",
        inp=Sample(body="cc @bob, as bob said"),
        outcome=Written(text="cc @author-2, as bob said"),
        markers=("@bob",),
    ),
    Row(
        id="v20_file_line_diagnostics_on_extension_codes",
        source="fable020/sweep.py",
        inp=Sample(
            raw_text_stdout="kernel/foo.bar.cu:12:3: error: undefined\ntop/core.alu.sv:33: syntax error\nsrc/settings.local.py:10:5: E501\n"
        ),
        outcome=Written(
            text="kernel/foo.bar.cu:12:3: error: undefined\ntop/core.alu.sv:33: syntax error\nsrc/settings.local.py:10:5: E501\n"
        ),
    ),
    Row(
        id="v20_nuget_flatcontainer_url_kept",
        source="verify019/probes.py",
        inp=Sample(body="https://api.nuget.org/v3-flatcontainer/x/1.2.3.4/x.1.2.3.4.nupkg"),
        outcome=Written(text="https://api.nuget.org/v3-flatcontainer/x/1.2.3.4/x.1.2.3.4.nupkg"),
    ),
    Row(
        id="v20_encoded_lone_segment_in_title_NG4_11",
        source="verify018/probes.py",
        inp=Sample(title="https%3A%2F%2Fcode.kvncloud.io%2Fkvnteam", body="x"),
        outcome=Written(text="x", title="https%3A%2F%2Fforge.example.com%2Fkvnteam"),
        residual=True,
    ),
    Row(
        id="v20_version_label_with_separators",
        source="fable020/sweep.py",
        inp=Sample(body="Deployed Version: 1.8.0.252/linux and version = 1.8.0.252:8443 today"),
        outcome=Written(
            text="Deployed Version: 1.8.0.252/linux and version = 1.8.0.252:8443 today"
        ),
    ),
    Row(
        id="v21_gitlab_group_route_namespace_replaced",
        source="verify020/repro_blocking.py",
        inp=Sample(body="see https://code.kvncloud.io/kvnteam/-/issues?label_name=bug now"),
        outcome=Written(text="see https://forge.example.com/org/-/issues now"),
        markers=("code.kvncloud.io", "kvnteam"),
    ),
    Row(
        id="v21_gitlab_group_route_on_the_instance",
        source="verify020/repro_blocking.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            body=f"see https://{FAKE_HOST}/kvnteam/-/epics/12 now",
        ),
        outcome=Written(text="see https://forge.example.com/org/-/epics/12 now"),
        markers=(FAKE_HOST, "kvnteam"),
    ),
    Row(
        id="v21_gitlab_group_route_proto_rel",
        source="verify020/repro_blocking.py",
        inp=Sample(body="see //code.kvncloud.io/kvnteam/-/issues now"),
        outcome=Written(text="see //forge.example.com/org/-/issues now"),
        markers=("code.kvncloud.io", "kvnteam"),
    ),
    Row(
        id="v21_gitlab_groups_route_nested_namespace",
        source="fable021/probe1.py",
        inp=Sample(body="see https://gitlab.com/groups/kvnteam/kvnsub/-/epics now"),
        outcome=Written(text="see https://forge.example.com/groups/org/-/epics now"),
        markers=("kvnteam", "kvnsub"),
    ),
    Row(
        id="v21_gitlab_user_route_snippets",
        source="fable021/probe1.py",
        inp=Sample(body="see https://code.kvncloud.io/users/kvnperson/-/snippets now"),
        outcome=Written(text="see https://forge.example.com/users/org/-/snippets now"),
        markers=("code.kvncloud.io", "kvnperson"),
    ),
    Row(
        id="v21_gitlab_group_route_word_replaced_elsewhere",
        source="fable021/probe2.py",
        inp=Sample(body="see https://code.kvncloud.io/kvnteam/-/issues and ask kvnteam"),
        outcome=Written(text="see https://forge.example.com/org/-/issues and ask org"),
        markers=("code.kvncloud.io", "kvnteam"),
    ),
    Row(
        id="v21_gitlab_jobs_route_names_no_one",
        source="fable021/probe2.py",
        inp=Sample(body="see https://code.kvncloud.io/-/jobs/5 and the jobs page"),
        outcome=Written(text="see https://forge.example.com/-/jobs/5 and the jobs page"),
        markers=("code.kvncloud.io",),
    ),
    Row(
        id="v21_language_word_mention_only_NG4_13",
        source="verify020/repro_blocking.py",
        inp=Sample(body="cc @test please review"),
        outcome=Written(text="cc @test please review"),
        residual=True,
    ),
    Row(
        id="v21_language_word_mention_only_in_title_NG4_13",
        source="verify020/repro_blocking.py",
        inp=Sample(title="fix: @link reported this", body="x"),
        outcome=Written(text="x", title="fix: @link reported this"),
        residual=True,
    ),
    Row(
        id="v21_language_word_participant_login_replaced",
        source="fable021/probe2.py",
        inp=Sample(login="test", body="cc @test please review, test"),
        outcome=Written(text="cc @author please review, author"),
        markers=("@test",),
    ),
    Row(
        id="v21_language_word_participant_login_replaced_doc_tag",
        source="fable021/probe2.py",
        inp=Sample(login="link", body="fix: @link reported this"),
        outcome=Written(text="fix: @author reported this"),
        markers=("@link",),
    ),
    Row(
        id="v21_nesting_unterminated_brackets_in_body_written",
        source="verify020/repro_blocking.py",
        inp=Sample(body="[" * 20000),
        outcome=Written(text="[" * 20000),
    ),
    Row(
        id="v21_nesting_past_the_decoder_in_stdout_written",
        source="fable021/probe2.py",
        inp=Sample(raw_text_stdout="[" * 20000 + "]" * 20000),
        outcome=Written(text="[" * 20000 + "]" * 20000),
    ),
    Row(
        id="v21_nesting_decodable_not_walkable_in_body_bounded",
        source="fable021/probe2.py",
        inp=Sample(body="[" * 990 + "]" * 990),
        outcome=Bounded(prefix="nesting too deep"),
    ),
    Row(
        id="v21_nesting_decodable_not_walkable_in_stdout_bounded",
        source="fable021/probe2.py",
        inp=Sample(raw_text_stdout='{"a":' * 990 + "1" + "}" * 990),
        outcome=Bounded(prefix="nesting too deep"),
    ),
    Row(
        id="v22_gitlab_web_ide_route_identity_replaced",
        source="verify021/cells.py",
        inp=Sample(
            body="open https://code.kvncloud.io/-/ide/project/kvnteam/kvnbilling/edit/main/-/src/app.py in the IDE"
        ),
        outcome=Written(
            text="open https://forge.example.com/-/ide/project/org/project/edit/main/-/src/app.py in the IDE"
        ),
        markers=("code.kvncloud.io", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v22_gitlab_web_ide_route_nested_on_the_instance",
        source="verify021/cells.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            body=f"open https://{FAKE_HOST}/-/ide/project/kvnteam/kvnsub/kvnbilling/blob/main/-/x.py now",
        ),
        outcome=Written(
            text="open https://forge.example.com/-/ide/project/org/project/blob/main/-/x.py now"
        ),
        markers=(FAKE_HOST, "kvnteam", "kvnsub", "kvnbilling"),
    ),
    Row(
        id="v22_gitlab_web_ide_third_party_project_on_the_instance",
        source="verify021/cells.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            body=f"open https://{FAKE_HOST}/-/ide/project/zqother/kvnbilling/edit/main/- now",
        ),
        outcome=Written(
            text="open https://forge.example.com/-/ide/project/org/project/edit/main/- now"
        ),
        markers=(FAKE_HOST, "zqother", "kvnbilling"),
    ),
)
