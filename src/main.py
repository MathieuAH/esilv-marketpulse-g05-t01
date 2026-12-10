
from pathlib import Path
import csv
import json

from analytics import (
    align_series,
    calculate_period_return,
    calculate_base_100,
    calculate_relative_performance,
)

DATA_DIR = Path("data/sample")

LOOKBACK_LABEL = "1 month"
INTERVAL_LABEL = "Daily"


def load_instruments():
    with open(DATA_DIR / "instruments.json", encoding="utf-8") as file:
        return json.load(file)


def load_prices():
    with open(DATA_DIR / "prices.csv", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def filter_prices(prices, ticker):
    return [row for row in prices if row["ticker"] == ticker]


def main():
    instruments = load_instruments()
    prices = load_prices()

    instrument = instruments["instrument"]
    benchmark = instruments["benchmark"]

    instrument_prices = filter_prices(prices, instrument["ticker"])
    benchmark_prices = filter_prices(prices, benchmark["ticker"])

    # Align both series on common dates
    instrument_prices, benchmark_prices = align_series(
        instrument_prices, benchmark_prices
    )

    if not instrument_prices:
        raise ValueError("No common dates between instrument and benchmark.")

    instrument_latest = instrument_prices[-1]
    benchmark_latest = benchmark_prices[-1]

    # Calculate performance metrics
    instrument_return = calculate_period_return(instrument_prices)
    benchmark_return = calculate_period_return(benchmark_prices)

    relative_performance = calculate_relative_performance(
        instrument_return, benchmark_return
    )

    # Calculate Base 100 series
    instrument_base_100 = calculate_base_100(instrument_prices)
    benchmark_base_100 = calculate_base_100(benchmark_prices)

    print("=== MarketPulse ===")
    print()

    print("Instrument")
    print(f"{instrument['ticker']} - {instrument['name']}")
    print(f"Last price: {instrument_latest['close']} {instrument['currency']}")
    print(f"Period return: {instrument_return:.2f}%")
    print()

    print("Benchmark")
    print(f"{benchmark['ticker']} - {benchmark['name']}")
    print(f"Last level: {benchmark_latest['close']}")
    print(f"Period return: {benchmark_return:.2f}%")
    print()

    print("Relative Performance")
    print(f"Outperformance / Underperformance: {relative_performance:+.2f} pts")
    print()

    print(f"Period: {LOOKBACK_LABEL}")
    print(f"Interval: {INTERVAL_LABEL}")
    print()

    print("Observations")
    print(f"{instrument['ticker']}: {len(instrument_prices)}")
    print(f"{benchmark['ticker']}: {len(benchmark_prices)}")
    print()

    print("Base 100")
    print(f"{instrument['ticker']}: {len(instrument_base_100)} observations")
    print(f"{benchmark['ticker']}: {len(benchmark_base_100)} observations")


if __name__ == "__main__":
    main()
