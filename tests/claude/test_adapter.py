import json

import numpy as np
import pandas as pd
import pytest
from curl_cffi.requests.exceptions import RequestException

from stockdex.claude_adapter import (
    _PROVIDER_LOCK,
    MACROTRENDS_DEFAULT_METRICS,
    STATEMENTS,
    _scalar,
    encode_json,
)
from stockdex.exceptions import (
    LayoutChangedError,
    NoDataError,
    ProviderBlockedError,
    RateLimitError,
)


def test_default_metrics_cover_every_statement():
    assert set(MACROTRENDS_DEFAULT_METRICS) == set(STATEMENTS)


def test_prices(adapter, provider):
    result = adapter.get_prices("aapl", limit=1)
    assert result["ok"]
    assert result["ticker"] == "AAPL"
    assert result["source"] == "digrin"
    assert provider.calls == [{"digrin": "price"}]
    assert result["records"][0] == {
        "month": "2026-09",
        "adjusted_price": 255.46,
        "price": 255.46,
    }
    assert result["total_rows"] == 2
    assert result["returned_rows"] == 1
    assert result["truncated"]
    assert json.loads(encode_json(result)) == result


@pytest.mark.parametrize(
    "symbol",
    [
        "https://example.com",
        "../AAPL",
        "AAPL;id",
        "AAPL\n",
        "A" * 21,
        "",
        None,
        "AAPL?x=1",
        "AAPL/TEST",
        "ß",
        "^",
        "^^GSPC",
        "GC==F",
        "AAPL^",
        "=X",
    ],
)
def test_reject_symbols_before_network(adapter, provider, symbol):
    result = adapter.get_prices(symbol)
    assert result["error"]["code"] == "invalid_input"
    assert provider.calls == []


@pytest.mark.parametrize(
    "symbol", ["BRK-B", "BMW.DE", "7203.T", "^GSPC", "GC=F", "EURUSD=X", "^n225"]
)
def test_exchange_symbols(adapter, symbol):
    assert adapter.get_prices(symbol)["ok"]


@pytest.mark.parametrize("limit", [0, 501, -1, True, 1.5, "20"])
def test_reject_limit(adapter, provider, limit):
    assert adapter.get_prices("AAPL", limit=limit)["error"]["code"] == "invalid_input"
    assert provider.calls == []


def test_dividends(adapter):
    result = adapter.get_dividends("AAPL")
    assert result["ok"] and result["source"] == "digrin"
    assert result["records"][0]["amount"] == 0.26
    assert result["records"][0]["currency"] == "USD"
    assert result["records"][1]["amount"] is None
    assert result["records"][1]["payable_date"] is None
    assert result["warnings"]


@pytest.mark.parametrize("value", [np.nan, np.inf, -np.inf, pd.NaT, pd.NA, None])
def test_missing_values(value):
    assert _scalar(value) is None


def _replace_property(monkeypatch, provider, name, getter):
    # FakeTicker exposes provider data as properties, like the real Ticker.
    monkeypatch.setattr(type(provider), name, property(getter))


@pytest.mark.parametrize(
    "error,code",
    [
        (RateLimitError("https://private/secret", "5"), "rate_limited"),
        (ProviderBlockedError("https://private/secret", 403), "provider_blocked"),
        (LayoutChangedError("Finviz", "secret"), "layout_changed"),
        (NoDataError(), "no_data"),
        (RequestException("secret"), "network_error"),
        (KeyError("secret"), "provider_schema_error"),
        (RuntimeError("secret"), "provider_error"),
    ],
)
def test_errors_are_sanitized(adapter, provider, monkeypatch, error, code):
    def fail(self):
        raise error

    _replace_property(monkeypatch, provider, "digrin_price", fail)
    result = adapter.get_prices("AAPL")
    assert not result["ok"] and result["error"]["code"] == code
    assert "secret" not in encode_json(result)
    assert result["records"] == []
    assert not _PROVIDER_LOCK.locked()


def test_busy_does_not_call_provider(adapter, provider):
    with _PROVIDER_LOCK:
        assert adapter.get_prices("AAPL")["error"]["code"] == "busy"
    assert not provider.calls


def test_empty_data(adapter, provider, monkeypatch):
    _replace_property(
        monkeypatch, provider, "digrin_price", lambda self: pd.DataFrame()
    )
    assert adapter.get_prices("AAPL")["error"]["code"] == "no_data"


def test_byte_budget(adapter, provider, monkeypatch):
    large = pd.DataFrame(
        {
            "Ex-dividend date": ["2025-01-02", "2026-01-02"],
            "Payable date": ["2025-01-10", "2026-01-10"],
            "Dividend amount (change)": ["x" * 150_000, "y" * 150_000],
        }
    )
    _replace_property(monkeypatch, provider, "digrin_dividend", lambda self: large)
    result = adapter.get_dividends("AAPL")
    assert result["ok"] and result["truncated"]
    assert result["returned_rows"] == 1
    assert len(encode_json(result).encode()) <= 256 * 1024


def test_caller_parameters_are_not_mutated(adapter):
    parameters = {
        "statement": "income_statement",
        "frequency": "annual",
        "start_date": None,
        "end_date": None,
        "metrics": None,
        "limit": 5,
    }
    original = dict(parameters)
    result = adapter._request("financial_statement", "AAPL", parameters)
    assert result["parameters"]["metrics"] == (
        MACROTRENDS_DEFAULT_METRICS["income_statement"]
    )
    assert parameters == original
