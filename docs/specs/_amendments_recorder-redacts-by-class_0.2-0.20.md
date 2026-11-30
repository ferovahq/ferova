# SP-RECORDER-REDACTS-BY-CLASS: amendments 0.2 to 0.20

Moved verbatim from `docs/specs/2026-11-18_SP-RECORDER-REDACTS-BY-CLASS_the-forge-recorder-writes-class-words-and-drops-names-at-record-time.md` at 0.33, so that no file of the change outgrows what the review reads whole. The spec states the rules in force; this file keeps the reasoning and evidence of each step. Test names are as written at the time: the redaction tests now live in `tests/unit/test_forge_recording_redaction*.py`.

Amendment (0.2, 2026-11-18): the verifier's NO-GO on 0.1 re-measured.
The forges read `web_url` (`gitlab.py:223,982,1021`), `url`
(`github.py:501`) and `name` (`github.py:281,1776,1809`,
`gitlab.py:1016`, check-run and job names), so those keys are not
dropped: URL values are redacted by class with their path shape kept
(D1b), and `name` is dropped only inside a user object, like `id`
(D1). A test replays a redacted recording through the forge readers.

Amendment (0.3, 2026-11-18): the verifier's NO-GO on 0.2. `id` is
kept everywhere: `gitlab.py:728` builds `Review(id=_int(user.get("id")))`
from `approved_by[].user`, and `reviews_two_approvals.json` expects
11 and 12 (F1c); an id is an opaque number in none of the owner's
classes. Only `name` is dropped in a user object. The user-object keys
the readers consume are swept (F1c) and the replay test covers
approvals.

Amendment (0.4, 2026-11-18, reconstructed from git, commit `70b0cf1`
"approve the personal-data cleanup family"): status `reviewed` →
`approved`; no other line changed. The text of this entry was not recorded
at the time and is written here at 0.8 from `git diff 77817ab 70b0cf1`.

Amendment (0.5, 2026-11-18, reconstructed from git, commit `06b82c3`
"hold the recorder regexes equal to the gate and fix D2"): D3 gained
"and held equal by a test in SP-NO-PERSONAL-DATA-GATE" after "a comment
naming their source"; no other line of this spec changed. The text of this
entry was not recorded at the time and is written here at 0.8 from
`git diff 70b0cf1 06b82c3`.

Amendment (0.6, 2026-11-18, the implementer, measured on `origin/develop`
`7fd31af`): D4 was false. Parent F27: after child 1 the fixtures still
held 115 `url`/`web_url`/`html_url` values on the real forge hosts, in 33
files (`git grep -o -E '(url|web_url|html_url)\\?": \\?"https://(github\.com|gitlab\.com)' 7fd31af -- tests/fixtures/forge`
→ 115, `-l` → 33; the parent counted 34), and 149 forge-host URLs in 41
files once `api.github.com`, `link` values, argv, stdin, stderr and text
stdout are counted (`docs.*` links excluded). The namespace SCRUB wrote
(`maintainer`) is itself a real account on those hosts. So D4 and G4 are
replaced: the fixtures are rewritten by the recorder's own functions,
offline (`scripts/redact_forge_fixtures.py`, D4 below), and C2 is a fixed
point instead of an empty diff. Other claims measured wrong against the
code and corrected here: (a) `RECORDED_FIELDS` is not "every key the forges
read" — `_squash_body_from_view` reads `commits[].messageHeadline` and
`messageBody` (`github.py:170-175`); applying `redact_payload` to
`github/merge.json` dropped them and turned `test_merge[github]` red, so
the three keys are added (D1 no longer leaves `RECORDED_FIELDS` unchanged);
(b) a user object keeps `state` beside `login`/`username` and `id`
(GitLab), so "exactly what the readers consume" is false; its URL keys
(`web_url`, `html_url`, `url`, a profile link) are now dropped with `name`;
(c) GitHub's `gh pr checks` link is under `link`, a URL key the spec did not
name: `link` joins `url`/`web_url`/`html_url`; (d) URLs also stand in free
text (a `glab` error, `gh pr create` output, a check link passed as a method
argument), so text URLs are redacted too, RFC 2606 and loopback hosts kept;
(e) the hand-written placeholder logins `alice`, `bob`, `dev`, `devops` are
also real accounts, and one GitLab project-bot username names a real project
id: the transform maps them to `author-<n>` and `service`; (f) the recorder
also classifies the method's arguments and the forge's bot login (`bot`),
since replay compares argv and trust compares the bot login; the result is
recomputed by replaying the redacted exchanges. The F1 line numbers are those
of `0be2a56`.

Amendment (0.7, 2026-11-18, owner decision on O1): a user `id` is still
kept as a key, but its value is remapped to a synthetic one (D1c). The
readers consume the GitLab approval user id (`gitlab.py:728`) only as an
opaque number, so a stable synthetic value replays identically. Measured on
the fixtures at `fc8df78`: 58 user-object ids, 52 of them real, 10 distinct
accounts before and after.

Amendment (0.8, 2026-11-18, the verifier's NO-GO on `4f78a96`, every item
fixed, measured on the branch over `origin/develop` `7fd31af`):
(a) defect 1 — the test held a salted SHA-256 of the maintainer's two real
ids, and the salt was in the tree: enumerating every candidate id reverses
it in about a minute, the very argument D1c makes against a hash. The
hashes are gone from the branch's whole history (the commit that added them
was rewritten before any push); the real ids are read at test time from the
maintainer's untracked deny-list, SP-NO-PERSONAL-DATA-GATE D3's own
mechanism, and the test skips with that reason when the deny-list is absent
(D1c, D3). (b) defect 2 — End state, D1, G1 and the Hard part still said
"every id is kept/as recorded" and D1 that `RECORDED_FIELDS` was unchanged;
both were false since 0.6/0.7 and are corrected below, as is
`docs/security_posture.md`. (c) defect 3 — the offline map was keyed by
the number alone, so a GitHub and a GitLab account with the same number
merged, and `apply_known` remapped any result `id` equal to a user id seen
earlier; the map is now keyed by `(forge, id)` and a result id follows its
account only where it is one, a GitLab `Review.id` (D1c). (d) defect 4 —
one map per fixture (M11) and a sequence restarting at 1001 over the
existing 1001–1004 (M13) both survived mutation; two tests over
temporary corpora now kill them (Tests). (e) the 10000 threshold kept any
small real id silently (P2): a fixture now declares its synthetic ids under
`synthetic_user_ids`, the recorder writes the declaration, and an
undeclared id is remapped whatever its size (D1c). (f) a recorded `source`
named the checkout's folder (`<private repository>`, or the recorder's own) and D3
ran before the field existed (P1): `source` names the forge, the offline
transform rewrites the 30 that did, and D3 judges the whole fixture (D3,
D4). (g) the real-account rule was implicit and uneven — the recorder
mapped `repoach-bot` to `bot` while the offline transform kept it, and a
GitLab project bot became `bot-<n>` in one and `service` in the other
(P3): one rule, D2. (h) an `@<handle>` in free text was neither replaced
nor refused (P5): it becomes a class word, in both tools (D2). (i) the
tests outside the fixtures still held `gitlab.com/maintainer/<private repository>` and
its scp and API forms, derived from a real remote and naming the real
account `maintainer` (P4): this spec takes them on (D5). Wrong facts
corrected: AC1's C1 count was 131, the measured count was 134; the
out-of-fixture forge URLs are 56 occurrences on 54 lines (54 without the
two `docs.*` links), not 52; `LEGACY_LOGINS` also held `owner`, which D4
did not list (it is now gone: D4 states the general rule); a `test:`
commit edited this spec at 0.7 without a bump (`4f78a96`), which this entry
supersedes.

Amendment (0.9, 2026-11-18, the second verifier's NO-GO on `58b928a`, every
item fixed, measured on the branch over `origin/develop` `7fd31af`):
(a) defect 1 — the suite's autouse `_hermetic_xdg_dirs` points
`XDG_CONFIG_HOME` at a scratch directory, so under pytest `read_denylist()`
never saw `~/.config/repoach/personal-denylist`: with the real file present
(10 entries, mode 600) the deny-list test skipped, and D1c, O2 and C1, which
say the file and the variable are merged, were false under pytest. The
test now asks for `real_user_config_dir`, a session fixture of
`tests/conftest.py` that names the directory from `XDG_CONFIG_HOME` as the
process found it, before the override; `read_denylist(config_dir)` reads the
file there; every other test stays hermetic; the skip names the path it
checked (home written `~`); a test pins the file route (D1c, D3).
(b) defect 2 — `clone git@github.com:<login>/r.git` kept the login and the
real host: `_login_pattern` refused a token after `:` (to keep `:owner`),
and text URLs were `http(s)` only. An scp remote `<user>@<host>:<ns>/<repo>`
and an `ssh://`/`git://` URL now get the placeholder host, namespace and
repository in both tools; a login after `<host>:` is a token (not after `/:`
or `::`); and D3 refuses any URL or remote left on a host the redaction
rewrites (`unredacted host at <path>`). (c) preference 1 — `@pytest.fixture`,
`@dataclass` and `@property` were handles, and the bare word was then
replaced everywhere (`import dataclass` became `import author-3`): a dotted
name, a decorator call, a standard-library decorator and anything in a
Markdown code span are no handle, and a login known only from a mention is
replaced in its `@<handle>` form only (D2). (d) preference 2 — a declared
id was trusted at any value, so a real one could be declared: only
`1001..1999` is trusted, a declaration outside it is remapped, and the six
hand-written ids 0.8 declared (3, 7, 8, 9, 11, 12) are now remapped like any
real id, so the D4 reproduction declares nothing (D1c, D4). (e) preference
3 — commit `2122754` (`test(forge)`) edited this spec at 0.7 without a bump;
its row was folded into the 0.8 `docs(specs)` commit before any push. (f)
preference 4 — a login equal to a git word (`main`) is replaced in every
value, branch fields and prose included; that is the safer option and is
stated in D2. (g) preference 5 — the private project name stood in 30 URLs
and a GitLab project object of the fixtures: the repository segment of
every recorded URL is `project`, and a repository object's `name`/`path`
too (D1b). (h) preference 6 — the repository secret
`REPOACH_PERSONAL_DENYLIST` reaches the unit-test step of `ci.yml` (O2).
Wrong facts corrected: D1c, O2 and C1 said the file was read under pytest,
false until (a); D2's claim that `@pytest.fixture` in a diff "stays" held
for diffs but not for the same decorator in prose, true after (c); AC1's
C1 figure is now measured by the file route.

Amendment (0.10, 2026-11-18, the third verifier's NO-GO on `7066d3a` and
the analyst's class plan, every class fixed, measured on the branch over
`origin/develop` `7fd31af`): rounds 2 and 3 each found a known value in a
string position the redactor's grammar had not foreseen (after `:`, after
`.`, uppercase, a userinfo, a display `name`, a query), and the refusal was
built from the same grammar. 0.10 changes what is judged. (K1, I1) one
token boundary, `TOKEN_CHARS` and `token_pattern`, for the login replacer,
the `@` replacer and the deny-list; the `:owner` exception is gone, the
tools' own literals (`:owner`, `:repo`, `:id`, `/dev/null`) are declared
instead (D2). (K2, I2) every recogniser of a scheme, host or login is
`re.I`, the case-sensitive ones named by a test; the oracle casefolds. (K3,
I3) a closure oracle by needles, built from the raw exchanges and from
facts and independent of every redaction regex, judges the built fixture
casefolded and URL-decoded; the recorder and the offline transform exit 2
on a hit (D3, D4). (K4, I4) a repository object's `name`/`path` are
`project` by key and its `description` is dropped (D1b). (K5, I5) an scp
remote is normalised through `redact_url`, a userinfo is never kept, the
query and any fragment but a comment anchor are dropped (D1b). (K6, I6)
each exit path and grammar alternative has a test that names it (Tests).
(K8) both scripts log to stderr, the deny-list is opaque, the secret
reaches one step (D3, D6). Owner decisions of 2026-11-18 (Open Questions):
Q1, the client project's code identifiers in recorded prose and diffs (12
lines in 10 files: a case-insensitive `git grep -c <client identifier> 7066d3a -- tests/fixtures/forge`)
were rewritten once by hand to `acme` in the same case, and their 21 forms
added to the maintainer's deny-list file and secret; Q2, a repository id
is synthetic in `2001..2999` (D1c); Q3, the residual is named (NG4); Q4,
masking measured (D6). Wrong facts corrected: AC1's "21 of 22" was typed
from memory, the 0.10 list is in AC1 by id with its command; D6's "GitHub
masks the value" held for the whole value only, now measured line by line;
D2 called a project bot's id "a real project id" while the same number
stood as the project `id` of `gitlab/branch_protection.json`, now `2001`; "98 segments" had no command,
AC1 names one; D1b said the private name "belongs in the deny-list" while
the list did not hold it, it does now; and the commit that redacted the
fixtures (`24cce22` before the rewrite) added 21 lines naming the private
repository that a later commit removed: the unpushed history was rebuilt
so that no commit adds one (AC1, the per-commit count). Two hand edits
precede the offline transform in the D4 reproduction: Q1's, and the three
`source` fields that cited documentation by a URL on a forge host now cite
it by title, since the oracle judges every forge-host string.

Amendment (0.11, 2026-11-18, the fourth verifier's NO-GO on `5393cb6`,
every item fixed, measured on the branch over `origin/develop`
`7fd31af`). (R1) The oracle shared the replacer's token boundary, in
which `-` and `_` were token characters, so `<login>-patch-1` (GitHub's
web-edit branch, through `headRefName`), `x-<v>`, `_<v>` and `<v>_x`
escaped both, for every needle kind: `TOKEN_CHARS` is now letters and
digits only, for the replacer, the `@` replacer, the deny-list and the
oracle alike, so the replacer clears the branch name and the oracle's
doubt resolves toward refusing (D2). (R2) Logins under keys the
redaction drops never became needles: `raw_logins` reads them from the
raw decoded stdout, as needles and as roles (D3). (R3) Segments came only
from the public forges and the remote's host: they now come from the
recorded project (the remote's path, an ssh alias's included, the argv's
API paths), from every URL on the remote's host when it is a private
one, and from every URL on any private host when the remote names none
(D3). (R4) A node id inside a longer string was not decoded: every
node-id-shaped run is, in `residual` and `denylist_hit` alike
(`embedded_id_numbers`). (R5) Dict keys were never judged: every key
outside `CODE_KEYS` is, and a path names it by ordinal. (R6) A
third-party link made an ordinary pull request unrecordable (PR #316's
`conversation_comments` exited 2 on `residual segment 4 at forge`): a
public third party's project is no needle, and the recorder's
`CONSTANT_FIELDS` and `source` head are judged by the deny-list only.
The oracle also judges every encoded and lookalike form (`oracle_forms`:
double percent, HTML entities, `\u` escapes, full-width, invisible and
lookalike letters), and finds hosts with its own reader (`locations`),
so the independence claim is now stated exactly (D3). (R7) The
verifier's eight survivors (V4-05, 06, 07, 08, 10, 11, 13, 14) and V4-16
are killed by named tests; the new code has its own mutants (AC1).
Two findings of this round's own re-measurement are fixed as well: with
`-` a delimiter, a placeholder login became a word of a spec identifier
(`SP-OWNER-…`, the D4 reproduction refused) and a raw login a word of the
kept `github-actions[bot]` (a live recording refused); spec identifiers
and the non-person logins are declared literals, and the deny-list judges
the text with the literals kept. Wrong
facts corrected: AC2's explanation of the 0.10 refusal (it was the
segment `github` hitting `forge`, not a deny-list entry); the claim that
a later round could only find a missing needle source (D3); "independent
of every redaction regex" (D3, now exact); AC1's "each of the seven
needle sources dropped" (the remote-host segment source had no mutant);
and D5, which did not declare `tests/merge_wait_fakes.py` (`e7d23f1`) or
`docs/security_posture.md`. C3 now lists the six methods, each with its
allowed outcome.

Amendment (0.12, 2026-11-18, owner decision on the threat model and the
fifth verifier's NO-GO on `1b90c23`, every realistic defect fixed,
measured on the branch over `origin/develop` `7fd31af`). Owner decision:
the threat model is **accidental leaks** from real pull requests, not an
adversary crafting text on purpose to evade the recorder (new **Threat
model** section below). NG4 is extended to name, as accepted and out of
scope, the adversarial forms: Unicode confusables of any case (Cyrillic,
Greek, full-width) and invisible characters (D1), Markdown-split or
escaped values (`**zqx**jdoe7`, `zq\_jdoe`), values in non-node-id
base64, and JSON-in-a-string escapes (D8). What 0.11 already does for
these forms is kept intact without extending it, and every claim that
they are caught in general is dropped. Realistic defects fixed: (D2)
`embedded_id_numbers` scans current-format `U_…` runs independently of
base64 runs and finds the legacy `MDQ6VXNl` prefix anywhere in a run
(URL paths, branch names, prefixed or suffixed strings), in both
`residual()` and `Denylist.hit()`; (D3) spec-id literals in
`CLI_PLACEHOLDER_RE` are bounded to actual `docs/specs/` spec ids
(`SPEC_IDS`, 329 ids) so invented `SP-<value>` tokens never hide a real
login, segment or id, deny-list judgement keeps literals intact, and
free-form `case` is removed from `CONSTANT_FIELDS` (`forge` and `method`
only); (D4) `path_identity` (plus `_repository_root` and `_api_project`)
collapses empty segments from double slashes (`org//repo`, `repos//o/r`,
`users//u`) so segments never shift or leak; (D5) `classify_calls` (and
offline `_exchanges`) runs `redact_urls_in_value` on `call["args"]`, and
redacts URLs and noreply mailboxes before `classify_logins`; (D6) GitHub
and GitLab noreply mailboxes (`@users.noreply.github.com`,
`@users.noreply.gitlab.com`, self-hosted `@users.noreply.<host>`) redact
their local part and host by class (`author@users.noreply.forge.example.com`
/ `bot@users.noreply.forge.example.com`) instead of failing as
`generic class mailbox`, `_personal_mailbox` requires `/` after `:`
before skipping an scp remote (catching `real.person@private-mail.org:25`
and `:hello`), `locations()` rejects un-led code expressions
(`self.ms/1000`, `README.md/foo`, `foo.py:80/bar`) and accepts a DNS
trailing dot, and `needles()` infers the forge host from `URL_KEYS`
under an ssh-alias remote so third-party links like `docs.python.org` do
not raise `NeedleError`; (D7) all realistic surviving V5 mutants
(`V5-03`, `06`, `08`, `10`, `11`, `14`; `V5-07` concerns the confusable
table, now NG4) and 11 new 0.12 mutants are killed by named tests (AC1).
Wrong facts corrected: D1b now lists `link` beside `url`/`web_url`/
`html_url`; D2 and the diagram reflect that `redact_payload` runs before
`classify_logins`; D2, Edge cases and the Tests table no longer claim
`main-fix` or `_jdoe`/`jdoe_x` stay or that `-` is a word character
(false since 0.11 R1); D5 names the actual commit count for
`docs/security_posture.md` (5 at 0.11, 6 at 0.12, not 4) and marks the
0.8 out-of-fixture URL count by version; AC1 notes the 0.11 `grep`
command's `94 project` / `1 project\` quirk vs the 0.10 command's
`99 project`.

Amendment (0.13, 2026-11-19, the sixth verifier's NO-GO on `83ab01f`,
every item fixed, measured on the branch over `origin/develop`
`7fd31af`). (R6-D1) Markdown delimiters — backtick, `*`, `|` in
`_URL_IN_TEXT_RE` and `_AFTER_HOST_RE`, and trailing boundary `~` and
`_` via `_URL_TRIM_TAIL` in `redact_urls_in_text`, `unredacted_host` and
`locations()` — terminate text URLs without being eaten, so backticked
RFC 2606 / loopback URLs stay unchanged and backticked/bold/table/tilde/
underscore self-hosted URLs yield clean segment needles; `_SCP_IN_TEXT_RE`
accepts an optional DNS trailing dot and `URL_SCHEMES` / `_URL_IN_TEXT_RE`
include `ftp`/`ftps`. (R6-D2) Any `<name>[bot]` login (such as
`dependabot[bot]`, `renovate[bot]`) shares one consistent class word
across its login key, `@<name>` mention and bare prose stem (in
`build_roles`, `classify_text`, `needles` and offline `legacy_roles`/
`_rename`), while `@github-actions` is skipped via `_names_no_one`;
`_MENTION_END` rejects `/[A-Za-z0-9_.-]` so npm scoped packages
(`@types/node`, `@vue/cli`, `@babel/core`, `@actions/checkout`) are not
mentions; `PYTHON_DECORATORS` is checked case-insensitively (`@Override`).
(R6-D3) `locations()` replaces the growing `_NON_HOST_TLDS` denylist with
a positive DNS TLD allowlist (`_KNOWN_HOST_TLDS`) plus `known_hosts`
(the forge/remote host), rejecting code expressions
(`config.dir/sub/file.toml`, `obj.total/count/100`, `this.base/api/v1`,
`components.tsx/Header/index`, `cfg.root/sub/file`) and wheel paths
(`*.dist-info/…`) while still finding real schemeless hosts
(`gitlab.corp-x.io/grp-x/proj-x`, trailing-dot form) and custom-TLD
known hosts; scheme- or user-led IPv4 URLs (`https://10.20.30.40/…`)
are also parsed by `locations()` and collected as host and segment
needles so self-hosted IPv4 mirrors cannot leak prose repo names.
(R6-D4) All 10 round-6 surviving mutants (`V5-11`, `R5-D2b`/`V6-03`,
`V6-01`, `V6-11`, `V6-17`, `V6-18`, `V6-22`, `V6-24`, `V6-25`, `V6-26`)
plus 17 new 0.13 mutants are killed in a detached git worktree with a
verified green baseline and strict `rc == 1` kill criterion (AC1).
(R6-D5) Numeric GitLab project ids in `api/v4/projects/<id>/…` URLs map
through the same `UserIdMap.for_projects()` (`2001..2999`), are declared
under `synthetic_project_ids`, and are collected by `project_id_values`;
offline `scripts/redact_forge_fixtures.py` also redacts `kwargs`, and
`redact_urls_in_text` rewrites system noreply mailboxes
(`noreply@github.com`, `noreply@<self-hosted>`) to
`noreply@forge.example.com`. (Preferences 2–4) `needles()` infers the
public forge host from `URL_KEYS` when `remote=""` so third-party links
like `docs.python.org` do not raise `NeedleError`; well-known public
reference hosts (`PUBLIC_REFERENCE_HOSTS`: `docker.io`, `ghcr.io`,
`golang.org`, `k8s.io`, `pypi.org`, `npmjs.com`, `www.npmjs.com`,
`registry.npmjs.org`, `pkg.go.dev`, `proxy.golang.org`,
`docs.github.com`, `docs.gitlab.com`) stay intact in free text
(`docs.github.com` and `docs.gitlab.com` are literals in
`CLI_PLACEHOLDER_RE` so they do not collide with `FORGE_HOSTS`);
`CONFUSABLES` docstring aligned with 0.12 NG4. (Preference 1 — RFC 2606
subdomain mailboxes, `actions@github.com`, 4-part versions `from … to …`,
and Windows `C:\Users\<unknown>\…` — belongs to the shared constants of
SP-NO-PERSONAL-DATA-GATE and is left unchanged here.) Wrong facts
corrected: 0.12 AC1's "26 of 26 mutants killed" was false (`tmp/r5/mutate.py`
omitted `prompts/` and crashed `rc=4` on unmodified HEAD; real count was
24/26, `V5-11` and `R5-D2b` survived); schemeless `10.0.0.5/…` is a
schemeless private IPv4 path, not CIDR-shaped, and is now named in NG4;
`fixture_needles` docstring corrected to state `min_length=1`.

Amendment (0.14, 2026-11-19, the seventh verifier's NO-GO on `b1f675d`,
every item fixed by invariant in one commit per defect class, measured
on the branch over `origin/develop` `7fd31af`). Five invariants are now
stated and enforced across code and tests:
(1) **URL termination**: a text URL ends at the first character that
cannot end a URL in prose — any trailing punctuation ``.,:;!?)]}>'"``
plus Markdown delimiters (`` ` ``, ``*``, ``|``, ``~``, ``_``) — and
that character is never eaten (`_URL_TRIM_TAIL`, `_split_url_tail`,
fixing R7-D2 `!` and Preference 5 `?` in `redact_urls_in_text`,
`unredacted_host` and `locations`).
(2) **Userinfo**: a URL userinfo (`user[:pass]@`) is NEVER kept,
whatever the host — `PUBLIC_REFERENCE_HOSTS` (`ghcr.io`, `pypi.org`,
…) and RFC 2606 hosts included — and `unredacted_host` flags any
unredacted URL userinfo (R7-D1).
(3) **Case-invariant host decisions**: kept-host URLs normalize scheme
and host lowercase on the original `parts.netloc` via `urlunsplit`
(`_normalize_kept_url`), replacing 0.13's dead `url.replace(parts.hostname, …)`
no-op, and `docs.github.com` / `docs.gitlab.com` match case-insensitively
in `CLI_PLACEHOLDER_RE`, so `Docs.GitHub.com`, `DOCS.GITHUB.COM` and
`Docs.GitLab.com` never corrupt or refuse (R7-D1).
(4) **`[bot]` identity**: any `<name>[bot]` login shares one consistent
class word across its login key and `@<name>` mention whatever the stem
length (`bot_mention_stem`: fixing `cla[bot]`/`@cla`, `bob[bot]`/`@bob`,
`ci[bot]`/`@ci` in both tools), and across its bare prose stem when
`>= NEEDLE_MIN_LENGTH` and outside class words and `_PLACEHOLDERS`
(`bot_stem`: preventing offline `project[bot]` from rewriting
`/org/project/`); offline `legacy_roles` checks `[bot]` case-insensitively
(`Dependabot[BOT]` → `bot`) (R7-D4).
(5) **GitLab API project ids**: documentation example ids on kept/doc
hosts (`gitlab.example.com`, `docs.gitlab.com`) and `< 4`-digit mock ids
(`/api/v4/projects/1`, `/42`) are not personal data and stay untouched
without `NeedleError`; real project ids (`>= 4` digits outside kept URL
spans) are synthesized (`2001..2999`) with or without the `api/v4/`
prefix (`glab api projects/<id>/…` in comments, `call["args"]`, top-level
`args`/`kwargs`, `stdin`, `stderr`, non-JSON `stdout` and `result`)
(R7-D3).
Preferences applied: (Pref 3) `needles()` infers `instance = inferred`
whenever `_raw_url_host` finds a host under `remote=""` (public or
self-hosted), removing the self-hosted `docs.python.org` `NeedleError`;
(Pref 4) `locations()` replaces the `_KNOWN_HOST_TLDS` heuristic with a
strict `known_hosts`-only rule for un-led schemeless hosts (`FORGE_HOSTS`,
remote/inferred host, and hosts already seen led by `//` or `@` in the
same fixture), preventing corruption of `Xcode.app/Contents/…`,
`config.dev/env/prod`, `ssl.ca/certs/root.pem`, `stream.io/read/write`
and `torch.net/layers/conv`, with unknown schemeless third-party hosts
documented in NG4; (Pref 5) trailing `?` preserved outside redacted URLs;
(`actions@github.com`) normalized to `noreply@forge.example.com` in
`_SYSTEM_NOREPLY_RE` (the other three Preference-1 items remain for
SP-NO-PERSONAL-DATA-GATE, whose regexes will be held equal by that
spec's tests once it lands).
Convergence & R7-D5: promoted the realistic samples of `tmp/verify5/`,
`tmp/verify6/` and `tmp/verify7/` into a permanent table-driven
regression corpus (`tests/unit/test_forge_recording_regression_corpus.py`,
51 parametrized rows); killed all 11 round-7 surviving mutants
(`V7-05`, `V7-07`, `V7-08` on real normalization, `V7-14`, `V7-17`,
`V7-18`, `V7-21`–`V7-25`) plus 9 exact round-6 survivors (with the exact
original `V5-11` form, never rewritten) and 14 new 0.14 mutants: 34/34
killed, 0 survived.
Wrong facts corrected: (1) SP-NO-PERSONAL-DATA-GATE equality tests are
stated in future tense ("will be held equal by that spec's tests once it
lands") in D3, A3 and reports; (2) 0.13's universal `<name>[bot]` stem
claim was false for `< 4`-char stems — now fixed and stated precisely in
D2 and `docs/security_posture.md`; (3) 0.13's "userinfo is never kept"
and "`docs.github.com` stays intact" claims were contradicted by
`a1e7c27` — now enforced by R7-D1; (4) 0.13's `tmp/r6/mutate.py` had
rewritten `V5-11` — 0.14's `tmp/r7/mutate.py` runs the exact original
`V5-11` form; (5) `synthesize_user_ids` / `record()` coverage of `args`,
`kwargs`, `stdin`, `stderr`, non-JSON `stdout` and `result` is now
directly tested (killing `V7-21` and `V7-22`).

Amendment (0.15, 2026-11-19, the eighth verifier's NO-GO on `55010db`,
rebased onto `origin/develop` `8ee2c38`, every defect class fixed by
design in one commit per class). Each overly broad or incomplete regex
is replaced with its own rule, stated here and enforced by targeted and
property tests:
(1) **Public reference hosts & GFM balanced parentheses (R8-D1, Pref 2)**:
replaced the 12-entry exact-match set with 18 curated registrable
suffixes in `PUBLIC_REFERENCE_HOSTS` (`crates.io`, `docker.io`,
`docs.github.com`, `docs.gitlab.com`, `docs.rs`, `ghcr.io`, `go.dev`,
`golang.org`, `k8s.io`, `mozilla.org`, `npmjs.com`, `npmjs.org`,
`pypi.org`, `python.org`, `readthedocs.io`, `readthedocs.org`,
`stackoverflow.com`, `wikipedia.org`) matched by `_is_public_reference_host`
(exact host or `.<suffix>`, trailing dot stripped, casefolded; `docs.github.com`
and `docs.gitlab.com` stay scoped to their docs subdomains so `github.com`
and `gitlab.com` are never matched). Unlisted hosts are rewritten (documented
residual: over-redaction is the safe direction). Kept URLs still strip
userinfo, lowercase scheme and host, and scan path and query for planted
needles and deny-list values. `_URL_IN_TEXT_RE`, `_AFTER_HOST_RE` and
`_strip_balanced_tail` apply GFM balanced parentheses so Wikipedia/MSDN URLs
(`https://en.wikipedia.org/wiki/Python_(programming_language)`) stay intact
while outer enclosing parentheses are preserved. Pinned by
`test_public_reference_hosts_match_by_suffix_and_balance_url_parens`
(`R9-D1b`) and `test_python_code_and_third_party_links_under_ssh_alias_are_not_corrupted_or_refused` (`R9-D1a`);
the trailing-dot and case normalisation of `_is_public_reference_host` and the
balanced-tail trimming of `_strip_balanced_tail` are pinned by
`test_url_tail_splitting_public_host_normalisation_and_balanced_tail_by_construction`
(`V9-01`, `V9-05`; 0.16 — 0.15 named the first test for these and it stayed
green under both mutants).
(2) **Project ids scoped to API shapes (R8-D2)**: numeric project ids are
taken only from `api/v<N>/projects/<id>` paths (`_API_PROJECT_ID_RE`,
`_API_VERSION_RE`, `path_identity`, handling `v3`/`v4`/`v5`/… cleanly
without `NeedleError` on `"v3"`) or `glab api` command
lines tokenised with `shlex` and argv lists (`_glab_api_endpoint`,
`_glab_api_text_id_spans`, `_GLAB_API_VALUE_FLAGS`, `_GLAB_API_ARG_PROJECT_ID_RE`,
`_is_glab_api_argv`, 0.16),
never from bare repository or file paths (`projects/2026/q1.md`,
`/projects/2025/architecture.md`), eliminating year-path corruption and
2026 PR refusals. Property-tested across years 2020–2030 and ordinary
folder paths in `test_api_project_ids_ignore_year_paths_and_support_api_versions`
(`R9-D2a`, `V8-17`; the `["glab", "api", …]` argv form by
`test_glab_api_shlex_parsing_quoted_flags_argv_and_unbalanced_fallback`, `V9-07`),
with argv and offline coverage pinned by
`test_api_project_ids_skip_doc_examples_and_cover_all_positions` (`R9-D2b`)
and `test_offline_transform_redacts_all_six_positions_and_non_json_project_ids` (`R9-D2c`).
(3) **Unified userinfo rule (R8-D3, WF6)**: one rule (`_RFC3986_USERINFO_CLASS`,
`_URL_USERINFO_PREFIX`, `_URL_USERINFO_BEFORE_RE`, `_USERINFO_AHEAD_RE`,
`_has_user_before`, `_allowed_userinfo`, and `Location.authenticated`)
governs `locations()`, `needles()`, `redact_url`, `redact_urls_in_text`,
`unredacted_host()` and SCP remotes on every host class (RFC 2606 and
public reference hosts included). It covers empty passwords (`token:@`),
every RFC 3986 userinfo character (`!`, `$`, `&`, `'`, `(`, `)`, `*`, `+`,
`,`, `;`, `=`, `~`, `%xx`, `:`), authenticated second-host segment
collection in `needles()`, and SCP `user@host:path` (redacting
`alice@example.com:org/repo.git` to `git@forge.example.com:org/project.git`
while allowing only `git@forge.example.com` and `git@<example>`). Pinned by
`test_userinfo_rule_covers_empty_passwords_rfc3986_chars_and_scp_hosts`
(`V8-06`, `R9-D3a`–`R9-D3d`).
(4) **URL termination, SCP delimiter and `//` line comments (R8-D4, Pref 1)**:
`_split_url_tail` trims prose punctuation and non-underscore delimiters
(`_URL_TRIM_PUNCT`) before checking dropped fragments and queries so
`#__init__` and `?q=__main__` leave no stray `__` (while matching paired
leading `_` delimiters via `open_under`); `_SCP_IN_TEXT_RE` requires an
alphanumeric first user character so italic `_git@host:ns/repo.git_` never
eats its opening `_`; `_is_slash_led` accepted a `//host` unless a regex
said it followed a comment (`_COMMENT_SLASH_BEFORE_RE`, replaced in 0.16 by the
positive URL-context rule: a protocol-relative `//host/path` is read only in
a whole JSON or decoded structured string value, after `="` / `='` / `=`,
in `url(` or `](`, or after `<`; everywhere else `//` starts a comment and
the text stays byte-identical). Pinned by
`test_url_termination_preserves_dunder_fragments_scp_delimiters_and_line_comments`
(`R9-D4a`–`R9-D4c`) and, at 0.16, by
`test_protocol_relative_urls_require_positive_url_context_and_leave_code_comments_intact`.
(5) **Unbundled exact-outcome regression corpus (R8-D5, WF3)**:
`tests/unit/test_forge_recording_regression_corpus.py` expanded from 51 to
205 rows (160 unbundled single-probe `PlantedCase` rows each asserting ONE
exact expected outcome — `WRITTEN` with concrete redacted assertions,
`REFUSED` with expected refusal prefix, or `NEEDLE_ERR` with expected error
prefix; 38 `OrdinaryCase` rows asserting `title` whenever set and removing
the 3 rows that pinned `docs.python.org` corruption; 7 `OFFLINE_CORPUS`
rows), promoting the realistic probes from rounds 5, 6, 7 and 8 — all but
two, `R8-P24` and `R8-Inv1`, which 0.15 wrongly claimed (promoted at 0.16,
which holds 260 rows).
(6) **Mutants & offline 6-position coverage (R8-D6, WF1, WF4)**: added
`test_round8_guard_invariants_kill_surviving_mutants` (killing `V8-06`,
`V8-08`, `V8-09`, `V8-10`, `V8-11`, `V8-14`, `V8-17`) and
`test_offline_transform_redacts_all_six_positions_and_non_json_project_ids`
(plus string-list delegation in `scripts/redact_forge_fixtures.py:_remap_projects`,
killing `OFF-01`–`OFF-04` and `R9-D2c`). Full 35-mutant proof in a detached
worktree (`tmp/r8/mutate.log`, GREEN baseline `408 passed`): **35/35 killed,
0 survived** (11 round-7 + 7 round-8 + 5 offline + 12 round-9).
(7) **Wrong facts 2 & 5**: removed the stale `_KNOWN_HOST_TLDS` and `V6-24`
claims from `## Tests` (WF2) and updated `docs/security_posture.md`
(commit `8735a42`, WF5) to state the 0.15 registrable-suffix public-host
rule, API-scoped project-id rule, unified userinfo rule and URL termination
rules.
(8) **Rebase**: rebased onto `origin/develop` `8ee2c38` (`build(ci): pin ruff
and spawn the toolchain through the interpreter (#318)`); verified `.venv`
pins `ruff 0.15.4` via `python -P -m ruff`.

Amendment (0.16, 2026-11-20, the ninth verifier's NO-GO on `f82aa41`, every
defect class fixed by construction in one commit per class, based on
`origin/develop` `8ee2c38`, which had not moved: nothing to merge). The root cause was the
same for the ninth time: a hand-written regex accepting a shape different
from the class it names. Each class below is now built from an explicit
set or a positive rule and proved by a test that enumerates its inputs:
(1) **Userinfo class (R9-D1, WF1, WF4)**: `_RFC3986_USERINFO_CHARS`
concatenated with `@` formed the ASCII range `:-@`, dropping `-` and
admitting `<`, `>` and `?`. Every character class of `recording.py` is
now built by `_char_class` (one `re.escape` per character, optional
negation) from an explicit set; the userinfo class is exactly
`unreserved / pct-encoded / sub-delims / ":"`. Pinned by
`test_regex_character_classes_and_rfc3986_userinfo_enumeration` (all 128
ASCII characters plus one non-ASCII one) and
`test_userinfo_chains_host_token_boundary_and_nested_parens_by_construction`.
(2) **SCP remotes in unified diffs (R9-D2, V9-16)**: `_SCP_IN_TEXT_RE` now
accepts a line-leading `+` / `-` diff marker (`_DIFF_MARKER_CLASS`) and a
`+` inside the user. Pinned by
`test_scp_remotes_in_unified_diffs_and_plus_usernames_are_redacted`.
(3) **Protocol-relative URLs versus `//` comments (R9-D3)**: replaced the
"what comes before the slashes" heuristic with a positive URL-context
rule (whole JSON or decoded structured string value, `="` / `='` / `=`,
`url(`, `](`, `<`); `//` elsewhere starts a comment. Residual, named: a
bare `//host/path` at the start of a line in prose is not redacted (it
is still a needle when the host is seen in any other position, so the
closure oracle refuses it). Pinned by
`test_protocol_relative_urls_require_positive_url_context_and_leave_code_comments_intact`
and `test_protocol_relative_body_context_and_value_rules_by_construction`.
(4) **`glab api` command lines (R9-D4, V9-07, WF3)**: tokenised with
`shlex` (POSIX), value flags skipped through `_GLAB_API_VALUE_FLAGS` in both
the `-H v` and `--header=v` forms, the first positional token is the
endpoint, one function (`_glab_api_endpoint`) serves text and argv; an
unbalanced quote falls back to every `projects/<digits>` after `glab api`.
Pinned by `test_glab_api_shlex_parsing_quoted_flags_argv_and_unbalanced_fallback`
and `test_glab_api_command_recognition_flag_table_and_span_rules_by_construction`.
(5) **Web `projects/<id>/merge_requests/42` (Pref 2)**: redacted without a
`NeedleError`, pinned by `test_web_projects_numeric_path_redacts_without_needle_error`
and `test_web_projects_identity_distinguishes_numeric_ids_from_names_by_construction`.
(6) **Mutants (R9-D5, WF2, WF3)**: `V9-01` (trailing dot of a public host),
`V9-07`, `V9-15` and `V9-16` now die, each by the test named in this
amendment, never by the test 0.15 named (which stayed green under `V9-01`
and `V9-07`). Mutation proof (`tmp/r9/mutate.py`, six throwaway worktrees at the final code, baseline GREEN `472 passed`, strict kill = rc 1 plus a `FAILED` line, log `tmp/r9/mutate.log`): the 35 mutants of `tmp/r8/mutate.log` (11 + 7 + 5 + 12), the 19 verifier mutants `V9-01`–`V9-19` and 180 new `N10-xx` mutants on every function changed this round make 234 mutants: **219 killed, 0 survived, 0 crashed, 0 not applied, 15 retired** because the code they mutated was proven equivalent and removed (`V9-09`, `V9-19`, `N10-29`, `N10-46`, `N10-65`, `N10-67`, `N10-68`, `N10-89`, `N10-97`, `N10-98`, `N10-105`, `N10-112`, `N10-122`, `N10-128`, `N10-166`); no mutant was rewritten to make it die. `V9-05` (`_strip_balanced_tail`'s balance check, unreachable through the public callers because every URL regex only emits balanced trailing parentheses) is killed by a direct test of the function instead of being waived.
Simplifications that the mutation run proved equivalent were made in the
code instead of waived: the dead `=` branch, the `--` and `-` special
cases of `_glab_api_endpoint`, `_GLAB_API_RAW_ENDPOINT_ID_RE` (subsumed by
the fallback search), the `tail_offset` of the fallback scan, the
unreachable kept-span check on `glab` spans, `count=1`, the `(?!/)` and
`///` guards, the tail adjustment of `url_end`, the repetition of
`_USERINFO_AHEAD_RE` and the empty-path guard of `is_structured_json_path`.
Dropping the `"://" in core` guard of `_split_url_tail` also fixed a real
defect the mutant exposed: `//host/ns/repo#__init__` left a stray `__`.
(7) **Corpus (WF5)**: `R8-P24` and `R8-Inv1` and every round-9 planted
survivor and corruption are one exact-outcome row each (260 rows).
(8) **Wrong facts corrected**: 0.15's "every RFC 3986 userinfo character"
was false (WF1); `test_public_reference_hosts_match_by_suffix_and_balance_url_parens`
and `test_api_project_ids_ignore_year_paths_and_support_api_versions` did
not pin the trailing-dot and `["glab", "api", …]` claims (WF2, WF3); one
shared userinfo rule did not cover diff SCP lines (WF4); the corpus
completeness claim omitted two probes (WF5). Each claim now names the test
that turns red, taken from `tmp/r9/mutate.log`. The measurements are written under AC1 and AC3.

Amendment (0.17, 2026-11-22, owner decision after the tenth verifier's
NO-GO on `95ccaf9`; the design, not another round of fixes). Ten rounds
did not converge: each fixed the exact shapes the verifier found, the next
verifier invented new shapes (`src = "//…"`, YAML single quotes, Go and
Rust strings, `${CI_JOB_TOKEN}` userinfo, `insteadOf` blocks, a `glab api`
line with an apostrophe) and found two to five more leaks, and round 10
regressed a 0.15 fix (R10-D1: 13 protocol-relative shapes replaced at
0.15, leaked at 0.16). The cause is the design: the safety of the fixture
rested on recognising every syntactic shape a private value can take in
free text, and that set has no end. 0.17 settles it with one design, one
implementation pass and one verifier:
(a) **Known private values become exact tokens everywhere** (D7). Every
private value the recording holds in a structured field — host, namespace,
repository, logins, numeric ids, node ids, names, emails — and every
deny-list entry is a known value; each is replaced in every string of the
fixture, at every position, by its class token, with one token boundary.
Shapes no longer matter for the guarantee: `const CDN = '//<host>/<ns>/<repo>/'`
is redacted because `<host>`, `<ns>` and `<repo>` are known, not because a
regex recognised a JavaScript assignment.
(b) **Shape recognisers are convenience only** (D1b). `redact_url`,
`redact_urls_in_text`, the SCP normaliser and the noreply rules keep
producing the nice placeholders (`https://forge.example.com/org/project`);
nothing about safety depends on them any more, and the ones whose only job
was safety are deleted (the protocol-relative grammar, the `glab api`
tokeniser, `unredacted_host`, `locations`, the generic `mailbox` and
`public_ipv4` classes: the list is in **What 0.17 removes or demotes**).
(c) **The closure oracle is a separate, deliberately simple module that
refuses** (D3, `src/repoach/forge/closure.py`). It shares no grammar, no
regex and no code object with the redactor — a test imports both modules
and asserts it — and refuses the recording when any known value survives
(casefolded, token-bounded, in the raw text and in its decoded forms), when
any token is host-shaped (D8) and is neither a placeholder, nor on the
public allowlist (option A, registrable suffix), nor on the explicit
non-host list, or when any `user@host` is neither a placeholder, nor
`git@`, nor a declared literal.
(d) **Where the trade-off lands.** An unrecognised shape now yields a
refusal with a named reason and a position, never a leak. Over-refusal on
unusual text is accepted when it is documented (NG4); over-refusal on
ordinary text is not, and the acceptance corpus pins it: 149 ordinary rows
written unchanged or with exactly the stated public-host-preserving output,
across Go, JS, TS, C, C++, Rust, Java and Python with `//` comments and
dotted identifiers, macOS bundle paths, reverse-DNS package names,
three-label file names, CI logs, Markdown and configuration formats.
**Host-shaped, by construction** (D8, amended 0.18): a dotted label run is a
host when it is led by a scheme or by `<user>@` (any length), or when it is
led by `//` or followed by `/<segment>` or `:<port>` and has at least three
labels, a last label in the explicit `HOST_TLDS` list and a first label that
is not a reverse-DNS head; an IPv4 address follows the same rule (0.19): a host when it is led or
followed, a public one then refused, and ordinary text when it is bare. A dotted
name that is neither led nor followed (`response.data.id`, `Xcode.app`,
`config.dev`, `ssl.ca`, `stream.io`, `torch.net`, `os.path`, `self.config`,
`np.array`, `file.py`, `README.md`, `Host mirror.zqcorp.net is down`) is
ordinary text by construction: at 0.17 this paragraph held for two labels
only and was false for three (19 of 70 ordinary snippets corrupted), a
two-label private apex host cited only un-led or protocol-relative is the
named residual (NG4-3) and a third party's three-label private host cited
bare is NG4-8.
**The acceptance corpus, written first and frozen** (`tests/unit/test_forge_recording_acceptance_corpus.py`,
569 rows, one input and exactly one outcome each, through the public
`record` path live and `redact_fixture` offline): every row of the 0.16
regression corpus (260, the seven offline rows as live rows), every planted survivor, refusal and corruption of
round 10 (`tmp/verify10/`, 139 rows: the 34 + 42 fresh samples, the 25
`=`/quote/space shapes and 5 same-host variants, the `.git/config`,
apostrophe, `%2F` and `insteadOf` follow-ups, the item-1 anomalies), and
170 new rows along the axes. Measured on `95ccaf9`: 188 of 569 rows fail
live today; the offline path fails on every row (its 0.17 signature does
not exist yet); the module is `xfail(strict=True)` until the implementer
removes the mark. Values are synthetic; no real host, login, id or deny
entry is in the file.
**Kept from 0.16**: the classes and placeholders (D1, D1c, D2), option A
(the registrable-suffix allowlist, extended by six documentation and CDN
suffixes the round-10 sweep named: `pythonhosted.org`, `cloudflare.com`,
`jsdelivr.net`, `unpkg.com`, `renovatebot.com`, `mend.io`), the NG4
residuals under the accidental threat model, the offline script parity
(D4, now with the remote and the deny-list as inputs), the deny-list
opacity (D3), the ids as a sequence (D1c), D5 and D6. **Superseded**: the
0.16 grammar of positive URL contexts (R9-D3, NG4-5), the shlex `glab api`
rule (R9-D4), the `known_hosts`-only schemeless rule (0.14 Pref 4, NG4-3
narrowed), the generic `mailbox` and `public_ipv4` classes of D3 (now
oracle rules with their own reasons), the kept-host and four-digit
exceptions of the project-id rule (one rule, D9), the 0.9 rule that a
known id standing in free text is refused (it is replaced by its synthetic
number, D7), and every 0.11–0.16 claim that the oracle's independence
rests on `locations()` (deleted).
**Wrong facts corrected** (round 10): L497/L534–556/NG4-5 said "after `="`
/ `='` / `=`" while the code required no whitespace (WF1, now moot: the
grammar is gone); L1078 claimed the oracle shared no recogniser while
`_is_slash_led` and `_PROTO_REL_IN_TEXT_RE` were one grammar (WF2, now a
tested property); L538 "every character class is built by `_char_class`"
held for the userinfo class only (WF3, the word is withdrawn); L554 said a
prose `//host` is refused when in fact it was replaced and written (WF4,
now D7 by construction); L562/L842's unbalanced-quote fallback held only
when the lexer reached the quote first (WF5, the tokeniser is deleted);
`N10-68` changed behaviour and was not an equivalence (WF6); `ftp`/`ftps`
was pinned by no test (WF7, pinned by the acceptance rows
`g_*_https_prose` through `redact_url`'s scheme set). One more fact the
acceptance harness measured: `record()` runs `find_secrets` on the redacted
exchanges, and `SECRET_VALUE_PATTERNS` holds a generic mailbox pattern, so
today's recorder refuses every fixture holding `git@forge.example.com:…`,
`noreply@forge.example.com`, `author@users.noreply.forge.example.com` or
`support@example.com` with `refusing to write a fixture carrying 1
secret-shaped value(s)` — 79 corpus rows, none of which the 0.16 regression
corpus could see because it bypassed `record()`. D3 states the fix: the
recorder's secret gate judges forge-token shapes only; mailboxes are the
oracle's.

Amendment (0.18, 2026-11-22, owner decisions after the eleventh
verifier's NO-GO on `db92cee`: the 0.17 design stands, one rule of it was
too wide; one implementation pass). The verifier measured, at 0.17, 19 of
70 ordinary snippets corrupted (`response.data.id`, `self.logger.info(`,
`request.user.email`, `cfg.Server.Host` rewritten to `forge.example.com`:
55 entries of `HOST_TLDS` are common identifier tails, so any dotted
chain of three names ending in one was a host), 5 leaks through encoded
forms, one crash, one order-dependent test and two over-refusals of
four-part versions. 0.18 fixes each by the rule of its class:
(a) **A dotted name is a host only when it is led or followed** (D8, one
place, `closure.hosts`): led by a scheme `://`, by `<local>@` (a run of
two labels or more) or by `//`, or followed by `/<segment>` or
`:<port digits>` (a run of three labels or more on a listed TLD, first
label not a reverse-DNS head); anything else is ordinary text, whatever
its last label. Known values (D7) are replaced everywhere with no lead
and no follow. `NON_HOST_TOKENS` is deleted: its one entry was a crutch
the rule no longer needs. The new residual is NG4-8: a third party's
private host cited bare in prose is written. Pinned by
`test_a_dotted_name_is_a_host_only_when_led_or_followed_by_construction`,
`test_a_bare_dotted_host_in_prose_is_the_documented_residual` and the
corpus rows `v17_*` (70 ordinary: 0 corrupted, 0 refused but the two
documented placeholder-host rewrites).
(b) **Four-part versions** (`1.8.0.252`, `4.8.1.0`, `pkg == 1.2.3.4`): a
comparator may stand before the quad with spaces, and a quad with a zero
octet reads as a version, so it is never judged as a bare public
address (a led one is still a host); NG4-9 names the address this lets
through. **IPv6**: a bracketed literal is judged like IPv4 (led by a
scheme, `<local>@` or `//` it is a host, un-led and global with more than
two colons it is a `public address`; `[::1]`, `2001:db8::/32` and
`3fff::/20` are placeholder-class, so `http://[2001:db8::1]/<ns>/<repo>`
keeps its host and replaces the namespace and the repository).
(c) **Encoded forms** (D2): `hosts`, `mailboxes` and `public_addresses`
run over `decoded_forms(text)` in `judge`, and `hosts` does in D7 source 3,
so `https%3A%2F%2Fcode.kvncloud.io%2F<ns>%2F<repo>`, `<local>&#64;<host>`
and `<local>%40<host>` are replaced or refused; a percent escape is never
part of a label run, so `%2F%2Fgit.zqcorp.io` leaves no stray `%`.
(d) **Defects**: `_legacy_number` never raises (a run ending in `=` was
padded twice: D3; `test_the_legacy_node_reader_never_raises_on_a_malformed_run`);
the order-dependent test failed because `configure_logging` leaves an
INFO-level filtering wrapper class in structlog's global configuration
and a `debug` event never reaches `capture_logs` (the autouse fixture of
`tests/conftest.py` now resets the wrapper class beside the cache flag,
`test_6_capture_logs_sees_a_debug_event_after_the_level_filter`); a git
author or committer object (a `name` beside an `email`, no `login`)
yields its name words (D5, D7 source 1); the GHE `url` key
`…/api/v3/repos/<o>/<r>/…` no longer raises `NeedleError`
(`path_identity` skips a leading `api/v<N>` before `repos`, `users`,
`orgs` and `apps`); `@font-face` and every CSS, Sass and Tailwind at-rule
is no mention (`CSS_AT_RULES`); the offline transform reads the logins
under keys it drops through `legacy_roles(data, also=raw_logins(exchanges))`,
as the live recorder does; the `_version_context` guard of a led IPv4
address has a test; `uk`, `eu`, `su` and `ac` join the country codes of
`HOST_TLDS` (`ac` stays in `EXTENSION_TLDS`, hence out).
(e) **The harness and seven rows** (owner authorisation): `_live_only_values`
of the acceptance corpus reads every login under a `login` or `username`
key, each word of a name, a mailbox with its local part and host, and
every `id` with its node forms, wherever the object stands, so the five
rows that cite them pass offline with no edit; seven rows are corrected
to the D1b/D7 expectation (`reg_r10_prose_double_slash_host_known_from_remote_is_replaced_as_a_token`,
`r10_p22`, `r10_p23`, `r10_p25`, `r10_p26`, `r10_p27`: a
protocol-relative path is kept; and `code_three_label_private_host_schemeless_no_path`:
NG4-8); 155 rows `v17_*` are added from the verifier's probes (85 planted,
70 ordinary). Corpus at 0.18: 724 rows = 505 planted + 219
ordinary = 658 written + 66 refused.
(f) **Wrong facts corrected**: AC5's counts (the suite gave 4703 passed and
2 failed, not 4704 and 1: one of the two was the order-dependent test);
D4's list of the values only the live path learns (it named the user's
login, name and id, and missed the logins under `assignees` and
`mergedBy`, each word of a name, the local part and host of a mailbox
and repository ids); the claim that ordinary text is safe by
construction (preamble (d) and D8: false for any three-label chain on a
listed TLD at 0.17); the end state, which said no string holds a host
that is not a placeholder (false for an encoded form at 0.17); AC3's
log path (`tmp/impl017/mutate.log`, not `tmp/r11/mutate.log`);
`owns.code`, which still listed the deleted
`tests/unit/test_forge_recording_regression_corpus.py`; D8's `HOST_TLDS`,
which claimed every ISO 3166-1 alpha-2 code and missed `uk`, `eu`, `su`.

Amendment (0.19, 2026-11-22, owner decision after the twelfth verifier's
NO-GO on `8073555`: one blocking item, the zero-octet exception of NG4-9,
no owner decision covered it; one implementation pass). At 0.18 a public
IPv4 address with no zero octet cited bare, a four-part version
(`3.4.0.12`, `Bump to 1.2.3.4`, `pkg = 1.2.3.4`, `ASA 9.12.4.1`) and a real
public DNS address (`resolver 1.1.1.1`) were refused as a `public
address`, and `104.16.0.1:8080` and `104.16.0.1/kvnteam` were written. 0.19
fixes it by the rule of its class, not by an octet test:
(a) **IPv4 follows the host rule** (D8, one place, `closure.hosts`): a
dotted quad is an address only when it is **led** (a scheme `://`, `//` or
`<local>@`) or **followed** (`:<port digits>` or `/<segment>`), in the same
way as a host. A led or followed public address is refused (`public
address`; led and replaced by the recorder as a host first, since 0.17); a
private or reserved one is judged as before; the namespace and repository
after it are read in every case. A bare quad in prose is ordinary text,
whatever its octets (versions, `resolver 1.1.1.1`). The zero-octet
exception (`_version_shaped`) and NG4-9 as worded at 0.18 are deleted with
its assertions; `public_addresses` reads IPv6 literals only; the version
guard `_version_context` stays, for a led or followed quad (H07). The new
residual is NG4-9: a public IPv4 address cited bare in prose is written
(`ping 104.16.0.1`), pinned by `test_a_bare_dotted_quad_in_prose_is_ordinary_text_whatever_its_octets`
and the rows `g_ipv4_public_bare_prose_written_NG4_9`,
`v18_bare_public_ipv4_in_prose_NG4_9`; `104.16.0.1:8080` and
`104.16.0.1/kvnteam` are refused (`v18_followed_public_ipv4_*`).
(b) **IPv6**: a `%<zone>` or `%25<zone>` after the groups belongs to a
bracketed literal (`http://[2a00:1450::1%25eth0]/<ns>/<repo>` is a host and
its namespace and repository are read), and a dotted IPv4 tail is two
groups (`[::ffff:51.15.20.30]`, which the bare-quad rule no longer
catches). An **unbracketed** IPv6 address (`ping 2a00:1450:4001:80b::200e`)
and a bracketed literal with a path but no lead (`[fd00::1]/<ns>/<repo>`)
are named in NG4-10 and in the posture, each with a test
(`test_a_bare_or_un_led_ipv6_address_is_the_documented_residual`).
(c) **Preferences**: `apache.org` joins the public allowlist (25
suffixes: `v17_ci_log_maven` expects the Maven Central URL unchanged);
the blanking of the literals before `judge` decodes is pinned
(`test_the_judge_blanks_the_literals_before_it_decodes`: `x@docs.github.com`
and `x@docs.gitlab.com` are written); a GitLab commit object's
`author_name` and `committer_name` beside `author_email` and
`committer_email` are learnt like a `name` beside an `email` (D5, D7
source 1, `test_known_values_read_a_gitlab_commit_objects_author_and_committer_names`);
a user with a `name` only, and the keys `LOGIN`, `user_login` and
`author_login`, are named in NG4-1 as unreached key shapes (rows
`v18_name_only_user_NG4_1`, `v18_login_upper_key_NG4_1`).
(d) **Corpus**: `Row` gets a `residual` flag, set on the four NG4 rows
that had no marker (`code_three_label_private_host_schemeless_no_path`,
`code_two_label_apex_host_schemeless_prose_residual`,
`v17_apex_two_label_unled_NG4_3`, `v17_zero_width_split_NG4_4`) and on the
new residual rows, and a test computes the planted and ordinary split from
the file (`test_the_planted_and_ordinary_split_is_computed_from_the_rows`),
so the split is no longer written down by hand. Three rows move by the
owner decision: `g_ipv4_public_bare_prose_refused` is written
(`..._written_NG4_9`), `v17_private_ipv4_path_NG4_2` reads its namespace and
repository (`..._followed_reads_namespace`), `v17_ci_log_maven` keeps its
URL; 28 rows `v18_*` are added from the verifier's probes and the new
shapes. The harness reads `author_name`, `committer_name` and the two
mailbox keys among the values only the live path learns.
(e) **Wrong facts corrected**: AC4's C1 count was 261 and the suite
measured 263 passed at `8073555`; AC1 said "the seven the owner authorised",
but the owner authorised six rows (amendment 0.18 (e): the six named there)
and the seventh, `code_three_label_private_host_schemeless_no_path`, follows
from D1, so AC1 now says six plus one forced by D1; the tests table cited
`NON_HOST_TOKENS`, deleted at 0.18, and "H2 two versus three labels" for
`test_host_rule_tld_lists_reverse_dns_heads_and_extension_codes_by_enumeration`;
NG4 ran 1, 2, 3, 8, 9, 4, 5, 6, 7 and is renumbered in order, 1 to 10; and
three guarantees were pinned by tests the table never named, now listed:
the GHE `/api/v3/repos/` path
(`test_path_identity_names_the_namespace_and_the_repository_by_enumeration`),
D4's keyword arguments walked and a positional login refused
(`test_offline_roles_walk_the_keyword_arguments_and_refuse_positional_logins`),
and the URL rewrite of arguments, keyword arguments and results
(`test_offline_redaction_rewrites_urls_in_arguments_keyword_arguments_and_results`).
Corpus at 0.19: 752 rows = 523 planted (a marker, a refusal or a
residual) + 229 ordinary = 684 written + 68 refused, of which 10
residuals.

Amendment (0.20, 2026-11-23, one Fable agent: a full audit of every rule
and reader, then the implementation, after the owner's remark that the
rounds did not converge — each of 0.17, 0.18 and 0.19 fixed a rule on
the examples a verifier had found and not on its class. The audit is
`tmp/fable020/AUDIT.md`; its instrument is a class sweep,
`tests/unit/test_forge_recorder_sweep.py`: every lead, token kind, follow,
encoding and position of every rule, 46 realistic carriers in every host
class and 40 ordinary lines, 4 088 cells through `record()` live and the
offline transform, each cell's expectation computed from the rule set
below and never from the code. At head `2322070` plus the stopped
implementer's edits the sweep failed 215 cells in fifteen classes, the
corpus 3 rows and the crash probe 1 input.) 0.20 fixes each class by a
rule stated by construction, one commit each:
(a) **A path is read only after a led host** (D7 source 3, C1; the
orchestrator's correction of the 0.19 rule): a followed address is judged
but its path is never read, so `curl 10.0.0.12:8080/metrics` is written
unchanged (NG4-2); rows `v17_private_ipv4_path_followed_NG4_2` and
`v18_followed_private_ipv4_port_path_NG4_2` flip back.
(b) **A lone path segment is a page, not a namespace** (D7 source 3, C2,
NG4-11): `path_identity` names a lone segment a namespace, so source 3
learnt `docs`, `health`, `metrics`, `explore` from any URL on a
third-party host and `replace_known` rewrote that word everywhere else in
the fixture; a text path now yields values only with both a namespace and
a repository or through an API root (`users/`, `orgs/`, `repos/`, `apps/`,
`api/vN/`). Row `v17_prefixed_label_known_host` is corrected under this
rule (`assets` is a page).
(c) **Nothing is read after a placeholder-class or public host**, IPv4,
IPv6 and name alike (D7 source 3, C3, NG4-12): the 0.18 read after an
allowed IPv6 literal corrupted `http://[2001:db8::1]:8080/docs` and would
have learnt `api` and `users` from `http://localhost:3000/api/users`; row
`v17_ipv6_url_private_path` flips to `v17_ipv6_doc_url_path_NG4_12`.
(d) **A quad after a single `/` is a version context**, and a version
label allows a run of separators (D8 IPv4, C4): `/ojdbc8/19.3.0.0/`,
`/x/1.2.3.4/files`, `Version: 1.8.0.252/linux` and `version = 1.8.0.252:8443`
are written; `1.2.3.4/24` is still an address; the comparator allowance
with spaces is pinned (the verifier's hand mutant C59).
(e) **`0.0.0.0`, `255.255.255.255` and `::` are placeholder-class** (D8,
C5): `Uvicorn running on http://0.0.0.0:8000` is unchanged.
(f) **The oracle never raises** (D3, C6): `_ipv6` builds the address from
the canonical dotted tail (`[::ffff:01.2.3.4]`), `node_id_numbers` reads at
most twenty digits (`U_` + 5 000 digits raised `ValueError`); every other
call that can raise on input is audited in `AUDIT.md` section 5.
(g) **`\/` and `\xHH` are a decoded layer** (D3, D2, C7): the
string-escape layer is `\uXXXX`, `\xHH`, `\/`, so
`http:\/\/<host>\/<ns>` is judged and learnt as its plain form (59 sweep
cells leaked; probe E06 was filed under NG4-4, which only excludes escapes
beyond four rounds).
(h) **An IPv6 URL in text is a text URL** (D1b, C8): `[` was a body
delimiter, so only the token replacement rewrote
`http://[2a00::1]:8443/ns/repo/x`, keeping the port and the path, and the
offline transform rewrote it again (48 cells not a fixed point; the
verifier's port inconsistency). One rule: a rewritten URL carries the
placeholder host and no port; a kept one is byte-identical but for its
scheme and host case.
(i) **A mailbox on a placeholder-class address names no one** (D8, C9):
`root@127.0.0.1`, `deploy@0.0.0.0`, `admin@203.0.113.9` were refused (45
cells); a credential on one is still refused; `forge.example.com` stays
out (NG4-5).
(j) **Language keywords after `@` are no mention** (D2, C10, C11):
`CSS_AT_RULES` is completed from the CSS, PostCSS and Tailwind
specifications, `DOC_TAGS` (JSDoc, TSDoc, Javadoc, PHPDoc, Doxygen) and
`LANGUAGE_ANNOTATIONS` (Java, Kotlin, Swift, Dart and their standard
libraries) are added, `PYTHON_DECORATORS` completed; their union
`LANGUAGE_AT_WORDS` is what `mentions` skips (48 cells were `@author-2`).
The userinfo characters `:${}` block a mention like a letter does
(`${TOKEN}@localhost` was `@author-2`). A framework's annotation
(`@Autowired`, `@Test`) still gets a class word: named in D2.
(k) **A short mention-only handle never refuses the recording** (D2, D7,
C12): `cc @bob` or `@var` raised `NeedleError`; a handle shorter than
`NEEDLE_MIN_LENGTH` is replaced in its `@` form and is no value (NG4-1).
(l) **`EXTENSION_TLDS` states its class and is completed** (D8, C13):
source, build and binary file extensions a tool cites as `<file>:<line>`;
`cr`, `cu`, `gd`, `mm`, `pro`, `sc`, `st`, `sv` join (`kernel/foo.bar.cu:12:3`
was an unknown host).
(m) **`nuget.org` joins the allowlist** (D8, C14; 26 suffixes).
(n) **The readers are linear** (C15): `_led`, `_version_context`, `hosts`
and `public_addresses` copied `text[:start]` per run (the oracle alone,
`closure.judge` on an empty `Known`: 16 s for 5 000 URLs, 15 s for a 1.2 MB
diff; now 0.15 s and 1.3 s — not `record()`, whose cost is `residual`'s,
see 0.21 (e)).
(o) **The harness** (T01): the split test asserts the five counts computed
from the file and that every residual is planted.
(p) **Wrong facts corrected**: D8 IPv4 "its namespace and repository are
read in every case" and the examples `127.0.0.1:8000`, `203.0.113.9`
"followed, replaced" (false: a placeholder is skipped before any read, a
followed address has no path read); D8 IPv6 "read even when the literal is
allowed" (reversed by (c)); the placeholder-class list, the allowlist
count, the mailbox literals, the decoding layers, NG4-2's second sentence,
NG4-9's "in prose", the row name `v18_v13_ipv6_unled_ula_path_NG4_2`
(`…_NG4_10`); NG4-11 and NG4-12 added; every guarantee of 0.20 named with
its test in the tests table. Corpus at 0.20: 800 rows = 545 planted + 255
ordinary = 729 written + 71 refused, 16 residuals; 48 rows `v20_` (22
planted, 26 ordinary, 3 residuals — this line said 4; the 0.20 verifier
counted the flag).

