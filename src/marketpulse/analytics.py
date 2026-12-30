"""MarketPulse analytics: pure functions for comparison and risk."""

from math import isclose, sqrt
from statistics import mean, stdev

TRADING_DAYS = 252


def index_by_date(prices):
    result = {}

    for price in prices:
        result[price["date"]] = price

    return result


def align_series(instrument_prices, benchmark_prices):

    instrument_by_date = index_by_date(instrument_prices)
    benchmark_by_date = index_by_date(benchmark_prices)

    common_dates = sorted(set(instrument_by_date) & set(benchmark_by_date))

    aligned_instrument = []
    aligned_benchmark = []

    for date in common_dates:
        aligned_instrument.append(instrument_by_date[date])
        aligned_benchmark.append(benchmark_by_date[date])

    return aligned_instrument, aligned_benchmark


def calculate_period_return(prices):

    if not prices:
        raise ValueError("Price series cannot be empty")

    first_close = float(prices[0]["close"])
    last_close = float(prices[-1]["close"])

    if first_close == 0:
        raise ValueError("First close cannot be zero")

    period_return = ((last_close / first_close) - 1.0) * 100.0

    return period_return


def calculate_base_100(prices):

    if not prices:
        raise ValueError("Price series cannot be empty")

    first_close = float(prices[0]["close"])

    if first_close == 0:
        raise ValueError("First close cannot be zero")

    base_100 = []

    for price in prices:
        current_close = float(price["close"])

        value = (current_close / first_close) * 100.0

        base_100.append({"date": price["date"], "ticker": price["ticker"], "value": value})

    return base_100


def calculate_relative_performance(instrument_return, benchmark_return):

    relative_performance = instrument_return - benchmark_return

    return relative_performance


def calculate_daily_returns(prices):
    """Return simple daily returns in percent from chronologically sorted closing prices."""
    returns = []

    for previous, current in zip(prices, prices[1:], strict=False):
        previous_close = float(previous["close"])
        current_close = float(current["close"])

        if previous_close == 0:
            raise ValueError("Previous close cannot be zero")

        returns.append((current_close - previous_close) / previous_close * 100.0)

    return returns


def calculate_annual_volatility(prices):
    """Return annualised sample volatility (%) or None for fewer than two returns."""
    returns = calculate_daily_returns(prices)

    if len(returns) < 2:
        return None

    volatility = stdev(returns) * sqrt(TRADING_DAYS)
    return 0.0 if isclose(volatility, 0.0, abs_tol=1e-12) else volatility


def calculate_sharpe_ratio(prices, risk_free_rate=0):
    """Return annualised arithmetic excess return / volatility, or None if undefined.

    risk_free_rate is an annual percentage (3 means 3%).
    """
    volatility = calculate_annual_volatility(prices)

    if volatility is None or volatility == 0:
        return None

    annual_return = mean(calculate_daily_returns(prices)) * TRADING_DAYS
    return (annual_return - risk_free_rate) / volatility
