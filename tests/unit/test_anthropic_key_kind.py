"""A user-level Anthropic key is refused by name unless its workspace id travels (SP-ANTHROPIC-BUDGET-GUARD D6, G6)."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from repoach.agent_engine.agent_loop import AgentLoop
from repoach.cli.doctor_cmds import budget_report
from repoach.core import config as core_config
from repoach.core import paths
from repoach.core.config import Settings
from repoach.core.paths import legacy_env_file as real_legacy_env_file
from repoach.llm.capability import CapabilityTier
from repoach.llm_proxy.api.app import create_app
from repoach.llm_proxy.config.settings import get_settings
from repoach.llm_proxy.routing import reset_breaker
from repoach.providers import prices as prices_module
from repoach.providers.budget import (
    USER_KEY_MESSAGE,
    WORKSPACE_HEADER,
    key_kind,
    reset_budget_process_state,
)
from repoach.providers.errors import ProviderConfigError
from repoach.providers.prices import ANTHROPIC_HOST, PRICES_READ_ON, price_row
from repoach.providers.select import build_direct_provider, resolve_route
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


def _gateway_boot_refusal(
    state_db: Path, monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> str:
    """Ask the real gateway for a turn on ``anthropic/…`` and return why it refused to boot the provider."""
    reset_breaker()
    monkeypatch.setenv("REPOACH_ANTHROPIC_AUTH_TOKEN", "test-token")
    monkeypatch.setenv("MODEL_OPUS", "anthropic/claude-opus-5-5")
    get_settings.cache_clear()
    request.addfinalizer(get_settings.cache_clear)
    monkeypatch.setattr(get_settings(), "anthropic_auth_token", "test-token")
    monkeypatch.setattr(get_settings(), "breaker_state_persist_enabled", False)
    monkeypatch.setattr(get_settings(), "breaker_probe_seed_db", str(state_db))
    app = create_app()
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.post(
            "/v1/agent",
            json={
                "capability": "opus",
                "messages": [{"role": "user", "content": [{"type": "text", "text": "x"}]}],
            },
            headers={"x-api-key": "test-token"},
        )
    return response.text


def test_user_level_key_without_workspace_id_is_refused_by_name_without_the_key(
    clone: Path,
    monkeypatch: pytest.MonkeyPatch,
    capfd: pytest.CaptureFixture[str],
    request: pytest.FixtureRequest,
) -> None:
    monkeypatch.setenv("REPOACH_ANTHROPIC_API_KEY", USER_KEY)
    with pytest.raises(ProviderConfigError) as direct:
        build_direct_provider(resolve_route(clone), timeout_s=1.0)
    assert str(direct.value) == USER_KEY_MESSAGE
    assert "user-level" in str(direct.value)

    gateway = _gateway_boot_refusal(clone.parent / "gateway-state.db", monkeypatch, request)
    assert USER_KEY_MESSAGE in gateway

    lines, problems = budget_report(clone, Settings())
    assert USER_KEY_MESSAGE in problems
    assert any(line.startswith("anthropic_key_kind=user ") for line in lines)

    printed = "\n".join([str(direct.value), gateway, *lines, *problems])
    captured = capfd.readouterr()
    for text in (printed, captured.out, captured.err):
        assert _key_characters(USER_KEY) not in text
        assert USER_KEY not in text


@pytest.mark.parametrize("env_file", [".repoach.env", ".env"])
def test_a_committed_env_file_never_supplies_the_workspace_id(
    clone: Path, monkeypatch: pytest.MonkeyPatch, env_file: str
) -> None:
    monkeypatch.setenv("REPOACH_ANTHROPIC_API_KEY", USER_KEY)
    monkeypatch.setattr(paths, "legacy_env_file", real_legacy_env_file)
    (clone / "pyproject.toml").write_text('[project]\nname = "repoach"\n', encoding="utf-8")
    (clone / env_file).write_text(COMMITTED_WORKSPACE_ID, encoding="utf-8")
    _git(clone, "add", "-f", "pyproject.toml", env_file)
    _git(clone, "commit", "-q", "-m", "pull request")
    with pytest.raises(ProviderConfigError) as refused:
        build_direct_provider(resolve_route(clone), timeout_s=1.0)
    assert str(refused.value) == USER_KEY_MESSAGE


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

    lines, problems = budget_report(clone, Settings())
    assert USER_KEY_MESSAGE not in problems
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
