"""Isolated, historical-candle paper evaluation for observe-only strategies.

This module has no exchange client, forward-runner, account, or order imports.
It reads one provenance-verified OHLCV CSV and writes a self-contained report
under an explicitly supplied output directory. It never edits forward ledgers.
"""

from __future__ import annotations

import argparse
import hashlib
import math
import importlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, NamedTuple

import numpy as np
import pandas as pd

from atomic_io import publish_new_file
from research_phase9.cost_engine import CostEngine


STRATEGIES: dict[str, tuple[str, str]] = {
    "donchian20": ("strategy_donchian_observe_only", "get_signal"),
    "adx_ema": ("strategy_adx_ema", "get_signal"),
    "efficiency_trend": ("paper_signals", "efficiency_trend"),
    "trend_reclaim": ("paper_signals", "trend_reclaim"),
    "compression_break": ("paper_signals", "compression_break"),
    "volume_rejection": ("paper_signals", "volume_rejection"),
    # TASK-STR-CLEANUP-001 (2026-11-15): swing, bb_reversion, rsi_burst,
    # vwap_trend and supertrend were deleted (verified OOS PF < 1.2).
}
REQUIRED_COLUMNS = {"open", "high", "low", "close", "volume"}
DEFAULT_STARTING_CAPITAL = 10_000.0
DEFAULT_RISK_FRACTION = 0.01


def _load_verified_candles(csv_path: Path, manifest_path: Path) -> tuple[pd.DataFrame, dict]:
    """Load real exchange candles only when their sidecar verifies provenance."""
    metadata = json.loads(manifest_path.read_text(encoding="utf-8"))
    raw = csv_path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if metadata.get("sha256") != digest:
        raise ValueError("candle CSV SHA-256 does not match provenance manifest")
    if not metadata.get("source") or metadata.get("source") in {"fixture", "synthetic", "unknown"}:
        raise ValueError("provenance manifest must identify a real market-data source")
    if not metadata.get("symbol") or not metadata.get("timeframe"):
        raise ValueError("provenance manifest must include symbol and timeframe")
    if not metadata.get("fetched_at_utc"):
        raise ValueError("provenance manifest must include fetched_at_utc")
    candles = pd.read_csv(csv_path)
    if candles.empty:
        raise ValueError("candle CSV must contain at least one market candle")
    missing = REQUIRED_COLUMNS.difference(candles.columns)
    if missing:
        raise ValueError(f"candle CSV missing columns: {sorted(missing)}")
    if "timestamp" not in candles:
        raise ValueError("candle CSV must include timestamp")
    candles["timestamp"] = pd.to_datetime(candles["timestamp"], utc=True, errors="raise")
    for name in REQUIRED_COLUMNS:
        candles[name] = pd.to_numeric(candles[name], errors="raise")
        if not np.isfinite(candles[name].to_numpy(dtype=float)).all():
            raise ValueError(f"candle column {name} contains non-finite values")
    candles = candles.sort_values("timestamp", kind="stable").reset_index(drop=True)
    if candles["timestamp"].duplicated().any():
        raise ValueError("candle timestamps must be unique")
    if (candles["high"] < candles[["open", "close", "low"]].max(axis=1)).any():
        raise ValueError("candle high is inconsistent with OHLC")
    if (candles["low"] > candles[["open", "close", "high"]].min(axis=1)).any():
        raise ValueError("candle low is inconsistent with OHLC")
    metadata["sha256"] = digest
    return candles, metadata


class Bracket(NamedTuple):
    """Distances fixed before the next opening price is known."""
    side: str
    stop_distance: float
    target_distance: float


def _signal_fields(signal) -> tuple[str | None, float | None, float | None]:
    side = getattr(signal, "side", None)
    stop = getattr(signal, "stop", getattr(signal, "sl", None))
    target = getattr(signal, "tp", None)
    if side not in {"BUY", "SELL"}:
        return None, None, None
    return side, _finite_optional(stop), _finite_optional(target)


def _finite_optional(value) -> float | None:
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if np.isfinite(number) else None


def _exit_fill(position: dict, bar: pd.Series) -> tuple[float | None, str | None]:
    """Conservative intrabar stop/target handling; stop wins ambiguous bars."""
    side = position["side"]
    stop, target = position["stop"], position["target"]
    op, hi, lo = float(bar.open), float(bar.high), float(bar.low)
    if side == "LONG":
        if op <= stop or lo <= stop:
            return (op if op <= stop else stop), "STOP"
        if target is not None and (op >= target or hi >= target):
            return (op if op >= target else target), "TARGET"
    else:
        if op >= stop or hi >= stop:
            return (op if op >= stop else stop), "STOP"
        if target is not None and (op <= target or lo <= target):
            return (op if op <= target else target), "TARGET"
    return None, None


def evaluate_candidate(
    candles: pd.DataFrame,
    strategy_name: str,
    *,
    starting_capital: float = DEFAULT_STARTING_CAPITAL,
    risk_fraction: float = DEFAULT_RISK_FRACTION,
    cost_engine: CostEngine | None = None,
    signal_fn: Callable | None = None,
    evaluation_start: int = 0,
    funding_reserve_bps: float = 0.,
    funding_debit_multiplier: float = 1.,
    funding_stop: bool = False,
) -> dict:
    """Evaluate one strategy causally: close signal, next-open entry, OHLC exit.

    A single position is allowed. Stop/target touches use conservative stop
    priority. An open position is marked out at the final close. Sizing risks
    the configured fraction of equity at the initial stop including modeled
    round-trip execution friction. Gaps and later funding can exceed it.
    The optional funding stop only uses completed bars and never widens.
    """
    if (not math.isfinite(funding_reserve_bps) or funding_reserve_bps < 0
            or not math.isfinite(funding_debit_multiplier) or funding_debit_multiplier < 1):
        raise ValueError("Invalid funding reserve or stress multiplier")
    if strategy_name not in STRATEGIES and signal_fn is None:
        raise ValueError(f"unknown strategy {strategy_name!r}")
    if starting_capital <= 0 or not 0 < risk_fraction <= 1:
        raise ValueError("capital must be positive and risk_fraction in (0, 1]")
    missing = REQUIRED_COLUMNS.difference(candles.columns)
    if missing:
        raise ValueError(f"candles missing columns: {sorted(missing)}")
    frame = candles.reset_index(drop=True)
    if frame.empty:
        raise ValueError("candles must contain at least one market candle")
    if not isinstance(evaluation_start, int) or not 0 <= evaluation_start < len(frame):
        raise ValueError("evaluation_start must identify a candle index in the frame")
    # Settlement occurs before new orders at the boundary. Pop the
    # series before feature computation so signals cannot inspect it.
    funding = None
    if "funding_per_unit" in frame:
        funding = frame.pop("funding_per_unit").astype(float).tolist()
        if not all(math.isfinite(f) for f in funding):
            raise ValueError("invalid funding series")
    if funding_stop and funding is None:
        raise ValueError("funding stop requires settlement history")
    if signal_fn is None:
        module_name, fn_name = STRATEGIES[strategy_name]
        strategy_module = importlib.import_module(module_name)
        signal_fn = getattr(strategy_module, fn_name)
        if strategy_name == "donchian20":
            from strategy_donchian_observe_only import add_candidate_features
            frame = add_candidate_features(frame)
        elif strategy_name == "swing":
            from features import add_features
            frame = add_features(frame)
        elif strategy_name in {"adx_ema", "efficiency_trend", "volume_rejection", "trend_reclaim", "compression_break"}:
            frame = strategy_module.add_features(frame)
        elif strategy_name in {"bb_reversion", "rsi_burst", "vwap_trend"}:
            frame = strategy_module.add_features(frame)
        elif strategy_name == "supertrend":
            from features import add_features
            frame = add_features(frame)
    costs = cost_engine or CostEngine.get_binance_taker_config()
    equity = float(starting_capital)
    peak = equity
    max_drawdown = 0.0
    position = None
    trades: list[dict] = []

    for i in range(len(frame)):
        bar = frame.iloc[i]
        if position is not None:
            if funding is not None and i > position["entry_index"]:
                sign = 1 if position["side"] == "LONG" else -1
                payment = sign * funding[i] * position["quantity"]
                position["funding"] += payment * funding_debit_multiplier if payment > 0 else payment
            if position.get("funding_exit"):
                raw_exit, reason = float(bar.open), "FUNDING_EXIT"
            else:
                raw_exit, reason = _exit_fill(position, bar)
            if raw_exit is None and strategy_name == "donchian20":
                from strategy_donchian_observe_only import get_channel_exit
                history = frame.iloc[: i + 1]
                if get_channel_exit(history, position["signal_side"]):
                    raw_exit, reason = float(bar.close), "CHANNEL"
            if raw_exit is not None:
                direction = 1.0 if position["side"] == "LONG" else -1.0
                exit_price = raw_exit * (1 - direction * costs.exit_slip)
                exit_notional = position["quantity"] * raw_exit
                gross = position["quantity"] * direction * (raw_exit - position["entry_raw"])
                fee = costs.entry_fee * position["entry_notional"] + costs.exit_fee * exit_notional
                slip_cost = position["quantity"] * (
                    abs(position["entry_fill"] - position["entry_raw"])
                    + abs(exit_price - raw_exit)
                )
                spread_cost = costs.spread * (position["entry_notional"] + exit_notional)
                net = gross - fee - slip_cost - spread_cost - position["funding"]
                equity += net
                trades.append({
                    "entry_timestamp": position["entry_timestamp"], "risk_budget": position["risk_budget"],
                    "exit_timestamp": bar.timestamp.isoformat() if "timestamp" in frame else i,
                    "side": position["side"],
                    "entry_price": position["entry_raw"],
                    "exit_price": raw_exit,
                    "quantity": position["quantity"],
                    "exit_reason": reason,
                    "gross_pnl": gross, "funding_cost": position["funding"],
                    "fees": fee,
                    "slippage": slip_cost,
                    "spread": spread_cost,
                    "net_pnl": net,
                })
                position = None
                peak = max(peak, equity)
                max_drawdown = max(max_drawdown, (peak - equity) / peak)

        # Signals are calculated after this candle closes; fills are on next open.
        if position is None and equity > 0 and i >= evaluation_start and i + 1 < len(frame):
            history = frame.iloc[max(0, i - 255): i + 1]
            signal = signal_fn(history)
            side, stop, target = _signal_fields(signal)
            if side:
                next_bar = frame.iloc[i + 1]
                entry = float(next_bar.open)
                long_side = side == "BUY"
                if isinstance(signal, Bracket):
                    distances = (signal.stop_distance, signal.target_distance)
                    if not all(math.isfinite(x) and x > 0 for x in distances):
                        raise ValueError("Invalid bracket distance")
                    sign = 1 if long_side else -1
                    stop = entry - sign * signal.stop_distance
                    target = entry + sign * signal.target_distance
                    if min(stop, target) <= 0:
                        raise ValueError("Nonpositive bracket price")
                if stop is not None and ((long_side and stop < entry) or (not long_side and stop > entry)):
                    risk_budget = equity * risk_fraction
                    risk_per_unit = (
                        abs(entry - stop)
                        # Sizing allowance only. Charge actual settlements once.
                        + entry * funding_reserve_bps / 10_000
                        + entry * (costs.entry_fee + costs.entry_slip + costs.spread)
                        + stop * (costs.exit_fee + costs.exit_slip + costs.spread)
                    )
                    quantity = min(risk_budget / risk_per_unit, equity / entry)
                    direction = 1.0 if long_side else -1.0
                    entry_fill = entry * (1 + direction * costs.entry_slip)
                    position = {
                        "side": "LONG" if long_side else "SHORT",
                        "signal_side": side,
                        "stop": stop, "initial_stop": stop,
                        "target": target,
                        "entry_raw": entry,
                        "entry_fill": entry_fill,
                        "entry_notional": quantity * entry,
                        "quantity": quantity,
                        "funding": 0.0,
                        "risk_budget": risk_budget,
                        "entry_index": i + 1,
                        "entry_timestamp": next_bar.timestamp.isoformat() if "timestamp" in frame else i + 1,
                    }

        # Track mark-to-market drawdown on every completed candle while open.
        if position is not None and i >= position["entry_index"]:
            direction = 1.0 if position["side"] == "LONG" else -1.0
            mark = float(bar.close)
            if funding_stop and position["funding"] > 0:
                # Positive net debits move the stop towards the entry. An
                # extra unit of exit price changes net P&L by direction
                # minus the proportional cost of that unit on the exit.
                exit_cost = costs.exit_fee + costs.exit_slip + costs.spread
                debit = position["funding"] / position["quantity"]
                proposed = position["initial_stop"] + debit / (direction - exit_cost)
                if direction * (proposed - position["stop"]) > 0:
                    position["stop"] = proposed
                    # A newly calculated stop already through the market
                    # cannot fill at a historical price. Exit next open.
                    position["funding_exit"] = direction * (mark - proposed) <= 0
            marked_gross = position["quantity"] * direction * (mark - position["entry_raw"])
            marked_exit_notional = position["quantity"] * mark
            marked_fees = costs.entry_fee * position["entry_notional"] + costs.exit_fee * marked_exit_notional
            marked_slippage = position["quantity"] * (
                abs(position["entry_fill"] - position["entry_raw"]) + mark * costs.exit_slip
            )
            marked_spread = costs.spread * (position["entry_notional"] + marked_exit_notional)
            marked_equity = equity + marked_gross - marked_fees - marked_slippage - marked_spread - position["funding"]
            peak = max(peak, marked_equity)
            max_drawdown = max(max_drawdown, (peak - marked_equity) / peak)

    if position is not None:
        bar = frame.iloc[-1]
        direction = 1.0 if position["side"] == "LONG" else -1.0
        raw_exit = float(bar.close)
        exit_price = raw_exit * (1 - direction * costs.exit_slip)
        exit_notional = position["quantity"] * raw_exit
        gross = position["quantity"] * direction * (raw_exit - position["entry_raw"])
        fee = costs.entry_fee * position["entry_notional"] + costs.exit_fee * exit_notional
        slip_cost = position["quantity"] * (abs(position["entry_fill"] - position["entry_raw"]) + abs(exit_price - raw_exit))
        spread_cost = costs.spread * (position["entry_notional"] + exit_notional)
        net = gross - fee - slip_cost - spread_cost - position["funding"]
        equity += net
        peak = max(peak, equity)
        max_drawdown = max(max_drawdown, (peak - equity) / peak)
        trades.append({
            "entry_timestamp": position["entry_timestamp"], "risk_budget": position["risk_budget"],
            "exit_timestamp": bar.timestamp.isoformat() if "timestamp" in frame else len(frame) - 1,
            "side": position["side"], "entry_price": position["entry_raw"],
            "exit_price": raw_exit, "quantity": position["quantity"],
            "exit_reason": "END_OF_DATA", "gross_pnl": gross, "funding_cost": position["funding"], "fees": fee,
            "slippage": slip_cost, "spread": spread_cost, "net_pnl": net,
        })
    for trade in trades:
        trade["budget_overrun"] = max(0.0, round(-trade["net_pnl"] - trade["risk_budget"], 10))
    wins = [t["net_pnl"] for t in trades if t["net_pnl"] > 0]
    losses = [t["net_pnl"] for t in trades if t["net_pnl"] < 0]
    gross_profit, gross_loss = sum(wins), abs(sum(losses))
    return {
        "strategy": strategy_name,
        "evidence_status": "HISTORICAL_PAPER_RESEARCH_ONLY",
        "over_budget_trades": sum(t["budget_overrun"] > 0 for t in trades),
        "largest_overrun": max((t["budget_overrun"] for t in trades), default=0.0),
        "funding_cost": sum(t["funding_cost"] for t in trades),
        "starting_capital": starting_capital,
        "final_equity": equity,
        "net_pnl": equity - starting_capital,
        "return_pct": (equity / starting_capital - 1) * 100,
        "trade_count": len(trades),
        "win_rate_pct": (len(wins) / len(trades) * 100) if trades else None,
        "profit_factor": gross_profit / gross_loss if gross_loss else None,
        "max_drawdown_pct": max_drawdown * 100,
        "trades": trades,
    }


def _validate_output_dir(output_dir: Path) -> Path:
    output_dir = output_dir.resolve()
    protected = {"experiments", "forward_daily_reports"}
    if any(part.lower() in protected for part in output_dir.parts):
        raise ValueError("paper lab output cannot be written under forward experiment directories")
    if output_dir == Path(__file__).resolve().parent:
        raise ValueError("paper lab output must use a dedicated output directory")
    return output_dir


def paper_cost_report(costs: CostEngine) -> dict:
    """The paper simulator charges spread on each leg at its own notional."""
    report = costs.get_report_dict()
    report["spread_per_leg_bps"] = report["spread_bps"]
    report["total_friction_bps"] += report["spread_bps"]
    return report


def run_lab(csv_path: Path, manifest_path: Path, output_dir: Path, strategies: list[str]) -> Path:
    unknown = set(strategies).difference(STRATEGIES)
    if unknown:
        raise ValueError(f"unknown strategies: {sorted(unknown)}")
    output_dir = _validate_output_dir(output_dir)
    candles, provenance = _load_verified_candles(csv_path, manifest_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    report = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "methodology": {
            "chronology": "signal on completed close; entry at next candle open",
            "exit": "intrabar stop/target; stop has priority when both touched; end-of-data close",
            "position_limit": 1,
            "risk_fraction": DEFAULT_RISK_FRACTION,
            "leverage_limit": 1.0,
            "costs": paper_cost_report(CostEngine.get_binance_taker_config()),
            "funding": "not modeled; futures results may be overstated for holding periods charged funding",
            "claim_limit": "historical paper research only; not forward evidence or profitability claim",
        },
        "data": {**provenance, "rows": len(candles), "first_timestamp": candles.timestamp.iloc[0].isoformat(), "last_timestamp": candles.timestamp.iloc[-1].isoformat()},
        "results": [evaluate_candidate(candles, strategy) for strategy in strategies],
    }
    target = output_dir / "paper_lab_report.json"
    payload = json.dumps(report, indent=2, allow_nan=False)
    try:
        # Exclusive publish: two concurrent runs can no longer both pass an
        # exists() check and overwrite each other's report.
        publish_new_file(target, payload)
    except FileExistsError:
        raise FileExistsError(f"refusing to overwrite existing paper lab report: {target}") from None
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candles", required=True, type=Path, help="CSV of real OHLCV candles")
    parser.add_argument("--manifest", required=True, type=Path, help="JSON provenance sidecar including sha256")
    parser.add_argument("--output-dir", required=True, type=Path, help="isolated paper lab output directory")
    parser.add_argument("--strategies", nargs="+", choices=sorted(STRATEGIES), default=sorted(STRATEGIES))
    args = parser.parse_args()
    print(run_lab(args.candles, args.manifest, args.output_dir, args.strategies))


if __name__ == "__main__":
    main()
