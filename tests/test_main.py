import pytest

from marketpulse import main, market_data


@pytest.fixture
def snapshot(monkeypatch):
    closes = {"MSFT": [200.0, 220.0], "NVDA": [100.0, 150.0], "NASDAQ": [1000.0, 1050.0]}

    def fake_load_prices(tickers, period):
        prices = {
            ticker: [
                {"date": f"2026-09-0{day}", "ticker": ticker, "close": close}
                for day, close in enumerate(closes[ticker], start=1)
            ]
            for ticker in tickers
        }
        return prices, False

    monkeypatch.setattr(market_data, "load_prices", fake_load_prices)
    return main.build_market_snapshot()


def test_snapshot_compares_each_asset_with_the_benchmark(snapshot):
    assert [asset["ticker"] for asset in snapshot["assets"]] == ["MSFT", "NVDA", "NASDAQ"]
    assert [asset["performance"] for asset in snapshot["assets"]] == pytest.approx([10, 50, 5])
    relative = [asset["relative_performance"] for asset in snapshot["assets"]]
    assert relative == pytest.approx([5, 45, 0])


def test_print_snapshot_warns_about_the_saved_copy(snapshot, capsys):
    main.print_market_snapshot({**snapshot, "from_cache": True})
    assert "saved copy" in capsys.readouterr().out
