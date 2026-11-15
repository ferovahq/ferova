"""The gateway's pre-dispatch budget check for metered hops (SP-ANTHROPIC-BUDGET-GUARD D2, D3).

The chain walk (:meth:`~repoach.llm_proxy.api.services.ClaudeProxyService._stream_with_failover`)
asks :func:`skip_for_budget` about every candidate before it dispatches
one, next to the rate-limit skip of SP-FAILOVER-SKIPS-BLOCKED-PROVIDER:
a candidate of a metered provider (``anthropic/*``) whose estimate would
pass the budget, whose model has no price row, or whose spend table
cannot be read is skipped with zero dispatch cost and a named reason.
What happens next is ``[budget].on_exhausted``: the next hop of the
chain (``next_hop``, the default) or the end of the chain (``refuse``).

A metered candidate that ran is recorded from the ``usage`` its own
stream reported (:class:`SpendMeter`), never from the estimate, and the
stream gains one ``repoach_metering`` event (:func:`metering_event`)
carrying the call's cost and the running total, which the capability
gateway hands to the review process (:class:`~repoach.llm_proxy.api.models.agent_v1.Metering`).

The table lives in the gateway's state database
(``settings.breaker_probe_seed_db``, SP-PROXY-STATE-PERSIST) unless
``REPOACH_BUDGET_DB_PATH`` pins another file.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from loguru import logger
from pydantic import BaseModel, ConfigDict

from repoach.core.paths import project_root
from repoach.llm_proxy.providers.anthropic_messages import ANTHROPIC_DEFAULT_MAX_TOKENS
from repoach.llm_proxy.routing.refs import ModelRef
from repoach.providers.budget import (
    METERED_PROVIDERS,
    BudgetConfig,
    BudgetRefusedError,
    BudgetState,
    Reservation,
    estimate_prompt_tokens,
    load_budget_config,
    price_spend,
    record_spend,
    refusal_head,
    reserve,
    state_json,
)

METERING_EVENT = "repoach_metering"
"""The SSE event type the guard adds to a stream (read by ``aggregate_sse_stream``)."""

DEFAULT_HOST = "api.anthropic.com"
"""The host of a metered provider whose transport names no base URL."""


class BudgetSkip(BaseModel):
    """Why a metered candidate was not dispatched.

    Attributes:
        reason: One of :data:`~repoach.providers.budget.BUDGET_REFUSALS`.
        message: The first half of the refusal sentence
            (:func:`~repoach.providers.budget.refusal_head`): the figures
            for ``budget_exhausted``.
        state: The running total when it could be read.
    """

    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    reason: str
    message: str
    state: BudgetState | None = None


def is_metered(candidate: ModelRef) -> bool:
    """True for a candidate of a provider the guard meters (``anthropic``)."""
    return candidate.provider_id in METERED_PROVIDERS


def gateway_budget_config(state_db: str) -> BudgetConfig:
    """Return the gateway's budget, read once per process (D4).

    Args:
        state_db: The gateway's state database (``settings.breaker_probe_seed_db``).
    """
    return load_budget_config(project_root(), Path(state_db).expanduser())


def candidate_host(provider: Any) -> str:
    """Return the API host a provider's transport posts to (the price lookup key)."""
    base_url = str(getattr(provider, "_base_url", "") or "")
    if not base_url:
        return DEFAULT_HOST
    return urlparse(base_url).hostname or ""


def request_prompt_tokens(request: Any) -> int:
    """Estimate a request's prompt as ``len(text) / 3.2`` over its messages, system and tools."""
    parts: list[Any] = [
        getattr(request, "system", None),
        getattr(request, "messages", None),
        getattr(request, "tools", None),
    ]
    text = json.dumps(
        [part.model_dump() if hasattr(part, "model_dump") else _dump(part) for part in parts],
        default=str,
        ensure_ascii=False,
    )
    return estimate_prompt_tokens(len(text))


def _dump(value: Any) -> Any:
    if isinstance(value, list):
        return [item.model_dump() if hasattr(item, "model_dump") else item for item in value]
    return value


def skip_for_budget(
    candidate: ModelRef, config: BudgetConfig, request: Any, *, host: str
) -> tuple[BudgetSkip | None, Reservation | None]:
    """Judge one candidate before dispatch and hold its estimate when it may go.

    The estimate's output bound is the request's ``max_tokens``, else the
    transport's default (:data:`ANTHROPIC_DEFAULT_MAX_TOKENS`), what the
    upstream would be allowed to produce.

    Args:
        candidate: The chain entry.
        config: The gateway's budget.
        request: The :class:`MessagesRequest` about to be sent.
        host: The API host the candidate's transport reaches.

    Returns:
        ``(None, None)`` for an unmetered candidate; ``(None, reservation)``
        for an admitted call, whose reservation the caller releases once
        the call is recorded or failed; ``(skip, None)`` naming the reason
        (``budget_exhausted``, ``unpriced_model``, ``budget_ledger_unwritable``)
        with its figures.
    """
    if not is_metered(candidate):
        return None, None
    max_tokens = int(getattr(request, "max_tokens", None) or ANTHROPIC_DEFAULT_MAX_TOKENS)
    try:
        reservation = reserve(
            config,
            host=host,
            model=candidate.model,
            prompt_tokens=request_prompt_tokens(request),
            max_tokens=max_tokens,
            on=datetime.now(UTC).date(),
        )
    except BudgetRefusedError as exc:
        return BudgetSkip(reason=exc.reason, message=refusal_head(exc), state=exc.state), None
    return None, reservation


class SpendMeter:
    """Reads the ``usage`` a metered stream reports, chunk by chunk.

    A transport yields whole events or single lines, so the text is kept
    and split on blank lines; every count takes the largest value seen on
    ``message_start`` or ``message_delta``, as ``aggregate_sse_stream`` does.
    """

    def __init__(self) -> None:
        self._pending = ""
        self.input = 0
        self.output = 0
        self.cache_read = 0
        self.cache_write = 0

    def feed(self, chunk: str | bytes) -> None:
        """Read the complete events of ``chunk`` (the rest waits for the next one)."""
        text = chunk.decode("utf-8", errors="replace") if isinstance(chunk, bytes) else chunk
        self._pending += text
        *events, self._pending = self._pending.split("\n\n")
        for event in events:
            self._read(event)

    def close(self) -> None:
        """Read whatever is left once the stream ended."""
        if self._pending.strip():
            self._read(self._pending)
        self._pending = ""

    def _read(self, event: str) -> None:
        for line in event.splitlines():
            if not line.startswith("data:"):
                continue
            try:
                data = json.loads(line[len("data:") :].strip())
            except json.JSONDecodeError as exc:
                logger.debug("budget_meter_skipped_line error={}", str(exc)[:120])
                continue
            if not isinstance(data, dict):
                continue
            usage: Any = None
            if data.get("type") == "message_start":
                usage = (data.get("message") or {}).get("usage")
            elif data.get("type") == "message_delta" or "usage" in data:
                usage = data.get("usage")
            if isinstance(usage, dict):
                self.input = max(self.input, int(usage.get("input_tokens") or 0))
                self.output = max(self.output, int(usage.get("output_tokens") or 0))
                self.cache_read = max(
                    self.cache_read, int(usage.get("cache_read_input_tokens") or 0)
                )
                self.cache_write = max(
                    self.cache_write, int(usage.get("cache_creation_input_tokens") or 0)
                )

    @property
    def any_tokens(self) -> bool:
        """True when the stream reported any token (a billed call)."""
        return bool(self.input or self.output or self.cache_read or self.cache_write)


def record_metered(
    config: BudgetConfig,
    candidate: ModelRef,
    meter: SpendMeter,
    *,
    host: str,
    run_id: str,
) -> str | None:
    """Record a metered call that ran and return its ``repoach_metering`` event.

    Args:
        config: The gateway's budget.
        candidate: The chain entry that ran.
        meter: What its stream reported.
        host: The API host it reached.
        run_id: The dispatch id, kept on the row.

    Returns:
        The SSE event naming the cost and the new total, None when the
        stream reported no token (nothing billed, nothing recorded) or
        the row could not be written (logged; the next call is refused
        by :func:`skip_for_budget`, since a guard that cannot count does
        not admit).
    """
    meter.close()
    if not meter.any_tokens:
        return None
    try:
        row = price_spend(
            host=host,
            model=candidate.model,
            input_tokens=meter.input,
            output_tokens=meter.output,
            cache_read_tokens=meter.cache_read,
            cache_write_tokens=meter.cache_write,
            on=datetime.now(UTC).date(),
            run_id=run_id,
        )
        state = record_spend(config, row)
    except BudgetRefusedError as exc:
        logger.error(
            "budget_record_failed candidate={} reason={} message={}",
            f"{candidate.provider_id}/{candidate.model}",
            exc.reason,
            str(exc)[:300],
        )
        return None
    return metering_event(
        cost_usd=str(row.cost_usd),
        price_source=row.price_source,
        budget=state_json(state),
    )


def metering_event(**fields: Any) -> str:
    """One ``repoach_metering`` SSE event carrying ``fields`` (None values dropped)."""
    payload = {"type": METERING_EVENT, **{k: v for k, v in fields.items() if v is not None}}
    return f"event: {METERING_EVENT}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"


__all__ = [
    "METERING_EVENT",
    "BudgetSkip",
    "SpendMeter",
    "candidate_host",
    "gateway_budget_config",
    "is_metered",
    "metering_event",
    "record_metered",
    "request_prompt_tokens",
    "skip_for_budget",
]
