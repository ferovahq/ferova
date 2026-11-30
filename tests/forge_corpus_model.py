"""The row model and the invented values of the forge recorder acceptance corpus (SP-RECORDER-REDACTS-BY-CLASS)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

FAKE_LOGIN = "zqxjdoe7"


FAKE_HOST = "git.zqcorp.io"


FAKE_NS = "zqgroup"


FAKE_REPO = "zqmainrepo"


FAKE_UID = 74928163


FAKE_DENY = "zqdenyval"


FAKE_DENY_ID = "91827364"


@dataclass(frozen=True)
class Sample:
    """One synthetic recording: the change request's answers and the recorder's inputs."""

    forge: str = "github"
    body: str = "Looks good to me."
    title: str | None = None
    login: str = FAKE_LOGIN
    uid: int = FAKE_UID
    ns: str = FAKE_NS
    repo: str = FAKE_REPO
    remote: str = f"git@github.com:{FAKE_NS}/{FAKE_REPO}.git"
    url: str | None = None
    head_ref: str | None = None
    base_ref: str | None = None
    argv_extra: tuple[str, ...] = ()
    api_path: str | None = None
    call_args: tuple[str, ...] | None = None
    second_api_path: str | None = None
    stderr: str = ""
    stdin: str | None = None
    case: str = "sample"
    extra_item: dict[str, Any] = field(default_factory=dict)
    extra_items: tuple[dict[str, Any], ...] = ()
    raw_text_stdout: str | None = None
    top_args: tuple[Any, ...] = (42,)
    top_kwargs: dict[str, Any] = field(default_factory=dict)
    author: str | None = None
    bot: str = "repoach-bot"
    deny: tuple[str, ...] = (FAKE_DENY, FAKE_DENY_ID)


@dataclass(frozen=True)
class Written:
    """The fixture is written: the exact text at the row's position, title and named fields."""

    text: str
    title: str | None = None
    fields: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class Refused:
    """The recorder refuses with this reason prefix and writes nothing."""

    prefix: str


@dataclass(frozen=True)
class Bounded:
    """Past the readers' bound, which is the interpreter's: written as it stands, or refused with this prefix."""

    prefix: str


@dataclass(frozen=True)
class Row:
    """One acceptance row: an id, its source probe, its input and its one outcome.

    A row is **planted** when it carries a marker that must not survive, when it is refused, or
    when it is a ``residual``: a planted shape that NG4 documents as accepted and that is
    therefore written as it stands. Every other row is ordinary text. ``url_field_class`` declares
    a row whose class is decided by a value only a ``URL_KEYS`` field names: the offline transform
    reads a committed fixture, where that field is already written, so the raw-text parity half
    cannot hold and is not judged (the fixed-point half still is).
    """

    id: str
    source: str
    inp: Sample
    outcome: Written | Refused | Bounded
    markers: tuple[str, ...] = ()
    residual: bool = False
    url_field_class: bool = False
