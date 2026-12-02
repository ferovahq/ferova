# SP-RECORDER-REDACTS-BY-CLASS: amendments 0.21 to 0.32

Moved verbatim from `docs/specs/2026-11-18_SP-RECORDER-REDACTS-BY-CLASS_the-forge-recorder-writes-class-words-and-drops-names-at-record-time.md` at 0.33, so that no file of the change outgrows what the review reads whole. The spec states the rules in force; this file keeps the reasoning and evidence of each step. Test names are as written at the time: the redaction tests now live in `tests/unit/test_forge_recording_redaction*.py`.

Amendment (0.21, 2026-11-23, one Fable agent, after the 0.20 verifier's
NO-GO and the owner's scope change: the red points only, every green rule
untouched; the diagnosis is `tmp/fable021/DIAGNOSIS.md`, the untouched
preferences `tmp/fable021/DEFERRED.md`). Each of the three blocking items
was a missing **generator dimension** of the 0.20 sweep, not a missing
example, and each gets its dimension (1 060 cells join the 4 088):
(a) **Everything before `/-/` is an identity** (D1b, D7 source 3, B1):
`path_identity` read the GitLab separator only with two or more segments
before it, so `https://<host>/<ns>/-/issues` kept `<ns>` on every host
class, live and offline, and `known_values` skipped a text path with no
repository unless it went through an API root. Now one segment before
`-` is the namespace (`<group>/-/issues`, `<user>/-/snippets`), two or
more are the namespace and the repository, and after an owner root every
segment up to the separator is the namespace (`groups/<g>/<sub>/-/epics`,
`users/<u>/-/snippets`); `groups` joins the owner roots and the API roots;
`_api_route` counts a `-` after a first segment as naming an owner. The
placeholder is `org/-/<route>`. Three assertions that enshrined
`foo/-/jobs/5` → `foo` kept are corrected under the verifier's proof.
Dimension: `route_cells`, 17 forge route grammars (GitLab `/-/`, `groups`,
`users`; GitHub `orgs`, `users`, `repos`; Gitea `org` and its API;
Bitbucket's repository route) × 5 host classes × 2 schemes, the identity
planted and the route words held unreplaced (157 cells). The path after a
public forge host is still not read (D7): `https://gitlab.com/<g>/-/x` is
rewritten by the convenience layer alone.
(b) **A mention-only handle equal to a language word is the named residual
NG4-13** (D2, B2, decided under the owner's goal): `cc @test`, `@main`,
`@link` of a non-participant whose login is one of the 425
`LANGUAGE_AT_WORDS` is written in its `@` form, since the finder cannot
tell the handle from the word by construction; narrowing the skip set to a
syntactic context (doc tags in a comment, annotations line-leading) would
rewrite 33 ordinary mention cells of the sweep (`cc @param please`,
`(@Override)`) and pasted Swift or Java (`completion: @escaping`) to
`@author-n`, and would not close a line-leading `@test please review`, the
commonest mention shape; where the goals conflict for one shape the
owner's tie-break is ordinary text with a named residual. A participant's
login equal to a language word is a known value: replaced wherever it
stands (`cc @test please review, test` with `test` the comment's author →
`cc @author please review, author`), refused when it survives. Dimension:
`language_word_cells`, every word mention-only (written) and as a
participant's login (replaced; a word shorter than `NEEDLE_MIN_LENGTH` is
the D7 needle refusal; the one class word is skipped), 849 cells.
(c) **A recording nested past the readers is refused, never crashed on**
(D3, B3): `decode_json_values` caught the decode error only, so a body of
20 000 `[` raised `RecursionError` out of `record()`. Measured after
catching it with the decode error: such a text is text and is written; a
value that **does** decode (depth 990 under Python 3.12, whose C decoder
goes deeper than the Python frame limit) still crashed a recursive reader.
`record()` and `redact_fixture()` now turn a `RecursionError` of any reader
into the named refusal `nesting too deep` (`UnclassifiedValueError` live,
`ResidualValueError` offline), nothing written: the readers' bound is the
interpreter's, and a fixed depth constant would have been a second, false
boundary (string-in-string layers defeat any per-value bound). No
committed forge answer nests past 12. The oracle has no recursion.
Dimension: `nesting_cells`, depth 1 to 20 000 in three shapes and three
positions, shallow cells ordinary, deep ones `BOUNDED` (written or refused
as `nesting too deep`, never a crash), 54 cells.
(d) **The three operator mutants the verifier found alive are pinned**:
M21 (`_BRACKETED` 45 → 39 characters: the 45-character fully expanded
mapped literal is a host, led, and a public address, un-led), R01
(`_path_after` reads the path after a five-digit port) and R13
(`_kept_host` compares the placeholder casefolded; asserted directly,
since `urlsplit` lowercases every host the text rewrite hands it). They
were outside the 0.20 operator classes (a constant mutated by `+1`, a
regex string never, `_kept_host` not in the function list), so the 0.20
line "0 non-equivalent survivors" holds for the sites it ran and not for
these three; corrected in AC3.
(e) **Wrong facts corrected**: NG4-11 said "a third-party host" where the
rule applies to every host (the instance, a public forge, a third party);
amendment (p) said "4 residuals" among the `v20_` rows where 3 carry the
flag; the timings of (n) and AC8 (5 000 URLs in 0.15 s, a 1.2 MB diff in
1.3 s) were the oracle's alone, not `record()`'s — `record()` on 1 000
URLs on distinct hosts takes 37.7 s, 37.0 s of it in `closure.residual`
(one `token_pattern` compiled per value per string; the `re` cache holds
512), measured by `cProfile` and deferred by the owner's scope; the
mutation claim, above. Left as they were by the owner's scope change and
listed in `tmp/fable021/DEFERRED.md`: the performance of `record()`, the
`home_path` refusal of CI runner homes, the scp branch of NG4-11, the
stdin parity case, Bitbucket's `workspace` route and 2.0 API, the route
words on the recorded instance. Corpus at 0.21: 815 rows = 558 planted +
257 ordinary = 742 written + 73 refused, 18 residuals; 15 rows `v21_` (13
planted, 2 ordinary, 2 residuals).

Amendment (0.22, 2026-11-23, one Fable agent, after the 0.21 verifier's
NO-GO and the owner's scope: the red points only, every green rule
untouched, the preferences of `tmp/fable021/DEFERRED.md` still deferred).
The four red points are one class — a forge route or a package-registry
grammar whose identity sits elsewhere than the generic `<ns>/<repo>`
reading assumes — and get one table-driven rule in `path_identity`:
**reserved route words are never an identity, and identity slots are
given per grammar** (D1b, D7 source 3). Run against the 0.21 code the
new sweep dimension finds 594 failing cells in the four classes (46
leaks, 548 corruptions, `tmp/fable022/sweep_base.log`); at 0.22, 0.
(a) **A reserved route word is never an identity** (the corruption
`uploads` → `org`). `_RESERVED_ROUTE_WORDS` holds GitLab's top-level
words — the owner's list: `uploads`, `help`, `explore`, `admin`,
`dashboard`, `snippets`, `search`, `public`, `s`, `files`, `assets`,
`import`, `oauth`, `jwt`, `.well-known`, `-` — and the words GitHub
(`marketplace`, `settings`, `login`, `notifications`, `topics`, …), Gitea
(`repo`, `milestones`, `attachments`, `avatars`) and Bitbucket
(`account`, `plugins`) reserve and let no user or group take; a path led
by one, in any case, names no one: nothing is learnt and the word is
written as it stands. `user` stays out: `<host>/user/<repo>` is the
stand-in of every documentation example and the regression row
`reg_short_third_party_url_x_com` keeps it rewritten. An identity that
follows a reserved word is not read: NG4-14, below. Named test
`test_a_reserved_route_word_is_never_an_identity`.
(b) **The Web IDE reads its project path** (the leak `<ns>/<repo>` kept
in `/-/ide/project/<ns>/<repo>/edit/<branch>/-/<path>`, every host
class). After `-/ide/project/` the segments up to an IDE word (`edit`,
`blob`, `tree`, `merge_requests`, `_IDE_ROUTES`) or the end are the
namespace and the repository, subgroups included; `_api_route` counts
the route as naming an owner, so a text path with the namespace alone is
learnt. Written `-/ide/project/org/project/edit/…`. Named test
`test_a_web_ide_route_reads_its_project_path`.
(c) **An owner root reads the identity slots of its grammar** (the leaks
`<repo>` in Bitbucket Server's `users/<u>/repos/<repo>/…` and the team
slug in GitHub's `orgs/<o>/teams/<team>`). `_IDENTITY_SLOTS` names, per
root, the route word that opens the next slot and its placeholder:
`users/<u>/repos/<r>` and `projects/<KEY>/repos/<r>` name a repository
(`users/org/repos/project`), `orgs/<o>/teams/<t>` a team, a namespace of
people (`orgs/org/teams/org`), in the `api/vN/` shape too;
`_follow_segments` reads the whole path of a project route so
`known_values` learns what `redact_url` writes. Named test
`test_an_owner_root_reads_the_identity_slots_of_its_grammar`.
(d) **A package tarball before a dash names no one** (the corruption
`lodash` → `org` from `<pkg>/-/<pkg>-<version>.tgz` on a registry host
that is not allowlisted). A segment followed by `/-/<same segment>-
<version>.tgz` is a package, scoped (`@scope/<pkg>/-/<pkg>-<v>.tgz`) or
under a Nexus `repository/<repo>/` prefix, neither a namespace nor a
repository: the host is replaced when it is private, the path is written
as it stands. `yarnpkg.com` and `npmmirror.com` join the allowlist (28
suffixes), so a yarn.lock line is kept whole. Named test
`test_a_package_tarball_before_a_dash_names_no_one`.
(e) **The survivor N14 is pinned**: the owner after an owner root ends
at the FIRST `-`; `groups/<g>/-/epics/-/x` keeps its second dash as a
route. Named test `test_the_owner_root_stops_at_the_first_dash`. Two
mutants of the new code had no assertion telling them from it (a project
route read only from five segments, the `dash < 1` guard of the tarball
check) and are pinned too.
(f) **Dimension added.** `route_cells` gains nine route grammars (the
Web IDE in five shapes, Bitbucket Server's two repository routes,
GitHub's team slug and its API shape) on the five host classes; every
forge's reserved words, from the sweep's own per-forge table and not
from the code under test, in two shapes on the five host classes; the
npm tarball grammar in five shapes (plain, scoped, Nexus prefix,
prerelease, a yarn.lock diff) on the five host classes and five registry
hosts: 1 183 route cells, up from 157; the sweep holds 6 174 cells.
Fourteen `v22_` rows join the corpus (10 planted, 4 ordinary): 829 rows
= 568 planted + 261 ordinary = 756 written + 73 refused, 18 residuals.
(g) **One old probe line changes.** `tmp/verify018/probes.py`
`p02_unknown_host_dot_segment` planted a namespace after `.well-known`
(`<host>/.well-known/<ns>`); under (a) the segment after a reserved word
is not read (RFC 8615 well-known URIs never name a user), so the probe
now reports that cell as a leak: it is NG4-14, not a regression; the
017 and 019 probe sets are identical line for line.

Amendment (0.23, 2026-11-23, one Fable agent, after the 0.22 verifier's
NO-GO and the owner's scope: the two red points only, every green rule
untouched, the verifier's other findings measured and appended to
`tmp/fable021/DEFERRED.md`).
(a) **A remote names a repository by construction** (the regression: a
recorded remote whose namespace is one of the 35 `_RESERVED_ROUTE_WORDS`
— nine are real GitHub accounts, `jwt` and `assets` among them — lost
its namespace and repository as known values, since `path_identity`
applied the reserved-word rule to the remote's path). The rule is a URL
path's. `path_identity(segments, remote=True)` reads a remote as
`<ns>/…/<repo>` (`_repository_path`, the generic reading, a lone segment
the namespace) whatever its first word, and `known_values` passes the
remote through it; the structured URL fields (`web_url`, `avatar_url`)
keep the route grammar, so an avatar under `uploads/-/system/…` still
names no one. Live and offline agree on `snippets/<repo>` (the 0.22
verifier's parity cell), both learning the two values from the remote;
`jwt` and `s` are shorter than `NEEDLE_MIN_LENGTH` and are the D7
configuration error (`needle segment 1: too short`), as any short
structured value since 0.10. The price is that of every known value: the
word is replaced wherever it stands (`the snippets page` → `the org page`
when the remote is `snippets/<repo>`). Named test
`test_a_remote_path_names_a_repository_by_construction`; rows
`v23_remote_namespace_reserved_word_*`; sweep cells `remote:<word>`, one
per reserved word an account may carry.
(b) **The scope of GitLab's npm registry is a root group** (the leak:
`@<scope>` kept on the instance). On `api/v<N>/packages/npm/`,
`api/v<N>/projects/<id>/packages/npm/` and
`api/v<N>/groups/<id>/-/packages/npm/` (`_npm_registry`) a segment
`@<scope>` or `@<scope>%2F<pkg>` (`_NPM_SCOPE_RE`) carries a root group
of the instance by construction — GitLab's registry accepts no other
scope (0.24: this premise is false and the rule is withdrawn, 0.24 (c)) —
so the scope is the namespace, written `@org`, in the tarball
path (`@<s>/<p>/-/<p>-<v>.tgz`), in GitLab's own file name
(`@<s>/<p>/-/@<s>/<p>-<v>.tgz`, which the generic reading corrupted at
0.22 into `org/project/-/org/project-1.0.0.tgz`), in the encoded metadata
path and under `-/package/…/dist-tags`; the package and its files name no
one; what stands before `packages/npm` (`projects/<id>`, `groups/<id>/-`)
reads as at 0.22. Decided under the owner's goal for every other host: a
scoped tarball on a private registry (`npm.<corp>/@<s>/<p>/-/<p>-<v>.tgz`,
a Nexus `repository/<r>/@babel/core/-/…`) stays ordinary text — the
namespace rule there would turn every proxied public scope (`@babel`,
`@types`) into `org`, the corruption the sweep's Nexus cells measure —
and the third party's scope it may carry is the named residual NG4-15.
Named test `test_a_gitlab_npm_scope_is_a_root_group`; rows
`v23_gitlab_npm_scope_*`, `v23_gitlab_npm_unscoped_package_names_no_one`,
`v23_scoped_tarball_on_a_private_registry_keeps_its_scope_NG4_15`,
`v23_scoped_tarball_on_a_nexus_proxy_keeps_its_scope`; sweep grammars
`gitlab_npm_*` (five shapes on the five host classes).
(c) **The roots are matched in any case.** `core[2] in _API_RESOURCES`,
`core[0] == "repos"` and `core[0] in _API_RESOURCES` compared raw while
`_project_root`, the reserved words and `_ide_route` casefold:
`API/V4/Repos/<o>/<r>` read `API`, `V4`, `Repos` and `<o>` as a
four-segment namespace. Casefolded now, the root word written as it
stands. Named test `test_an_owner_root_is_read_in_any_case`; row
`v23_api_resource_root_in_upper_case_reads_its_identity`.
(d) **Facts corrected.** NG4-14 cited the ordinary rows
`v22_*_reserved_word_*` as its rows; it cites the live row
`v22_gitlab_s_redirect_identity_after_a_reserved_word_NG4_14` now (the
instance host replaced, the identity after `s/` written; the `residual`
flag of the corpus asks for a byte-identical text, which no row on a
private host can give, so the row is planted by its host marker and
named for the residual). The sweep's module docstring claimed an
expectation computed "never from the code under test"; its `logins`
dimension enumerates `LANGUAGE_AT_WORDS`, `CLASS_WORD_RE` and
`NEEDLE_MIN_LENGTH` and its string walker decodes with
`decode_json_values`; the docstring says so and names the route tables as
the sweep's own.
(e) **Counts.** Fourteen `v23_` rows (14 planted, 1 of them refused) and
one `v22_` row join the corpus: 844 rows = 583 planted + 261 ordinary =
770 written + 74 refused, 18 residuals. The `routes` dimension holds
1 266 cells (0.22: 1 183). Out of scope by the owner's brief, measured
and appended to `tmp/fable021/DEFERRED.md`: the GitHub identity slots
`orgs/<o>/members/<login>`, `teams/<t>/memberships/<login>`,
`repos/<o>/<r>/collaborators/<login>` and the others (7 cells), Bitbucket
Server's `scm/~<user>/<repo>.git`, GitLab's Maven artifacts, the allowlist
for maven.org, helm.sh, bitnami, rubygems, packagist and anaconda, the
NG4-14 grammars, and the verifier's seven cells that list a package name
both as a marker and as a kept word.

Amendment (0.24, 2026-11-23, one implementer, after the 0.23 verifier's
NO-GO and the owner's scope: « on garde tout le reste qui est vert, on n'y
touche pas, on travaille sur les points rouges »; every green rule
untouched, `tmp/fable021/DEFERRED.md` still deferred).
The class of the three red items is one: since 0.22 the reserved-word rule
(`_RESERVED_ROUTE_WORDS`) applies to a TEXT route path only, never to a
hard source, and 0.23 had exempted the flat remote alone; at 0.21, before
the table existed, every cell below was right.
(a) **A nested remote under a reserved root word is one namespace** (B1-a,
the parity break: a remote `<word>/<sub>/<repo>` learnt both segments, but
a text path led by the word is written as it stands, so the live recorder
wrote `org/org/project` and the offline transform, reading that text
again, `org/project`; 14 cells of the 0.23 verifier). One rule, read the
same way live and offline: a hard identity path — the remote, an argv API
path — yields the namespace every segment but the last and the repository
the last, whatever the words (`path_identity(remote=True)`), and a
namespace of two segments or more is a value as each of its leading paths
too (`<word>/<sub>` → `org`, `known_values`), so the text path the route
grammar keeps is written `org/project` (after a `/-/` route, on the project
and group pages, in a clone address) and is a fixed point. A nested remote
whose words are no reserved ones was already written so by the route
grammar. Named test
`test_every_hard_identity_path_reads_a_repository_path_by_construction`;
`test_a_remote_path_names_a_repository_by_construction` pinned the
defective `org/org/project` and pins `org/project` now; rows
`v24_nested_remote_under_reserved_root_*` (GitLab subgroups under
`marketplace`, `uploads`, `settings`); sweep cells `remote:nested:<word>:*`.
(b) **An argv API path names a repository by construction** (B1-b, the
leak: `repos/<word>/<repo>/…` and `projects/<word>%2F<repo>/…` in argv
went through the route grammar, so a reserved namespace learnt nothing and
the repository was kept; 8 cells of the 0.23 verifier). `known_values`
passes `remote=True` to `_segments` for `_api_project` too. The audit of
every `_segments(..., hard=True)` call site: three. The remote and the argv
API path are identity paths and read by construction; the third, a
`URL_KEYS` value (`web_url`, `avatar_url`), is a URL whose path carries
routes, so it keeps the route grammar (read as a remote, `merge_requests`
and `-` would be learnt as namespaces and `uploads/-/system/…` would name
`uploads`; the 0.23 verifier's mutant N25, every hard source read as a
remote, is killed by that assertion). A short reserved namespace
(`repos/jwt/<r>`, `projects/s%2F<r>`) is the D7 configuration error
`needle segment 1: too short`, as every short structured value. Named test
`test_every_hard_identity_path_reads_a_repository_path_by_construction`;
rows `v24_argv_github_repos_path_with_a_reserved_owner_is_read`,
`v24_argv_gitlab_encoded_project_with_a_reserved_namespace_is_read`; sweep
cells `argv:<shape>:<word>`.
(c) **A scope read from a URL is never learnt** (B2-c, the corruption:
0.23 (b) learnt the `@<scope>` after GitLab's `packages/npm/` as a root
group on the premise that GitLab's registry accepts no other scope. The
premise is false: package forwarding brings `@types` and `@babel` to these
endpoints, and the project and group endpoints impose no scope naming, so
a forwarded `@types` was learnt and written `@org` in the URL and in every
import of the fixture's code). Decided under the owner's goal (prefer
ordinary text): a scope read from a URL is never a known value, on any
registry host, GitLab's own included; a scope that equals an already-known
namespace (the remote's, the recorded group) is replaced, as that known
value, the existing behaviour; every other scope is ordinary text on every
host. What follows `packages/npm/` names no one and is written as it
stands; the prefix before it (`projects/<id>`, `groups/<g>/-`) reads as at
0.22. `_NPM_SCOPE_RE` is deleted. NG4-15 covers every npm registry now,
the instance included, and names the company-scope case. Named test
`test_an_npm_scope_is_never_learnt_on_any_registry` (renamed from
`test_a_gitlab_npm_scope_is_a_root_group`); rows
`v24_forwarded_types_scope_next_to_a_gitlab_npm_url_stays_in_code`,
`v24_forwarded_babel_scope_on_a_gitlab_project_endpoint_stays_in_code`,
`v24_company_scope_on_its_own_registry_is_ordinary_text_NG4_15`,
`v24_gitlab_npm_scope_equal_to_the_remote_namespace_is_replaced`; the five
rows `v23_gitlab_npm_scope_*` pinned the withdrawn rule and are corrected
and renamed `*_is_ordinary_text_NG4_15`, planted by their host marker;
the sweep's five `gitlab_npm_*` shapes keep their scope and two forwarded
public scopes join them.
(d) **N13 is pinned**: a lone remote segment that is a reserved word
(`https://<host>/assets`) is the namespace, the remote reading for every
length (the 0.23 verifier's mutant N13, the lone segment sent to the route
grammar, survived). Named test
`test_every_hard_identity_path_reads_a_repository_path_by_construction`.
(e) **Facts corrected.** 0.23 (a) stated the remote rule as the whole of
B1; the claim of completeness was wrong: the argv API path was a second
hard source the reserved-word rule still reached, and the nested remote
broke the parity gate. 0.23 (b), D7 source 3 and NG4-15 stated the false
premise above; each now says 0.24.
(f) **Counts.** Nine `v24_` rows join the corpus (9 planted, 0 refused,
0 ordinary) and five `v23_` rows are corrected: 853 rows = 592 planted +
261 ordinary = 779 written + 74 refused, 18 residuals. The `routes`
dimension holds 1 484 cells (0.23: 1 266: 99 nested remote cells, 99 argv
cells, 20 forwarded scope cells); the sweep holds 6 475 cells.
Not a defect of this pass, measured and appended to
`tmp/fable021/DEFERRED.md`: the 0.23 verifier's `b2_priv_enc_meta`
(`GET https://npm.<corp>/@types%2Fnode`, a lone segment on a private host
written `org` by the generic reading, the same at 0.21) and
`n_priv_scope_is_participant_login`, a harness case (the cell compares the
offline transform of a raw text that holds a login only the live recorder
can learn; `_offline_parity_possible` excludes it in the corpus, and the
written fixture is a fixed point).

Amendment (0.25, 2026-11-23, one implementer, after the 0.24 verifier's
NO-GO and the owner's scope: « on garde tout le reste qui est vert, on n'y
touche pas, on travaille sur les points rouges »; every green rule
untouched, `tmp/fable021/DEFERRED.md` still deferred).
(a) **An API path is read from the recorded argv only** (the 0.24
regression: 0.24 (b) read `_api_project` with `remote=True` over every
string of `fixture_strings(raw, "")`, not over the argv it names, so a
body or a review comment's `path` led by `repos/<word>/…` or
`projects/<word>%2F…` learnt the word, reserved or not, as a hard
namespace and rewrote it everywhere: `make the page public` beside a path
`repos/public/index.html` was written `make the page org`; 4 corruption
cells of the 0.24 verifier, right at 0.23). The rule: the hard reading of
`_api_project` (`path_identity(remote=True)`) applies to the argv strings
of the recorded calls and to nothing else. `_argv_strings` yields them:
the `args` list of an exchange object (one holding `args` and `stdout`)
wherever it stands in the raw recording, its strings only, never a
string's decoded JSON. Every other string is read by the text readers
alone (`_ENCODED_PROJECT_RE` as a soft source, `closure.hosts`). Measured,
the 0.23 text reading kept for those strings would leave the older variant
without a reserved word corrupted (`repos/frontend/main.py` in a body or a
path field written `repos/org/project`, at every tree since 0.21); dropping
it closes that variant too (its cost, the leaks no cell then exercised, is
0.26 (b)): no verdict of the cells of the 0.20
to 0.24 verifiers changes but the four corruptions this item closes,
`sweep_v2.py` keeps its 17 findings line for line, the corpus and the
sweep stay green; so the variant is closed and pinned, not deferred. The
argv path is still read by construction. Named test
`test_only_an_argv_string_is_read_as_an_api_path` (and
`test_every_hard_identity_path_reads_a_repository_path_by_construction`
unchanged); rows
`v25_review_path_field_led_by_repos_and_a_reserved_word_is_ordinary`,
`v25_review_path_field_led_by_repos_public_is_ordinary`,
`v25_body_led_by_repos_and_a_reserved_word_is_ordinary`,
`v25_body_led_by_an_encoded_project_and_a_reserved_word_is_ordinary`,
`v25_body_led_by_repos_and_a_plain_directory_is_ordinary`,
`v25_review_path_field_led_by_repos_and_a_plain_directory_is_ordinary`,
`v25_argv_repos_path_with_a_reserved_owner_is_still_read_by_construction`.
(b) **A URL field path learns no joined namespace** (the 0.24 verifier's
mutant V09, `if remote:` to `if remote or hard:` in the joined-prefix loop
of `known_values`, survived: nothing pinned that only a path read by
construction makes a namespace of two segments or more a value as a whole
path). A `URL_KEYS` value names its segments one by one, so a GitLab
`web_url` under `kvnteam/kvnsub/…` beside a body `kvnteam/kvnsub-old`
writes `org/org-old`, not `org-old`. Named test
`test_a_url_field_path_learns_no_joined_namespace`; row
`v25_gitlab_url_field_nested_group_learns_no_joined_namespace` (its body
carries the URL too, so the offline half can read what the field names).
(c) **Facts corrected.** 0.24 (b) said `known_values` passes `remote=True`
to `_segments` for `_api_project`, and D7 source 1 and the posture named
"an argv API path": the code read every fixture string that way. D7
source 1 and the posture now say an argv string of a recorded call, and
only there (`docs(security)` commit of 0.25).
(d) **Counts.** Eight `v25_` rows join the corpus (2 planted, 0 refused,
6 ordinary): 861 rows = 594 planted + 267 ordinary = 787 written + 74
refused, 18 residuals; the sweep holds 6 475 cells, unchanged.
Not a defect of this pass, measured and appended to
`tmp/fable021/DEFERRED.md`: a numeric group id learnt as a namespace
(`groups/77/-/packages/npm/…`, 3 cells, and `groups/77123/-/…` beside
`at line 77123` written `at line org`), the `.npmrc` `@types:registry=`
read as a mention (1 cell), the query string of a reserved route URL
dropped (3 cells), and `_offline_parity_possible`, which misses a value
only a URL field names (the 2 harness parity cells of the 0.24 verifier).

Amendment (0.26, 2026-11-24, one implementer, after the 0.25 verifier's
NO-GO; the owner's scope unchanged: only the red items, every green rule
untouched, `tmp/fable021/DEFERRED.md` still deferred).
(a) **The provenance table is THE rule of which source names an
identity.** Six rounds moved one boundary, which strings are read as a
hard identity source and which as text, because the boundary was implied
by which `_segments` call ran on which strings (0.22 to 0.25). It is now
declared once, `recording.PROVENANCE`, an ordered tuple of
`(source, reading)`: `remote` → `repository`, `url_field` → `route`,
`argv` → `repository`, `text` → `text`. `known_values` builds the items of
each source (the remote's path; every `URL_KEYS` string of a decoded
answer; `_api_project` of every `_argv_strings` string; every
`fixture_strings` string, the three sources above included) and runs each
item through the reader its row names, in the table's order; no
`_segments` call stands outside the three readers, and `_api_project`
and `_text_api_projects` run once each, as a source and inside the text
reader. The readings are those of 0.25: `repository` is hard and by
construction (`path_identity(remote=True)`, the joined namespace values),
`route` is hard through the route grammar, reserved words applying and no
joined value (V09), `text` is soft and never refuses. The order is the
learning order: a value two rows name keeps the class of the first, so
a value a URL field names as a namespace and an argv path as a
repository is written `org` (the 0.25 verifier's mutant B19). Named test
`test_the_provenance_table_is_the_one_rule_of_what_names_an_identity`
(the table enumerated; every `_segments` call inside a reader; the
source and reading names of the dispatch equal to the table's);
`test_a_value_a_url_field_names_as_a_namespace_keeps_its_class`; row
`v26_url_field_namespace_keeps_its_class_before_an_argv_repository`,
whose raw-text parity half is declared impossible (`url_field_class`):
the offline transform reads a committed fixture, whose `web_url` is
already written, so it learns the value from the argv alone; this is the
deferred `_offline_parity_possible` class, the fixed-point half holds.
(b) **A GitHub API path in text names a repository through a REST route
word** (the 0.25 regression, leak side: 0.25 dropped every text reading
of `repos/<o>/<r>/…`, so a body, kwargs, positional or nested method
args, stdin, stderr, a stdout field, a review comment's `path`, a raw
stdout or a JSON string inside a body led by such a path learnt nothing;
34 LEAK cells of `tmp/verify025/cells25.py`). In the `text` reading,
`[/][api/v<N>/]repos/<o>/<r>/<word>…` (`api/v3/` on GitHub Enterprise, `api/v1/`
on Gitea), in any case, not inside a longer path or a URL,
names `<o>` as a namespace and `<r>` as a repository, soft, only when
`<word>` is one of the 74 sub-resources of GitHub's REST repository
endpoints (`_GITHUB_REPO_API_ROUTES`, transcribed from the `paths`
`/repos/{owner}/{repo}/<word>` of GitHub's REST OpenAPI description,
`github/rest-api-description`, read 2026-11-23; `pulls`, `issues`,
`hooks`, `branches`, `commits`, `contents`, `git`, `actions`,
`releases`, `collaborators`, …). Every other word after the repository
(`main.py`, `index.html`, `src`) leaves the path ordinary text, so
`repos/frontend/main.py` and `repos/public/index.html` stay as they are.
The route grammar of text applies to the owner (L1): a reserved route
word, a tool literal, a placeholder or a number is not learnt, the
repository still is (`repos/settings/<r>/pulls/5` is written
`repos/settings/project/pulls/5`). The reader runs over every decoded
form of the string, as the host reader does. **A bare `repos/<o>/<r>`**
(nothing after the repository) was measured both ways over the bank
(the cells of the 0.20 to 0.25 verifiers and the corpus): read as an
identity it costs 32 corruption cells (30 of `tmp/verify025/cells25.py`, 2 of `tmp/verify024/cells24.py`: `repos/frontend/main.py`, `repos/settings/defaults.yaml`, `repos/public/index.html` read as a bare `repos/<a>/<b>` once the file name is the repository) and 3 corpus rows (`v25_body_led_by_repos_and_a_reserved_word_is_ordinary`, `v25_body_led_by_repos_and_a_plain_directory_is_ordinary`, `v25_review_path_field_led_by_repos_and_a_plain_directory_is_ordinary`), and closes 0 leak (tree `tmp/fix026/tbare`, `tmp/fix026/bank_tbare`, `tmp/fix026/corpus_tbare.log`); not read, it costs nothing, so it is
ordinary text (row `v26_bare_text_api_path_is_ordinary`). GitLab's
`projects/<a>%2F<b>` keeps `_ENCODED_PROJECT_RE`. Named test
`test_a_text_github_api_path_names_a_repository_only_through_a_rest_route`;
rows `v26_body_led_by_a_github_api_path_with_a_rest_route_is_replaced`,
`v26_method_kwargs_github_api_path_with_a_rest_route_is_replaced`,
`v26_stdin_ghe_api_v3_path_with_a_rest_route_is_replaced`,
`v26_json_string_in_a_body_with_a_leading_slash_api_path_is_replaced`,
`v26_review_path_field_github_api_path_with_a_rest_route_is_replaced`,
`v26_text_api_path_with_a_reserved_owner_learns_the_repository_only`,
`v26_text_api_path_with_a_file_after_the_repository_is_ordinary`,
`v26_bare_text_api_path_is_ordinary`.
(c) **Every exchange's argv is read** (the 0.25 verifier's mutant B09,
`_argv_strings` walking the first member of a list, survived: no test had
two exchanges). Named test `test_every_exchange_argv_is_read_by_construction`;
row `v26_second_exchange_argv_api_path_is_read_by_construction` (the
corpus harness's `Sample.second_api_path`: the method issues a second
call, whose argv names `repos/settings/<r>/pulls/5/comments`, a path only
the argv reading writes `repos/org/project/…`).
(d) **Facts corrected.** 0.25 (a) said dropping the 0.23 text reading
closed the `repos/frontend/main.py` variant "at no cost". The claim is
withdrawn: no earlier cell exercised the leak side, and the cost was the
34 leaks of (b). 0.25 (a) also said every other string is read by
`_ENCODED_PROJECT_RE` and `closure.hosts` alone; at 0.26 the text reading
also holds the GitHub API path of (b).
(e) **Counts.** Ten `v26_` rows join the corpus (8 planted, 0 refused, 2
ordinary): 871 rows = 602 planted + 269 ordinary = 797 written + 74
refused, 18 residuals; the sweep holds 6 475 cells, unchanged.
What it could break, measured: a text path `repos/<a>/<b>/<word>` whose
`<word>` is one of the 74 REST words but which names a directory
(`repos/frontend/src/tags`) learns `<a>` as a namespace and `<b>` as a
repository; no cell or row of the bank holds one, and the corpus's
ordinary texts are unchanged.

Amendment (0.27, 2026-11-24, one implementer, after the 0.26 verifier's
NO-GO; the owner's decision of 2026-11-24, **structure versus prose**,
fixed and not re-litigated; only the red items, every green rule
untouched, `tmp/fable021/DEFERRED.md` still deferred).
(a) **The provenance table splits structure from prose.** A GitHub-form
API path `[/][api/v<N>/]repos/<o>/<r>/<REST word>…` names an identity only
in the **structured sources of a recorded call**: its argv, its stdin
(raw or JSON), its stderr, the field values of its JSON stdout, and the
method's positional and keyword arguments, nested or JSON-encoded. It is
never read in **prose**: a comment's or a change request's body (GitHub
`body`, GitLab's merge request `description` and note `body`), a code
block inside one, a review comment's file path (`path`, GitLab's
`position.new_path`/`old_path`), and a stdout that is not JSON (a diff,
a raw answer). `PROVENANCE` gains its fifth row, `structured` →
`api_path`, after `text`: `_structured_strings` walks the raw recording
in its order (an exchange is an object with an `args` list and a
`stdout`, as `_argv_strings` reads it; a JSON string is walked inside,
keys included) and skips the value of every `_PROSE_KEYS` key
(`body`, `description`, `path`, `new_path`, `old_path`: the keys the
forges read as a body or a review path) and every non-JSON stdout;
the `api_path` reader runs `_api_path_projects` (0.26's reader, renamed)
over every decoded form of each string. The `text` reading goes back to
its 0.25 content for API paths, which is none: hosts and the paths
after them, and GitLab's `projects/<a>%2F<b>` (`_ENCODED_PROJECT_RE`),
unchanged. Inside a structured string a path whose last segment is a
file name (`_FILE_NAME_RE`, `\.[A-Za-z][A-Za-z0-9]{0,5}$`) followed by
more words of a sentence (`_SENTENCE_AFTER_RE`, read where the path's
token ends at a `_PATH_END` character: commas or question marks, a
space, a word character; a dot, colon, semicolon or bang after the file
name is inside the token) is a file cited in prose and names no one
(`repos/<a>/<b>/releases/v1.md documents …` in a stdin); followed by a
query, a fragment, a closing delimiter or nothing it is a call and is
read (`GET repos/<o>/<r>/contents/README.md#L3`). This closes the 74
corruption cells of `tmp/verify026/cells26.py` (directory and file
paths under `repos/` in a body, a review path, a code block, a stdin
sentence, a GitLab body) and the one of `cells26b.py`. The AST test now
also pins every `_add("segment", …)` call inside `_segments` or a reader
the table dispatches, `_structured_strings` once as a source and
`_api_path_projects` once, inside the `api_path` reader. Named tests
`test_the_provenance_table_is_the_one_rule_of_what_names_an_identity`,
`test_a_github_api_path_names_a_repository_only_through_a_rest_route`
(0.26's `test_a_text_github_api_path_…`, its prose cases moved to a
stderr), `test_an_api_path_is_read_in_the_structured_sources_of_a_call_only`;
rows `v27_stderr_api_path_with_a_reserved_owner_learns_the_repository_only`,
`v27_stderr_api_path_in_an_error_line_is_replaced`,
`v27_method_positional_arg_api_path_is_replaced`,
`v27_stdin_api_path_to_a_file_with_a_fragment_is_replaced`, and the
ordinary rows `v27_body_directory_path_under_repos_is_ordinary`,
`v27_review_path_directory_under_repos_is_ordinary`,
`v27_code_block_directory_path_under_repos_is_ordinary`,
`v27_monorepo_layout_under_repos_is_ordinary`,
`v27_stdin_file_cited_in_a_sentence_is_ordinary`.
(b) **NG4-16, an API path cited in prose**, is a named residual: written
as it stands, covered later by SP-NO-PERSONAL-DATA-GATE and its optional
NER oracle. The leaks that come back by design are exactly the 0.25 leak
cells that sit in prose, each NG4-16 and nothing else, measured by
`tmp/fix027/attrib.py` over the bank: `cells25.py` 12 (`L_body_led_*`,
`L_json_in_body_*`, `L_path_field_*`, `L_raw_stdout_led_*`), `cells26.py`
48 (`L_path_*`, `L_nested_*` — a JSON string in a body —,
`L_body_mid_*`, `L_raw_stdout_*`, `L_gl_body_*`), `cells26b.py` 7 (the
six `L_body_*` and `O_upper_reserved_word`, a body). The four 0.26 rows
that pinned the prose reading become NG4-16 residual rows:
`v27_body_led_by_a_github_api_path_is_prose_NG4_16`,
`v27_json_string_in_a_body_is_prose_NG4_16`,
`v27_review_path_field_api_path_is_prose_NG4_16` (the path asserted as
written, `Written.fields` reading `path`),
`v27_reserved_owner_api_path_in_a_body_is_prose_NG4_16`; with
`v27_code_block_api_path_is_prose_NG4_16`,
`v27_gitlab_body_api_path_is_prose_NG4_16` and
`v27_raw_stdout_led_by_an_api_path_is_prose_NG4_16` (a residual row now
compares its text with the raw text at its position, `_planted_text`).
Named test `test_an_api_path_cited_in_prose_is_the_named_residual_ng4_16`.
(c) **Mutants.** Every non-equivalent survivor of the 0.26 verifier's
`tmp/verify026/mut26v.py` is killed by a named test:
`test_the_api_path_reader_reads_a_whole_path_between_its_bounds` (X01–X05
the lookbehind `% . _ ~ -`, X06 a percent-encoded owner learnt in its
decoded form only, X07 one `api/v<N>/` prefix, X08 a version of two
digits, X09 a one-character owner keeps its repository, X10 no route
across a space, X12 `pulls:`/`pulls;`, X13 casefolding, X14 a `.git`
owner learnt as written, X16 a reserved owner in any case),
`test_inside_a_source_the_first_reading_in_recording_order_keeps_the_class`
(X21, X22: two URL fields of one answer, of two exchanges, two stderr,
method arguments), `test_a_url_field_on_a_single_label_host_learns_the_host`
(X26). X16 was a missing test, not a wrong rule: the reserved check was
already casefolded at 0.26, and the mutant that dropped the casefold
learnt `Settings`; the test now holds it.
(d) **Facts corrected.** 0.26 (e) said of a directory path
`repos/<a>/<b>/<REST word>` that "no cell or row of the bank holds one";
true of the bank, and the understatement of the round: such a path is
the common case, not an edge, and the 0.26 verifier's cells corrupted
74 of 94 ordinary directory cells with it, prose included. 0.26 (b) read
that path in every string; 0.27 (a) reads it in the structured sources
only.
(e) **Counts.** Sixteen `v27_` rows, four of them the 0.26 rows renamed
(11 planted, 7 of them residual, 0 refused; 5 ordinary): 883 rows =
609 planted + 274 ordinary = 809 written + 74 refused, 25 residuals.
What it could break, measured: an API path in a structured source that
is a directory, with no file name (`repos/frontend/src/tags` in a
stderr), is still read; a file a sentence cites inside a structured
string names no one, so `repos/<o>/<r>/contents/README.md was not found`
in a stderr is NG4-16; neither is in the bank or the corpus.

Amendment (0.28, 2026-11-24, one implementer, after the 0.27 verifier's
NO-GO; the owner's two decisions of 2026-11-24 fixed and not
re-litigated: **structure versus prose**, and **no sentence rule: prose
is declared by the call, never guessed from its wording**; only the red
items, every green rule untouched, `tmp/fable021/DEFERRED.md` still
deferred).
(a) **The sentence rule is withdrawn.** `_FILE_NAME_RE`,
`_SENTENCE_AFTER_RE` and the "cited file" exception of 0.27 (a) are
gone: inside a structured string an API path
`repos/<o>/<r>/<REST word>…` is read whatever follows it, a sentence, a
comma, a colon, a newline, an HTTP status. This closes the 60 leaks of
`tmp/verify027/cells27.py` (error and log lines in a stderr, a stdin,
kwargs and a JSON field: `…/README.md: HTTP 404`, `GET …/README.md
HTTP/1.1`, `…, retrying`, `…\nexit status 1`) and the three of
`demo_w.py`; it brings back, by the owner's decision, the rewrite of a
sentence written in an undeclared structured channel: 11 `O_stdin_*`
cells of `cells26.py` and 7 `O_stderr_*` cells of `cells27.py`
(`repos/payments/ledger/releases/v1.md documents the ledger …` in a
stdin or a stderr learns `payments` and `ledger`). Row
`v27_stdin_file_cited_in_a_sentence_is_ordinary` becomes the planted row
`v28_undeclared_stdin_sentence_is_a_structured_source`; with
`v28_stderr_file_then_words_is_read`.
(b) **Prose is the channel the call declares** (`_declared_prose`,
`_prose_parameters`, `_PROSE_KEYS`). It is part of the provenance rule:
neither the `argv` reading (`_argv_strings`, hard) nor the `structured`
reading (`_structured_strings`, soft) reads a declared value.

| Channel | Declared by | Source in the forge code |
|---|---|---|
| argv field value | `-f`/`-F`/`--field`/`--raw-field` with a key of `_PROSE_KEYS` (`body=`, `path=`, `title=`…), separate, `-f<field>`, `-f=<field>` or `--field=<field>` | `github.py` `_pr_review_comment`, reply (`-f body=`, `-f path=`) |
| argv flag argument | the argument after `--body`, `--title`, `--message`, `--description`, or joined (`--body=<text>`) | `gh pr create --title --body`, `gh pr comment|review --body`, `glab mr create --title --description` |
| stdin | `--body-file -` (or `--body-file=-`), a prose field whose value is `@-` (`-F body=@-`) | `gh pr merge --squash --body-file -`; `--input -` sends JSON, whose prose keys are `_PROSE_KEYS` |
| positional argument | a parameter of `protocol.Forge.<method>` whose name is a prose key | `post_comment(number, body)`, `reply(number, comment_id, body)`, `upsert_marked_comment(number, marker, body)` |
| JSON key, any depth | `_PROSE_KEYS`, matched as written: `body`, `description`, `title`, `message`, `messageHeadline`, `messageBody`, `diff`, `path`, `new_path`, `old_path` | audited over every answer, stdin and argument of `tests/fixtures/forge/**` (`tmp/fix028/keys_audit.py`): the other keys are ids, states, dates, refs, URLs and labels (`name`, `workflow`) |

`known_values` takes `method` (the live recorder passes it, the offline
transform reads the fixture's `method`); an argument the signature does
not name, and every argument of an unknown method, stays structured, so
the 0.27 row `v27_method_positional_arg_api_path_is_replaced` is
unchanged. `glab` records no raw-stdin body: its write payloads go
through `--input -` as JSON. This closes the 0.27 verifier's red 1 (a
posted body and review path in the argv, the positional body; the four
older `--body` corruptions, which the hard `argv` reading made since
0.24) and red 2 (`title`, `message`, `messageHeadline`, `messageBody`):
`tmp/verify027/repro_post.py` writes the body and the path as they
stand; `tmp/fix028/cells28.py`, 276 cells over the fifteen prose values
and three review paths of the real write-method fixtures (each with a
planted stderr control) through the offline transform: 0 LEAK, 0
CORRUPTION at the head (89 CORRUPTION at `3cd7f8e`, 120 at `0d604fe`).
(c) **The corpus harness sends a row's stdin to the call only**, as a
real method does; it no longer echoes it into the method's kwargs (which
made every stdin row a kwargs row too, so a declared stdin could not be
pinned). No row changed by it; the one deferred `stdin differs` parity
case of `sweep_v2.py`/`sweep.py`/`probe1.py`/`probe_b.py` (the harness's
two copies of the stdin rewritten apart) is now the named refusal
`unknown mailbox at exchanges[0].stdin`.
(d) **Fact corrected.** 0.27 (a) said a comment's body and a review
comment's path are "never read". False at 0.27: carried in a write
call's argv (`-f body=`, `--body`, `-f path=`) or as the method's
positional body they were structured strings, and the hard `argv`
reading read an argv element led by `repos/` since 0.24. 0.28 (b) makes
the statement true for every channel the call declares.
(e) **Remaining cells, named** (L6). Head LEAK/CORRUPTION per set:
`cells25` 12/0, `cells26` 48/11, `cells26b` 7/0, `cells27` 0/21,
`cells28` 0/0, `demo_w` 0/1; `cells021`–`cells24` identical to every
earlier tree. Every LEAK is NG4-16 prose (`tmp/fix027/attrib.py`).
CORRUPTION: 11 `cells26` `O_stdin_*` and 7 `cells27` `O_stderr_*` are
prose in an undeclared structured channel (a); 7 `cells27`
`O_posarg_*` and 7 `O_argv_body_*` put the body as an extra positional
argument of `conversation_comments(number)`, which no recording can
hold (the live recorder refuses every write method and the signature
names no such argument; the same harness channel carries the planted
`L_args_*` leaks of `cells25`/`cells26`, which stay closed), and their
real counterpart, `post_comment`, is 0/0 in `cells28`; 1 `demo_w` W15
is `{"Body": …}`, a key no forge writes (keys are matched as written).
(f) **Counts.** Twenty-three `v28_` rows, one of them the renamed 0.27 row
(5 planted, 0 residual, 0 refused; 18 ordinary): 905 rows = 614
planted + 291 ordinary = 831 written + 74 refused, 25 residuals.
What it could break, measured: a sentence written in a stderr, an
undeclared stdin or a non-prose field (the 18 cells of (e)) is rewritten
where it names a REST route under `repos/`; a prose value a forge sends
through a flag or key outside the table above would be read.
(g) **Interpreter-dependent pins corrected** (PR #319 CI, Python 3.11.15
and 3.13.14). The bound of (c) of 0.21 is the interpreter's, so the
outcome at depth 990 is too: Python 3.11's C decoder counts against the
frame limit and its readers overflow from about depth 500, so the two
990-deep rows decode to text and are written as they stand; 3.12 and 3.13
decode them and refuse `nesting too deep`. Both are the BOUNDED outcome
the sweep already names. The two corpus rows are now `Bounded`
(`v21_nesting_decodable_not_walkable_in_{body,stdout}_bounded`): written
byte-identical, or refused with that prefix, live and offline; the
refusal itself is pinned on every interpreter by a reader that raises
`RecursionError` (`_redact_fixture` offline, `_record` live). `str()` of
an IPv4-mapped `IPv6Address` is `::ffff:51.15.20.30` on recent patch
releases and `::ffff:330f:141e` on 3.12.3: the closure tests now compare
addresses, not their text; no written string comes from `str()` of an
address. No code change. Counts: 905 rows = 614 planted + 291 ordinary
= 831 written + 72 refused + 2 bounded, 25 residuals.
(h) **Review round 1 of PR #319.** The deny-list reader moves to
`repoach.forge.denylist` and the last judge (`refuse_unclassified`,
`generic_class`, `HOME_PATH_RE`, `UnclassifiedValueError`) to
`repoach.forge.fixture_judge`; the offline transform imports them instead
of loading the recorder script by its file path. The offline transform
carries the opaque `Denylist` down to the refusal and `known_values`
unwraps it, so no frame of a refused run binds the entries
(`test_an_offline_refusal_binds_no_deny_list_entry_in_a_frame`). The live
token scan reads every string the fixture writes (`scanned_strings`), the
method's arguments, argv and stdin included, not stdout and stderr only
(`test_a_secret_in_any_string_of_the_fixture_is_refused`). D8: a local part
also holds any Unicode letter or digit (`josé@acme.io` is a mailbox), and a
URL's userinfo leads its host whatever it ends with (`https://u:abc=@acme.io`);
no ASCII symbol joins `LOCAL_CHARS`, since a local part decides whether a
mailbox is a placeholder (`remote=git@…` stays `git`, measured on
`val_ini_scp_private`) (`test_a_unicode_local_part_and_a_userinfo_lead_their_host`).
(i) **Review round 2 of PR #319.** D8: a reverse-DNS head
(`REVERSE_DNS_HEADS`) keeps a name from being a host only when a
`/<segment>` alone follows it; led by `//` or followed by a port it is a
host (`dev.acme.internal:8443`, `//dev.acme.io/ns`), and
`see dev.acme.io/ns` is the named residual
(`test_a_reverse_dns_head_is_a_host_after_slashes_or_before_a_port`; the
sweep's `reverse_dns` cells led by `//` or followed by a port are planted).
The userinfo scan of (h) stops at the previous `@` (RFC 3986: a userinfo
holds none), so the reader stays linear: `x://` + `=@a` x 20 000 took
81.6 s at (h) and 0.08 s now
(`test_the_userinfo_scan_stops_at_the_previous_at_and_stays_linear`). The
deny-list reader raises from a frame that binds no entry (`_read_entries`,
`Denylist.short_entry`), and `REPOACH_PERSONAL_DENYLIST` holds one entry
per line, a comma refused by name: the runner masks a secret's value and
each line, never the parts of a line (SP-NO-PERSONAL-DATA-GATE D3
amended alike). D3 `home_path` is judged in every decoded form of a
string and also matches `/var/home/<x>` and a Windows profile
`C:\Users\<x>` (single or JSON-escaped backslashes); the gate's D1 copy is
amended alike, and row `reg_path_windows_users_known_login_redacted`
becomes `reg_path_windows_users_known_login_refused`, like its POSIX twins
(`test_a_home_path_is_judged_decoded_on_posix_and_windows`). The posture's
names test runs as its own gate suite (`tests/unit/test_security_posture_names.py`,
`[gate].pytest`), since a docs-only change skips the unit job. Counts: 905
rows = 614 planted + 291 ordinary = 830 written + 73 refused + 2 bounded,
25 residuals.
(j) **Review round 3 of PR #319.** The token scan moves from the live
recorder into `refuse_unclassified`, so the offline transform refuses a
token too: every string is read for a `SECRET_TOKEN_PATTERNS` shape and
each JSON stdout for a secret-shaped key, refused as `secret-shaped value
at <path>` (row `r10_p21b_gh_api_realistic_ghp_token_refused` takes that
prefix; the 96 committed fixtures hold none). D8: an IDNA `xn--` label is
a last label, and a one-label authority right after `<scheme>://` is a host
unless it holds a userinfo (`https://gitlab/ns/repo`, `http://intranet:8080/x`;
`ssh://git@<host>` does not name `git`); the text reader learns it and
replaces it (`test_a_one_label_authority_and_an_idna_last_label_are_hosts`).
The replay asks `select_forge(bot_username=)` for the classified bot
instead of writing the forge's private attributes. The CI deny-list step
runs its test by node id. Counts unchanged from (i).
(k) **Review round 4 of PR #319.** D8: a URL userinfo
(`<scheme>://<userinfo>@<host>`, any scheme, `closure.userinfos`) is judged as
the mailbox `<userinfo>@<host>` by `is_literal_mailbox`, whatever character
ends it: `git` on a placeholder-class host and a password-less user on a
documentation host pass, a credential or any userinfo on a public or unknown
host is refused as `url userinfo at <path>` (`redis://u:abc=@pypi.org:6379`,
`postgres://u:abc=@localhost`, `ldap://u:pw!@example.com` were written
before; `test_a_url_userinfo_is_refused_on_every_allowlisted_and_placeholder_host`
enumerates every public suffix, its `www` host, the placeholder hosts and
addresses and a one-label host; row `v20_credential_before_at_is_no_mention`
is now that refusal, its no-mention half kept by
`r4_credential_template_before_at_is_no_mention`). D8 allowlist audit: a
suffix is listed only when no host under it is a tenant surface;
`cloudflare.com`, `mend.io` and `renovatebot.com` leave `PUBLIC_SUFFIXES`
(25 suffixes) for `PUBLIC_HOSTS` (their documentation, CDN, apex and `www`
hosts, exact), and `TENANT_ROUTES` names Stack Overflow for Teams'
`/c/<team>`: the redactor no longer keeps such a URL and the oracle refuses it
as `tenant path at <path>`
(`test_a_vendor_with_tenant_consoles_is_public_by_its_documentation_hosts_only`).
The tables of the oracle and of the recorder move to
`closure_tables.py` and `recording_tables.py` (`_RESERVED_ROUTE_WORDS` and
`_GITHUB_REPO_API_ROUTES` become `RESERVED_ROUTE_WORDS` and
`GITHUB_REPO_API_ROUTES`). D2/D4: `recording.assign_roles` is the one role
builder, fed by `login_sightings`; the live `build_roles` reads the recorded
answers, the offline `fixture_roles` (formerly `legacy_roles`) the committed
fixture with the words it holds, `author` included, taken; words are handed
out once every sighting is read, so a stem met before its bot no longer spends
an author word, a stem is keyed as the mention spells it, and a plain login
beside its `[bot]` login is no longer merged with the bot offline; the
committed fixtures rebuild byte-identical. D3: the deny-list fails closed in
`redact_fixture`, `fixture_known` and `known_values` (`None` reads the
maintainer's, only an explicit `Denylist()` is empty). `origin_url` runs
`git` with `GIT_ENV_KEYS` only. `record()` refuses a name that is no protocol
method and turns a replay mismatch into its `SystemExit`; `main()` turns a
`ForgeError` into exit 2; every entry point's `Raises` lists what escapes.
Counts: 920 rows = 628 planted + 292 ordinary = 837 written + 81 refused +
2 bounded, 25 residuals.
(l) **Review round 5 of PR #319: every reader fails closed.** D8: a URL
userinfo is read by URL grammar, never by a character allowlist: after
`<scheme>://` the authority runs to the first whitespace, `/`, `<`, `>` or
`"`, and everything before its LAST `@` is the userinfo, whatever it holds
(`^ | \ [ ] # ? @` and the rest), on every host; `closure.userinfos`,
the leading of a host after it and the one-label authority read that one
span (`_url_userinfo_spans`), so `postgres://app:<pw>^x@localhost` and
`https://u:<pw>^@pypi.org` are refused as `url userinfo`, and the pipeline,
whose redactor reads RFC 3986 characters only, refuses what it leaves. A
tenant route is judged lexically by host and path (`closure.has_tenant_path`),
whatever leads the host: a scheme, `//`, nothing, a port, a Markdown link
(`stackoverflow.com:443/c/<team>`, `[x](stackoverflow.com/c/<team>)`). D3:
the token shapes are judged on every decoded form of a string
(`fixture_judge.has_secret_token`, the one decoder `closure.decoded_forms`
the home-path rule and the deny-list read), so `ghp%5F…`, `ghp&#95;…` and
`ghp\u005f…` are refused. A deny-list file that exists but cannot be read (a
dangling symlink, a directory, a permission, an encoding, any `OSError`) is a
`DenylistError` naming the reason, never an empty list; `known_values` takes
an opaque `Denylist` or `None` only (a tuple is a `TypeError`), and the
entries reach the oracle through `Denylist.judged_with(known)`, no caller.
D4: the live `_record` is split into its stages and runs
`repoach.forge.fixture_pipeline.redact_recording`; both scripts declare the
synthetic ids and judge through `fixture_pipeline.seal_fixture`; the offline
script reaches the text rewriting through `rename_logins_in_text`,
`rename_logins_in_argument`, `rewrite_recorded_source` and
`replace_known_in_source`, never its patterns. The CI deny-list check judges
the fixtures in its own step only; the main step has no list and skips it
naming the reason. Counts: 934 rows = 642 planted + 292 ordinary = 837
written + 95 refused + 2 bounded, 25 residuals.
(m) **Review round 6 of PR #319: the same readers, closed on three more
shapes.** D8: every decoded form is also read in NFC and NFKC (each peeled
again) and with its Unicode label runs in IDNA A-labels
(`closure.ascii_labels`, punycode of the casefolded label, the ideographic,
fullwidth and halfwidth full stops read as dots), inside the one decoder
`closure.decoded_forms`; an ASCII text keeps exactly its former forms. A
mailbox or a host on an internationalised domain (`<x>@müller.de`, its NFD
form, `https://éclair.fr/…`, a fullwidth `https：／／`, `<x>@müller。de`)
reaches the ASCII grammar of `hosts` and `mailboxes` and is refused, and the
pipeline fails closed: the redactor rewrites a scheme URL on such a host, the
recorder learns the A-label host from every form, and the judge refuses what
is left (`residual host`). A two-label protocol-relative IDN host behaves as
its ASCII twin (NG4-3). NFKC also makes a fullwidth known value a residual;
`Cf` removal and confusables stay NG4-4. D3: `HOME_PATH_RE` reads the Windows
profile as a POSIX layer mounts it, WSL `/mnt/<drive>/Users/<x>`, Git-Bash and
MSYS2 `/<drive>/Users/<x>`, Cygwin `/cygdrive/<drive>/Users/<x>`, and
`C:/Users/<x>`, `users` in either case; the SP-NO-PERSONAL-DATA-GATE D1 copy
is the same pattern, held equal by a gate-suite test. A single-letter directory
before `users` (`/v/users/<x>`) is therefore refused too. D8: the first path
segment of `ghcr.io`, `docker.io` (after an OCI `v2/`) and npm's `~<user>` is an
identity slot (`closure_tables.ACCOUNT_NAMESPACES`; `docker.io/library` holds
no account; `k8s.io` is not listed, every path under it being a Kubernetes
project), and `TENANT_ROUTES` gains the account routes of the other listed
registries (PyPI `user`/`org`, crates.io `users`/`teams`, NuGet `profiles`,
npm `org`/`settings`, jsDelivr `gh`); both are a `tenant path` whatever leads
the host, and the redactor rewrites a URL on one to the placeholder. A bare
`ghcr.io/<public org>/<image>` is refused like any other namespace, so two
ordinary rows that cited `ghcr.io/astral-sh/uv` are refused rows now. A
Stack Overflow profile (`users/<id>/<name>`) is not listed: the redactor's
`users/<u>` slot would keep the name after it. D4: the offline transform
(`redact_fixture`, `redact_corpus`, formerly the script's `run`,
`fixture_known`, `fixture_roles` and their helpers) lives in
`repoach.forge.fixture_pipeline`; `scripts/redact_forge_fixtures.py` is its
command line, and neither script exports a name it imports. Every refusal
class names all its reasons in its docstring. CI collects the deny-list test
in its own step only: the main unit step deselects it by node id. Counts: 955
rows = 661 planted + 294 ordinary = 844 written + 109 refused + 2 bounded, 25
residuals.
(n) **Review round 7 of PR #319: four readers read by grammar, and one
module boundary.** D3: the judge reads a fixture through
`repoach.forge.fixture_reading`, which holds what the recorder and the judge
both read (`RECORDED_FIELDS`, the fixture's own keys and `CODE_KEYS`,
`LOGIN_KEYS`, `CLASS_WORD_RE`, `NON_PERSON_LOGINS`, `is_classified_login`,
`login_values`, `decode_json_values`, `fixture_strings`, `scanned_strings`,
`secret_keys`, `SYNTHETIC_IDS_KEY`, `SYNTHETIC_PROJECT_IDS_KEY`,
`RECORDED_SOURCE_HEAD_RE`); `SECRET_TOKEN_PATTERNS`, `find_secret_tokens` and
`CONSTANT_FIELDS` live in `fixture_judge`, their one user. The judge imports
nothing from `recording`, and no forge module or script imports a private
name or a name its source module does not define. D8: a host name is read by
DNS label grammar, letters, digits and hyphens in every label, the last led
by a letter or an `xn--` label, so `https://gitlab.dc1/…` and `u@ci.node1` are
a host and a mailbox; an all-numeric last label (`v1.2.3`, an address) is
not, and a run whose labels before the last are all digits is a version tag
(`7.1.0.rc1`, `pkg@1.0.0-rc1`), never a host. D8: every allowlisted host was
audited for a route that embeds another forge's identity path or names an
account. `TENANT_ROUTES` takes routes of several segments (`*` for a
locale, a final `*:` for a `<namespace>:<title>` segment) with public
identities beside them (`TENANT_ROUTE_PUBLIC`), and lists the Go hosts'
forge paths (`pkg.go.dev`, the module proxy, `sum.golang.org/lookup`, each
forge of `FORGE_PATH_HOSTS` and the placeholder host, `GO_MODULE_HOSTS`, its
`org` public), the npm, yarn and npmmirror registries' `-/user`
(`org.couchdb.user:<login>`), `-/org` and `-/team`, crates.io's user and team
API, PyPI's organisation console, docs.rs owners (its own listings public),
jsDelivr `combine`, Discourse profiles on `discuss.python.org` and
`discourse.mozilla.org`, Mozilla people and add-on authors, Apache's roster,
Read the Docs profiles and organisations, Wikipedia's non-public namespaces
(`User:`, `Special:`, a localised user namespace; articles, categories,
help, templates, files, portals, modules, drafts and talk are public, and a
title led by `_` is an article) and Stack Overflow profiles
(`users/<id>/<name>`); Apache's `~<id>` joins `ACCOUNT_NAMESPACES`. The
redactor reads a tenant URL with the oracle's grammar (`is_tenant_path`, on
every decoded form) and keeps its rewrite only when no identity
(`closure.tenant_identities`) survives it; otherwise it leaves the URL as it
stands and the oracle refuses it as a `tenant path`, which supersedes (m)'s
note on Stack Overflow profiles. D3: the deny-list and the oracle compare
full casefolds on both sides (`closure.folds`: NFC and NFKC, each
normalised, casefolded and normalised again): the judged text in every
decoded form, the deny-list entry in its NFKC casefold
(`denylist.entry_fold`), one value per entry so a refusal keeps its ordinal;
`ß`, a decomposed entry and a fullwidth one match whichever way either side
was typed. D2: a mention handle is read on the letters and digits of every
script (`@müller` is the handle `müller`, learnt and replaced whole, never
`@m` and `üller`), and `mention_pattern` ends a handle at the same place. A
lone segment after a host stays a page (NG4-11), percent-encoded or not.
Counts: 976 rows = 678 planted + 298 ordinary = 856 written + 118 refused + 2
bounded, 25 residuals.
(o) **Review round 8 of PR #319: a userinfo across a `/`, and the text forms
outside the forge package.** D8: a raw `/` in a URL password no longer ends
the authority early (`redis://:<pw>/<pw>@redis:6379` read no userinfo, host
or mailbox and passed the judge). `closure._url_userinfo_spans` reads the
authority to its first `/` and checks that what follows its last `@`, or the
whole of it, is a `<host>[:<port>]` (`_host_port`: a dotted name by DNS label
grammar, an IPv4 address, a bracketed IPv6 literal or a placeholder-class host
such as `localhost`, the port ASCII digits; an empty authority, `file:///…`,
is one). When it is not, the userinfo runs to the last `@` of the token
(whitespace, `<`, `>` or `"` ends it), whatever it crosses (`/`, `:`, `?`,
`#`, `@`), and `judge` refuses a userinfo holding a `/` as `url userinfo` on
every host. The redactor reads the same grammar on its own
(`recording.userinfo_crosses_path`, the authority ending at `/`, `?` or `#`)
and leaves such a URL as it stands, never rewritten (`redact_url` returns it
unchanged, `redact_urls_in_text` keeps the match), so the judge refuses the
recording live and offline. A path holding an `@` after a host stays a path
(`https://www.npmjs.com/package/@scope/name`, `unpkg.com/@babel/core@7`,
`http://localhost:4873/@scope%2fpkg`, an `@` in a query or a fragment). Named
costs: a one-label host other than a placeholder followed by a path `@`
(`http://verdaccio:4873/@scope/pkg`) is refused, since it reads as a user and
a password as well; a password `<digits>/…` after a user named like a
placeholder host (`redis://localhost:6379/<x>@redis`) reads as a host and a
path, by RFC 3986. D3 (architecture): the forms a text is judged in move to
`repoach.core.text_forms`, which imports the standard library only:
`decoded_forms`, `ascii_labels`, `folds`, `node_id_numbers`, `token_pattern`
and `folded_forms` (the literal-free `forms_of`). The oracle, the judge, the
recorder and the deny-list read them there; `repoach.forge.denylist` imports
no forge module (`Denylist.judged_with` copies the oracle's `Known` as the
dataclass it is), so the gate of SP-NO-PERSONAL-DATA-GATE can read the
deny-list without depending on the forge package. Counts: 987 rows = 686
planted + 301 ordinary = 861 written + 124 refused + 2 bounded, 25 residuals.
(p) **Review round 9 of PR #319: numeric-label hosts, account pages, an origin
that cannot be read, and one live recorder.** D8: round 7's rule that a run
whose labels before the last are all digits is a version dropped `163.com`,
`126.com` and `360.cn`, and a mailbox or a URL on one passed the judge. A run
led by a scheme, a userinfo, a `<local>@` or an scp user is now a host by
label grammar alone, whatever its labels hold (`closure._label_run(run, *,
led)`, the keyword without a default). One led run is not a host: the version
of a `<package>@<version>`, two all-digit labels or more and a release tag of
a closed list, outside a URL and an scp remote (`rails@7.1.0.rc1`, pinned
since round 7). Un-led, such a run is a host before a path or a port on a last
label of `HOST_TLDS`, with two labels too (`360.cn/<ns>/<repo>`,
`163.com:8443`). After `//`, it is one before a path or a port on any last
label, a release tag and, before a port, an extension code aside, and with
nothing after it on a `HOST_TLDS` label; two labels whose first holds one or
two digits are a numbered comment (`//1.build the list`, `//1.get/set`) where
the follow or the top-level domain is missing. D7: the text reader learns the
namespace and repository after such a host but never the host itself
(`closure.is_numeric_label_host`), so nothing is replaced by a class token
that would make a refused text weaker: a URL or an scp remote on it is
rewritten whole by the convenience layer, and anywhere else the judge refuses
the recording as `unknown host`. Measured: 4 091 real numeric-label hosts (the
Tranco list JZW4Y) in 13 positions, 0 marker written in the ten led ones and
`//` (16 of 862 hosts off the list after `//`, the numbered-comment shape), 0
un-led on a listed label; 17 735 generated texts, none refused at `638dcf5` or
`27d9654` written with a marker. Named costs: `pkg@0.1.md` (an extension code
after `@`), `1.0.dev/<x>` and `10.ms/2` (a top-level domain word un-led before
a path) and a path double slash before such a run (`a//100.x/y`) are refused.
Residuals: un-led on a label outside `HOST_TLDS` (`168.vip/<ns>`, NG4-3) and a
bare `163.com` in prose (NG4-8). D8: `TENANT_ROUTES` gains Mozilla support and
wiki users, Apache Confluence personal spaces (a route ending in `~`), Stack
Overflow profiles by id alone and developer stories, Wikipedia
`w/index.php/<Ns>:`, Mozilla's Mercurial and Apache's Review Board users; a
longer route is read first, so a profile's name is read before its id.
`TENANT_QUERIES` names the accounts a query holds (`title`, `titles` and
`page` of MediaWiki, `key`, `spaceKey` and `username` of Confluence, Jira's
and Bugzilla's profiles), read after their host in every decoded form and
whatever leads it; the redactor hands the oracle the query with the path and
drops it with the URL it rewrites. A wiki namespace may spell its space `%20`
(`+` in a query), and a leading `:` is skipped. D4: the live recorder moves to
`repoach.forge.fixture_pipeline.record_live`, text unchanged, with
`build_roles`, `origin_url`, `git_env`, `GIT_ENV_KEYS` and `WRITE_METHODS`;
the script keeps its command line and exit codes. D7: `origin_url` fails
closed (`OriginRemoteError`, exit 2 `origin remote: unreadable (<reason>)`):
a missing `git`, a timeout, an unreadable or empty answer and any failure but
git's own report of no such remote (`git remote get-url` fails, and `git
remote` succeeds and lists no `origin`), whatever the locale and version. K8:
`repoach.forge.denylist` states that it is the one source of the deny-list's
names, contract and reader; a test holds every module, every script and
`ci.yml` to it. O2: every `--deselect` of `ci.yml` is held to one collected
test. The docstrings of `repoach.core.text_forms` state every parameter and
value, and the order of `decoded_forms`. Counts: 1 010 rows = 705 planted +
305 ordinary = 871 written + 137 refused + 2 bounded, 25 residuals.

Amendment (0.29, 2026-11-25): review round 10 of PR #319, the nine threads an
audit of the answered ones left open.

(a) **D8, no remainder of a userinfo is written** (4683464677, 4688674758). A
text URL ended at a delimiter a password may hold (`]`, `[`, `|`, `\`, a
backtick, a quote, `<`, `>`, a comma, a brace), so
`https://deploy:S3cr]t@localhost/db` was rewritten to
`https://forge.example.com]t@localhost/db`: the rest of the password was
written, and the rewrite hid the userinfo from the judge, which then read
`forge.example.com]t` on a documentation host. Three rules replace the list of
delimiters. The redactor reads the authority by RFC 3986, not the delimiter:
when the URL is cut and an `@` follows in the same whitespace-free run, in any
encoding, it is left whole (`_cuts_userinfo`), unless the authority is a whole
`<host>[:<port>]` ended by `/`, `?` or `#` inside the URL, or by `"`, `<`, `>` or
a no-break space on an allowed host. The oracle ends an authority at `/`, `<`,
`>`, `"` or an encoded space only when `<host>[:<port>]` stands before it
(`_past_authority`), otherwise the userinfo runs to the last `@` of the run, and
a userinfo that is none by RFC 3986 grammar is refused on every host
(`is_cut_userinfo`), a passwordless one too. And what the redactor leaves, or a
userinfo in the text right after the URL redaction, is refused before any login,
id or known value is replaced, live and offline through the one `seal_fixture`
(`cut_userinfo_path`): a learnt host would turn `redis://deploy:12/<pw>@<host>`
into a host and a path. Placeholders in angle brackets
(`<user>:<password>`, `<host>:<port>`) are not a userinfo, and `"https://"`
closes the quote it opens with. Any scheme is in the class; `jdbc:` before one
too. Not in it: a `//<user>:<pw>@<host>` with no scheme and Oracle's
`jdbc:oracle:thin:<u>/<pw>@…`, which hold no `<scheme>://`. Measured: the audit's
fuzz (seed 28, 1 500 texts) 46 written with a password part at `44b27e8`, live
and offline, 0 here; 40 000 more texts over five seeds, 0; a wider generator
(30 schemes, 9 users, 11 hosts, 12 wraps, plain, percent-, entity- and
string-escaped delimiters and `@`), where every text still written is one of the
two residuals of NG4-18 or a passwordless user on a documentation host. Real
text (2.03 million lines of the repository and its site-packages, 6 100 of them
holding a URL): 9 lines older than the round go from written to refused, all of them examples of a
userinfo or a `http://host:port`. Named costs: a one-label or private host
before a delimiter with an `@` later in the same run, `http://host:port`.

(b) **D8, the last label** (4687852986). Led, a last label may be led by a digit
(`u@ci.1node`, `redis://cache.1dc`), but for a version (the first label is digits,
a `v` before them or not); in a URL's authority it may be one character. Measured
on 37 107 real lines: 0 more refused. A one-character last label after a
mailbox's `@` would refuse 2 lines (`x@y.z`, `t@t.t`), the ordinary row
`r8_an_at_in_a_query_or_a_fragment_is_ordinary` (`a@b.c`) and Python's `A@B.T`:
it is NG4-17.

(c) **D4, the recorder's named refusals** (4681868948). The origin remote is read
before the forge is selected, so a missing `git`, a `--cwd` that is missing or no
repository is exit 2 `origin remote: unreadable (<reason>)` on the real path of
`main()`, where `select_forge` raised first (a traceback, rc 1, the checkout's
path printed). A write that fails is `FixtureWriteError`, exit 2 `fixture not
written (<OSError class>)`. `record_live` lists every exception that escapes it.
Nine tests recorded from a scratch directory that was no checkout and were red
wherever it stood outside a git repository; they record from a real one.

(d) **D8, combining marks** (4684965361). A label holds the marks IDNA admits
(`Mn`, `Mc`, read from the Unicode categories) and its exceptions after a letter
or a digit, never first, and no variation selector, so a mailbox, an scp remote
and a `//` host in every script that writes vowels as marks are read. Emoji
domains (IDNA 2003 only) stay unread without a scheme.

(e) **D8, account pages** (4687852992). `TENANT_ROUTES` and `TENANT_QUERIES` gain
the forms of the audit that a vendor page documents, its URL beside each row:
pkg.go.dev's badge, module, file and API routes and its search, the Go proxy's
`cached-only`, `gopkg.in/<user>/…` and `framagit.org`, Roundup's `user<id>`,
Apache's phonebook, Pontoon, NuGet's and npm's search qualifiers, Prow, and
MediaWiki's `ucuser` and `ususers`. Not added, no source found:
`www.python.org/users/<u>` (the current source has no such route),
`people.mozilla.org/~<u>`, `blog.mozilla.org/author/<u>`,
`www.npmjs.com/search?q=maintainer:<u>` (the page answers 403). The claim of (n)
that every allowlisted host was audited is withdrawn: the tables hold the forms
found and sourced.

(f) **D3, home paths** (4684965373). A Windows profile's `users` is read in any
case, a separator may be doubled, and Docker Desktop's `/host_mnt/<drive>/Users`
and `/run/desktop/mnt/host/<drive>/Users` are read; the gate spec's D1 copy
follows.

(g) **K8, one module outside the forge** (4688673733). The deny-list's reader,
names and contract move to `repoach.core.denylist`, which imports no forge
module. The comment of `ci.yml` still names the old path (a workflow the factory
does not edit).

(h) **D4, one renaming rule** (4683464072). The offline transform applies
`classify_logins`, the live rule, to every string; `rename_logins_in_text` and
`rename_logins_in_argument` are deleted. The two drifts close: a login spelt in
two cases was `unclassified` offline, and a login inside an argument was left to
the judge. The walk stays apart because a committed fixture is more than its exchanges
(`bot_username`, `result`, a `gate/` capture), and a test holds both sides to the
same written strings.

(i) **Not done, the owner's choice** (4681867295). `select_forge` runs `git`
twice through `repoach.core.paths` with the whole environment. That code serves
every command of the package, so a reduced environment there is not this spec's
to impose.

Counts: 1 108 rows = 796 planted + 312 ordinary = 890 written + 216 refused + 2
bounded, 26 residuals.

Amendment (0.30, 2026-11-29): review round 11 of PR #319.

(a) **D4, a forge failure is named by its class.** `main()` of
`scripts/record_forge_fixture.py` wrote a `ForgeError` as its message, and
`raise_for_gh` builds that message from up to 500 characters of `gh`'s stderr,
which can name a private remote, a login or a token-shaped value. It now writes
`forge call failed (<class>)`, the most specific class raised (`ForgeError`,
`ForgeUnavailableError`, `ForgeNotFoundError`, `ForgeForbiddenError`, ...),
followed for a missing CLI by `: needs the '<gh|glab>' CLI on PATH` (the
binary the forge sets, never its output), and exits 2 as before; the other refusals keep
their messages, which name no value. Test:
`test_a_forge_failure_exits_2_naming_its_class_and_never_what_the_cli_printed`.

Amendment (0.31, 2026-11-30): verifier round on PR #319 at `85e216d`.

(a) **D4, the recorder's logs name a field by its class.** 0.30 (a) kept the
CLI's words out of `main()`'s own line, but not out of the logs: the script
pointed structlog's unconfigured default (every level, every field) at
stderr, and the forge modules log what `gh` or `glab` printed
(`github.py` `forge.github.not_a_collaborator error=exc.message[:120]`,
`gh.pr_list_failed stderr=res.stderr[:200]`, `gitlab.py` the same with
`[:200]`), plus a `login=`. A fake `gh` answering `HTTP 404` with a token
and a URL had both reach the terminal. `main()` now runs `record_live`
inside `fixture_pipeline.recorder_logs_on_stderr()`: a log line keeps its
level, its event name and its numbers, booleans and `None`, and writes every
other value as its type's name (`error='str'`), on stderr; the previous
structlog configuration is put back on exit. The forge modules' own logging is
unchanged (out of scope: they log for the CLI's operator). The script takes
`recorder_logs_on_stderr` from the pipeline instead of calling
`route_default_logs_to_stderr`. Tests:
`test_the_recorder_logs_no_word_of_what_the_cli_printed` (fake `gh` 404 in a
fresh interpreter, no marker on stderr),
`test_the_recorder_log_policy_names_each_field_by_class_and_puts_the_old_one_back`,
`test_the_live_script_is_the_command_line_of_the_pipeline` (its allowed
names follow).

Amendment (0.32, 2026-11-30): review round 14 of PR #319 at `397b693`.

(a) **D3, the deny-list file is read without its byte order mark.** The
reader decoded the file as `utf-8`, so a byte order mark an editor wrote
stayed on line 1 (`strip()` keeps U+FEFF): the first entry never matched,
and the recorder wrote a fixture the deny-list should refuse, or a
first-line comment became a one-character entry. `_read_entries` now
decodes it as `utf-8-sig`; a file that is no UTF-8 is still refused
`not UTF-8`. Test:
`test_a_bom_in_the_denylist_file_does_not_disable_the_first_entry`.

(b) **The live recorder refuses an `--args` or `--kwargs` that is no
JSON.** `main()` decoded both inside the call of `record_live`, and no
clause caught `json.JSONDecodeError`: a traceback and exit 1. Both are now
decoded before any forge call, and a malformed one is exit 2 with one
stderr line, `<flag> is not JSON (<decoder message> at line <l> column
<c>)`, never the text. The check that every class `main` catches is one
`record_live` documents reads the clauses of the `try` that calls
`record_live` only. Test: `test_recorder_exits_2_on_malformed_args_json`.

(c) **D3, the token shapes are a named tuple.** `fixture_judge` built
`SECRET_TOKEN_PATTERNS` by keeping each pattern of
`SECRET_VALUE_PATTERNS` whose source held no `@`, so a token shape
written with an `@`, or a mailbox shape without one, would have changed
what the judge refuses. `repoach.core.redaction` now defines
`SECRET_TOKEN_PATTERNS` and `MAILBOX_PATTERNS`, and
`SECRET_VALUE_PATTERNS` is their concatenation, in the same order; the
judge imports the token tuple. No pattern changes. Test:
`test_record_refuses_in_the_fixed_order_and_keeps_only_the_token_secret_gate`
asserts the identity and the concatenation.

(d) The `ci.yml` comment above the `Pytest — fixture deny-list` step
still names `repoach.forge.denylist`, the module before 0.29; a workflow
change needs the owner, so it is `docs/tech_debt.md` row 115.

(e) **D3, what is JSON no longer depends on the interpreter's decoder.**
`decode_json_values` read a text as text only when the decoder raised
`RecursionError`, a limit that differs by interpreter (measured: a
nested array decodes to depth 995 on Python 3.11, 9 997 on 3.12, 9 998 on
3.13 and without limit on 3.14). On 3.14 the 20 000-deep `[` + `]` of 0.21
(c) therefore decoded, a reader overflowed and the row
`v21_nesting_past_the_decoder_in_stdout_written` was refused `nesting too
deep` instead of written, with CI on 3.13 green. A decoded value whose
arrays and objects nest deeper than `MAX_JSON_NESTING` (1 000, the default
recursion limit) is now text on every interpreter: the depth is measured by
`nests_past`, without recursion, and the decoder's `RecursionError` is
still caught. The 0.21 (c) refusal of a value that decodes and cannot be
walked is unchanged below the bound; the bound only fixes where a text
stops being JSON, and below it the readers' own overflow is still refused
`nesting too deep`. Tests:
`test_the_nesting_depth_of_a_decoded_value_is_measured_without_recursion`,
`test_a_text_nested_past_the_bound_is_text_on_an_interpreter_whose_decoder_has_no_limit`
(a decoder without limit, faked at the boundary) and the 0.21 test and
corpus rows, which now pass on 3.11, 3.12, 3.13 and 3.14.
