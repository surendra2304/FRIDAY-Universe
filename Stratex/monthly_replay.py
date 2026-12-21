"""Offline UTC daily check against a 30-day channel on verified four-hour bars."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from demo_validation import _scenarios
from funding_replay import UnsupportedFundingInterval, load_archive
from stratex_paper_lab import evaluate_candidate

from paper_signals import Signal
from reversal_replay import replay


def monthly_break(history):
    if len(history) < 181:
        return None
    bar = history.iloc[-1]
    # Pinned Binance timestamps mark bar opens. Only the 20:00 UTC bar
    # completes the UTC day. The next open is the first eligible fill.
    if bar.timestamp.tz_convert("UTC").hour != 20:
        return None
    prior = history.iloc[-181:-1]
    if bar.close > prior.high.max():
        direction = 1
    elif bar.close < prior.low.min():
        direction = -1
    else:
        return None
    # Exclude the breakout candle from both range and volatility.
    high = prior.high.to_numpy()[-24:]
    low = prior.low.to_numpy()[-24:]
    prev = prior.close.to_numpy()[-25:-1]
    distance = 4 * np.mean(np.maximum(high, prev) - np.minimum(low, prev))
    stop = float(bar.close - direction * distance)
    target = float(bar.close + direction * 3 * distance)
    if distance > 0 and min(stop, target) > 0:
        return Signal("BUY" if direction == 1 else "SELL", stop, target)


def earlier_history(root, symbol):
    """Separate pre-2024 historical check. No overlap with the original study."""
    data = load_archive(root, symbol, Path(__file__).with_name("earlier.json"))
    expected = pd.date_range("2022-01-01", "2024-01-01", freq="4h", tz="UTC", inclusive="left")
    if not pd.DatetimeIndex(data.timestamp).equals(expected):
        raise ValueError("Incomplete or shifted 2022–2023 archive")
    return data


def original_history(root, symbol):
    chunks = [load_archive(root, symbol, Path(__file__).with_name(f"compression_{y}.json"))
              for y in (2024, 2025)]
    chunks.append(load_archive(root, symbol))
    data = pd.concat(chunks, ignore_index=True)
    if not data.timestamp.diff().iloc[1:].eq(pd.Timedelta(hours=4)).all():
        raise ValueError("Non-contiguous archive")
    return data


def continuous(root, *, reserve_bps=0., debit_multiplier=1., audit=False, funding_stop=False,
               history=original_history):
    """One warmup, no forced year-end liquidation or equity reset."""
    for symbol in ("BTCUSDT", "ETHUSDT", "SOLUSDT"):
        try:
            data = history(root, symbol)
        except UnsupportedFundingInterval as exc:
            if history is not earlier_history:
                raise
            yield dict(symbol=symbol, evidence_status="UNSUPPORTED", reason=str(exc),
                       funding_debit_multiplier=debit_multiplier)
            continue
        for name, costs in _scenarios().items():
            result = evaluate_candidate(data, "monthly_break", signal_fn=monthly_break,
                                        evaluation_start=150, risk_fraction=.0025, cost_engine=costs,
                                        funding_reserve_bps=reserve_bps,
                                        funding_debit_multiplier=debit_multiplier, funding_stop=funding_stop)
            trades = result.pop("trades")
            for key in ("gross_pnl", "fees", "slippage", "spread"):
                result[key] = sum(t[key] for t in trades)
            if audit:
                result["overruns_without_funding"] = sum(
                    -t["net_pnl"] - t["funding_cost"] > t["risk_budget"] + 1e-8
                    for t in trades
                )
                result["funding_reserve_bps"] = reserve_bps
                result["funding_debit_multiplier"] = debit_multiplier
            yield dict(symbol=symbol, scenario=name, bars=len(data), **result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive_root", type=Path)
    root = parser.parse_args().archive_root
    rows = replay(root, name="monthly_break", signal=monthly_break, risk=.0025)
    print(json.dumps(dict(annual=list(rows), continuous=list(continuous(root))),
                     allow_nan=False, indent=2))
