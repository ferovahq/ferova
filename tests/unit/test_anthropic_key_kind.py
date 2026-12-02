"""A user-level Anthropic key carries its workspace id when one is set, and is sent without it otherwise (SP-ANTHROPIC-BUDGET-GUARD D6, G6)."""

from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from repoach.agent_engine.agent_loop import AgentLoop
from repoach.cli.doctor_cmds import budget_report
from repoach.core import config as core_config
from repoach.core import paths
from repoach.core.config import Settings
from repoach.core.paths import legacy_env_file as real_legacy_env_file
from repoach.llm.capability import CapabilityTier
from repoach.llm_proxy.config.settings import get_settings
from repoach.llm_proxy.providers.anthropic_messages import AnthropicMessagesTransport
from repoach.llm_proxy.providers.registry import create_provider
from repoach.providers import prices as prices_module
from repoach.providers.budget import (
    USER_KEY_WARNING,
    WORKSPACE_HEADER,
    key_kind,
    reset_budget_process_state,
)
from repoach.providers.prices import ANTHROPIC_HOST, PRICES_READ_ON, price_row
from tests.provider_fakes import FakeAnthropicServer
from tests.unit.test_provider_select import PROVIDER_ENV
from tests.unit.test_universal_install import _git, _repo

USER_KEY = "sk-ant-usr01-QWERTYUIOPASDFGHJKLZXCVBNM0123456789"
WORKSPACE_KEY = "sk-ant-api03-MNBVCXZLKJHGFDSAPOIUYTREWQ9876543210"
COMMITTED_WORKSPACE_ID = "REPOACH_ANTHROPIC_WORKSPACE_ID=wrkspc_from_the_pull_request\n"


@pytest.fixture
def clone(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg_config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "xdg_data"))
    for name in PROVIDER_ENV:
        monkeypatch.delenv(name, raising=False)
    for name in ("REPOACH_ANTHROPIC_WORKSPACE_ID", "REPOACH_BUDGET_DB_PATH"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.delenv("REPOACH_LLM_PROXY_BASE_URL", raising=False)
    monkeypatch.setenv("REPOACH_DB_PATH", str(tmp_path / "review.db"))
    monkeypatch.setenv("REPOACH_PROVIDER", "anthropic")
    monkeypatch.setenv("REPOACH_BUDGET_USD", "100")
    repo = _repo(tmp_path / "clone")
    monkeypatch.chdir(repo)
    monkeypatch.setattr(core_config, "_settings", None)
    reset_budget_process_state()
    return repo


def _price_loopback(monkeypatch: pytest.MonkeyPatch, model: str) -> None:
    row = price_row(ANTHROPIC_HOST, model, on=PRICES_READ_ON)
    assert row is not None
    monkeypatch.setitem(
        prices_module._BY_KEY, ("127.0.0.1", model), row.model_copy(update={"host": "127.0.0.1"})
    )


def _key_characters(key: str) -> str:
    """The key's 8th to 20th characters: C3's oracle string."""
    return key[7:20]


def test_key_kind_names_the_kind_only() -> None:
    assert key_kind(USER_KEY) == "user"
    assert key_kind(WORKSPACE_KEY) == "workspace"
    assert key_kind("something-else") == "unknown"


def _gateway_anthropic_headers(
    monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> dict[str, str]:
    """Boot the gateway's real ``anthropic`` provider on :data:`USER_KEY` and return its request headers."""
    get_settings.cache_clear()
    request.addfinalizer(get_settings.cache_clear)
    monkeypatch.setattr(get_settings(), "anthropic_api_key", USER_KEY)
    provider = create_provider("anthropic", get_settings())
    try:
        assert isinstance(provider, AnthropicMessagesTransport)
        return provider._request_headers()
    finally:
        asyncio.run(provider.cleanup())


def test_user_level_key_without_workspace_id_is_sent_without_the_header_and_doctor_warns(
    clone: Path,
    monkeypatch: pytest.MonkeyPatch,
    capfd: pytest.CaptureFixture[str],
    request: pytest.FixtureRequest,
) -> None:
    """D6 (0.11): no workspace id → the key is used, the header is absent, ``doctor`` warns."""
    monkeypatch.setenv("REPOACH_ANTHROPIC_API_KEY", USER_KEY)
    monkeypatch.setenv("REPOACH_MODEL_SONNET", "claude-sonnet-5-5")
    _price_loopback(monkeypatch, "claude-sonnet-5-5")
    with FakeAnthropicServer(text="ok") as server:
        monkeypatch.setenv("REPOACH_ANTHROPIC_BASE_URL", server.base_url)
        AgentLoop(capability=CapabilityTier.SONNET, max_tokens=50).run_oneshot("one")
    (sent,) = server.requests
    assert WORKSPACE_HEADER not in {k.lower() for k in sent["headers"]}

    gateway_headers = _gateway_anthropic_headers(monkeypatch, request)
    assert WORKSPACE_HEADER not in {k.lower() for k in gateway_headers}

    lines, problems, warnings = budget_report(clone, Settings())
    assert warnings == [USER_KEY_WARNING]
    assert problems == []
    assert any(line.startswith("anthropic_key_kind=user ") for line in lines)

    printed = "\n".join([*lines, *problems, *warnings])
    captured = capfd.readouterr()
    for text in (printed, captured.out, captured.err):
        assert _key_characters(USER_KEY) not in text
        assert USER_KEY not in text


@pytest.mark.parametrize("env_file", [".repoach.env", ".env"])
def test_a_committed_env_file_never_supplies_the_workspace_id(
    clone: Path, monkeypatch: pytest.MonkeyPatch, env_file: str
) -> None:
    monkeypatch.setenv("REPOACH_ANTHROPIC_API_KEY", USER_KEY)
    monkeypatch.setenv("REPOACH_MODEL_SONNET", "claude-sonnet-5-5")
    monkeypatch.setattr(paths, "legacy_env_file", real_legacy_env_file)
    _price_loopback(monkeypatch, "claude-sonnet-5-5")
    (clone / "pyproject.toml").write_text('[project]\nname = "repoach"\n', encoding="utf-8")
    (clone / env_file).write_text(COMMITTED_WORKSPACE_ID, encoding="utf-8")
    _git(clone, "add", "-f", "pyproject.toml", env_file)
    _git(clone, "commit", "-q", "-m", "pull request")
    with FakeAnthropicServer(text="ok") as server:
        monkeypatch.setenv("REPOACH_ANTHROPIC_BASE_URL", server.base_url)
        AgentLoop(capability=CapabilityTier.SONNET, max_tokens=50).run_oneshot("one")
    (sent,) = server.requests
    assert WORKSPACE_HEADER not in {k.lower() for k in sent["headers"]}


def test_workspace_header_travels_when_the_id_is_set(
    clone: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("REPOACH_ANTHROPIC_API_KEY", USER_KEY)
    monkeypatch.setenv("REPOACH_ANTHROPIC_WORKSPACE_ID", "wrkspc_fixture")
    monkeypatch.setenv("REPOACH_MODEL_SONNET", "claude-sonnet-5-5")
    _price_loopback(monkeypatch, "claude-sonnet-5-5")
    with FakeAnthropicServer(text="ok") as server:
        monkeypatch.setenv("REPOACH_ANTHROPIC_BASE_URL", server.base_url)
        loop = AgentLoop(capability=CapabilityTier.SONNET, max_tokens=50)
        loop.run_oneshot("one")
        loop.run_oneshot("two")
    assert len(server.requests) == 2
    headers = [{k.lower(): v for k, v in r["headers"].items()} for r in server.requests]
    assert [h.get(WORKSPACE_HEADER) for h in headers] == ["wrkspc_fixture", "wrkspc_fixture"]

    lines, problems, warnings = budget_report(clone, Settings())
    assert warnings == []
    assert problems == []
    assert any("REPOACH_ANTHROPIC_WORKSPACE_ID present" in line for line in lines)


def test_workspace_key_sends_no_workspace_header(
    clone: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("REPOACH_ANTHROPIC_API_KEY", WORKSPACE_KEY)
    monkeypatch.setenv("REPOACH_MODEL_SONNET", "claude-sonnet-5-5")
    _price_loopback(monkeypatch, "claude-sonnet-5-5")
    with FakeAnthropicServer(text="ok") as server:
        monkeypatch.setenv("REPOACH_ANTHROPIC_BASE_URL", server.base_url)
        AgentLoop(capability=CapabilityTier.SONNET, max_tokens=50).run_oneshot("one")
    (request,) = server.requests
    assert WORKSPACE_HEADER not in {k.lower() for k in request["headers"]}
