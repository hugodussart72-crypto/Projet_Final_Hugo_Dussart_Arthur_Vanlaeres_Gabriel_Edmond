import pytest

from marketpulse.analytics import (
    align_series,
    calculate_annual_volatility,
    calculate_base_100,
    calculate_daily_returns,
    calculate_period_return,
    calculate_relative_performance,
    calculate_sharpe_ratio,
)


@pytest.fixture
def prices():
    """Three sessions whose returns are easy to check by hand."""
    return [
        {"date": "2026-09-01", "ticker": "AAPL", "close": 200.0},
        {"date": "2026-09-02", "ticker": "AAPL", "close": 210.0},
        {"date": "2026-09-03", "ticker": "AAPL", "close": 189.0},
    ]


def test_calculate_relative_performance_nominal():
    assert calculate_relative_performance(5.0, 3.0) == 2.0


def test_calculate_period_return_known_value(prices):
    # (189 / 200 - 1) * 100 = -5.5
    assert calculate_period_return(prices) == pytest.approx(-5.5)


def test_calculate_base_100_known_values(prices):
    values = [row["value"] for row in calculate_base_100(prices)]
    assert values == pytest.approx([100.0, 105.0, 94.5])


def test_calculate_period_return_single_price_is_zero(prices):
    assert calculate_period_return(prices[:1]) == 0.0


def test_align_series_without_common_date_is_empty(prices):
    assert align_series(prices[:1], prices[1:]) == ([], [])


@pytest.mark.parametrize("function", [calculate_period_return, calculate_base_100])
@pytest.mark.parametrize(
    ("invalid_prices", "message"),
    [
        ([], "cannot be empty"),
        ([{"date": "2026-09-01", "ticker": "AAPL", "close": 0}], "cannot be zero"),
    ],
)
def test_invalid_prices_raise_value_error(function, invalid_prices, message):
    with pytest.raises(ValueError, match=message):
        function(invalid_prices)


def test_calculate_daily_returns_known_values(prices):
    assert calculate_daily_returns(prices) == pytest.approx([5.0, -10.0])


def test_calculate_annual_volatility_known_value():
    prices = [{"close": close} for close in [100, 110, 99]]
    # Daily returns: +10%, -10%. Sample variance: 200. Annual variance: 50400.
    assert calculate_annual_volatility(prices) == pytest.approx(224.4994432)


def test_calculate_sharpe_ratio_known_value(prices):
    # Daily mean: -2.5%; sample variance: 112.5; annual volatility: sqrt(28350).
    assert calculate_sharpe_ratio(prices) == pytest.approx(-630 / (28350**0.5))
    assert calculate_sharpe_ratio(prices, risk_free_rate=3) == pytest.approx(-633 / (28350**0.5))


@pytest.mark.parametrize("number_of_prices", [0, 1, 2])
def test_risk_metrics_with_too_few_prices(prices, number_of_prices):
    short_prices = prices[:number_of_prices]
    assert len(calculate_daily_returns(short_prices)) == max(0, number_of_prices - 1)
    assert calculate_annual_volatility(short_prices) is None
    assert calculate_sharpe_ratio(short_prices) is None


@pytest.mark.parametrize("closes", [[100, 100, 100], [100, 110, 121]])
def test_zero_volatility_has_no_sharpe(closes):
    prices = [{"close": close} for close in closes]
    assert calculate_annual_volatility(prices) == 0.0
    assert calculate_sharpe_ratio(prices) is None


def test_daily_returns_reject_zero_previous_close():
    with pytest.raises(ValueError, match="cannot be zero"):
        calculate_daily_returns([{"close": 0}, {"close": 100}])
