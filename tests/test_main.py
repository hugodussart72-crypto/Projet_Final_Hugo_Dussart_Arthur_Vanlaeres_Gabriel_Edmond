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


def test_snapshot_exposes_risk_metrics_for_each_asset(snapshot):
    for asset in snapshot["assets"]:
        # Two prices provide only one return, not enough for sample volatility.
        assert asset["volatility"] is None
        assert asset["sharpe"] is None


def test_print_snapshot_displays_risk_metrics(snapshot, capsys):
    snapshot["assets"][0].update(volatility=12.345, sharpe=1.234)
    main.print_market_snapshot(snapshot)
    output = capsys.readouterr().out
    assert "Volatility" in output
    assert "Sharpe" in output
    assert "12.35%" in output
    assert "1.23" in output
    assert "N/A" in output


def test_snapshot_calculates_risk_metrics(monkeypatch):
    def fake_load_prices(tickers, period):
        return {
            ticker: [
                {"date": f"2026-09-0{day}", "ticker": ticker, "close": close}
                for day, close in enumerate([100, 110, 99], start=1)
            ]
            for ticker in tickers
        }, False

    monkeypatch.setattr(market_data, "load_prices", fake_load_prices)
    snapshot = main.build_market_snapshot(period="1mo")
    for asset in snapshot["assets"]:
        assert asset["volatility"] == pytest.approx(224.4994432)
        assert asset["sharpe"] == pytest.approx(0.0)
