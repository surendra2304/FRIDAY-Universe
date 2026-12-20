"""FU-X82. Offline only. Run python reversal_replay.py ARCHIVE_ROOT."""
import argparse
import json
from pathlib import Path

from demo_validation import _scenarios
from funding_replay import load_archive
from paper_signals import Signal
from stratex_paper_lab import evaluate_candidate


def reversal(history):
    """Fade a single failed break of the preceding 24 completed four-hour bars."""
    if len(history) < 25:
        return None
    prior = history.iloc[-25:-1]
    floor, ceiling = prior.low.min(), prior.high.max()
    bar = history.iloc[-1]
    if not floor < bar.close < ceiling:
        return None
    below, above = bar.low < floor, bar.high > ceiling
    if below == above:
        return None
    stop = bar.low if below else bar.high
    target = bar.close + 2 * (bar.close - stop)
    if min(stop, target) > 0:
        return Signal("BUY" if below else "SELL", float(stop), float(target))


def replay(root, *, name="failed_range", signal=reversal, risk=.005):
    for year in (2024, 2025, 2026):
        manifest = Path(__file__).with_name(f"compression_{year}.json") if year < 2026 else None
        for symbol in ("BTCUSDT", "ETHUSDT", "SOLUSDT"):
            data = load_archive(root, symbol, manifest)
            for scenario, costs in _scenarios().items():
                stats = evaluate_candidate(
                    data, name, signal_fn=signal, evaluation_start=150,
                    risk_fraction=risk, cost_engine=costs,
                )
                trades = stats.pop("trades")
                for field in ("gross_pnl", "fees", "slippage", "spread"):
                    stats[field] = sum(t[field] for t in trades)
                yield dict(year=year, symbol=symbol, bars=len(data), scenario=scenario, **stats)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive_root", type=Path)
    print(json.dumps(list(replay(parser.parse_args().archive_root)), allow_nan=False, indent=2))
