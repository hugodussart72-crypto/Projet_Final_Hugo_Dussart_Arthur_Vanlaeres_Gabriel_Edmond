import pytest

from marketpulse import market_data
from marketpulse.providers import yahoo_provider


def make_rows(ticker, *dates):
    return [{"date": date, "ticker": ticker, "close": 100.0} for date in dates]


@pytest.fixture
def cache_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(market_data, "CACHE_DIR", tmp_path)
    return tmp_path


def fail_download(ticker, period):
    raise ConnectionError("Yahoo is unavailable")


def test_load_assets_has_two_instruments_then_the_benchmark():
    roles = [asset["role"] for asset in market_data.load_assets()]
    assert roles == ["instrument", "instrument", "benchmark"]


def test_every_configured_asset_has_a_yahoo_symbol():
    for asset in market_data.load_assets():
        assert yahoo_provider.get_yahoo_symbol(asset["ticker"])


def test_align_prices_keeps_sorted_common_dates():
    aligned = market_data.align_prices(
        {
            "MSFT": make_rows("MSFT", "2026-09-03", "2026-09-01", "2026-09-02"),
            "NVDA": make_rows("NVDA", "2026-09-01", "2026-09-03", "2026-09-04"),
        }
    )
    for rows in aligned.values():
        assert [row["date"] for row in rows] == ["2026-09-01", "2026-09-03"]


def test_align_prices_without_common_date_raises_value_error():
    with pytest.raises(ValueError, match="No common observation dates"):
        market_data.align_prices(
            {"MSFT": make_rows("MSFT", "2026-09-01"), "NVDA": make_rows("NVDA", "2026-09-02")}
        )


def test_load_prices_uses_the_saved_copy_when_yahoo_fails(cache_dir, monkeypatch):
    rows = make_rows("MSFT", "2026-09-01")
    monkeypatch.setattr(yahoo_provider, "fetch_canonical_prices", lambda ticker, period: rows)
    assert market_data.load_prices(["MSFT"]) == ({"MSFT": rows}, False)

    monkeypatch.setattr(yahoo_provider, "fetch_canonical_prices", fail_download)
    assert market_data.load_prices(["MSFT"]) == ({"MSFT": rows}, True)


def test_load_prices_without_saved_copy_raises_the_error(cache_dir, monkeypatch):
    monkeypatch.setattr(yahoo_provider, "fetch_canonical_prices", fail_download)
    with pytest.raises(ConnectionError):
        market_data.load_prices(["MSFT"])
