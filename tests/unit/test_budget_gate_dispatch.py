"""The gateway skips a metered hop past the budget and names who served instead (SP-ANTHROPIC-BUDGET-GUARD G3).

The real gateway app (``create_app``) walks a two-hop chain,
``anthropic/claude-opus-5-5`` then ``claude_code/opus``, over fake
providers that count their requests; ``/v1/agent`` answers as it does to
a review.  No network, no key, no spend.
"""

from __future__ import annotations

import json
import re
from collections.abc import AsyncIterator, Iterator
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from loguru import logger

from repoach.core import config as core_config
from repoach.llm_proxy.api.app import create_app
from repoach.llm_proxy.config.settings import get_settings
from repoach.llm_proxy.providers.base import BaseProvider, ProviderConfig
from repoach.llm_proxy.routing import reset_breaker
from repoach.providers.budget import budget_state, load_budget_config, reset_budget_process_state
from tests.unit.test_universal_install import _repo

SINCE = date(2026, 11, 15)
FALLBACK_LINE = re.compile(
    r"^budget exhausted: \d+\.\d\d of \d+\.\d\d USD since \d{4}-\d{2}-\d{2}; "
    r"reviewed on the subscription \(claude_code/opus\)$"
)


def _sse(event: str, data: dict[str, Any]) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


class FakeRegistry:
    """Stands for the gateway's provider registry: a fixed provider per id."""

    def __init__(self, providers: dict[str, BaseProvider]) -> None:
        self._providers = providers

    def is_cached(self, provider_id: str) -> bool:
        return provider_id in self._providers

    def get(self, provider_id: str, _settings: Any) -> BaseProvider:
        return self._providers[provider_id]

    async def cleanup(self) -> None:
        return None


class CountingProvider(BaseProvider):
    """Answers every request with one text block and the given usage; counts the requests."""

    SUPPORTS_NATIVE_TOOLS: bool = True

    def __init__(self, text: str, *, input_tokens: int, output_tokens: int) -> None:
        super().__init__(ProviderConfig(api_key="x"))
        self.text = text
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens
        self.requests = 0

    async def cleanup(self) -> None:
        return None

    async def stream_response(
        self, request: Any, input_tokens: int = 0, *, request_id: str | None = None
    ) -> AsyncIterator[str]:
        self.requests += 1
        yield _sse(
            "message_start",
            {
                "type": "message_start",
                "message": {
                    "id": "m",
                    "type": "message",
                    "role": "assistant",
                    "content": [],
                    "model": str(request.model),
                    "stop_reason": None,
                    "usage": {"input_tokens": self.input_tokens, "output_tokens": 0},
                },
            },
        )
        yield _sse(
            "content_block_start",
            {"type": "content_block_start", "index": 0, "content_block": {"type": "text"}},
        )
        yield _sse(
            "content_block_delta",
            {
                "type": "content_block_delta",
                "index": 0,
                "delta": {"type": "text_delta", "text": self.text},
            },
        )
        yield _sse("content_block_stop", {"type": "content_block_stop", "index": 0})
        yield _sse(
            "message_delta",
            {
                "type": "message_delta",
                "delta": {"stop_reason": "end_turn"},
                "usage": {"output_tokens": self.output_tokens},
            },
        )
        yield _sse("message_stop", {"type": "message_stop"})


@pytest.fixture
def gateway(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> Iterator[dict[str, Any]]:
    reset_breaker()
    reset_budget_process_state()
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg_config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "xdg_data"))
    for name in ("REPOACH_BUDGET_DB_PATH", "REPOACH_BUDGET_WARN_RATIO", "REPOACH_BUDGET_USD"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("REPOACH_BUDGET_SINCE", SINCE.isoformat())
    monkeypatch.setenv("REPOACH_ANTHROPIC_AUTH_TOKEN", "test-token")
    monkeypatch.setenv("MODEL_OPUS", "anthropic/claude-opus-5-5,claude_code/opus")
    repo = _repo(tmp_path / "clone")
    monkeypatch.chdir(repo)
    monkeypatch.setattr(core_config, "_settings", None)
    get_settings.cache_clear()
    request.addfinalizer(get_settings.cache_clear)
    request.addfinalizer(reset_budget_process_state)
    state_db = tmp_path / "gateway-state.db"
    monkeypatch.setattr(get_settings(), "anthropic_auth_token", "test-token")
    monkeypatch.setattr(get_settings(), "breaker_probe_seed_db", str(state_db))
    monkeypatch.setattr(get_settings(), "breaker_state_persist_enabled", False)
    metered = CountingProvider("metered answer", input_tokens=1000, output_tokens=100)
    tail = CountingProvider("subscription answer", input_tokens=1000, output_tokens=100)
    events: list[dict[str, Any]] = []
    sink = logger.add(
        lambda message: events.append(
            dict(message.record["extra"]) | {"event": message.record["message"]}
        )
    )
    request.addfinalizer(lambda: logger.remove(sink))
    yield {"repo": repo, "state_db": state_db, "metered": metered, "tail": tail, "events": events}


def _ask(context: dict[str, Any]) -> dict[str, Any]:
    app = create_app()
    with TestClient(app) as client:
        app.state.provider_registry = FakeRegistry(
            {"anthropic": context["metered"], "claude_code": context["tail"]}
        )
        response = client.post(
            "/v1/agent",
            json={
                "capability": "opus",
                "messages": [{"role": "user", "content": [{"type": "text", "text": "review"}]}],
                "max_tokens": 1000,
            },
            headers={"x-api-key": "test-token"},
        )
    assert response.status_code == 200, response.text
    return response.json()


def test_gateway_skips_anthropic_candidate_for_budget_exhausted_and_falls_to_the_subscription_named(
    gateway: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("REPOACH_BUDGET_USD", "0.001")
    body = _ask(gateway)
    assert gateway["metered"].requests == 0
    assert gateway["tail"].requests == 1
    assert body["stop_reason"] == "end_turn"
    assert body["content"][0]["text"] == "subscription answer"
    metering = body["metering"]
    assert metering["refusal"] == "budget_exhausted"
    assert metering["served_by"] == "claude_code/opus"
    assert FALLBACK_LINE.match(metering["note"]), metering["note"]
    fallbacks = [e for e in gateway["events"] if e["event"] == "budget_exhausted_fallback"]
    assert len(fallbacks) == 1
    assert fallbacks[0]["served_by"] == "claude_code/opus"
    assert fallbacks[0]["note"] == metering["note"]


def test_refuse_setting_exhausts_the_chain_with_the_figures(
    gateway: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("REPOACH_BUDGET_USD", "0.001")
    monkeypatch.setenv("REPOACH_BUDGET_ON_EXHAUSTED", "refuse")
    body = _ask(gateway)
    assert gateway["metered"].requests == 0
    assert gateway["tail"].requests == 0
    assert body["stop_reason"] == "error"
    assert body["error"]["code"] == "budget_exhausted"
    assert body["error"]["message"].startswith(
        f"budget exhausted: 0.00 of 0.00 USD since {SINCE.isoformat()}; next hop not taken"
    )


def test_metered_total_keeps_counting_after_the_fallback(
    gateway: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("REPOACH_BUDGET_USD", "0.025")
    first = _ask(gateway)
    assert gateway["metered"].requests == 1
    cost = Decimal(1000 * 4 + 100 * 20) / Decimal(1_000_000)
    assert first["metering"]["cost_usd"] == str(cost)
    assert first["metering"]["budget"]["spent_usd"] == "0.01"
    assert "refusal" not in first["metering"] or first["metering"]["refusal"] is None

    second = _ask(gateway)
    assert gateway["metered"].requests == 1
    assert gateway["tail"].requests == 1
    assert second["metering"]["refusal"] == "budget_exhausted"
    assert second["metering"]["note"].startswith("budget exhausted: 0.01 of 0.03 USD since")

    third = _ask(gateway)
    assert gateway["metered"].requests == 1
    assert third["metering"]["refusal"] == "budget_exhausted"
    config = load_budget_config(gateway["repo"], gateway["state_db"])
    assert budget_state(config).spent_usd == cost
