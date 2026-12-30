import pytest

from marketpulse import dashboard, main


def make_asset(ticker, role, closes, volatility=None, sharpe=None):
    asset = {
        "ticker": ticker,
        "name": ticker.title(),
        "role": role,
        "prices": [{"date": f"2026-09-0{i}", "close": c} for i, c in enumerate(closes, 1)],
        "performance": (closes[-1] / closes[0] - 1) * 100,
        "base_100": [
            {"date": f"2026-09-0{i}", "value": c / closes[0] * 100} for i, c in enumerate(closes, 1)
        ],
        "relative_performance": 0.0,
    }
    if volatility is not None:
        asset["volatility"] = volatility
        asset["sharpe"] = sharpe
    return asset


@pytest.fixture
def snapshot():
    """Fake data, no call to Yahoo."""
    return {
        "provider": "Yahoo Finance (remote)",
        "from_cache": False,
        "period": "1y",
        "first_date": "2026-09-01",
        "last_date": "2026-09-03",
        "assets": [
            make_asset("MSFT", "instrument", [100.0, 110.0, 99.0], volatility=224.5, sharpe=-0.0),
            make_asset("NVDA", "instrument", [50.0, 55.0, 60.0]),
            make_asset("NASDAQ", "benchmark", [1000.0, 1010.0, 1020.0]),
        ],
    }


def test_figure_has_one_line_per_asset_starting_at_100(snapshot):
    figure = dashboard.build_figure(snapshot)
    assert len(figure.data) == 3
    assert [trace.y[0] for trace in figure.data] == pytest.approx([100, 100, 100])
    assert figure.data[0].y[-1] == pytest.approx(99)


def test_cards_show_the_indicators(snapshot):
    cards = dashboard.build_cards(snapshot)
    assert len(cards) == 3
    msft_text = str(cards[0])
    assert "-1.00%" in msft_text
    assert "224.50 %" in msft_text


def test_cards_show_na_when_volatility_is_missing(snapshot):
    nvda_text = str(dashboard.build_cards(snapshot)[1])
    assert "Volatility : N/A" in nvda_text
    assert "Sharpe : N/A" in nvda_text


def test_message_when_prices_come_from_the_saved_copy(snapshot):
    assert "saved copy" in str(dashboard.build_source_message({**snapshot, "from_cache": True}))
    assert "saved copy" not in str(dashboard.build_source_message(snapshot))


def test_period_selector_reloads_the_snapshot(snapshot, monkeypatch):
    periods = []

    def fake_snapshot(period):
        periods.append(period)
        return snapshot

    monkeypatch.setattr(main, "build_market_snapshot", fake_snapshot)
    figure, message = dashboard.update_chart("3mo")
    assert periods == ["3mo"]
    assert len(figure.data) == 3
    assert message == ""


def test_period_selector_shows_an_error_without_data(monkeypatch):
    def no_data(period):
        raise ValueError("No common observation dates.")

    monkeypatch.setattr(main, "build_market_snapshot", no_data)
    figure, message = dashboard.update_chart("1mo")
    assert len(figure.data) == 0
    assert "No data for 1mo" in message
