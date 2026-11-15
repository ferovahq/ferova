"""The metered Anthropic budget: every call priced before dispatch, summed, refused by name (SP-ANTHROPIC-BUDGET-GUARD).

One module serves the two places a metered key is used (D1): the
gateway (:mod:`repoach.llm_proxy.routing.budget_gate`, the table in its
state database) and the in-process ``anthropic`` provider
(:mod:`repoach.providers.direct`, the table beside its usage ledger).
Both write ``anthropic_spend`` rows through :func:`record_spend` and read
the running total through :func:`budget_state`; the two never add up to
one total, since one key is used by one of them at a time (A2), unless
both name the same ``REPOACH_BUDGET_DB_PATH``.

A call is judged before it is sent (D2): :func:`admit` estimates it as an
upper bound (the prompt at the input price plus ``max_tokens`` at the
output price, the prompt counted as ``len(text) / 3.2`` rounded up when
the route offers no count) and refuses it when the running total plus
the estimate would pass the budget (``budget_exhausted``), when the model
has no price row on the day (``unpriced_model``, D5), or when the table
cannot be read (``budget_ledger_unwritable``: a guard that cannot count
does not admit).  The real usage of an admitted call is recorded, so the
total may pass the budget by at most one call's real cost.

The budget is configuration read once per process (D4,
:func:`load_budget_config`): ``[budget]`` in ``repoach.toml`` or the
``REPOACH_BUDGET_*`` variables.  A budget of 0, the default, refuses
every metered call: the owner states a budget before the key spends.

No key value, prefix included, ever reaches a log or an error
(:func:`key_kind` names the kind, never the characters, D6).
"""

from __future__ import annotations

import math
import threading
from datetime import UTC, date, datetime
from decimal import ROUND_HALF_UP, Decimal
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict
from sqlalchemy import (
    Column,
    Date,
    DateTime,
    Float,
    Index,
    Integer,
    MetaData,
    String,
    Table,
    create_engine,
    func,
    insert,
    select,
)
from sqlalchemy.exc import SQLAlchemyError

from ..core.config import configured_env_value
from ..core.logging import get_logger
from ..core.paths import project_root
from ..core.sqlite_schema_init import ensure_schema_created
from ..project.config import BudgetOnExhausted, ConfigError
from ..project.resolve import resolve_project_config
from .errors import GatewayError, ProviderConfigError
from .prices import price_call, price_row

_log = get_logger(__name__)

METERED_PROVIDERS: frozenset[str] = frozenset({"anthropic"})
"""Providers whose calls the guard prices, admits and sums."""

CHARS_PER_TOKEN = Decimal("3.2")
"""Characters per prompt token assumed when the route offers no count (an upper bound on code)."""

DEFAULT_WARN_RATIO = 0.8

BUDGET_DB_PATH_VAR = "REPOACH_BUDGET_DB_PATH"
"""Pins the ``anthropic_spend`` database; both routes naming one file share one total (A2)."""

WORKSPACE_ID_VAR = "REPOACH_ANTHROPIC_WORKSPACE_ID"

WORKSPACE_HEADER = "anthropic-workspace-id"

USER_KEY_PREFIX = "sk-ant-usr"
WORKSPACE_KEY_PREFIX = "sk-ant-api"

USER_KEY_MESSAGE = (
    "anthropic key is user-level: set REPOACH_ANTHROPIC_WORKSPACE_ID or use a workspace key"
)
"""What ``repoach doctor`` and the gateway say about a user-level key without a workspace id (D6)."""

REFUSAL_BUDGET_EXHAUSTED = "budget_exhausted"
REFUSAL_UNPRICED_MODEL = "unpriced_model"
REFUSAL_LEDGER_UNWRITABLE = "budget_ledger_unwritable"

BUDGET_REFUSALS: tuple[str, ...] = (
    REFUSAL_BUDGET_EXHAUSTED,
    REFUSAL_UNPRICED_MODEL,
    REFUSAL_LEDGER_UNWRITABLE,
)
"""Every reason a metered call is refused before dispatch."""

SUBSCRIPTION_SUFFIX = "reviewed on the subscription"
NOT_TAKEN_SUFFIX = "next hop not taken"

_CENT = Decimal("0.01")

KeyKind = Literal["workspace", "user", "unknown"]

_metadata = MetaData()

anthropic_spend = Table(
    "anthropic_spend",
    _metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("host", String, nullable=False),
    Column("model", String, nullable=False),
    Column("input", Integer, nullable=False),
    Column("output", Integer, nullable=False),
    Column("cache_read", Integer, nullable=False),
    Column("cache_write", Integer, nullable=False),
    Column("cost_usd", Float, nullable=False),
    Column("price_source", String, nullable=False),
    Column("day", Date, nullable=False),
    Column("run_id", String, nullable=True),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Index("ix_anthropic_spend_day", "day"),
)
"""``db:table:anthropic_spend``: one row per metered call that ran."""


class BudgetConfig(BaseModel):
    """The budget one process admits metered calls against.

    Attributes:
        budget_usd: The budget in USD; 0 refuses every metered call.
        since: The first day counted.
        warn_ratio: The share of the budget past which lines say ``WARN``.
        on_exhausted: ``next_hop`` (a refused hop falls to the next one,
            named) or ``refuse`` (the chain ends there).
        db_path: The database holding ``anthropic_spend``.
    """

    model_config = ConfigDict(frozen=True)

    budget_usd: Decimal = Decimal(0)
    since: date
    warn_ratio: float = DEFAULT_WARN_RATIO
    on_exhausted: BudgetOnExhausted = "next_hop"
    db_path: Path


class SpendRow(BaseModel):
    """One metered call that ran, priced from its real ``usage``.

    Attributes:
        host: The API host the call reached.
        model: The model id as sent.
        input: Uncached prompt tokens.
        output: Completion tokens.
        cache_read: Prompt-cache hits.
        cache_write: Prompt-cache writes.
        cost_usd: The priced cost.
        price_source: The price row used (:attr:`~repoach.providers.prices.PriceRow.source`).
        day: The day of the call.
        run_id: The run or dispatch the call belonged to, None when unknown.
    """

    model_config = ConfigDict(frozen=True)

    host: str
    model: str
    input: int
    output: int
    cache_read: int
    cache_write: int
    cost_usd: Decimal
    price_source: str
    day: date
    run_id: str | None = None


class BudgetState(BaseModel):
    """The running total against the budget.

    Attributes:
        spent_usd: Sum of ``anthropic_spend.cost_usd`` since ``since``.
        budget_usd: The budget.
        since: The first day counted.
        ratio: ``spent / budget``; 1.0 when the budget is 0.
    """

    model_config = ConfigDict(frozen=True)

    spent_usd: Decimal
    budget_usd: Decimal
    since: date
    ratio: float


class BudgetRefusedError(GatewayError):
    """A metered call refused before dispatch; ``reason`` is one of :data:`BUDGET_REFUSALS`.

    ``retryable = False``: the same call is refused the same way, so no
    retry loop repeats it.  ``state`` is the running total when known.
    """

    retryable = False
    reason: str = REFUSAL_BUDGET_EXHAUSTED

    def __init__(self, message: str, *, state: BudgetState | None = None) -> None:
        super().__init__(message)
        self.state = state


class BudgetExhaustedError(BudgetRefusedError):
    """The call's estimate would take the total past the budget (``budget_exhausted``)."""

    reason = REFUSAL_BUDGET_EXHAUSTED


class UnpricedModelError(BudgetRefusedError):
    """A metered model with no price row on the day of the call (``unpriced_model``)."""

    reason = REFUSAL_UNPRICED_MODEL


class BudgetLedgerUnwritableError(BudgetRefusedError):
    """The spend table cannot be read or written (``budget_ledger_unwritable``)."""

    reason = REFUSAL_LEDGER_UNWRITABLE


REFUSAL_ERRORS: dict[str, type[BudgetRefusedError]] = {
    REFUSAL_BUDGET_EXHAUSTED: BudgetExhaustedError,
    REFUSAL_UNPRICED_MODEL: UnpricedModelError,
    REFUSAL_LEDGER_UNWRITABLE: BudgetLedgerUnwritableError,
}
"""The error each refusal reason is raised as, on the client side of the gateway too."""

_SCHEMA_READY: set[Path] = set()
_SCHEMA_LOCK = threading.Lock()
_WARNED = threading.Event()


def reset_budget_process_state() -> None:
    """Forget the cached configuration, the held estimates and the once-per-process warning (tests only)."""
    load_budget_config.cache_clear()
    _WARNED.clear()
    with _PENDING_LOCK:
        _PENDING.clear()
    with _SCHEMA_LOCK:
        _SCHEMA_READY.clear()


def _usd(value: Decimal) -> str:
    """Two decimals, half up: the figure every line prints."""
    return str(value.quantize(_CENT, rounding=ROUND_HALF_UP))


def _engine(db_path: Path) -> Any:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(
        f"sqlite:///{db_path}",
        future=True,
        connect_args={"timeout": 30, "check_same_thread": False},
    )
    with _SCHEMA_LOCK:
        if db_path not in _SCHEMA_READY:
            ensure_schema_created(engine, _metadata)
            _SCHEMA_READY.add(db_path)
    return engine


def _first_day(db_path: Path) -> date | None:
    """The day of the first recorded call, None when the table is empty or unreadable."""
    if not db_path.exists():
        return None
    try:
        with _engine(db_path).connect() as conn:
            first = conn.execute(select(func.min(anthropic_spend.c.day))).scalar()
    except (OSError, SQLAlchemyError) as exc:
        _log.warning("budget_first_day_unreadable", db_path=str(db_path), exc=type(exc).__name__)
        return None
    return first if isinstance(first, date) else None


@lru_cache(maxsize=8)
def load_budget_config(root: Path, default_db_path: Path) -> BudgetConfig:
    """Read the budget once per process: environment, then ``[budget]``, then the defaults.

    Args:
        root: The project root whose ``repoach.toml`` and env layers are read.
        default_db_path: The table's database when ``REPOACH_BUDGET_DB_PATH``
            is unset (the gateway's state database, or the review ledger).

    Returns:
        The configuration; ``since`` defaults to the day of the first
        recorded call, else today.

    Raises:
        ProviderConfigError: ``repoach.toml`` or a ``REPOACH_BUDGET_*``
            value is invalid.
    """
    try:
        section = resolve_project_config(root).config.budget
    except ConfigError as exc:
        raise ProviderConfigError(f"budget configuration invalid: {exc}") from exc
    pinned = configured_env_value((BUDGET_DB_PATH_VAR,), root)
    db_path = Path(pinned).expanduser() if pinned else default_db_path
    if section.since is not None:
        since = date.fromisoformat(section.since)
    else:
        since = _first_day(db_path) or datetime.now(UTC).date()
    return BudgetConfig(
        budget_usd=Decimal(section.usd),
        since=since,
        warn_ratio=float(section.warn_ratio),
        on_exhausted=section.on_exhausted,
        db_path=db_path,
    )


def estimate_prompt_tokens(text_length: int) -> int:
    """Return ``ceil(text_length / 3.2)``: the prompt count used when the route gives none."""
    return math.ceil(Decimal(max(text_length, 0)) / CHARS_PER_TOKEN)


def estimate_call_usd(
    *, host: str, model: str, prompt_tokens: int, max_tokens: int, on: date
) -> Decimal:
    """Price the worst case of one call: the whole prompt uncached, ``max_tokens`` produced.

    Args:
        host: The API host the call will reach.
        model: The model id as sent.
        prompt_tokens: The prompt's token count (or its estimate).
        max_tokens: The request's output cap.
        on: The day of the call.

    Returns:
        The estimate in USD.

    Raises:
        UnpricedModelError: ``model`` has no price row at ``host`` on ``on``.
    """
    row = price_row(host, model, on=on)
    if row is None:
        raise UnpricedModelError(
            f"unpriced model: no price row for {model} at {host} on {on.isoformat()}; "
            "a guard cannot sum what it cannot price"
        )
    return (
        Decimal(prompt_tokens) * row.input_per_mtok + Decimal(max_tokens) * row.output_per_mtok
    ) / Decimal(1_000_000)


def budget_state(config: BudgetConfig) -> BudgetState:
    """Return the running total since ``config.since``.

    A database that does not exist yet holds no spend; it is not created
    by a read, so ``repoach doctor`` and ``/health`` leave no file behind.

    Raises:
        BudgetLedgerUnwritableError: The table cannot be read.
    """
    if not config.db_path.exists():
        spent: object = 0
    else:
        spent = _sum_since(config)
    spent_usd = Decimal(str(spent or 0))
    budget = config.budget_usd
    ratio = float(spent_usd / budget) if budget > 0 else 1.0
    return BudgetState(spent_usd=spent_usd, budget_usd=budget, since=config.since, ratio=ratio)


def _require_writable(config: BudgetConfig) -> None:
    """Create the spend table before a call is admitted, so a call that cannot be counted never goes.

    Raises:
        BudgetLedgerUnwritableError: The database cannot be created or opened.
    """
    try:
        _engine(config.db_path)
    except (OSError, SQLAlchemyError) as exc:
        raise BudgetLedgerUnwritableError(
            f"budget ledger unwritable at {config.db_path}: {type(exc).__name__}; "
            "a guard that cannot count does not admit"
        ) from exc


def _sum_since(config: BudgetConfig) -> object:
    """Sum ``cost_usd`` since ``config.since`` in an existing database.

    Raises:
        BudgetLedgerUnwritableError: The table cannot be read.
    """
    try:
        with _engine(config.db_path).connect() as conn:
            return conn.execute(
                select(func.coalesce(func.sum(anthropic_spend.c.cost_usd), 0)).where(
                    anthropic_spend.c.day >= config.since
                )
            ).scalar()
    except (OSError, SQLAlchemyError) as exc:
        raise BudgetLedgerUnwritableError(
            f"budget ledger unreadable at {config.db_path}: {type(exc).__name__}; "
            "a guard that cannot count does not admit"
        ) from exc


def exhausted_sentence(state: BudgetState) -> str:
    """``budget exhausted: <spent> of <budget> USD since <date>`` (format:budget-refusal-line)."""
    return (
        f"budget exhausted: {_usd(state.spent_usd)} of {_usd(state.budget_usd)} USD "
        f"since {state.since.isoformat()}"
    )


def refusal_head(error: BudgetRefusedError) -> str:
    """The first half of every refusal sentence: the figures, else the refusal itself."""
    if error.reason == REFUSAL_BUDGET_EXHAUSTED and error.state is not None:
        return exhausted_sentence(error.state)
    return str(error)


def fallback_sentence(head: str, served_by: str, *, subscription: bool = True) -> str:
    """The D3 sentence of a refused hop the chain's next hop served.

    ``<head>; reviewed on the subscription (claude_code/opus)`` when the
    hop that served bills a subscription, else ``<head>; served by the
    next hop (<ref>)``.
    """
    if subscription:
        return f"{head}; {SUBSCRIPTION_SUFFIX} ({served_by})"
    return f"{head}; served by the next hop ({served_by})"


def refused_sentence(head: str) -> str:
    """The D3 sentence of a refused hop under ``on_exhausted = refuse``."""
    return f"{head}; {NOT_TAKEN_SUFFIX}"


class Reservation:
    """An admitted call's estimate, held against the budget until its real cost is recorded.

    Calls run in parallel (four reviewers at once): without the hold, each
    would be judged against a total that does not yet count the others.
    The hold lives in this process only; :meth:`release` is idempotent.
    """

    def __init__(self, db_path: Path, amount: Decimal, state: BudgetState, *, held: bool) -> None:
        self._db_path = db_path
        self.amount = amount
        self.state = state
        self._released = not held

    def release(self) -> None:
        """Stop holding the estimate (the call was recorded, failed or was abandoned)."""
        with _PENDING_LOCK:
            if self._released:
                return
            self._released = True
            _PENDING[self._db_path] = _PENDING.get(self._db_path, Decimal(0)) - self.amount


_PENDING_LOCK = threading.Lock()
_PENDING: dict[Path, Decimal] = {}
"""Estimates of admitted calls not yet recorded, per spend table (this process only)."""


def _judge(
    config: BudgetConfig,
    *,
    host: str,
    model: str,
    prompt_tokens: int,
    max_tokens: int,
    on: date,
    hold: bool,
) -> Reservation:
    try:
        estimate = estimate_call_usd(
            host=host, model=model, prompt_tokens=prompt_tokens, max_tokens=max_tokens, on=on
        )
        _require_writable(config)
        state = budget_state(config)
    except BudgetRefusedError as exc:
        _log.warning("budget_refused", reason=exc.reason, model=model, message=str(exc)[:300])
        raise
    with _PENDING_LOCK:
        held = _PENDING.get(config.db_path, Decimal(0))
        if state.spent_usd + held + estimate > state.budget_usd:
            refused = True
        else:
            refused = False
            if hold:
                _PENDING[config.db_path] = held + estimate
    if refused:
        message = f"{exhausted_sentence(state)} (this call estimated at {_usd(estimate)} USD)"
        _log.warning(
            "budget_refused",
            reason=REFUSAL_BUDGET_EXHAUSTED,
            model=model,
            spent_usd=_usd(state.spent_usd),
            held_usd=_usd(held),
            budget_usd=_usd(state.budget_usd),
            since=state.since.isoformat(),
            estimate_usd=_usd(estimate),
        )
        raise BudgetExhaustedError(message, state=state)
    return Reservation(config.db_path, estimate, state, held=hold)


def admit(
    config: BudgetConfig,
    *,
    host: str,
    model: str,
    prompt_tokens: int,
    max_tokens: int,
    on: date,
) -> BudgetState:
    """Judge one metered call before it is sent, holding nothing.

    Args:
        config: The budget.
        host: The API host the call will reach.
        model: The model id as sent.
        prompt_tokens: The prompt's token count (or its estimate).
        max_tokens: The request's output cap.
        on: The day of the call.

    Returns:
        The running total before the call, when it is admitted.

    Raises:
        UnpricedModelError: The model has no price row on ``on``.
        BudgetLedgerUnwritableError: The table cannot be read.
        BudgetExhaustedError: ``spent + held + estimate > budget`` (``held``:
            the estimates of calls admitted by :func:`reserve` and not yet
            recorded); the message holds the total, the budget and the
            first day counted.
    """
    return _judge(
        config,
        host=host,
        model=model,
        prompt_tokens=prompt_tokens,
        max_tokens=max_tokens,
        on=on,
        hold=False,
    ).state


def reserve(
    config: BudgetConfig,
    *,
    host: str,
    model: str,
    prompt_tokens: int,
    max_tokens: int,
    on: date,
) -> Reservation:
    """Judge one metered call like :func:`admit` and hold its estimate until it is released.

    The caller releases the reservation once the call's real cost is
    recorded or the call failed.

    Raises:
        UnpricedModelError: The model has no price row on ``on``.
        BudgetLedgerUnwritableError: The table cannot be read.
        BudgetExhaustedError: The call would pass the budget.
    """
    return _judge(
        config,
        host=host,
        model=model,
        prompt_tokens=prompt_tokens,
        max_tokens=max_tokens,
        on=on,
        hold=True,
    )


def price_spend(
    *,
    host: str,
    model: str,
    input_tokens: int,
    output_tokens: int,
    cache_read_tokens: int,
    cache_write_tokens: int,
    on: date,
    run_id: str | None,
) -> SpendRow:
    """Price one call's real usage into the row :func:`record_spend` writes.

    Raises:
        UnpricedModelError: The model has no price row on ``on``.
    """
    cost = price_call(
        "anthropic",
        model,
        host=host,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cache_read_tokens=cache_read_tokens,
        cache_write_tokens=cache_write_tokens,
        on=on,
    )
    if cost.cost_usd is None or cost.price_source is None:
        raise UnpricedModelError(f"unpriced model: no price row for {model} at {host}")
    return SpendRow(
        host=host,
        model=model,
        input=input_tokens,
        output=output_tokens,
        cache_read=cache_read_tokens,
        cache_write=cache_write_tokens,
        cost_usd=cost.cost_usd,
        price_source=cost.price_source,
        day=on,
        run_id=run_id,
    )


def record_spend(config: BudgetConfig, row: SpendRow) -> BudgetState:
    """Write one metered call's row and return the new total.

    Logs ``budget_recorded``, and ``budget_warn`` the first time in the
    process the total reaches ``warn_ratio``.

    Raises:
        BudgetLedgerUnwritableError: The row could not be written.
    """
    try:
        with _engine(config.db_path).begin() as conn:
            conn.execute(
                insert(anthropic_spend).values(
                    **{**row.model_dump(), "cost_usd": float(row.cost_usd)},
                    created_at=datetime.now(UTC),
                )
            )
    except (OSError, SQLAlchemyError) as exc:
        _log.error(
            "budget_refused",
            reason=REFUSAL_LEDGER_UNWRITABLE,
            model=row.model,
            exc=type(exc).__name__,
        )
        raise BudgetLedgerUnwritableError(
            f"budget ledger unwritable at {config.db_path}: {type(exc).__name__}"
        ) from exc
    state = budget_state(config)
    _log.info(
        "budget_recorded",
        model=row.model,
        cost_usd=_usd(row.cost_usd),
        spent_usd=_usd(state.spent_usd),
        budget_usd=_usd(state.budget_usd),
    )
    if state.ratio >= config.warn_ratio and not _WARNED.is_set():
        _WARNED.set()
        _log.warning("budget_warn", line=render_budget_line(state, warn_ratio=config.warn_ratio))
    return state


def render_budget_line(state: BudgetState, *, warn_ratio: float = DEFAULT_WARN_RATIO) -> str:
    """``spent 41.20 / 108.00 USD, 38 %, since 2026-11-15``, prefixed ``WARN`` past ``warn_ratio``."""
    percent = int(Decimal(str(state.ratio * 100)).quantize(Decimal(1), rounding=ROUND_HALF_UP))
    line = (
        f"spent {_usd(state.spent_usd)} / {_usd(state.budget_usd)} USD, {percent} %, "
        f"since {state.since.isoformat()}"
    )
    return f"WARN {line}" if state.ratio >= warn_ratio else line


def state_json(state: BudgetState) -> dict[str, object]:
    """The ``BudgetState`` as JSON: amounts as two-decimal strings, the date in ISO form."""
    return {
        "spent_usd": _usd(state.spent_usd),
        "budget_usd": _usd(state.budget_usd),
        "since": state.since.isoformat(),
        "ratio": round(state.ratio, 4),
    }


def state_from_json(data: dict[str, Any]) -> BudgetState:
    """Read back :func:`state_json` (the gateway sends it to the review process)."""
    return BudgetState(
        spent_usd=Decimal(str(data["spent_usd"])),
        budget_usd=Decimal(str(data["budget_usd"])),
        since=date.fromisoformat(str(data["since"])),
        ratio=float(data["ratio"]),
    )


def recent_spend(config: BudgetConfig, *, limit: int = 10) -> list[SpendRow]:
    """Return the last ``limit`` metered calls since ``config.since``, newest first.

    Raises:
        BudgetLedgerUnwritableError: The table cannot be read.
    """
    if not config.db_path.exists():
        return []
    try:
        with _engine(config.db_path).connect() as conn:
            rows = conn.execute(
                select(anthropic_spend)
                .where(anthropic_spend.c.day >= config.since)
                .order_by(anthropic_spend.c.id.desc())
                .limit(limit)
            ).mappings()
            found = [
                SpendRow.model_validate({**dict(row), "cost_usd": Decimal(str(row["cost_usd"]))})
                for row in rows
            ]
    except (OSError, SQLAlchemyError) as exc:
        raise BudgetLedgerUnwritableError(
            f"budget ledger unreadable at {config.db_path}: {type(exc).__name__}"
        ) from exc
    return found


def day_spend(config: BudgetConfig, day: date) -> Decimal:
    """Return the metered spend of one day.

    Raises:
        BudgetLedgerUnwritableError: The table cannot be read.
    """
    if not config.db_path.exists():
        return Decimal(0)
    try:
        with _engine(config.db_path).connect() as conn:
            spent = conn.execute(
                select(func.coalesce(func.sum(anthropic_spend.c.cost_usd), 0)).where(
                    anthropic_spend.c.day == day
                )
            ).scalar()
    except (OSError, SQLAlchemyError) as exc:
        raise BudgetLedgerUnwritableError(
            f"budget ledger unreadable at {config.db_path}: {type(exc).__name__}"
        ) from exc
    return Decimal(str(spent or 0))


def key_kind(key: str) -> KeyKind:
    """Classify an Anthropic key by its prefix without ever returning a character of it."""
    if key.startswith(USER_KEY_PREFIX):
        return "user"
    if key.startswith(WORKSPACE_KEY_PREFIX):
        return "workspace"
    return "unknown"


def gateway_key_check(key: str, root: Path | None = None) -> tuple[str, str | None]:
    """Read the workspace id the gateway sends with ``key`` and say whether the key may boot (D6).

    Args:
        key: The gateway's Anthropic key.
        root: The project root whose env layers are read; the current
            project when None.

    Returns:
        ``(workspace_id, problem)``: the id (empty when unset) and
        :data:`USER_KEY_MESSAGE` for a user-level key without one, else None.
    """
    workspace_id = (configured_env_value((WORKSPACE_ID_VAR,), root or project_root()) or "").strip()
    problem = USER_KEY_MESSAGE if key_kind(key) == "user" and not workspace_id else None
    return workspace_id, problem


def require_usable_key(key: str, workspace_id: str) -> None:
    """Refuse a user-level key that has no workspace id to send with it (D6).

    Raises:
        ProviderConfigError: :data:`USER_KEY_MESSAGE`; the key is never quoted.
    """
    if key_kind(key) == "user" and not workspace_id.strip():
        raise ProviderConfigError(USER_KEY_MESSAGE)


__all__ = [
    "BUDGET_REFUSALS",
    "METERED_PROVIDERS",
    "REFUSAL_BUDGET_EXHAUSTED",
    "REFUSAL_ERRORS",
    "REFUSAL_LEDGER_UNWRITABLE",
    "REFUSAL_UNPRICED_MODEL",
    "USER_KEY_MESSAGE",
    "WORKSPACE_HEADER",
    "WORKSPACE_ID_VAR",
    "BudgetConfig",
    "BudgetExhaustedError",
    "BudgetLedgerUnwritableError",
    "BudgetRefusedError",
    "BudgetState",
    "Reservation",
    "SpendRow",
    "UnpricedModelError",
    "admit",
    "anthropic_spend",
    "budget_state",
    "day_spend",
    "estimate_call_usd",
    "estimate_prompt_tokens",
    "exhausted_sentence",
    "fallback_sentence",
    "gateway_key_check",
    "key_kind",
    "load_budget_config",
    "price_spend",
    "recent_spend",
    "record_spend",
    "refusal_head",
    "refused_sentence",
    "render_budget_line",
    "require_usable_key",
    "reserve",
    "reset_budget_process_state",
    "state_from_json",
    "state_json",
]
