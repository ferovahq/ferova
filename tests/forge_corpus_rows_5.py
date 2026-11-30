"""Acceptance corpus rows 5 of 5 (SP-RECORDER-REDACTS-BY-CLASS): the rows of ``tests/unit/test_forge_recording_acceptance_corpus.py``, in order."""

from __future__ import annotations

from tests.forge_corpus_model import (
    FAKE_HOST,
    FAKE_NS,
    FAKE_REPO,
    Refused,
    Row,
    Sample,
    Written,
)

ROWS_5: tuple[Row, ...] = (
    Row(
        id="v22_gitlab_reserved_word_uploads_is_written",
        source="verify021/cells.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            body=f"see https://{FAKE_HOST}/uploads/-/system/user/avatar/42/avatar.png and the uploads folder",
        ),
        outcome=Written(
            text="see https://forge.example.com/uploads/-/system/user/avatar/42/avatar.png and the uploads folder"
        ),
        markers=(FAKE_HOST,),
    ),
    Row(
        id="v22_gitea_reserved_word_repo_is_written",
        source="verify021/cells.py",
        inp=Sample(body="see https://gitea.kvncorp.net/repo/create and the repo page"),
        outcome=Written(text="see https://forge.example.com/repo/create and the repo page"),
        markers=("gitea.kvncorp.net",),
    ),
    Row(
        id="v22_github_reserved_word_marketplace_is_written",
        source="verify021/cells.py",
        inp=Sample(body="see https://github.com/marketplace/actions/checkout and the marketplace"),
        outcome=Written(
            text="see https://forge.example.com/marketplace/actions/checkout and the marketplace"
        ),
    ),
    Row(
        id="v22_bitbucket_reserved_word_account_is_written",
        source="verify021/cells.py",
        inp=Sample(body="see https://bitbucket.org/account/signin/ and the account page"),
        outcome=Written(text="see https://forge.example.com/account/signin/ and the account page"),
    ),
    Row(
        id="v22_bitbucket_server_personal_repository_replaced",
        source="verify021/cells.py",
        inp=Sample(body="see https://bb.kvncorp.net/users/kvnperson/repos/kvnbilling/browse now"),
        outcome=Written(text="see https://forge.example.com/users/org/repos/project/browse now"),
        markers=("bb.kvncorp.net", "kvnperson", "kvnbilling"),
    ),
    Row(
        id="v22_bitbucket_server_project_repository_replaced",
        source="verify021/cells.py",
        inp=Sample(
            body="see https://bb.kvncorp.net/projects/KVNKEY/repos/kvnbilling/pull-requests/5/overview now"
        ),
        outcome=Written(
            text="see https://forge.example.com/projects/org/repos/project/pull-requests/5/overview now"
        ),
        markers=("bb.kvncorp.net", "KVNKEY", "kvnbilling"),
    ),
    Row(
        id="v22_github_team_slug_replaced_elsewhere",
        source="verify021/cells.py",
        inp=Sample(body="see https://ghe.kvncorp.net/orgs/kvnteam/teams/kvnsub and ping kvnsub"),
        outcome=Written(text="see https://forge.example.com/orgs/org/teams/org and ping org"),
        markers=("ghe.kvncorp.net", "kvnteam", "kvnsub"),
    ),
    Row(
        id="v22_npm_tarball_on_the_yarn_registry_is_ordinary",
        source="verify021/cells.py",
        inp=Sample(
            body='resolved "https://registry.yarnpkg.com/lodash/-/lodash-4.17.21.tgz#679591c564c3bffaae8454cf0b3df370c3d6911c" and lodash is fine'
        ),
        outcome=Written(
            text='resolved "https://registry.yarnpkg.com/lodash/-/lodash-4.17.21.tgz#679591c564c3bffaae8454cf0b3df370c3d6911c" and lodash is fine'
        ),
    ),
    Row(
        id="v22_scoped_npm_tarball_on_npmmirror_is_ordinary",
        source="verify021/cells.py",
        inp=Sample(
            body="resolved https://registry.npmmirror.com/@babel/core/-/core-7.24.0.tgz now"
        ),
        outcome=Written(
            text="resolved https://registry.npmmirror.com/@babel/core/-/core-7.24.0.tgz now"
        ),
    ),
    Row(
        id="v22_npm_tarball_on_a_private_registry_names_no_one",
        source="verify021/cells.py",
        inp=Sample(
            body="resolved https://npm.kvncorp.net/lodash/-/lodash-4.17.21.tgz and lodash is fine"
        ),
        outcome=Written(
            text="resolved https://forge.example.com/lodash/-/lodash-4.17.21.tgz and lodash is fine"
        ),
        markers=("npm.kvncorp.net",),
    ),
    Row(
        id="v22_nexus_tarball_in_a_yarn_lock_diff_names_no_one",
        source="verify021/cells.py",
        inp=Sample(
            raw_text_stdout="diff --git a/yarn.lock b/yarn.lock\n--- a/yarn.lock\n+++ b/yarn.lock\n@@ -1 +1 @@\n"
            '+  resolved "https://nexus.kvncorp.net/repository/npm-all/lodash/-/lodash-4.17.21.tgz#679591c564c3bffaae8454cf0b3df370c3d6911c"\n'
            "+  lodash: ^4.17.21\n"
        ),
        outcome=Written(
            text="diff --git a/yarn.lock b/yarn.lock\n--- a/yarn.lock\n+++ b/yarn.lock\n@@ -1 +1 @@\n"
            '+  resolved "https://forge.example.com/repository/npm-all/lodash/-/lodash-4.17.21.tgz"\n'
            "+  lodash: ^4.17.21\n"
        ),
        markers=("nexus.kvncorp.net",),
    ),
    Row(
        id="v22_gitlab_s_redirect_identity_after_a_reserved_word_NG4_14",
        source="verify022/cells22.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            body=f"see https://{FAKE_HOST}/s/kvnperson and the s page",
        ),
        outcome=Written(text="see https://forge.example.com/s/kvnperson and the s page"),
        markers=(FAKE_HOST,),
    ),
    Row(
        id="v23_remote_namespace_reserved_word_github_assets_replaced",
        source="verify022/cells22.py",
        inp=Sample(
            remote="git@github.com:assets/zqmainrepo.git",
            body="see https://github.com/assets/zqmainrepo/-/x and zqmainrepo in assets",
        ),
        outcome=Written(text="see https://forge.example.com/org/project/-/x and project in org"),
        markers=("zqmainrepo",),
    ),
    Row(
        id="v23_remote_namespace_reserved_word_github_jwt_is_a_short_needle",
        source="verify022/cells22.py",
        inp=Sample(
            remote="git@github.com:jwt/zqmainrepo.git",
            body="see https://github.com/jwt/zqmainrepo/pull/5 and zqmainrepo again",
        ),
        outcome=Refused(prefix="needle segment 1: too short"),
    ),
    Row(
        id="v23_remote_namespace_reserved_word_gitlab_snippets_replaced",
        source="verify022/cells22.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:snippets/{FAKE_REPO}.git",
            body=f"see https://{FAKE_HOST}/snippets/{FAKE_REPO}/-/merge_requests/1 and {FAKE_REPO}",
        ),
        outcome=Written(
            text="see https://forge.example.com/org/project/-/merge_requests/1 and project"
        ),
        markers=(FAKE_HOST, FAKE_REPO),
    ),
    Row(
        id="v23_remote_namespace_reserved_word_gitlab_https_help_replaced",
        source="fable023/probe1.py",
        inp=Sample(
            forge="gitlab",
            remote=f"https://{FAKE_HOST}/help/{FAKE_REPO}.git",
            body=f"see https://{FAKE_HOST}/help/{FAKE_REPO}/-/issues/1 and the help page",
        ),
        outcome=Written(
            text="see https://forge.example.com/org/project/-/issues/1 and the org page"
        ),
        markers=(FAKE_HOST, FAKE_REPO),
    ),
    Row(
        id="v23_remote_namespace_reserved_word_is_replaced_in_a_route_too",
        source="fable023/probe1.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:uploads/{FAKE_REPO}.git",
            body=f"img https://{FAKE_HOST}/uploads/-/system/user/avatar/42/a.png and {FAKE_REPO}",
        ),
        outcome=Written(
            text="img https://forge.example.com/org/-/system/user/avatar/42/a.png and project"
        ),
        markers=(FAKE_HOST, FAKE_REPO),
    ),
    Row(
        id="v23_gitlab_npm_scope_on_the_instance_endpoint_is_ordinary_text_NG4_15",
        source="verify022/cells22.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            body=f"resolved https://{FAKE_HOST}/api/v4/packages/npm/@kvnteam/kvnpkg/-/kvnpkg-1.0.0.tgz and @kvnteam/kvnpkg",
        ),
        outcome=Written(
            text="resolved https://forge.example.com/api/v4/packages/npm/@kvnteam/kvnpkg/-/kvnpkg-1.0.0.tgz and @kvnteam/kvnpkg"
        ),
        markers=(FAKE_HOST,),
    ),
    Row(
        id="v23_gitlab_npm_scope_in_the_project_endpoint_file_name_is_ordinary_text_NG4_15",
        source="fable023/probe1.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            body=f"resolved https://{FAKE_HOST}/api/v4/projects/123/packages/npm/@kvnteam/kvnpkg/-/@kvnteam/kvnpkg-1.0.0.tgz now",
        ),
        outcome=Written(
            text="resolved https://forge.example.com/api/v4/projects/123/packages/npm/@kvnteam/kvnpkg/-/@kvnteam/kvnpkg-1.0.0.tgz now"
        ),
        markers=(FAKE_HOST,),
    ),
    Row(
        id="v23_gitlab_npm_scope_on_the_group_endpoint_is_ordinary_text_NG4_15",
        source="verify022/cells22.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            body=f"resolved https://{FAKE_HOST}/api/v4/groups/123/-/packages/npm/@kvnteam/kvnpkg/-/kvnpkg-1.0.0.tgz now",
        ),
        outcome=Written(
            text="resolved https://forge.example.com/api/v4/groups/org/-/packages/npm/@kvnteam/kvnpkg/-/kvnpkg-1.0.0.tgz now"
        ),
        markers=(FAKE_HOST,),
    ),
    Row(
        id="v23_gitlab_npm_scope_in_the_encoded_metadata_path_is_ordinary_text_NG4_15",
        source="fable023/probe1.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            body=f"GET https://{FAKE_HOST}/api/v4/packages/npm/@kvnteam%2Fkvnpkg now",
        ),
        outcome=Written(
            text="GET https://forge.example.com/api/v4/packages/npm/@kvnteam%2Fkvnpkg now"
        ),
        markers=(FAKE_HOST,),
    ),
    Row(
        id="v23_gitlab_npm_scope_on_a_third_party_instance_is_ordinary_text_NG4_15",
        source="fable023/probe1.py",
        inp=Sample(
            body="resolved https://code.kvncloud.io/api/v4/packages/npm/@kvnteam/kvnpkg/-/kvnpkg-1.0.0.tgz now"
        ),
        outcome=Written(
            text="resolved https://forge.example.com/api/v4/packages/npm/@kvnteam/kvnpkg/-/kvnpkg-1.0.0.tgz now"
        ),
        markers=("code.kvncloud.io",),
    ),
    Row(
        id="v23_gitlab_npm_unscoped_package_names_no_one",
        source="fable023/probe1.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            body=f"resolved https://{FAKE_HOST}/api/v4/projects/123/packages/npm/lodash/-/lodash-4.17.21.tgz and lodash",
        ),
        outcome=Written(
            text="resolved https://forge.example.com/api/v4/projects/123/packages/npm/lodash/-/lodash-4.17.21.tgz and lodash"
        ),
        markers=(FAKE_HOST,),
    ),
    Row(
        id="v23_scoped_tarball_on_a_private_registry_keeps_its_scope_NG4_15",
        source="verify022/cells22.py",
        inp=Sample(
            body="resolved https://npm.kvncorp.net/@kvnteam/kvnpkg/-/kvnpkg-1.0.0.tgz and @kvnteam/kvnpkg"
        ),
        outcome=Written(
            text="resolved https://forge.example.com/@kvnteam/kvnpkg/-/kvnpkg-1.0.0.tgz and @kvnteam/kvnpkg"
        ),
        markers=("npm.kvncorp.net",),
    ),
    Row(
        id="v23_scoped_tarball_on_a_nexus_proxy_keeps_its_scope",
        source="verify022/cells22.py",
        inp=Sample(
            body="resolved https://nexus.kvncorp.net/repository/npm-all/@babel/core/-/core-7.24.0.tgz now"
        ),
        outcome=Written(
            text="resolved https://forge.example.com/repository/npm-all/@babel/core/-/core-7.24.0.tgz now"
        ),
        markers=("nexus.kvncorp.net",),
    ),
    Row(
        id="v23_api_resource_root_in_upper_case_reads_its_identity",
        source="fable023/probe1.py",
        inp=Sample(
            body="see https://code.kvncloud.io/API/V4/Repos/kvnteam/kvnbilling and kvnbilling"
        ),
        outcome=Written(text="see https://forge.example.com/API/V4/Repos/org/project and project"),
        markers=("code.kvncloud.io", "kvnteam", "kvnbilling"),
    ),
    Row(
        id="v24_nested_remote_under_reserved_root_marketplace_is_one_namespace",
        source="verify023/cells23.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:marketplace/kvnsub/{FAKE_REPO}.git",
            ns="marketplace/kvnsub",
            body=f"see https://{FAKE_HOST}/marketplace/kvnsub/{FAKE_REPO}/-/merge_requests/1 and kvnsub",
        ),
        outcome=Written(
            text="see https://forge.example.com/org/project/-/merge_requests/1 and org"
        ),
        markers=(FAKE_HOST, "kvnsub", FAKE_REPO),
    ),
    Row(
        id="v24_nested_remote_under_reserved_root_uploads_project_and_group_pages",
        source="verify023/cells23.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:uploads/kvnsub/{FAKE_REPO}.git",
            ns="uploads/kvnsub",
            body=f"see https://{FAKE_HOST}/uploads/kvnsub/{FAKE_REPO} and https://{FAKE_HOST}/uploads/kvnsub now",
        ),
        outcome=Written(
            text="see https://forge.example.com/org/project and https://forge.example.com/org now"
        ),
        markers=(FAKE_HOST, "kvnsub", FAKE_REPO),
    ),
    Row(
        id="v24_nested_remote_under_reserved_root_settings_clone_address",
        source="verify023/cells23.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:settings/kvnsub/{FAKE_REPO}.git",
            ns="settings/kvnsub",
            body=f"clone git@{FAKE_HOST}:settings/kvnsub/{FAKE_REPO}.git now",
        ),
        outcome=Written(text="clone git@forge.example.com:org/project.git now"),
        markers=(FAKE_HOST, "kvnsub", FAKE_REPO),
    ),
    Row(
        id="v24_argv_github_repos_path_with_a_reserved_owner_is_read",
        source="verify023/cells23.py",
        inp=Sample(body="ok", api_path="repos/assets/kvnbilling/pulls/5/comments"),
        outcome=Written(text='["api", "repos/org/project/pulls/5/comments"]'),
        markers=("kvnbilling", "repos/assets"),
    ),
    Row(
        id="v24_argv_gitlab_encoded_project_with_a_reserved_namespace_is_read",
        source="verify023/cells23.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            body="ok",
            api_path="projects/settings%2Fkvnbilling/merge_requests/1/notes",
        ),
        outcome=Written(text='["api", "projects/org%2Fproject/merge_requests/1/notes"]'),
        markers=("kvnbilling", "settings%2f"),
    ),
    Row(
        id="v24_forwarded_types_scope_next_to_a_gitlab_npm_url_stays_in_code",
        source="verify023/cells23.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            raw_text_stdout="diff --git a/x.log b/x.log\n--- a/x.log\n+++ b/x.log\n@@ -1 +1,2 @@\n"
            f"+npm http fetch GET 200 https://{FAKE_HOST}/api/v4/packages/npm/@types%2fnode\n"
            '+import type { X } from "@types/node"\n',
        ),
        outcome=Written(
            text="diff --git a/x.log b/x.log\n--- a/x.log\n+++ b/x.log\n@@ -1 +1,2 @@\n"
            "+npm http fetch GET 200 https://forge.example.com/api/v4/packages/npm/@types%2fnode\n"
            '+import type { X } from "@types/node"\n'
        ),
        markers=(FAKE_HOST,),
    ),
    Row(
        id="v24_forwarded_babel_scope_on_a_gitlab_project_endpoint_stays_in_code",
        source="verify023/cells23.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            body=f"resolved https://{FAKE_HOST}/api/v4/projects/123/packages/npm/@babel/core/-/core-7.24.0.tgz and import x from '@babel/core'",
        ),
        outcome=Written(
            text="resolved https://forge.example.com/api/v4/projects/123/packages/npm/@babel/core/-/core-7.24.0.tgz and import x from '@babel/core'"
        ),
        markers=(FAKE_HOST,),
    ),
    Row(
        id="v24_company_scope_on_its_own_registry_is_ordinary_text_NG4_15",
        source="verify023/cells23.py",
        inp=Sample(
            body="resolved https://npm.kvncorp.net/@kvncorp/kvnpkg/-/kvnpkg-1.0.0.tgz and @kvncorp/kvnpkg"
        ),
        outcome=Written(
            text="resolved https://forge.example.com/@kvncorp/kvnpkg/-/kvnpkg-1.0.0.tgz and @kvncorp/kvnpkg"
        ),
        markers=("npm.kvncorp.net",),
    ),
    Row(
        id="v24_gitlab_npm_scope_equal_to_the_remote_namespace_is_replaced",
        source="fix024/probe_cell.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            body=f"resolved https://{FAKE_HOST}/api/v4/packages/npm/@{FAKE_NS}/kvnpkg/-/kvnpkg-1.0.0.tgz and @{FAKE_NS}/kvnpkg",
        ),
        outcome=Written(
            text="resolved https://forge.example.com/api/v4/packages/npm/@org/kvnpkg/-/kvnpkg-1.0.0.tgz and @org/kvnpkg"
        ),
        markers=(FAKE_HOST, FAKE_NS),
    ),
    Row(
        id="v25_review_path_field_led_by_repos_and_a_reserved_word_is_ordinary",
        source="verify024/cells24.py",
        inp=Sample(body="move the assets folder", extra_item={"path": "repos/assets/logo.png"}),
        outcome=Written(text="move the assets folder"),
    ),
    Row(
        id="v25_review_path_field_led_by_repos_public_is_ordinary",
        source="verify024/probe_one.py",
        inp=Sample(body="make the page public", extra_item={"path": "repos/public/index.html"}),
        outcome=Written(text="make the page public"),
    ),
    Row(
        id="v25_body_led_by_repos_and_a_reserved_word_is_ordinary",
        source="verify024/cells24.py",
        inp=Sample(body="repos/settings/defaults.yaml holds the settings"),
        outcome=Written(text="repos/settings/defaults.yaml holds the settings"),
    ),
    Row(
        id="v25_body_led_by_an_encoded_project_and_a_reserved_word_is_ordinary",
        source="verify024/cells24.py",
        inp=Sample(body="projects/help%2Fwiki is where help lives"),
        outcome=Written(text="projects/help%2Fwiki is where help lives"),
    ),
    Row(
        id="v25_body_led_by_repos_and_a_plain_directory_is_ordinary",
        source="verify024/cells24.py",
        inp=Sample(body="repos/frontend/main.py should stay frontend"),
        outcome=Written(text="repos/frontend/main.py should stay frontend"),
    ),
    Row(
        id="v25_review_path_field_led_by_repos_and_a_plain_directory_is_ordinary",
        source="verify024/probe_one.py",
        inp=Sample(body="the frontend build", extra_item={"path": "repos/frontend/index.html"}),
        outcome=Written(text="the frontend build"),
    ),
    Row(
        id="v25_argv_repos_path_with_a_reserved_owner_is_still_read_by_construction",
        source="verify024/probe_one.py",
        inp=Sample(body="ok", api_path="repos/settings/kvnbilling/pulls/5/comments"),
        outcome=Written(text='["api", "repos/org/project/pulls/5/comments"]'),
        markers=("kvnbilling", "repos/settings"),
    ),
    Row(
        id="v25_gitlab_url_field_nested_group_learns_no_joined_namespace",
        source="verify024/probe_v09.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            url=f"https://{FAKE_HOST}/kvnteam/kvnsub/kvnbilling/-/merge_requests/42#note_1",
            body=f"see https://{FAKE_HOST}/kvnteam/kvnsub/kvnbilling/-/merge_requests/42 "
            "and kvnteam/kvnsub-old now",
        ),
        outcome=Written(
            text="see https://forge.example.com/org/project/-/merge_requests/42 and org/org-old now"
        ),
        markers=(FAKE_HOST, "kvnteam", "kvnsub", "kvnbilling"),
    ),
    Row(
        id="v27_body_led_by_a_github_api_path_is_prose_NG4_16",
        source="verify025/cells25.py",
        inp=Sample(body="repos/kvnteam/kvnbilling/pulls/5/comments returns 404 since monday"),
        outcome=Written(text="repos/kvnteam/kvnbilling/pulls/5/comments returns 404 since monday"),
        residual=True,
    ),
    Row(
        id="v26_method_kwargs_github_api_path_with_a_rest_route_is_replaced",
        source="verify025/cells25.py",
        inp=Sample(top_kwargs={"endpoint": "repos/zqother/kvnbilling/issues/3"}),
        outcome=Written(text='{"endpoint": "repos/org/project/issues/3"}'),
        markers=("zqother", "kvnbilling"),
    ),
    Row(
        id="v26_stdin_ghe_api_v3_path_with_a_rest_route_is_replaced",
        source="verify025/cells25.py",
        inp=Sample(stdin="api/v3/repos/kvnteam/kvnbilling/hooks"),
        outcome=Written(text="api/v3/repos/org/project/hooks"),
        markers=("kvnteam", "kvnbilling"),
    ),
    Row(
        id="v27_json_string_in_a_body_is_prose_NG4_16",
        source="verify025/cells25.py",
        inp=Sample(body='{"endpoint": "/repos/kvnteam/kvnbilling/branches/main/protection"}'),
        outcome=Written(text='{"endpoint": "/repos/kvnteam/kvnbilling/branches/main/protection"}'),
        residual=True,
    ),
    Row(
        id="v27_review_path_field_api_path_is_prose_NG4_16",
        source="verify025/cells25.py",
        inp=Sample(
            body="see the file",
            extra_item={"path": "repos/kvnteam/kvnbilling/pulls/5/comments"},
        ),
        outcome=Written(
            text="see the file",
            fields=(("path", "repos/kvnteam/kvnbilling/pulls/5/comments"),),
        ),
        residual=True,
    ),
    Row(
        id="v27_reserved_owner_api_path_in_a_body_is_prose_NG4_16",
        source="verify025/cells25.py",
        inp=Sample(body="repos/settings/kvnbilling/pulls/5 returns 404 on the settings page"),
        outcome=Written(text="repos/settings/kvnbilling/pulls/5 returns 404 on the settings page"),
        residual=True,
    ),
    Row(
        id="v27_stderr_api_path_with_a_reserved_owner_learns_the_repository_only",
        source="verify025/cells25.py",
        inp=Sample(stderr="repos/settings/kvnbilling/pulls/5 returns 404 on the settings page"),
        outcome=Written(text="repos/settings/project/pulls/5 returns 404 on the settings page"),
        markers=("kvnbilling",),
    ),
    Row(
        id="v27_code_block_api_path_is_prose_NG4_16",
        source="verify026/cells26.py",
        inp=Sample(body="```\n$ gh api repos/kvnteam/kvnbilling/pulls/5/comments\n```"),
        outcome=Written(text="```\n$ gh api repos/kvnteam/kvnbilling/pulls/5/comments\n```"),
        residual=True,
    ),
    Row(
        id="v27_gitlab_body_api_path_is_prose_NG4_16",
        source="verify026/cells26.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            body="mirror repos/kvnteam/kvnbilling/pulls/5 broke",
        ),
        outcome=Written(text="mirror repos/kvnteam/kvnbilling/pulls/5 broke"),
        residual=True,
    ),
    Row(
        id="v27_raw_stdout_led_by_an_api_path_is_prose_NG4_16",
        source="verify025/cells25.py",
        inp=Sample(raw_text_stdout="repos/kvnteam/kvnbilling/pulls/5/comments\n+++ b/x\n"),
        outcome=Written(text="repos/kvnteam/kvnbilling/pulls/5/comments\n+++ b/x\n"),
        residual=True,
    ),
    Row(
        id="v27_stderr_api_path_in_an_error_line_is_replaced",
        source="verify026/cells26.py",
        inp=Sample(stderr="HTTP 404: Not Found (repos/kvnteam/kvnbilling/pulls/5/comments)"),
        outcome=Written(text="HTTP 404: Not Found (repos/org/project/pulls/5/comments)"),
        markers=("kvnteam", "kvnbilling"),
    ),
    Row(
        id="v27_method_positional_arg_api_path_is_replaced",
        source="verify025/cells25.py",
        inp=Sample(top_args=(42, {"api": ["repos/kvnteam/kvnbilling/pulls/5/comments"]})),
        outcome=Written(text='[42, {"api": ["repos/org/project/pulls/5/comments"]}]'),
        markers=("kvnteam", "kvnbilling"),
    ),
    Row(
        id="v27_stdin_api_path_to_a_file_with_a_fragment_is_replaced",
        source="verify026/cells26.py",
        inp=Sample(stdin="GET repos/kvnteam/kvnbilling/contents/README.md#L3"),
        outcome=Written(text="GET repos/org/project/contents/README.md#L3"),
        markers=("kvnteam", "kvnbilling"),
    ),
    Row(
        id="v28_undeclared_stdin_sentence_is_a_structured_source",
        source="verify026/cells26.py",
        inp=Sample(stdin="repos/payments/ledger/releases/v1.md documents the ledger release"),
        outcome=Written(text="repos/org/project/releases/v1.md documents the project release"),
        markers=("payments", "ledger"),
    ),
    Row(
        id="v28_stderr_file_then_words_is_read",
        source="verify027/cells27.py",
        inp=Sample(stderr="failed to get repos/kvnteam/kvnbilling/contents/README.md: HTTP 404"),
        outcome=Written(text="failed to get repos/org/project/contents/README.md: HTTP 404"),
        markers=("kvnteam", "kvnbilling"),
    ),
    Row(
        id="v28_stdin_declared_by_body_file_is_prose",
        source="verify027/cells27.py",
        inp=Sample(
            argv_extra=("--body-file", "-"),
            stdin="repos/payments/ledger/releases/v1.md documents the ledger release",
        ),
        outcome=Written(text="repos/payments/ledger/releases/v1.md documents the ledger release"),
    ),
    Row(
        id="v28_stdin_declared_by_a_body_field_is_prose",
        source="verify027/cells27.py",
        inp=Sample(
            argv_extra=("-F", "body=@-"),
            stdin="repos/payments/ledger/releases/v1.md documents the ledger release",
        ),
        outcome=Written(text="repos/payments/ledger/releases/v1.md documents the ledger release"),
    ),
    Row(
        id="v28_stdin_with_an_undeclared_field_is_read",
        source="verify027/cells27.py",
        inp=Sample(argv_extra=("-F", "line=@-"), stdin="GET repos/kvnteam/kvnbilling/pulls/5"),
        outcome=Written(text="GET repos/org/project/pulls/5"),
        markers=("kvnteam", "kvnbilling"),
    ),
    Row(
        id="v28_argv_body_field_is_declared_prose",
        source="verify027/repro_post.py",
        inp=Sample(
            body="repos/payments/ledger/releases/v1.md documents the ledger for payments",
            argv_extra=(
                "-f",
                "body=repos/payments/ledger/releases/v1.md documents the ledger for payments",
            ),
        ),
        outcome=Written(
            text="repos/payments/ledger/releases/v1.md documents the ledger for payments"
        ),
    ),
    Row(
        id="v28_argv_body_field_value_holding_equals_is_declared_prose",
        source="verify028/demo_v06.py",
        inp=Sample(
            body="set retries=3 in repos/payments/ledger/releases/v1.md for payments",
            argv_extra=(
                "-f",
                "body=set retries=3 in repos/payments/ledger/releases/v1.md for payments",
            ),
        ),
        outcome=Written(text="set retries=3 in repos/payments/ledger/releases/v1.md for payments"),
    ),
    Row(
        id="v28_argv_joined_raw_field_title_is_declared_prose",
        source="verify027/cells27.py",
        inp=Sample(
            body="repos/payments/ledger/releases/v1.md documents the ledger for payments",
            argv_extra=(
                "--raw-field=title=repos/payments/ledger/releases/v1.md documents the ledger",
            ),
        ),
        outcome=Written(
            text="repos/payments/ledger/releases/v1.md documents the ledger for payments"
        ),
    ),
    Row(
        id="v28_argv_path_field_is_declared_prose",
        source="verify027/repro_post.py",
        inp=Sample(
            body="see repos/payments/ledger/releases/notes.md",
            argv_extra=("-F", "path=repos/payments/ledger/releases/notes.md", "-fline=3"),
        ),
        outcome=Written(text="see repos/payments/ledger/releases/notes.md"),
    ),
    Row(
        id="v28_argv_undeclared_field_is_read",
        source="verify027/cells27.py",
        inp=Sample(argv_extra=("-f", "context=repos/kvnteam/kvnbilling/pulls/5")),
        outcome=Written(text="Looks good to me."),
        markers=("kvnteam", "kvnbilling"),
    ),
    Row(
        id="v28_argv_after_body_flag_is_declared_prose",
        source="verify027/cells27.py",
        inp=Sample(
            body="repos/payments/ledger/releases/v1.md documents the ledger for payments",
            argv_extra=(
                "--body",
                "repos/payments/ledger/releases/v1.md documents the ledger for payments",
            ),
        ),
        outcome=Written(
            text="repos/payments/ledger/releases/v1.md documents the ledger for payments"
        ),
    ),
    Row(
        id="v28_argv_after_title_flag_is_declared_prose",
        source="verify027/cells27.py",
        inp=Sample(
            body="repos/payments/ledger/releases/v1.md documents the ledger for payments",
            argv_extra=("--title", "repos/payments/ledger/releases/v1.md documents the ledger"),
        ),
        outcome=Written(
            text="repos/payments/ledger/releases/v1.md documents the ledger for payments"
        ),
    ),
    Row(
        id="v28_argv_after_message_flag_is_declared_prose",
        source="verify027/cells27.py",
        inp=Sample(
            body="repos/payments/ledger/releases/v1.md documents the ledger for payments",
            argv_extra=("--message=repos/payments/ledger/releases/v1.md documents the ledger",),
        ),
        outcome=Written(
            text="repos/payments/ledger/releases/v1.md documents the ledger for payments"
        ),
    ),
    Row(
        id="v28_gitlab_argv_after_description_flag_is_declared_prose",
        source="verify027/cells27.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            body="repos/payments/ledger/releases/v1.md documents the ledger for payments",
            argv_extra=(
                "--description",
                "repos/payments/ledger/releases/v1.md documents the ledger for payments",
            ),
        ),
        outcome=Written(
            text="repos/payments/ledger/releases/v1.md documents the ledger for payments"
        ),
    ),
    Row(
        id="v28_argv_after_a_prose_flag_only_the_next_argument_is_prose",
        source="verify027/cells27.py",
        inp=Sample(argv_extra=("--body", "ok", "repos/kvnteam/kvnbilling/pulls/5")),
        outcome=Written(text="Looks good to me."),
        markers=("kvnteam", "kvnbilling"),
    ),
    Row(
        id="v28_title_key_is_prose",
        source="verify027/cells27.py",
        inp=Sample(
            body="the ledger for payments",
            title="repos/payments/ledger/releases/v1.md documents the ledger for payments",
        ),
        outcome=Written(
            text="the ledger for payments",
            title="repos/payments/ledger/releases/v1.md documents the ledger for payments",
        ),
    ),
    Row(
        id="v28_gitlab_title_key_is_prose",
        source="verify027/cells27.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            body="the ledger for payments",
            title="repos/payments/ledger/releases/v1.md documents the ledger for payments",
        ),
        outcome=Written(
            text="the ledger for payments",
            title="repos/payments/ledger/releases/v1.md documents the ledger for payments",
        ),
    ),
    Row(
        id="v28_commit_message_key_is_prose",
        source="verify027/cells27.py",
        inp=Sample(
            body="the ledger for payments",
            extra_item={"message": "fix repos/payments/ledger/releases/v1.md for payments"},
        ),
        outcome=Written(text="the ledger for payments"),
    ),
    Row(
        id="v28_commit_message_headline_key_is_prose",
        source="verify027/cells27.py",
        inp=Sample(
            body="the ledger for payments",
            extra_item={"messageHeadline": "fix repos/payments/ledger/releases/v1.md"},
        ),
        outcome=Written(text="the ledger for payments"),
    ),
    Row(
        id="v28_commit_message_body_key_is_prose",
        source="verify027/cells27.py",
        inp=Sample(
            body="the ledger for payments",
            extra_item={"messageBody": "moved repos/payments/ledger/releases/v1.md"},
        ),
        outcome=Written(text="the ledger for payments"),
    ),
    Row(
        id="v28_gitlab_change_diff_key_is_prose",
        source="fix028/keys_audit.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            body="the ledger for payments",
            extra_item={"diff": "@@ -1 +1 @@\n+repos/payments/ledger/releases/v1.md\n"},
        ),
        outcome=Written(text="the ledger for payments"),
    ),
    Row(
        id="v28_kwargs_message_key_is_prose",
        source="verify027/cells27.py",
        inp=Sample(top_kwargs={"message": "repos/payments/ledger/releases/v1.md for payments"}),
        outcome=Written(text='{"message": "repos/payments/ledger/releases/v1.md for payments"}'),
    ),
    Row(
        id="v28_stdin_json_title_key_is_prose",
        source="verify027/cells27.py",
        inp=Sample(stdin='{"title": "repos/payments/ledger/releases/v1.md for payments"}'),
        outcome=Written(text='{"title": "repos/payments/ledger/releases/v1.md for payments"}'),
    ),
    Row(
        id="v27_body_directory_path_under_repos_is_ordinary",
        source="verify026/cells26.py",
        inp=Sample(body="repos/payments/ledger/releases/v1.md documents the ledger for payments"),
        outcome=Written(
            text="repos/payments/ledger/releases/v1.md documents the ledger for payments"
        ),
    ),
    Row(
        id="v27_review_path_directory_under_repos_is_ordinary",
        source="verify026/cells26.py",
        inp=Sample(
            body="the payments team owns ledger",
            extra_item={"path": "repos/payments/ledger/releases/v1.md"},
        ),
        outcome=Written(
            text="the payments team owns ledger",
            fields=(("path", "repos/payments/ledger/releases/v1.md"),),
        ),
    ),
    Row(
        id="v27_code_block_directory_path_under_repos_is_ordinary",
        source="verify026/cells26.py",
        inp=Sample(body="```\n$ cat repos/frontend/src/tags/index.ts\n```\nthe src file"),
        outcome=Written(text="```\n$ cat repos/frontend/src/tags/index.ts\n```\nthe src file"),
    ),
    Row(
        id="v27_monorepo_layout_under_repos_is_ordinary",
        source="verify026/cells26.py",
        inp=Sample(
            body="monorepo: repos/alpha/beta/releases/notes.md and repos/gamma/delta/tags/list.md"
        ),
        outcome=Written(
            text="monorepo: repos/alpha/beta/releases/notes.md and repos/gamma/delta/tags/list.md"
        ),
    ),
    Row(
        id="v26_text_api_path_with_a_file_after_the_repository_is_ordinary",
        source="fix026/probe_rows.py",
        inp=Sample(body="repos/kvnwork/kvnfiles/main.py stays where kvnwork keeps it"),
        outcome=Written(text="repos/kvnwork/kvnfiles/main.py stays where kvnwork keeps it"),
    ),
    Row(
        id="v26_bare_text_api_path_is_ordinary",
        source="fix026/probe_rows.py",
        inp=Sample(body="repos/kvnwork/kvnfiles is where kvnwork keeps it"),
        outcome=Written(text="repos/kvnwork/kvnfiles is where kvnwork keeps it"),
    ),
    Row(
        id="v26_second_exchange_argv_api_path_is_read_by_construction",
        source="verify025/demo_two_calls.py",
        inp=Sample(body="ok", second_api_path="repos/settings/kvnbilling/pulls/5/comments"),
        outcome=Written(text='["api", "repos/org/project/pulls/5/comments"]'),
        markers=("kvnbilling", "repos/settings"),
    ),
    Row(
        id="v26_url_field_namespace_keeps_its_class_before_an_argv_repository",
        source="verify025/demo_b19.py",
        inp=Sample(
            forge="gitlab",
            remote=f"git@{FAKE_HOST}:{FAKE_NS}/{FAKE_REPO}.git",
            url=f"https://{FAKE_HOST}/kvnbilling/kvnsub/-/merge_requests/1",
            api_path="projects/kvnteam%2Fkvnbilling/merge_requests/1/notes",
            body=f"see https://{FAKE_HOST}/kvnbilling/kvnsub/-/merge_requests/1 for the kvnbilling service",
        ),
        outcome=Written(text='["api", "projects/org%2Forg/merge_requests/1/notes"]'),
        markers=(FAKE_HOST, "kvnteam", "kvnsub", "kvnbilling"),
        url_field_class=True,
    ),
    Row(
        id="r4_url_userinfo_padded_credential_on_a_public_host",
        source="PR #319 review round 4 (4681867281)",
        inp=Sample(body="redis://u:abc=@pypi.org:6379"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r4_url_userinfo_on_a_public_cdn_host",
        source="PR #319 review round 4 (4681867281)",
        inp=Sample(body="mount webdav://u:abc=@cdnjs.cloudflare.com/x"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r4_url_userinfo_on_the_placeholder_host",
        source="PR #319 review round 4 (4681867281)",
        inp=Sample(body="REDIS=redis://:abc=@forge.example.com:6379/0"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r4_url_userinfo_on_a_loopback_address",
        source="PR #319 review round 4 (4681867281)",
        inp=Sample(body="amqp://u:abc=@127.0.0.1:5672/"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r4_url_userinfo_on_a_one_label_host",
        source="PR #319 review round 4 (4681867281)",
        inp=Sample(body="DATABASE_URL=postgres://u:abc=@localhost:5432/db"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r4_url_userinfo_symbol_password_on_a_documentation_host",
        source="PR #319 review round 4 (4681867281)",
        inp=Sample(body="ldap://u:pw!@example.com/x"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r4_credential_template_before_at_is_no_mention",
        source="PR #319 review round 4 (4681867281)",
        inp=Sample(body="DATABASE_URL=app:${DB_PASSWORD}@localhost:5432/db"),
        outcome=Written(text="DATABASE_URL=app:${DB_PASSWORD}@localhost:5432/db"),
    ),
    Row(
        id="r4_cloudflare_dashboard_is_a_tenant_surface",
        source="PR #319 review round 4 (4681867318)",
        inp=Sample(
            body="see https://dash.cloudflare.com/0a1b2c3d4e5f60718293a4b5c6d7e8f9/kvnshop.io/dns"
        ),
        outcome=Written(text="see https://forge.example.com/org/project"),
        markers=("0a1b2c3d4e5f60718293a4b5c6d7e8f9", "kvnshop.io", "dash.cloudflare.com"),
    ),
    Row(
        id="r4_cloudflare_api_account_path_is_a_tenant_surface",
        source="PR #319 review round 4 (4681867318)",
        inp=Sample(
            body="curl https://api.cloudflare.com/client/v4/accounts/0a1b2c3d4e5f60718293a4b5c6d7e8f9/workers"
        ),
        outcome=Written(text="curl https://forge.example.com/org/project"),
        markers=("0a1b2c3d4e5f60718293a4b5c6d7e8f9", "api.cloudflare.com"),
    ),
    Row(
        id="r4_cloudflare_dashboard_unled_is_a_host",
        source="PR #319 review round 4 (4681867318)",
        inp=Sample(body="dash.cloudflare.com/0a1b2c3d4e5f60718293a4b5c6d7e8f9/kvnshop.io/dns"),
        outcome=Written(text="forge.example.com/org/project/dns"),
        markers=("0a1b2c3d4e5f60718293a4b5c6d7e8f9", "kvnshop.io", "dash.cloudflare.com"),
    ),
    Row(
        id="r4_mend_console_is_a_tenant_surface",
        source="PR #319 review round 4 (4681867318)",
        inp=Sample(body="login https://saas.mend.io/app/orgs/kvnteam"),
        outcome=Written(text="login https://forge.example.com/org/project"),
        markers=("kvnteam", "saas.mend.io"),
    ),
    Row(
        id="r4_renovate_app_dashboard_is_a_tenant_surface",
        source="PR #319 review round 4 (4681867318)",
        inp=Sample(body="open https://app.renovatebot.com/dashboard#github/kvnteam/kvnbilling"),
        outcome=Written(text="open https://forge.example.com/dashboard"),
        markers=("kvnteam", "kvnbilling", "app.renovatebot.com"),
    ),
    Row(
        id="r4_stackoverflow_teams_route_is_a_tenant_path",
        source="PR #319 review round 4 (4681867318)",
        inp=Sample(body="ask https://stackoverflow.com/c/kvnteam/questions/12"),
        outcome=Written(text="ask https://forge.example.com/org/project"),
        markers=("kvnteam",),
    ),
    Row(
        id="r4_stackoverflow_teams_route_protocol_relative_is_refused",
        source="PR #319 review round 4 (4681867318)",
        inp=Sample(body="ask //www.stackoverflow.com/c/kvnteam/questions/12"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r4_vendor_documentation_hosts_stay_public",
        source="PR #319 review round 4 (4681867318)",
        inp=Sample(
            body="docs https://developers.cloudflare.com/workers/ and https://docs.renovatebot.com/configuration-options/ and https://docs.mend.io/platform/latest/ and https://stackoverflow.com/questions/12/how"
        ),
        outcome=Written(
            text="docs https://developers.cloudflare.com/workers/ and https://docs.renovatebot.com/configuration-options/ and https://docs.mend.io/platform/latest/ and https://stackoverflow.com/questions/12/how"
        ),
    ),
    Row(
        id="r5_url_userinfo_holding_a_caret_on_localhost",
        source="PR #319 review round 5 (4683464677)",
        inp=Sample(body="DATABASE_URL=postgres://app:zqpw4471^x@localhost/db"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r5_url_userinfo_holding_a_pipe_on_localhost",
        source="PR #319 review round 5 (4683464677)",
        inp=Sample(body="DATABASE_URL=postgres://app:zqpw4471|x@localhost/db"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r5_url_userinfo_holding_a_backslash_on_localhost",
        source="PR #319 review round 5 (4683464677)",
        inp=Sample(body="DATABASE_URL=postgres://app:zqpw4471\\x@localhost/db"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r5_url_userinfo_holding_a_bracket_on_localhost",
        source="PR #319 review round 5 (4683464677)",
        inp=Sample(body="DATABASE_URL=postgres://app:zqpw4471[x@localhost/db"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r5_url_userinfo_holding_a_hash_on_localhost",
        source="PR #319 review round 5 (4683464677)",
        inp=Sample(body="DATABASE_URL=postgres://app:zqpw4471#x@localhost/db"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r5_url_userinfo_holding_a_question_mark_on_localhost",
        source="PR #319 review round 5 (4683464677)",
        inp=Sample(body="DATABASE_URL=postgres://app:zqpw4471?x@localhost/db"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r5_url_userinfo_holding_a_at_sign_on_localhost",
        source="PR #319 review round 5 (4683464677)",
        inp=Sample(body="DATABASE_URL=postgres://app:zqpw4471@x@localhost/db"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r5_token_with_a_percent_escaped_delimiter_is_refused",
        source="PR #319 review round 5 (4683464687)",
        inp=Sample(body="token gh" + "p%5FA1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8 leaked"),
        outcome=Refused("secret-shaped value at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r5_token_with_a_entity_escaped_delimiter_is_refused",
        source="PR #319 review round 5 (4683464687)",
        inp=Sample(body="token gh" + "p&#95;A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8 leaked"),
        outcome=Refused("secret-shaped value at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r5_token_with_a_string_escape_escaped_delimiter_is_refused",
        source="PR #319 review round 5 (4683464687)",
        inp=Sample(body="token gh" + "p\\u005fA1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8 leaked"),
        outcome=Refused("secret-shaped value at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r5_tenant_path_bare_is_refused",
        source="PR #319 review round 5 (4683464700)",
        inp=Sample(body="see stackoverflow.com/c/kvnteam77 for the setting"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r5_tenant_path_protocol_relative_is_refused",
        source="PR #319 review round 5 (4683464700)",
        inp=Sample(body="see //stackoverflow.com/c/kvnteam77/questions/1 x"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r5_tenant_path_after_a_port_is_refused",
        source="PR #319 review round 5 (4683464700)",
        inp=Sample(body="see stackoverflow.com:443/c/kvnteam77/questions/1 x"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r5_tenant_path_in_a_markdown_link_is_refused",
        source="PR #319 review round 5 (4683464700)",
        inp=Sample(body="[team](stackoverflow.com/c/kvnteam77)"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r6_home_path_under_a_wsl_mount_is_refused",
        source="PR #319 review round 6 (4684965373)",
        inp=Sample(body='File "/mnt/c/Users/zqxjdoe9/work/app.py", line 3'),
        outcome=Refused("generic class home_path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r6_home_path_under_a_git_bash_mount_is_refused",
        source="PR #319 review round 6 (4684965373)",
        inp=Sample(body="cd /c/Users/zqxjdoe9/src && make"),
        outcome=Refused("generic class home_path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r6_home_path_under_a_cygwin_mount_is_refused",
        source="PR #319 review round 6 (4684965373)",
        inp=Sample(body="cwd=/cygdrive/d/users/zqxjdoe9/build"),
        outcome=Refused("generic class home_path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r6_home_path_windows_profile_with_forward_slashes_is_refused",
        source="PR #319 review round 6 (4684965373)",
        inp=Sample(body="at C:/Users/zqxjdoe9/AppData/Local/x"),
        outcome=Refused("generic class home_path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r6_a_drive_mount_outside_the_profiles_is_ordinary",
        source="PR #319 review round 6 (4684965373)",
        inp=Sample(body="copied to /mnt/c/Windows/Temp/build and /c/Program Files/tool"),
        outcome=Written(text="copied to /mnt/c/Windows/Temp/build and /c/Program Files/tool"),
    ),
    Row(
        id="r6_idn_mailbox_is_refused",
        source="PR #319 review round 6 (4684965361)",
        inp=Sample(body="write to zqhans@müllerzq.de for access"),
        outcome=Refused("residual host 4 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r6_idn_mailbox_decomposed_is_refused",
        source="PR #319 review round 6 (4684965361)",
        inp=Sample(body="write to zqhans@müllerzq.de for access"),
        outcome=Refused("residual host 4 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r6_idn_mailbox_with_an_ideographic_full_stop_is_refused",
        source="PR #319 review round 6 (4684965361)",
        inp=Sample(body="write to zqhans@müllerzq。de for access"),
        outcome=Refused("residual host 4 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r6_idn_url_is_rewritten",
        source="PR #319 review round 6 (4684965361)",
        inp=Sample(body="see https://éclairzq.fr/zqns/zqrepo/pull/3 now"),
        outcome=Written(text="see https://forge.example.com/org/project/pull/3 now"),
        markers=("éclairzq", "zqns", "zqrepo"),
    ),
    Row(
        id="r6_idn_url_protocol_relative_is_refused",
        source="PR #319 review round 6 (4684965361)",
        inp=Sample(body="see //git.éclairzq.fr/zqns/x now"),
        outcome=Refused("residual host 4 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r6_fullwidth_url_is_refused",
        source="PR #319 review round 6 (4684965361)",
        inp=Sample(body="see ｈｔｔｐｓ：／／ｚｑｃｏｒｐ．ｉｏ／x"),
        outcome=Refused("residual host 4 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r6_non_ascii_prose_is_ordinary",
        source="PR #319 review round 6 (4684965361)",
        inp=Sample(
            body="Le café est prêt. Voilà.C'est fini, naïve résumé; Größe 1.2.3 und Maße.Ende; 日本語のテキスト。終わり"
        ),
        outcome=Written(
            text="Le café est prêt. Voilà.C'est fini, naïve résumé; Größe 1.2.3 und Maße.Ende; 日本語のテキスト。終わり"
        ),
    ),
    Row(
        id="r6_non_ascii_path_on_a_public_host_is_ordinary",
        source="PR #319 review round 6 (4684965361)",
        inp=Sample(body="voir https://fr.wikipedia.org/wiki/Café et josé@example.com"),
        outcome=Written(text="voir https://fr.wikipedia.org/wiki/Café et josé@example.com"),
    ),
    Row(
        id="r6_ghcr_namespace_bare_is_refused",
        source="PR #319 review round 6 (4684965389)",
        inp=Sample(body="COPY --from=ghcr.io/kvnorg/kvnimage:1.0 /x /x"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r6_ghcr_namespace_url_is_rewritten",
        source="PR #319 review round 6 (4684965389)",
        inp=Sample(body="see https://ghcr.io/kvnorg/kvnimage now"),
        outcome=Written(text="see https://forge.example.com/org/project now"),
        markers=("kvnorg", "kvnimage"),
    ),
    Row(
        id="r6_ghcr_oci_api_path_is_rewritten",
        source="PR #319 review round 6 (4684965389)",
        inp=Sample(body="GET https://ghcr.io/v2/kvnorg/kvnimage/manifests/latest"),
        outcome=Written(text="GET https://forge.example.com/org/project"),
        markers=("kvnorg", "kvnimage"),
    ),
    Row(
        id="r6_docker_hub_namespace_bare_is_refused",
        source="PR #319 review round 6 (4684965389)",
        inp=Sample(body="FROM docker.io/kvnorg/redis:7"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r6_docker_hub_oci_api_path_is_rewritten",
        source="PR #319 review round 6 (4684965389)",
        inp=Sample(body="GET https://registry-1.docker.io/v2/kvnorg/app/manifests/latest"),
        outcome=Written(text="GET https://forge.example.com/org/project"),
        markers=("kvnorg",),
    ),
    Row(
        id="r6_npm_user_page_is_rewritten",
        source="PR #319 review round 6 (4684965389)",
        inp=Sample(body="see https://www.npmjs.com/~kvnuser now"),
        outcome=Written(text="see https://forge.example.com/org now"),
        markers=("kvnuser",),
    ),
    Row(
        id="r6_jsdelivr_github_proxy_bare_is_refused",
        source="PR #319 review round 6 (4684965389)",
        inp=Sample(body="load cdn.jsdelivr.net/gh/kvnuser/kvnrepo@1/x.js now"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r6_public_registry_pages_stay_ordinary",
        source="PR #319 review round 6 (4684965389)",
        inp=Sample(
            body="FROM docker.io/library/python:3.12-slim, https://pypi.org/project/ruff/, https://www.npmjs.com/package/typescript and https://cdn.jsdelivr.net/npm/lodash@4/x.js"
        ),
        outcome=Written(
            text="FROM docker.io/library/python:3.12-slim, https://pypi.org/project/ruff/, https://www.npmjs.com/package/typescript and https://cdn.jsdelivr.net/npm/lodash@4/x.js"
        ),
    ),
    Row(
        id="r7_url_on_a_digit_bearing_last_label_is_rewritten",
        source="PR #319 review round 7 (4687852986)",
        inp=Sample(body="see https://gitlab.dc1/zqns7/zqrepo7/-/merge_requests/3 now"),
        outcome=Written(text="see https://forge.example.com/org/project/-/merge_requests/3 now"),
        markers=("gitlab.dc1", "zqns7", "zqrepo7"),
    ),
    Row(
        id="r7_mailbox_on_a_digit_bearing_last_label_is_refused",
        source="PR #319 review round 7 (4687852986)",
        inp=Sample(body="write to zqkvn@ci.node1 for access"),
        outcome=Refused("unknown mailbox at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r7_scp_remote_on_a_digit_bearing_last_label_is_rewritten",
        source="PR #319 review round 7 (4687852986)",
        inp=Sample(body="git clone git@gitlab.dc1:zqns7/zqrepo7.git"),
        outcome=Written(text="git clone git@forge.example.com:org/project.git"),
        markers=("gitlab.dc1", "zqns7", "zqrepo7"),
    ),
    Row(
        id="r7_versions_addresses_and_file_names_with_digits_are_ordinary",
        source="PR #319 review round 7 (4687852986)",
        inp=Sample(
            body="bump v1.2.3 to 10.4.0-rc1; npm i pkg@1.0.0-rc1 and rails@7.1.0.rc1; open foo.py3, x.h264 and libc.so.6"
        ),
        outcome=Written(
            text="bump v1.2.3 to 10.4.0-rc1; npm i pkg@1.0.0-rc1 and rails@7.1.0.rc1; open foo.py3, x.h264 and libc.so.6"
        ),
    ),
    Row(
        id="r7_go_module_page_on_a_forge_path_url_is_rewritten",
        source="PR #319 review round 7 (4687852992)",
        inp=Sample(body="see https://pkg.go.dev/github.com/kvnorg7/kvnrepo7 now"),
        outcome=Written(text="see https://forge.example.com/org/project now"),
        markers=("kvnorg7", "kvnrepo7"),
    ),
    Row(
        id="r7_go_proxy_forge_path_bare_is_refused",
        source="PR #319 review round 7 (4687852992)",
        inp=Sample(body="fetch proxy.golang.org/github.com/kvnorg7/kvnrepo7/@v/list failed"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r7_npm_couchdb_user_url_is_refused",
        source="PR #319 review round 7 (4687852992)",
        inp=Sample(body="PUT https://registry.npmjs.org/-/user/org.couchdb.user:kvnuser7 failed"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r7_stack_overflow_profile_url_is_refused",
        source="PR #319 review round 7 (4687852992)",
        inp=Sample(body="see https://stackoverflow.com/users/12345/kvnuser7 for the answer"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r7_wikipedia_user_page_url_is_rewritten",
        source="PR #319 review round 7 (4687852992)",
        inp=Sample(body="see https://de.wikipedia.org/wiki/Benutzer:Kvnuser7 now"),
        outcome=Written(text="see https://forge.example.com/org/project now"),
        markers=("kvnuser7",),
    ),
    Row(
        id="r7_docs_rs_owner_bare_is_refused",
        source="PR #319 review round 7 (4687852992)",
        inp=Sample(body="crates listed at docs.rs/releases/kvnuser7"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r7_discourse_profile_url_is_rewritten",
        source="PR #319 review round 7 (4687852992)",
        inp=Sample(body="asked by https://discuss.python.org/u/kvnuser7 today"),
        outcome=Written(text="asked by https://forge.example.com/org/project today"),
        markers=("kvnuser7",),
    ),
    Row(
        id="r7_apache_committer_home_bare_is_refused",
        source="PR #319 review round 7 (4687852992)",
        inp=Sample(body="notes at people.apache.org/~kvnuser7/notes"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r7_public_go_npm_docs_and_wiki_pages_stay_ordinary",
        source="PR #319 review round 7 (4687852992)",
        inp=Sample(
            body="see https://pkg.go.dev/golang.org/x/net/http2, https://registry.npmjs.org/lodash, https://docs.rs/releases/recent, https://en.wikipedia.org/wiki/Help:Contents and https://en.wikipedia.org/wiki/Mission:_Impossible"
        ),
        outcome=Written(
            text="see https://pkg.go.dev/golang.org/x/net/http2, https://registry.npmjs.org/lodash, https://docs.rs/releases/recent, https://en.wikipedia.org/wiki/Help:Contents and https://en.wikipedia.org/wiki/Mission:_Impossible"
        ),
    ),
    Row(
        id="r7_denylist_entry_with_a_sharp_s_matches_its_casefold",
        source="PR #319 review round 7 (4687852996)",
        inp=Sample(body="signed off by ZQKVNSTRASSE today", deny=("Zqkvnstraße",)),
        outcome=Refused("deny-list entry 1 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r7_denylist_entry_typed_decomposed_matches_composed_text",
        source="PR #319 review round 7 (4687852996)",
        inp=Sample(body="signed off by Zqkvnmüller today", deny=("Zqkvnmüller",)),
        outcome=Refused("deny-list entry 1 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r7_denylist_entry_typed_fullwidth_matches_ascii_text",
        source="PR #319 review round 7 (4687852996)",
        inp=Sample(body="signed off by zqkvnfw today", deny=("ｚｑｋｖｎｆｗ",)),
        outcome=Refused("deny-list entry 1 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r7_denylist_entry_folds_never_match_a_longer_token",
        source="PR #319 review round 7 (4687852996)",
        inp=Sample(
            body="the Zqkvnstrassenbahn and xzqkvnmüller stay", deny=("Zqkvnstraße", "zqkvnmüller")
        ),
        outcome=Written(text="the Zqkvnstrassenbahn and xzqkvnmüller stay"),
    ),
    Row(
        id="r7_unicode_mention_is_one_handle_replaced_whole",
        source="PR #319 review round 7 (pre-existing @müller corruption)",
        inp=Sample(body="thanks @zqmüller for the fix"),
        outcome=Written(text="thanks @author-2 for the fix"),
        markers=("zqm",),
    ),
    Row(
        id="r7_unicode_mention_next_to_its_ascii_head_mention",
        source="PR #319 review round 7 (pre-existing @müller corruption)",
        inp=Sample(body="cc @zqm and @zqmüller"),
        outcome=Written(text="cc @author-2 and @author-3"),
        markers=("zqm",),
    ),
    Row(
        id="r7_mention_followed_by_a_cjk_honorific_is_one_handle",
        source="PR #319 review round 7 (pre-existing @müller corruption)",
        inp=Sample(body="@zqkvnさん、ありがとう"),
        outcome=Written(text="@author-2、ありがとう"),
        markers=("zqkvn",),
    ),
    Row(
        id="r7_unicode_text_around_an_at_sign_is_ordinary",
        source="PR #319 review round 7 (pre-existing @müller corruption)",
        inp=Sample(body="write to jürgen@example.com, the café@home notes and `@müller` in code"),
        outcome=Written(
            text="write to jürgen@example.com, the café@home notes and `@müller` in code"
        ),
    ),
    Row(
        id="r8_url_password_holding_a_slash_is_refused",
        source="PR #319 review round 8 (4688674758)",
        inp=Sample(body="REDIS_URL=redis://:zqpw4471/zqcd9@redis:6379 now"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r8_url_password_holding_a_slash_on_localhost_is_refused",
        source="PR #319 review round 8 (4688674758)",
        inp=Sample(body="DATABASE_URL=postgres://app:zqpw4471/zqcd9@localhost/db"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r8_url_password_holding_a_slash_then_a_hash_is_refused",
        source="PR #319 review round 8 (4688674758)",
        inp=Sample(body="REDIS_URL=redis://app:zqpw4471/q#zqcd9@redis"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r8_url_password_holding_a_slash_percent_encoded_is_refused",
        source="PR #319 review round 8 (4688674758)",
        inp=Sample(body="dsn redis%3A%2F%2F%3Azqpw4471%2Fzqcd9%40redis%3A6379"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r8_https_password_holding_a_slash_on_a_public_host_is_refused",
        source="PR #319 review round 8 (4688674758)",
        inp=Sample(body="git clone https://app:zqpw4471/zqcd9@github.com/zqo/zqr.git"),
        outcome=Refused("unknown mailbox at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r8_a_path_at_after_a_one_label_host_is_refused",
        source="PR #319 review round 8 (4688674758)",
        inp=Sample(body="publish to http://verdaccio:4873/@scope/pkg"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r8_a_path_at_after_a_public_host_is_ordinary",
        source="PR #319 review round 8 (4688674758)",
        inp=Sample(
            body="see https://www.npmjs.com/package/@scope/name, https://unpkg.com/@babel/core@7.24.0/lib/index.js and https://cdn.jsdelivr.net/npm/@scope/pkg@1/x.js"
        ),
        outcome=Written(
            text="see https://www.npmjs.com/package/@scope/name, https://unpkg.com/@babel/core@7.24.0/lib/index.js and https://cdn.jsdelivr.net/npm/@scope/pkg@1/x.js"
        ),
    ),
    Row(
        id="r8_a_path_at_after_a_placeholder_host_is_ordinary",
        source="PR #319 review round 8 (4688674758)",
        inp=Sample(
            body="publish to http://localhost:4873/@scope%2fpkg and http://127.0.0.1:4873/@scope/pkg"
        ),
        outcome=Written(
            text="publish to http://localhost:4873/@scope%2fpkg and http://127.0.0.1:4873/@scope/pkg"
        ),
    ),
    Row(
        id="r8_an_at_in_a_query_or_a_fragment_is_ordinary",
        source="PR #319 review round 8 (4688674758)",
        inp=Sample(
            body="see https://example.com/search?q=a@b.c and https://example.com/doc#user@x"
        ),
        outcome=Written(
            text="see https://example.com/search?q=a@b.c and https://example.com/doc#user@x"
        ),
    ),
    Row(
        id="r8_a_path_at_on_an_unknown_host_is_rewritten_by_class",
        source="PR #319 review round 8 (4688674758)",
        inp=Sample(body="read https://medium.com/@zqwriter/post-1 today"),
        outcome=Written(text="read https://forge.example.com/org/project today"),
        markers=("medium.com", "zqwriter"),
    ),
    Row(
        id="r8_a_path_at_on_the_forge_host_keeps_its_shape",
        source="PR #319 review round 8 (4688674758)",
        inp=Sample(body="see https://github.com/zqo/zqr/blob/x/@types now"),
        outcome=Written(text="see https://forge.example.com/org/project/blob/x/@types now"),
        markers=("zqo/zqr",),
    ),
    Row(
        id="r9_numeric_label_host_mailbox_is_refused",
        source="PR #319 review round 9 (4689483320)",
        inp=Sample(body="write to zqkvn9@163.com for access"),
        outcome=Refused("unknown host at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r9_numeric_label_host_url_is_rewritten_and_its_path_learnt",
        source="PR #319 review round 9 (4689483320)",
        inp=Sample(body="see https://163.com/zqns9/zqrepo9/pull/3 now, the zqrepo9 of zqns9"),
        outcome=Written(
            text="see https://forge.example.com/org/project/pull/3 now, the project of org"
        ),
        markers=("163.com", "zqns9", "zqrepo9"),
    ),
    Row(
        id="r9_numeric_label_host_after_slashes_is_refused",
        source="PR #319 review round 9 (4689483320)",
        inp=Sample(body='<script src="//126.com/zqns9/zqrepo9/app.js"></script>'),
        outcome=Refused("unknown host at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r9_numeric_label_host_off_the_tld_list_after_slashes_is_refused",
        source="PR #319 review round 9 (4689483320)",
        inp=Sample(body="load //168.zqvip/zqns9/zqrepo9/app.js"),
        outcome=Refused("unknown host at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r9_numeric_label_host_scp_remote_is_rewritten",
        source="PR #319 review round 9 (4689483320)",
        inp=Sample(body="git clone git@360.cn:zqns9/zqrepo9.git then git@7.1.0.rc1:zqns9/zqrepo9"),
        outcome=Written(
            text="git clone git@forge.example.com:org/project.git then git@forge.example.com:org/project"
        ),
        markers=("360.cn", "7.1.0.rc1", "zqns9", "zqrepo9"),
    ),
    Row(
        id="r9_numeric_label_host_bare_before_a_path_is_refused",
        source="PR #319 review round 9 (4689483320)",
        inp=Sample(body="mirrored at 360.cn/zqns9/zqrepo9 and 8.163.com:8443 today"),
        outcome=Refused("unknown host at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r9_numeric_label_host_percent_encoded_is_refused",
        source="PR #319 review round 9 (4689483320)",
        inp=Sample(body="see https%3A%2F%2F163.com%2Fzqns9%2Fzqrepo9 now"),
        outcome=Refused("unknown host at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r9_numeric_label_private_host_mailbox_is_refused",
        source="PR #319 review round 9 (4689483320)",
        inp=Sample(stderr="rejected: zqkvn9@10.node1"),
        outcome=Refused("unknown host at exchanges[0].stderr"),
    ),
    Row(
        id="r9_numeric_version_tags_and_file_names_are_ordinary",
        source="PR #319 review round 9 (4689483320)",
        inp=Sample(
            body="bump 7.1.0.rc1 to 1.2.3.beta2, rails@7.1.0.rc1 and hibernate@5.4.0.Final; open 0.1.md:3, 2.0.py:10 and /gems/7.1.0.rc1/lib; v1.2.3"
        ),
        outcome=Written(
            text="bump 7.1.0.rc1 to 1.2.3.beta2, rails@7.1.0.rc1 and hibernate@5.4.0.Final; open 0.1.md:3, 2.0.py:10 and /gems/7.1.0.rc1/lib; v1.2.3"
        ),
    ),
    Row(
        id="r9_numbered_comments_and_decimals_are_ordinary",
        source="PR #319 review round 9 (4689483320)",
        inp=Sample(
            body="//1.build the list //2.get/set it //7.1.0.rc1/x, 163.com in prose, 3.14/2 and 10.5:3"
        ),
        outcome=Written(
            text="//1.build the list //2.get/set it //7.1.0.rc1/x, 163.com in prose, 3.14/2 and 10.5:3"
        ),
    ),
    Row(
        id="r9_account_route_mozilla_support_profile_url_is_rewritten",
        source="PR #319 review round 9 (4689483333)",
        inp=Sample(body="asked by https://support.mozilla.org/en-US/user/kvnuser9 today"),
        outcome=Written(text="asked by https://forge.example.com/org/project today"),
        markers=("kvnuser9", "support.mozilla.org"),
    ),
    Row(
        id="r9_account_route_mozilla_wiki_user_bare_is_refused",
        source="PR #319 review round 9 (4689483333)",
        inp=Sample(body="notes at wiki.mozilla.org/User:Kvnuser9"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r9_account_route_apache_personal_space_bare_is_refused",
        source="PR #319 review round 9 (4689483333)",
        inp=Sample(stderr="see cwiki.apache.org/confluence/display/~kvnuser9/Notes"),
        outcome=Refused("tenant path at exchanges[0].stderr"),
    ),
    Row(
        id="r9_account_route_apache_personal_space_key_url_is_rewritten",
        source="PR #319 review round 9 (4689483333)",
        inp=Sample(
            body="see https://cwiki.apache.org/confluence/spaces/viewspace.action?key=~kvnuser9 now"
        ),
        outcome=Written(text="see https://forge.example.com/org/project now"),
        markers=("kvnuser9", "cwiki.apache.org"),
    ),
    Row(
        id="r9_account_route_stack_overflow_id_alone_url_is_rewritten",
        source="PR #319 review round 9 (4689483333)",
        inp=Sample(body="see https://stackoverflow.com/users/918273645 for it"),
        outcome=Written(text="see https://forge.example.com/users/org for it"),
        markers=("918273645", "stackoverflow.com"),
    ),
    Row(
        id="r9_account_route_stack_overflow_id_alone_bare_is_refused",
        source="PR #319 review round 9 (4689483333)",
        inp=Sample(body="see stackoverflow.com/users/918273645 for it"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r9_account_route_wikipedia_user_title_query_url_is_rewritten",
        source="PR #319 review round 9 (4689483333)",
        inp=Sample(
            body="see https://en.wikipedia.org/w/index.php?title=User:Kvnuser9&action=history now"
        ),
        outcome=Written(text="see https://forge.example.com/org/project now"),
        markers=("kvnuser9", "wikipedia.org"),
    ),
    Row(
        id="r9_account_route_wikipedia_user_title_query_bare_is_refused",
        source="PR #319 review round 9 (4689483333)",
        inp=Sample(
            body="[talk](//en.wikipedia.org/w/index.php?action=edit&title=User_talk%3AKvnuser9)"
        ),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r9_public_wiki_page_and_project_space_are_ordinary",
        source="PR #319 review round 9 (4689483333)",
        inp=Sample(
            body="see https://en.wikipedia.org/w/index.php?title=Main_Page&oldid=1, https://wiki.mozilla.org/Firefox:Home, https://cwiki.apache.org/confluence/display/KAFKA/KIP-1 and https://support.mozilla.org/en-US/kb/x"
        ),
        outcome=Written(
            text="see https://en.wikipedia.org/w/index.php?title=Main_Page&oldid=1, https://wiki.mozilla.org/Firefox:Home, https://cwiki.apache.org/confluence/display/KAFKA/KIP-1 and https://support.mozilla.org/en-US/kb/x"
        ),
    ),
    Row(
        id="r9_public_wiki_page_stack_overflow_listing_is_ordinary",
        source="PR #319 review round 9 (4689483333)",
        inp=Sample(
            body="see https://stackoverflow.com/users?tab=Reputation and https://stackoverflow.com/users/login"
        ),
        outcome=Written(
            text="see https://stackoverflow.com/users?tab=Reputation and https://stackoverflow.com/users/login"
        ),
    ),
    Row(
        id="r9_numeric_label_host_under_a_git_user_is_refused",
        source="PR #319 review round 9 (4689483320)",
        inp=Sample(body="dsn redis://git@163.com/zqpage9 and https://163.com/zqns9/zqrepo9 now"),
        outcome=Refused("unknown host at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r9_numeric_label_authority_before_a_path_at_is_refused",
        source="PR #319 review round 9 (4689483320)",
        inp=Sample(body="dsn redis://163.com/zqpw9@redis now"),
        outcome=Refused("unknown host at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r9_numeric_label_host_before_a_path_holding_a_mailbox_is_refused",
        source="PR #319 review round 9 (4689483320)",
        inp=Sample(body="at 360.cn/zqkvn9@pypi.org/zqns9/zqrepo9 now"),
        outcome=Refused("unknown host at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_url_password_cut_by_a_bracket_is_refused",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see https://deploy:S3cr]tPart@localhost/db"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_url_password_cut_by_a_slash_and_a_bracket_is_refused",
        source="PR #319 review round 10 (4688674758)",
        inp=Sample(body="see https://deploy:Ab/c]d9tail@redis:6379/x"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_url_password_cut_in_a_stderr_is_refused",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(stderr="fatal: https://deploy:S3cr|tPart@localhost/db"),
        outcome=Refused("url userinfo at exchanges[0].stderr"),
    ),
    Row(
        id="r10_audit_fuzz_01",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ssh://u:zqsec]zqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_02",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ssh://u:zqsec#*zqsec@example.com/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_03",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ftp://u:zqseca`\\zqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_04",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ftp://u:zqsec)?zqsec@example.com/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_05",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ftp://u:zqsec[,zqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_06",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see https://u:zqsec;*[zqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_07",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ftp://u:zqsec'#}zqsec@127.0.0.1/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_08",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see https://u:zqsec||zqsec@127.0.0.1/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_09",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ftp://u:zqsec)^!zqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_10",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ssh://u:zqsec|(zqsec@127.0.0.1/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_11",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ssh://u:zqsec[$]zqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_12",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see https://u:zqsec`bzqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_13",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ssh://u:zqsec~]zqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_14",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ssh://u:zqsec`+-zqsec@example.com/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_15",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ssh://u:zqsec#}zqsec@127.0.0.1/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_16",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see https://u:zqsec=]zqsec@127.0.0.1/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_17",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ftp://u:zqsec%$`zqsec@127.0.0.1/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_18",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ssh://u:zqsec)[zqsec@example.com/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_19",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see https://u:zqsec](zqsec@example.com/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_20",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ssh://u:zqseca$[zqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_21",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ssh://u:zqsec`zqsec@example.com/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_22",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see git://u:zqsec{#zqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_23",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see git://u:zqsec~]zqsec@127.0.0.1/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_24",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see git://u:zqsec&[zqsec@127.0.0.1/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_25",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ssh://u:zqsec+/{zqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_26",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ssh://u:zqsec|*zqsec@example.com/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_27",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see git://u:zqsec[{zqsec@127.0.0.1/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_28",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ssh://u:zqsec/'bzqsec@127.0.0.1/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_29",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ftp://u:zqsec)#zqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_30",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see https://u:zqsec/}zqsec@127.0.0.1/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_31",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see https://u:zqsec`?zqsec@example.com/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_32",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ftp://u:zqsec|)!zqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_33",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ftp://u:zqsec\\'zqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_34",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see git://u:zqsec|~.zqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_35",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ssh://u:zqsecb]'zqsec@127.0.0.1/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_36",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ftp://u:zqsec`)|zqsec@example.com/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_37",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see https://u:zqsec#[bzqsec@127.0.0.1/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_38",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ftp://u:zqsec\\~}zqsec@example.com/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_39",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ssh://u:zqsec.&|zqsec@127.0.0.1/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_40",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ftp://u:zqsec`bzqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_41",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ssh://u:zqsec]zqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_42",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ftp://u:zqsec/,!zqsec@127.0.0.1/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_43",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ssh://u:zqsec],zqsec@localhost/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_44",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see https://u:zqsec[%zqsec@127.0.0.1/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_45",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see https://u:zqsec/`1zqsec@[::1]:80/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_audit_fuzz_46",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see ftp://u:zqsec'[zqsec@127.0.0.1/db end"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_url_password_cut_by_a_double_quote_is_refused",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body='dsn postgres://:zqhead"zqtail@localhost/db'),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_url_password_cut_by_an_opening_angle_is_refused",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="dsn redis://:zqhead<zqtail@localhost:6379/0"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_url_password_cut_by_a_closing_angle_is_refused",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="dsn amqp://:zqhead>zqtail@127.0.0.1"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_url_password_cut_by_an_encoded_space_is_refused",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="dsn redis://:zqhead&#32;zqtail&#64;localhost/0"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_url_password_cut_by_a_no_break_space_is_refused",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="dsn ftp://app:zqhead\xa0zqtail@localhost/x"),
        outcome=Refused("unknown host at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_url_password_cut_by_a_space_is_refused",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see https://deploy:zqhead zqtail@localhost/db"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_url_password_cut_by_a_comma_and_an_encoded_at_is_refused",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see https://deploy:zqhead,zqtail%40localhost/db"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_url_password_cut_by_a_bracket_after_a_user_that_is_a_mailbox_is_refused",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see https://zqj@corp.zqi:12]zqtail@localhost/db"),
        outcome=Refused("unknown mailbox at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_url_password_cut_by_a_quote_after_a_user_that_is_a_dotted_name_is_refused",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body='see https://ci.zqbot"zqtail@localhost/db'),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_url_password_cut_by_a_brace_after_digits_in_the_place_of_a_port_is_refused",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="see https://ci.zqbot:12/zqhead{zqtail@localhost/db"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_userinfo_a_learnt_host_would_hide_is_refused",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="dsn redis://zqdeploy:12/zqtail@localhost and https://zqdeploy/ns/repo"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_userinfo_an_encoded_at_after_an_escape_is_refused",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(body="dsn rediss://deploy:*~$bzqtail\\u0040git.zqcorp.io/ns/repo"),
        outcome=Refused("url userinfo at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_markdown_and_tables_around_urls_are_ordinary",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(
            body="[a](https://pypi.org/x)[b](https://www.npmjs.com/package/@scope/x) |https://pypi.org/p|@types/node| (https://docs.python.org/3/),mailto:a@example.com"
        ),
        outcome=Written(
            text="[a](https://pypi.org/x)[b](https://www.npmjs.com/package/@scope/x) |https://pypi.org/p|@types/node| (https://docs.python.org/3/),mailto:a@example.com"
        ),
    ),
    Row(
        id="r10_quoted_and_bracketed_urls_are_ordinary",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(
            body='{"homepage":"https://pypi.org","by":"a@example.com"} <https://pypi.org><a@example.com> [https://pypi.org/x] `https://pypi.org/y`'
        ),
        outcome=Written(
            text='{"homepage":"https://pypi.org","by":"a@example.com"} <https://pypi.org><a@example.com> [https://pypi.org/x] `https://pypi.org/y`'
        ),
    ),
    Row(
        id="r10_placeholder_userinfos_and_bare_schemes_are_ordinary",
        source="PR #319 review round 10 (4683464677)",
        inp=Sample(
            body='set postgres://<user>:<password>@db.example.com:5432/db, then url = "https://"+host+"/@x"'
        ),
        outcome=Written(
            text='set postgres://<user>:<password>@db.example.com:5432/db, then url = "https://"+host+"/@x"'
        ),
    ),
    Row(
        id="r10_host_whose_last_label_is_led_by_a_digit_is_refused",
        source="PR #319 review round 10 (4687852986)",
        inp=Sample(body="mail zqkvn@ci.1node now"),
        outcome=Refused("unknown mailbox at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_host_whose_last_label_is_led_by_a_digit_in_a_dsn_is_refused",
        source="PR #319 review round 10 (4687852986)",
        inp=Sample(body="dsn redis://cache.1dc:6379/0 now"),
        outcome=Written(text="dsn redis://forge.example.com:6379/0 now"),
        markers=("cache.1dc",),
    ),
    Row(
        id="r10_host_whose_last_label_is_led_by_a_digit_after_an_scp_user_is_refused",
        source="PR #319 review round 10 (4687852986)",
        inp=Sample(body="scp root@gitlab.1dc:/etc now"),
        outcome=Refused("unknown mailbox at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_url_authority_with_a_one_character_last_label_is_rewritten",
        source="PR #319 review round 10 (4687852986)",
        inp=Sample(body="see https://zqgit.x/zqns1/zqrepo1 now"),
        outcome=Written(text="see https://forge.example.com/org/project now"),
        markers=("zqgit.x", "zqns1"),
    ),
    Row(
        id="r10_dsn_authority_with_a_one_character_last_label_is_refused",
        source="PR #319 review round 10 (4687852986)",
        inp=Sample(body="dsn redis://zqcache.x:6379/0 now"),
        outcome=Written(text="dsn redis://forge.example.com:6379/0 now"),
        markers=("zqcache.x",),
    ),
    Row(
        id="r10_version_ranges_after_an_at_are_ordinary",
        source="PR #319 review round 10 (4687852986)",
        inp=Sample(
            body="uses: actions/checkout@v4.x, node@18.x, pkg@1.0.0-rc1, x@v1.2b3 and a@b.c"
        ),
        outcome=Written(
            text="uses: actions/checkout@v4.x, node@18.x, pkg@1.0.0-rc1, x@v1.2b3 and a@b.c"
        ),
    ),
    Row(
        id="r10_one_character_last_label_after_a_mailbox_at_NG4_17",
        source="PR #319 review round 10 (4687852986)",
        inp=Sample(body="mail zqu@ci.x now"),
        outcome=Written(text="mail zqu@ci.x now"),
        residual=True,
    ),
    Row(
        id="r10_idn_mailbox_with_combining_marks_devanagari_is_refused",
        source="PR #319 review round 10 (4684965361)",
        inp=Sample(body="mail zqhans@उदाहरण.भारत now"),
        outcome=Refused("residual host 4 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_idn_mailbox_with_combining_marks_thai_is_refused",
        source="PR #319 review round 10 (4684965361)",
        inp=Sample(body="mail zqhans@สำนัก.th now"),
        outcome=Refused("residual host 4 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_idn_mailbox_with_combining_marks_tamil_is_refused",
        source="PR #319 review round 10 (4684965361)",
        inp=Sample(body="mail zqhans@தமிழ்.com now"),
        outcome=Refused("residual host 4 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_idn_mailbox_with_combining_marks_vocalised_arabic_is_refused",
        source="PR #319 review round 10 (4684965361)",
        inp=Sample(body="mail zqhans@مَثال.com now"),
        outcome=Refused("residual host 4 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_idn_mailbox_with_combining_marks_joiner_is_refused",
        source="PR #319 review round 10 (4684965361)",
        inp=Sample(body="mail zqhans@क्\u200dष.com now"),
        outcome=Refused("residual host 4 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_idn_scp_with_combining_marks_is_refused",
        source="PR #319 review round 10 (4684965361)",
        inp=Sample(body="git clone git@उदाहरण.com:zqns1/r.git"),
        outcome=Refused("residual host 4 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_idn_network_path_with_combining_marks_is_refused",
        source="PR #319 review round 10 (4684965361)",
        inp=Sample(body="src=//git.தமிழ்.com/zqns1/r"),
        outcome=Refused("residual host 4 at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_prose_with_combining_marks_is_ordinary",
        source="PR #319 review round 10 (4684965361)",
        inp=Sample(
            body="हिन्दी में एक वाक्य। ราคา 1.000 บาท a/b ⚠️docs.python.org/3 1️⃣www.example.com உதாரணம் ok"
        ),
        outcome=Written(
            text="हिन्दी में एक वाक्य। ราคา 1.000 บาท a/b ⚠️docs.python.org/3 1️⃣www.example.com உதாரணம் ok"
        ),
    ),
    Row(
        id="r10_account_page_go_badge",
        source="PR #319 review round 10 (4687852992)",
        inp=Sample(body="see https://pkg.go.dev/badge/github.com/zqowner/r.svg now"),
        outcome=Written(text="see https://forge.example.com/org/project now"),
        markers=("zqowner",),
    ),
    Row(
        id="r10_account_page_go_mod",
        source="PR #319 review round 10 (4687852992)",
        inp=Sample(body="see pkg.go.dev/mod/github.com/zqowner/r now"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_account_page_go_search",
        source="PR #319 review round 10 (4687852992)",
        inp=Sample(body="see https://pkg.go.dev/search?q=github.com%2Fzqowner now"),
        outcome=Written(text="see https://forge.example.com/search now"),
        markers=("zqowner",),
    ),
    Row(
        id="r10_account_page_go_cached_only",
        source="PR #319 review round 10 (4687852992)",
        inp=Sample(
            body="see https://proxy.golang.org/cached-only/github.com/zqowner/r/@v/list now"
        ),
        outcome=Written(text="see https://forge.example.com/org/project now"),
        markers=("zqowner",),
    ),
    Row(
        id="r10_account_page_gopkg_owner",
        source="PR #319 review round 10 (4687852992)",
        inp=Sample(body="see pkg.go.dev/gopkg.in/zqowner/pkg.v2 now"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_account_page_roundup_user",
        source="PR #319 review round 10 (4687852992)",
        inp=Sample(body="see bugs.python.org/user9182736 now"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_account_page_phonebook_uid",
        source="PR #319 review round 10 (4687852992)",
        inp=Sample(body="see https://home.apache.org/phonebook.html?uid=zqowner now"),
        outcome=Written(text="see https://forge.example.com/org now"),
        markers=("zqowner",),
    ),
    Row(
        id="r10_account_page_pontoon",
        source="PR #319 review round 10 (4687852992)",
        inp=Sample(body="see https://pontoon.mozilla.org/contributors/zqowner/ now"),
        outcome=Written(text="see https://forge.example.com/org/project/ now"),
        markers=("zqowner",),
    ),
    Row(
        id="r10_account_page_nuget_owner",
        source="PR #319 review round 10 (4687852992)",
        inp=Sample(body="see https://www.nuget.org/packages?q=json+owner%3Azqowner now"),
        outcome=Written(text="see https://forge.example.com/org now"),
        markers=("zqowner",),
    ),
    Row(
        id="r10_account_page_npm_search",
        source="PR #319 review round 10 (4687852992)",
        inp=Sample(
            body="see https://registry.npmjs.org/-/v1/search?text=react%20maintainer%3Azqowner now"
        ),
        outcome=Written(text="see https://forge.example.com/-/v1/search now"),
        markers=("zqowner",),
    ),
    Row(
        id="r10_account_page_prow_author",
        source="PR #319 review round 10 (4687852992)",
        inp=Sample(body="see prow.k8s.io/?author=zqowner now"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_account_page_prow_pr_query",
        source="PR #319 review round 10 (4687852992)",
        inp=Sample(body="see prow.k8s.io/pr?query=is%3Apr%20author%3Azqowner now"),
        outcome=Refused("tenant path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_account_page_wikipedia_ucuser",
        source="PR #319 review round 10 (4687852992)",
        inp=Sample(
            body="see https://en.wikipedia.org/w/api.php?action=query&list=usercontribs&ucuser=zqowner now"
        ),
        outcome=Written(text="see https://forge.example.com/org/project now"),
        markers=("zqowner",),
    ),
    Row(
        id="r10_public_pages_of_the_same_hosts_are_ordinary",
        source="PR #319 review round 10 (4687852992)",
        inp=Sample(
            body="see https://pkg.go.dev/gopkg.in/yaml.v3 https://pkg.go.dev/badge/golang.org/x/mod.svg https://pkg.go.dev/search?q=json https://bugs.python.org/issue12 https://home.apache.org/phonebook.html?pmc=kafka https://www.nuget.org/packages?q=json https://prow.k8s.io/?state=failure"
        ),
        outcome=Written(
            text="see https://pkg.go.dev/gopkg.in/yaml.v3 https://pkg.go.dev/badge/golang.org/x/mod.svg https://pkg.go.dev/search?q=json https://bugs.python.org/issue12 https://home.apache.org/phonebook.html?pmc=kafka https://www.nuget.org/packages?q=json https://prow.k8s.io/?state=failure"
        ),
    ),
    Row(
        id="r10_home_path_wsl_capitals_is_refused",
        source="PR #319 review round 10 (4684965373)",
        inp=Sample(body="open /mnt/c/USERS/zqlogin/x now"),
        outcome=Refused("generic class home_path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_home_path_double_slash_is_refused",
        source="PR #319 review round 10 (4684965373)",
        inp=Sample(body="open /mnt/c//Users//zqlogin now"),
        outcome=Refused("generic class home_path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_home_path_docker_desktop_is_refused",
        source="PR #319 review round 10 (4684965373)",
        inp=Sample(body="open /host_mnt/c/Users/zqlogin/x now"),
        outcome=Refused("generic class home_path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_home_path_windows_capitals_is_refused",
        source="PR #319 review round 10 (4684965373)",
        inp=Sample(body="open C:\\USERS\\zqlogin now"),
        outcome=Refused("generic class home_path at exchanges[0].stdout[0].body"),
    ),
    Row(
        id="r10_routes_named_users_are_ordinary",
        source="PR #319 review round 10 (4684965373)",
        inp=Sample(body="GET /users/octo, /api/v3/users/x, /mnt/c/Windows/x and /USERS/x"),
        outcome=Written(text="GET /users/octo, /api/v3/users/x, /mnt/c/Windows/x and /USERS/x"),
    ),
)
