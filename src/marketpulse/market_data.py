"""Load aligned price histories for the instruments and their benchmark."""

import json
from pathlib import Path

from marketpulse.providers import yahoo_provider

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
INSTRUMENTS_PATH = DATA_DIR / "instruments.json"
CACHE_DIR = DATA_DIR / "raw"  # ignored by Git


def load_assets():
    """Return the instruments, then the benchmark, each with its role."""
    config = json.loads(INSTRUMENTS_PATH.read_text(encoding="utf-8"))
    assets = [{**instrument, "role": "instrument"} for instrument in config["instruments"]]
    return [*assets, {**config["benchmark"], "role": "benchmark"}]


def align_prices(prices_by_ticker):
    """Keep only the dates that every ticker has, in chronological order."""
    rows_by_date = {
        ticker: {row["date"]: row for row in rows} for ticker, rows in prices_by_ticker.items()
    }
    common_dates = sorted(set.intersection(*(set(rows) for rows in rows_by_date.values())))
    if not common_dates:
        raise ValueError("No common observation dates.")

    return {ticker: [rows[date] for date in common_dates] for ticker, rows in rows_by_date.items()}


def load_prices(tickers, period="1y"):
    """Return (prices by ticker, from_cache).

    Every successful download is saved, and that copy is used when Yahoo fails.
    """
    for ticker in tickers:
        yahoo_provider.get_yahoo_symbol(ticker)  # an unknown ticker must not use the copy

    cache_path = CACHE_DIR / f"{'_'.join(tickers)}_{period}.json"
    try:
        prices = {
            ticker: yahoo_provider.fetch_canonical_prices(ticker, period) for ticker in tickers
        }
    except Exception:
        if not cache_path.exists():
            raise
        return json.loads(cache_path.read_text(encoding="utf-8")), True

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(prices), encoding="utf-8")
    return prices, False
