"""Build and display the MarketPulse comparison."""

from marketpulse import analytics, market_data
from marketpulse.providers import yahoo_provider


def build_market_snapshot(period="1y"):
    """Return everything that the terminal and the dashboard display.

    "assets" holds the instruments, then the benchmark. Prices are aligned on common dates.
    """
    assets = market_data.load_assets()
    prices, from_cache = market_data.load_prices([asset["ticker"] for asset in assets], period)
    prices = market_data.align_prices(prices)

    for asset in assets:
        asset["prices"] = prices[asset["ticker"]]
        asset["performance"] = analytics.calculate_period_return(asset["prices"])
        asset["base_100"] = analytics.calculate_base_100(asset["prices"])
        asset["volatility"] = analytics.calculate_annual_volatility(asset["prices"])
        asset["sharpe"] = analytics.calculate_sharpe_ratio(asset["prices"])

    benchmark_performance = assets[-1]["performance"]
    for asset in assets:
        asset["relative_performance"] = analytics.calculate_relative_performance(
            asset["performance"], benchmark_performance
        )

    return {
        "provider": yahoo_provider.PROVIDER_LABEL,
        "from_cache": from_cache,
        "period": period,
        "first_date": assets[0]["prices"][0]["date"],
        "last_date": assets[0]["prices"][-1]["date"],
        "assets": assets,
    }


def print_market_snapshot(snapshot):
    """Display the comparison in the terminal."""
    source = snapshot["provider"]
    if snapshot["from_cache"]:
        source += " - saved copy, Yahoo is unavailable"

    print("=== MarketPulse ===")
    print(f"Source : {source}")
    print(f"Period : {snapshot['first_date']} to {snapshot['last_date']}")
    print()
    print(
        f"{'Asset':<8}{'Last close':>14}{'Performance':>14}{'vs benchmark':>16}"
        f"{'Volatility':>14}{'Sharpe':>10}"
    )
    for asset in snapshot["assets"]:
        volatility = asset["volatility"]
        sharpe = asset["sharpe"]
        volatility_text = "N/A" if volatility is None else f"{volatility:.2f}%"
        sharpe_text = "N/A" if sharpe is None else f"{sharpe:.2f}"
        print(
            f"{asset['ticker']:<8}{asset['prices'][-1]['close']:>14,.2f}"
            f"{asset['performance']:>+13.2f}%{asset['relative_performance']:>+13.2f} pp"
            f"{volatility_text:>14}{sharpe_text:>10}"
        )


def main():
    print_market_snapshot(build_market_snapshot())


if __name__ == "__main__":
    main()
