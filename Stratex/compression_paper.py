"""Fixed 4-hour compression study. Offline only, excluded from automatic selection."""
from paper_signals import Signal
from stratex_paper_lab import evaluate_candidate


def breakout(history):
    """After a quiet day, enter on a high-volume two-day range break."""
    if len(history) < 61:
        return None
    row = history.iloc[-1]
    if not (0 < row.short_range <= .75 * row.normal_range
            and row.volume >= 1.5 * row.base_volume > 0):
        return None
    distance = 2 * row.normal_range
    if row.close > row.ceiling:
        return Signal("BUY", row.close - distance, row.close + 3 * distance)
    if row.close < row.floor and row.close > 3 * distance:
        return Signal("SELL", row.close + distance, row.close - 3 * distance)
    return None


def features(frame):
    # Never include the breakout bar in its own thresholds.
    prior_range = (frame.high - frame.low).shift()
    return frame.assign(
        short_range=prior_range.rolling(6).mean(),
        normal_range=prior_range.rolling(60).mean(),
        base_volume=frame.volume.shift().rolling(60).median(),
        ceiling=frame.high.shift().rolling(12).max(),
        floor=frame.low.shift().rolling(12).min(),
    )


def study(frame, costs):
    if "funding_per_unit" not in frame:
        raise ValueError("settled funding data required")
    return evaluate_candidate(features(frame), "compression_paper", signal_fn=breakout,
                              risk_fraction=.0025, cost_engine=costs, evaluation_start=150)


def replay_year(directory, year, symbol):
    from pathlib import Path
    from demo_validation import _scenarios
    from funding_replay import load_archive

    if year not in (2024, 2025, 2026):
        raise ValueError("no pinned archives for year")
    manifest = None if year == 2026 else Path(__file__).with_name(f"compression_{year}.json")
    frame = load_archive(directory, symbol, manifest)
    results = {}
    for name, engine in _scenarios().items():
        result = study(frame, engine)
        trades = result.pop("trades")
        for key in ("gross_pnl", "fees", "spread", "slippage"):
            result[key] = sum(trade[key] for trade in trades)
        results[name] = result
    return results


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory")
    parser.add_argument("year", type=int, choices=[2024, 2025, 2026])
    args = parser.parse_args()
    print(json.dumps({pair: replay_year(args.directory, args.year, pair)
                      for pair in ("BTCUSDT", "ETHUSDT", "SOLUSDT")}, indent=2))
