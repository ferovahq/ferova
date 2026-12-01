"""The files of the recorder change stay readable by the review (SP-DIFF-SCOPER-OVERSIZE-BLOCK).

The diff scoper (:func:`repoach.review.diff_scoper.scope_diff`) shows a reviewer no file whose own
diff exceeds ``repoach.review.reviewer._DIFF_HARD_CAP_CHARS``, 140 000 characters, and the gate
blocks a pull request holding one: a blocking ``spec_gap`` finding, "exceeds the diff-scoping
character cap and was omitted from every reviewer's prompt". At ``e087615`` three files did, the
spec of this change (SP-RECORDER-REDACTS-BY-CLASS),
``tests/unit/test_forge_recording_redaction.py`` and
``tests/unit/test_forge_recording_acceptance_corpus.py``. The amendment log and the tests table
moved out of the spec and the tests were split (0.33); these tests hold the result. A file the
spec owns, and each file of the spec, stays under :data:`FILE_BUDGET_CHARS`, which leaves
:data:`DIFF_MARGIN_CHARS` of the cap for the removed lines of a modified file, and the three files
above fit the real scoper as added files.
"""

from __future__ import annotations

from pathlib import Path

import yaml

from repoach.review import reviewer
from repoach.review.diff_scoper import scope_diff

ROOT = Path(__file__).resolve().parents[2]
SPEC = next((ROOT / "docs" / "specs").glob("2026-11-18_SP-RECORDER-REDACTS-BY-CLASS_*.md"))

FILE_BUDGET_CHARS = 130_000
"""The most characters one file of this change holds (0.33 (a)); a file of it is shown whole."""

DIFF_MARGIN_CHARS = 10_000
"""What the cap keeps beyond the budget for a modified file's removed lines and its diff header."""

REFUSED_AT_E087615 = (
    SPEC.relative_to(ROOT).as_posix(),
    "tests/unit/test_forge_recording_redaction.py",
    "tests/unit/test_forge_recording_acceptance_corpus.py",
)
"""The three files the diff scoper refused at ``e087615`` (findings 181, 182 and 183)."""


def _owned_files() -> list[str]:
    """Return what the spec owns (``owns.code``) and each file of its own, as repository paths."""
    front = yaml.safe_load(SPEC.read_text(encoding="utf-8").split("---\n")[1])
    own_docs = sorted(
        path.relative_to(ROOT).as_posix()
        for path in (ROOT / "docs" / "specs").glob("*.md")
        if "recorder-redacts-by-class" in path.name.lower()
    )
    return sorted({*front["owns"]["code"], *own_docs})


def _added_file_unit(path: str) -> str:
    """Return the diff text of ``path`` as a new file, as :func:`scope_diff` splits and measures it."""
    lines = (ROOT / path).read_text(encoding="utf-8").splitlines(keepends=True)
    header = (
        f"diff --git a/{path} b/{path}\nnew file mode 100644\nindex 0000000..1111111\n"
        f"--- /dev/null\n+++ b/{path}\n@@ -0,0 +1,{len(lines)} @@\n"
    )
    return header + "".join(f"+{line}" for line in lines)


def test_the_review_cap_leaves_a_file_its_budget_and_a_margin() -> None:
    """The cap is the file budget plus the margin: a lower cap, or a larger budget, fails here."""
    assert FILE_BUDGET_CHARS + DIFF_MARGIN_CHARS <= reviewer._DIFF_HARD_CAP_CHARS


def test_the_three_files_refused_at_e087615_fit_the_diff_scoper_as_added_files() -> None:
    """Findings 181, 182 and 183: each file, as an added file, is whole in the scoper's prompt diff."""
    assert len(REFUSED_AT_E087615) == 3
    for path in REFUSED_AT_E087615:
        scoped = scope_diff(_added_file_unit(path), reviewer._DIFF_HARD_CAP_CHARS)
        assert scoped.oversized == [], path
        assert scoped.omitted == [], path
        assert scoped.included == [path], path


def test_every_file_the_recorder_spec_owns_stays_under_the_file_budget() -> None:
    """No file of the change grows past :data:`FILE_BUDGET_CHARS`; the offenders are named with their size."""
    owned = _owned_files()
    assert set(REFUSED_AT_E087615) <= set(owned)
    assert "tests/unit/test_forge_recording_review_fit.py" in owned
    sizes = {path: len((ROOT / path).read_text(encoding="utf-8")) for path in owned}
    assert {path: n for path, n in sizes.items() if n >= FILE_BUDGET_CHARS} == {}
