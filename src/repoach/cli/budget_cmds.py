"""``repoach budget``: the metered Anthropic spend against the budget (SP-ANTHROPIC-BUDGET-GUARD D7).

Reads ``anthropic_spend`` where the key spends: the database the gateway
and the CLI share (``REPOACH_DB_PATH`` or the per-project default), or
the file ``REPOACH_BUDGET_DB_PATH`` pins.  Prints the budget line
(``spent 41.20 / 108.00 USD, 38 %, window 2026-12-01..2026-12-31
(monthly)``, or ``since 2026-11-15`` under the ``since`` period), what
``[budget].on_exhausted`` does, the day's total and the last ten calls.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

import typer

from ..core.config import get_settings
from ..core.paths import project_root
from ..providers.budget import (
    BudgetRefusedError,
    budget_state,
    day_spend,
    load_budget_config,
    recent_spend,
    render_budget_line,
    state_json,
)
from ..providers.errors import ProviderConfigError

RECENT_CALLS = 10

_CENT = Decimal("0.01")


def budget(
    as_json: bool = typer.Option(False, "--json", help="Print the budget as one JSON document."),
) -> None:
    """Print the metered spend of the budget's window, the day's total and the last calls.

    The ``budget:`` line names the window (``window 2026-12-01..2026-12-31
    (monthly)``, or ``since <date>``); ``--json`` carries ``period``,
    ``since`` and ``until``.

    Exit codes: 0 printed, 2 the budget configuration or its table
    cannot be read.
    """
    try:
        config = load_budget_config(project_root(), Path(get_settings().db_path))
        today = datetime.now(UTC).date()
        state = budget_state(config, on=today)
        today_usd = day_spend(config, today)
        rows = recent_spend(config, limit=RECENT_CALLS, on=today)
    except (BudgetRefusedError, ProviderConfigError) as exc:
        typer.echo(f"repoach: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    if as_json:
        document = {
            **state_json(state),
            "line": render_budget_line(state, warn_ratio=config.warn_ratio),
            "on_exhausted": config.on_exhausted,
            "db_path": str(config.db_path),
            "today_usd": str(today_usd.quantize(_CENT)),
            "recent": [
                {**row.model_dump(mode="json"), "cost_usd": str(row.cost_usd)} for row in rows
            ],
        }
        typer.echo(json.dumps(document, indent=2))
        return
    typer.echo(f"budget: {render_budget_line(state, warn_ratio=config.warn_ratio)}")
    typer.echo(f"on_exhausted: {config.on_exhausted}")
    typer.echo(f"today: {today_usd.quantize(_CENT)} USD")
    typer.echo(f"table: {config.db_path}")
    if not rows:
        typer.echo("recent: no metered call recorded")
        return
    typer.echo(f"recent: last {len(rows)} calls")
    for row in rows:
        typer.echo(
            f"  {row.day.isoformat()} {row.model} in {row.input} out {row.output} "
            f"cache_read {row.cache_read} cache_write {row.cache_write} "
            f"{row.cost_usd.quantize(_CENT)} USD"
        )


__all__ = ["budget"]
