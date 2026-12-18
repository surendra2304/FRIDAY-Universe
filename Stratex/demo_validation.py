"""Offline expanding-window strategy and position risk selection for the paper lab."""
import argparse
import json
import math
from pathlib import Path

import numpy as np

from stratex_paper_lab import (
    STRATEGIES, CostEngine, _load_verified_candles, evaluate_candidate, paper_cost_report,
)

RISK_GRID = (0.005, 0.01)
MAX_DRAWDOWN_PCT = 5
MIN_TRADES = 5
# Failed the FU-X61 historical replay. Retain only for explicit research.
REPLAY_ONLY = frozenset({"compression_break"})


def _scenarios():
    base = CostEngine.get_binance_taker_config()
    return {
        "taker": base,
        "stress": CostEngine(base.entry_fee, base.exit_fee, base.entry_slip * 3,
                             base.exit_slip * 3, base.spread * 3),
    }


def _score(frame, start, strategy, risk, costs):
    result = evaluate_candidate(frame, strategy, evaluation_start=start,
                                risk_fraction=risk, cost_engine=costs)
    trades = result.pop("trades")
    for key in ("fees", "slippage", "spread", "gross_pnl"):
        result[key] = sum(t[key] for t in trades)
    failures = []
    if not all(math.isfinite(v) for v in result.values() if isinstance(v, (float, int))):
        failures.append("nonfinite")
    if result["over_budget_trades"]:
        failures.append("budget_overrun")
    if result["trade_count"] < MIN_TRADES:
        failures.append("insufficient_trades")
    if result["max_drawdown_pct"] > MAX_DRAWDOWN_PCT:
        failures.append("drawdown")
    if result["net_pnl"] <= 0:
        failures.append("nonpositive_net")
    result["failures"] = failures
    return result


def validate(frame, *, test_bars, holdout_bars, folds=3):
    """Use half-open row ranges. Every scored segment starts flat with fresh equity."""
    if any(type(n) is not int or n < 2 for n in (test_bars, holdout_bars, folds)):
        raise ValueError("window sizes and fold count must be integers >= 2")
    cutoff = len(frame) - holdout_bars
    first = cutoff - folds * test_bars
    if first < 256:
        raise ValueError("need at least 256 initial training bars before tests and holdout")
    ts = frame.timestamp
    if ts.isna().any() or not ts.is_monotonic_increasing or not ts.is_unique:
        raise ValueError("timestamps must be strictly increasing")
    prices = frame[["open", "high", "low", "close"]]
    if (not np.isfinite(frame[[*prices.columns, "volume"]].to_numpy()).all()
            or (prices <= 0).any().any() or (frame.volume < 0).any()
            or (prices.high != prices.max(axis=1)).any()
            or (prices.low != prices.min(axis=1)).any()):
        raise ValueError("invalid OHLCV")
    costs = _scenarios()

    def run_window(start, end):
        train = frame.iloc[:start]
        candidates = []
        for strategy in sorted(STRATEGIES.keys() - REPLAY_ONLY):
            for risk in RISK_GRID:
                score = _score(train, 0, strategy, risk, costs["taker"])
                # Stress only surviving training candidates. Never consult
                # the upcoming fold to decide which strategy to evaluate.
                stress = None
                if not score["failures"]:
                    stress = _score(train, 0, strategy, risk, costs["stress"])
                candidates.append(dict(score, risk_fraction=risk, stress=stress))
        eligible = [c for c in candidates if not c["failures"] and not c["stress"]["failures"]]
        window = {"train": [0, start], "test": [start, end], "candidates": candidates,
                  "selected": None, "passed": False}
        if not eligible:
            window["reason"] = "no_eligible_training_candidate"
            return window
        best = max(eligible, key=lambda c: (c["stress"]["return_pct"] - c["stress"]["max_drawdown_pct"],
                                            -c["risk_fraction"]))
        selected = {k: best[k] for k in ("strategy", "risk_fraction")}
        window["selected"] = selected
        # Retain earlier bars for indicators, never allow a pre-test position.
        scores = {name: _score(frame.iloc[:end], start, selected["strategy"],
                               selected["risk_fraction"], model)
                  for name, model in costs.items()}
        window["scores"] = scores
        window["passed"] = all(not score["failures"] for score in scores.values())
        return window

    windows = [run_window(i, i + test_bars) for i in range(first, cutoff, test_bars)]
    holdout = run_window(cutoff, len(frame))
    return {
        "evidence_status": "HISTORICAL_PAPER_RESEARCH_ONLY",
        "costs": {name: paper_cost_report(model) for name, model in costs.items()},
        "limits": {"max_drawdown_pct": MAX_DRAWDOWN_PCT, "min_trades": MIN_TRADES,
                   "max_over_budget_trades": 0, "max_leverage": 1, "funding_modeled": "funding_per_unit" in frame},
        "folds": windows, "holdout": holdout,
        "passed": all(w["passed"] for w in windows) and holdout["passed"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candles", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--test-bars", required=True, type=int)
    parser.add_argument("--holdout-bars", required=True, type=int)
    parser.add_argument("--folds", type=int, default=3)
    args = parser.parse_args()
    frame, metadata = _load_verified_candles(args.candles, args.manifest)
    result = validate(frame, test_bars=args.test_bars, holdout_bars=args.holdout_bars,
                      folds=args.folds)
    print(json.dumps(dict(result, data=metadata), allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
