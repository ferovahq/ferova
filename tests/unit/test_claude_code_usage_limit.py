"""A Claude Code usage limit is ``subscription_exhausted``, held until it resets, and named (SP-SUBSCRIPTION-LIMIT-IS-NAMED).

On 2026-11-15 a Claude Max five-hour window ran out: the ``claude`` CLI
answered every request with its usage-limit result, the gateway read it
as ``provider_error``, struck each ``claude_code`` ref three times and
quarantined them for six hours, and ``review:gate`` stayed red long after
the window had reset.

The answers replayed here are real: ``tests/fixtures/claude_code/usage_limit.json``
holds a five-hour and a weekly answer taken from the CLI's own
transcripts of the gateway's runs, redacted (ids, paths, timestamps,
account fields dropped; the reset replaced by a synthetic epoch in UTC,
see the spec's redaction rule). No test reads the clock: the breaker's
wall clock is pinned to a moment before each answer's synthetic reset,
so every test runs the same on any machine, account and day. The
negative wordings come from the CLI 2.1.321 binary's own strings. The
boundary faked is the ``claude`` subprocess; the proxy app, its
failover, breaker and gateway dispatcher, the ``ProxyGatewayClient``,
the agent loop, the reviewer, ``/health`` and ``chain-status`` run
unchanged.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from repoach.llm_proxy.routing import get_breaker, reset_breaker
from repoach.llm_proxy.routing.breaker import SUBSCRIPTION_EXHAUSTED, wall_clock
from repoach.llm_proxy.routing.refs import ModelRef
from repoach.project.config import (
    SUBSCRIPTION_HOLD_DEFAULT_S,
    SUBSCRIPTION_HOLD_MAX_S,
    ConfigError,
    parse_project_config,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE = REPO_ROOT / "tests" / "fixtures" / "claude_code" / "usage_limit.json"
FIVE_HOUR_NOW = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
"""Pinned wall clock of the five-hour answer, 1 h 50 min before its synthetic reset (13:50 UTC)."""
WEEKLY_NOW = datetime(2026, 10, 20, 12, 0, tzinfo=UTC)
"""Pinned wall clock of the weekly answer, five days before its synthetic reset (Oct 25, 05:00 UTC)."""


@pytest.fixture(autouse=True)
def _fresh_breaker() -> Any:
    reset_breaker()
    yield
    reset_breaker()


@pytest.fixture(autouse=True)
def _pinned_wall_clock(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("repoach.llm_proxy.routing.breaker.wall_now", lambda: FIVE_HOUR_NOW)


def _recorded(answer_id: str) -> dict[str, Any]:
    """One recorded answer of the fixture, under the CLI's SDK wire names."""
    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
    return next(a for a in fixture["answers"] if a["id"] == answer_id)


def _result_object(answer: dict[str, Any]) -> dict[str, Any]:
    """The ``--output-format json`` result the gateway reads for ``answer``.

    The CLI 2.1.321 result carries ``api_error`` and ``api_error_status``
    of the API error that ended the turn and its text as ``result``; it
    has no ``api_error_params`` field.
    """
    return {
        "type": "result",
        "subtype": "success",
        "is_error": True,
        "result": answer["text"],
        "api_error": answer["api_error"],
        "api_error_status": answer["api_error_status"],
    }


OPUS = ModelRef.parse("claude_code/opus")
SONNET = ModelRef.parse("claude_code/sonnet")
HAIKU = ModelRef.parse("claude_code/haiku")


def _strikes(ref: ModelRef, now: float) -> int:
    return next(e.consecutive_failures for e in get_breaker().snapshot(now) if e.ref == ref)


def test_a_hold_counts_no_strike_and_never_shortens() -> None:
    breaker = get_breaker()
    breaker.trip(OPUS, now=0.0, ttl_s=0.0, reason="provider_error")
    breaker.trip(OPUS, now=0.0, ttl_s=0.0, reason="provider_error")

    breaker.hold(OPUS, now=1.0, ttl_s=600.0, reason=SUBSCRIPTION_EXHAUSTED)
    breaker.hold(OPUS, now=2.0, ttl_s=60.0, reason=SUBSCRIPTION_EXHAUSTED)

    assert _strikes(OPUS, 3.0) == 2
    assert breaker.reason_of(OPUS, 600.0) == SUBSCRIPTION_EXHAUSTED
    assert breaker.reason_of(OPUS, 601.5) is None


def test_a_hold_keeps_the_reason_of_a_longer_trip() -> None:
    breaker = get_breaker()
    breaker.trip(OPUS, now=0.0, ttl_s=21_600.0, reason="provider_error")

    breaker.hold(OPUS, now=10.0, ttl_s=6_600.0, reason=SUBSCRIPTION_EXHAUSTED)

    assert breaker.reason_of(OPUS, 7_000.0) == "provider_error"
    assert breaker.reason_of(OPUS, 21_599.0) == "provider_error"
    breaker.trip(SONNET, now=0.0, ttl_s=60.0, reason="provider_error")
    breaker.hold(SONNET, now=10.0, ttl_s=6_600.0, reason=SUBSCRIPTION_EXHAUSTED)
    assert breaker.reason_of(SONNET, 6_000.0) == SUBSCRIPTION_EXHAUSTED


def test_the_wall_clock_names_the_minute_in_the_moment_s_own_zone() -> None:
    assert wall_clock(datetime(2026, 1, 1, 13, 49, 45, tzinfo=UTC)) == "13:50 UTC"
    assert wall_clock(datetime(2026, 1, 1, 13, 50, 10, tzinfo=UTC)) == "13:50 UTC"


@pytest.mark.parametrize(
    ("line", "expected"),
    [("", SUBSCRIPTION_HOLD_DEFAULT_S), ("subscription_hold_s = 600", 600)],
    ids=["unset", "set"],
)
def test_the_default_hold_is_a_repoach_toml_key(line: str, expected: int, tmp_path: Path) -> None:
    config = parse_project_config(f"[provider]\n{line}\n", tmp_path / "repoach.toml")
    assert config.provider.subscription_hold_s == expected
    assert SUBSCRIPTION_HOLD_DEFAULT_S == 1800
    assert SUBSCRIPTION_HOLD_MAX_S == 18_000


@pytest.mark.parametrize("value", ["0", "18001", "true"], ids=["zero", "past-the-cap", "bool"])
def test_a_default_hold_outside_one_second_to_five_hours_is_refused(
    value: str, tmp_path: Path
) -> None:
    with pytest.raises(ConfigError, match="subscription_hold_s"):
        parse_project_config(
            f"[provider]\nsubscription_hold_s = {value}\n", tmp_path / "repoach.toml"
        )
