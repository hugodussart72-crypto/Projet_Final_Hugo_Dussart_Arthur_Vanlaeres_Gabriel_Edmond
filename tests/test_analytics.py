import pytest

from marketpulse.analytics import (
    align_series,
    calculate_base_100,
    calculate_period_return,
    calculate_relative_performance,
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
