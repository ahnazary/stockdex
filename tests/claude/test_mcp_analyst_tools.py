"""Offline tests for the Nasdaq analyst estimates MCP tool."""

import pytest

from stockdex.claude_adapter import NASDAQ_DATASETS, StockdexAdapter
from tests.claude.conftest import FakeTicker


@pytest.fixture
def adapter():
    return StockdexAdapter(ticker_factory=FakeTicker)


def test_default_is_nasdaq_earnings_surprise(adapter):
    result = adapter.get_analyst_estimates("AAPL")
    assert result["ok"]
    assert result["source"] == "nasdaq"
    assert result["parameters"]["dataset"] == "earnings_surprise"
    assert result["records"][0] == {
        "fiscal_period_end": "Jun 2026",
        "date_reported": "2026-07-30",
        "eps_actual": 2.02,
        "eps_consensus": 1.89,
        "surprise_pct": 6.88,
    }


@pytest.mark.parametrize("dataset", ["estimates", "recommendations", "nope"])
def test_unknown_dataset_is_rejected(adapter, dataset):
    result = adapter.get_analyst_estimates("AAPL", dataset=dataset)
    assert result["error"]["code"] == "invalid_input"
    assert result["source"] == "nasdaq"


def test_analyst_tool_schema():
    pytest.importorskip("mcp")
    import anyio

    from stockdex.claude_mcp import create_server

    tools = {t.name: t for t in anyio.run(create_server(adapter=None).list_tools)}
    estimates = tools["get_analyst_estimates"].input_schema["properties"]["dataset"]
    assert set(estimates["enum"]) == set(NASDAQ_DATASETS)
