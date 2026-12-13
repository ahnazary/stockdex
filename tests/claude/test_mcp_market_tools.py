"""Offline tests for the Digrin dividend and split tools."""

import pytest

from stockdex.claude_adapter import StockdexAdapter
from stockdex.exceptions import RateLimitError
from tests.claude.conftest import FakeTicker


@pytest.fixture
def provider():
    return FakeTicker("AAPL")


@pytest.fixture
def adapter(provider):
    return StockdexAdapter(ticker_factory=lambda **kw: provider)


def test_dividends_come_from_digrin(adapter):
    result = adapter.get_dividends("AAPL")
    assert result["ok"] and result["source"] == "digrin"
    assert result["parameters"] == {"limit": 20}


def test_dividends_rate_limit_is_reported():
    class Limited(FakeTicker):
        @property
        def digrin_dividend(self):
            raise RateLimitError("https://www.digrin.com/x", "60")

    adapter = StockdexAdapter(ticker_factory=lambda **kw: Limited("AAPL"))
    result = adapter.get_dividends("AAPL")
    assert result["error"]["code"] == "rate_limited"
    assert result["source"] == "digrin"


def test_dividends_reject_source_argument(adapter):
    with pytest.raises(TypeError):
        adapter.get_dividends("AAPL", source="digrin")


def test_splits(adapter):
    result = adapter.get_splits("AAPL")
    assert result["ok"] and result["source"] == "digrin"
    assert result["records"] == [
        {"split_date": "2020-08-31", "ratio": 4},
        {"split_date": "2014-06-09", "ratio": 7},
    ]
