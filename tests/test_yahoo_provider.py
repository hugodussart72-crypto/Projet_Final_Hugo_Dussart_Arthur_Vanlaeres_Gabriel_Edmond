import pandas as pd
import pytest

from marketpulse.providers import yahoo_provider


@pytest.fixture
def fake_history(monkeypatch):
    """Replace the Yahoo call, so that the tests never need the network."""

    def install(history):
        class FakeTicker:
            def __init__(self, symbol):
                self.symbol = symbol

            def history(self, **_options):
                return history

        monkeypatch.setattr(yahoo_provider.yf, "Ticker", FakeTicker)

    return install


def test_get_yahoo_symbol_maps_the_benchmark():
    assert yahoo_provider.get_yahoo_symbol("SP500") == "^GSPC"


def test_get_yahoo_symbol_unknown_ticker_raises_key_error():
    with pytest.raises(KeyError):
        yahoo_provider.get_yahoo_symbol("UNKNOWN")


@pytest.mark.parametrize(
    ("value", "expected"),
    [(1500.0, 1500), (0, 0), (None, 0), (float("nan"), 0)],
)
def test_to_volume_returns_an_integer(value, expected):
    assert yahoo_provider.to_volume(value) == expected


def test_fetch_canonical_prices_normalizes_the_rows(fake_history):
    fake_history(
        pd.DataFrame(
            {"Open": [249.2], "High": [251.5], "Low": [248.0], "Close": [250.0], "Volume": [38.0]},
            index=pd.to_datetime(["2026-09-01"]),
        )
    )
    assert yahoo_provider.fetch_canonical_prices("AAPL") == [
        {
            "date": "2026-09-01",
            "ticker": "AAPL",
            "open": 249.2,
            "high": 251.5,
            "low": 248.0,
            "close": 250.0,
            "volume": 38,
        }
    ]


def test_fetch_yahoo_prices_without_data_raises_value_error(fake_history):
    fake_history(pd.DataFrame())
    with pytest.raises(ValueError, match="No Yahoo Finance data"):
        yahoo_provider.fetch_yahoo_prices("AAPL", "AAPL")


def test_fetch_yahoo_prices_skips_a_session_without_close(fake_history):
    fake_history(
        pd.DataFrame(
            {"Open": [1, 2], "High": [1, 2], "Low": [1, 2], "Close": [1, None], "Volume": [1, 2]},
            index=pd.to_datetime(["2026-09-01", "2026-09-02"]),
        )
    )
    rows = yahoo_provider.fetch_yahoo_prices("AAPL", "AAPL")
    assert [row["date"] for row in rows] == ["2026-09-01"]
