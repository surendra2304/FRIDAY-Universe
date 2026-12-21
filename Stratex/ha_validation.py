"""Reproduce the fixed FU-X103 research comparison without touching a venue."""
import argparse
import json

import pandas as pd

import strategy_ha_trend_one_candle_4h as one
import strategy_ha_trend_two_candle_4h as two
from demo_validation import _scenarios
from monthly_replay import original_history
from stratex_paper_lab import Bracket, evaluate_candidate


def prepare(frame, variant, filtered):
    """Precompute the causal registered indicators, including the 260-bar warmup."""
    module = {"one": one, "two": two}[variant]
    buy, sell = module.signal_masks(frame)
    atr = module.atr14(frame, module.ATR_PERIOD)
    change = frame.close.diff(180)
    signals = {}
    for i in range(module.WARMUP_BARS, len(frame)):
        direction = 1 if buy.iloc[i] else -1 if sell.iloc[i] else 0
        if not direction or (filtered and not direction * change.iloc[i] > 0):
            continue
        signals[i] = Bracket("BUY" if direction == 1 else "SELL",
                             float(atr.iloc[i] * module.SL_ATR),
                             float(atr.iloc[i] * module.TP_ATR))
    return signals


def rejection_reasons(result):
    reasons = []
    if result["trade_count"] < 50:
        reasons.append("sample")
    if not result["net_pnl"] > 0:
        reasons.append("net")
    if not (result["profit_factor"] or 0) >= 1.1:
        reasons.append("profit_factor")
    if not result["max_drawdown_pct"] <= 5:
        reasons.append("drawdown")
    return reasons


def study(root, period):
    for symbol in ("BTCUSDT", "ETHUSDT", "SOLUSDT"):
        data = original_history(root, symbol)
        grid = pd.date_range("2024-01-01", "2026-12-01", inclusive="left", freq="4h", tz="UTC")
        if not pd.DatetimeIndex(data.timestamp).equals(grid):
            raise ValueError("Unexpected study coverage")
        split = grid.get_loc("2026-01-01 00:00:00+00:00")
        if period == "development":
            data = data.iloc[:split]
            start = 260
        elif period == "evaluation":
            # Carry indicators only. The first possible fill is at the split.
            start = split - 1
        else:
            raise ValueError("Unknown period")
        for variant in ("one", "two"):
            for filtered in (False, True):
                signals = prepare(data, variant, filtered)
                for name, costs in _scenarios().items():
                    result = evaluate_candidate(
                        data, "ha_" + variant, signal_fn=lambda h: signals.get(h.index[-1]),
                        cost_engine=costs, risk_fraction=.001, evaluation_start=start,
                        funding_debit_multiplier=2 if name == "stress" else 1,
                    )
                    trades = result.pop("trades")
                    for key in ("gross_pnl", "fees", "slippage", "spread"):
                        result[key] = sum(t[key] for t in trades)
                    yield dict(period=period, symbol=symbol, variant=variant, filtered=filtered,
                               scenario=name, failures=rejection_reasons(result), **result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("period", choices=("development", "evaluation"))
    args = parser.parse_args()
    print(json.dumps(list(study(args.archive, args.period)), allow_nan=False, indent=2))
