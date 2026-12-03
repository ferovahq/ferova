"""The current Anthropic models are priced and dated; an unpriced metered model is refused (SP-ANTHROPIC-BUDGET-GUARD D5, G4)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from repoach.providers.budget import (
    BudgetConfig,
    UnpricedModelError,
    admit,
    budget_state,
    reset_budget_process_state,
)
from repoach.providers.prices import (
    ANTHROPIC_HOST,
    ANTHROPIC_PRICING_URL,
    PRICES,
    PRICES_READ_ON,
    price_row,
    prices_stale,
)

CURRENT_ROWS: dict[str, tuple[str, str, str, str]] = {
    "claude-sonnet-5-5": ("2", "10", "0.20", "2.50"),
    "claude-opus-5-5": ("4", "20", "0.20", "5.00"),
    "claude-fable-5-1": ("10", "50", "0.25", "12.50"),
}
"""Input / output / cache read / 5-minute cache write, USD per million, read 2026-11-15."""


@pytest.fixture(autouse=True)
def _fresh() -> None:
    reset_budget_process_state()


def test_current_anthropic_ids_are_priced_and_dated() -> None:
    assert date(2026, 11, 15) == PRICES_READ_ON
    for model, (inp, out, cache_read, cache_write) in CURRENT_ROWS.items():
        row = price_row(ANTHROPIC_HOST, model, on=PRICES_READ_ON)
        assert row is not None, model
        assert (row.input_per_mtok, row.output_per_mtok) == (Decimal(inp), Decimal(out))
        assert (row.cache_read_per_mtok, row.cache_write_per_mtok) == (
            Decimal(cache_read),
            Decimal(cache_write),
        )
        assert row.read_on == PRICES_READ_ON
        assert row.source_url == ANTHROPIC_PRICING_URL
    assert {row.read_on for row in PRICES} <= {PRICES_READ_ON, date(2026, 10, 21)}
    assert not prices_stale(PRICES_READ_ON)


def test_unpriced_model_is_refused_not_dispatched(tmp_path: Path) -> None:
    config = BudgetConfig(
        budget_usd=Decimal(108), since=date(2026, 11, 15), db_path=tmp_path / "spend.db"
    )
    with pytest.raises(UnpricedModelError) as caught:
        admit(
            config,
            host=ANTHROPIC_HOST,
            model="claude-haiku-5-5",
            prompt_tokens=10,
            max_tokens=10,
            on=PRICES_READ_ON,
        )
    assert caught.value.reason == "unpriced_model"
    assert "claude-haiku-5-5" in str(caught.value)
    assert budget_state(config).spent_usd == 0
