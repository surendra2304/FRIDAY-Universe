"""
paper_engine/statistical_report.py

Explicit statistical validation for forward experiment results.

CRITICAL METHODOLOGY NOTES:
  - Passing software tests (pytest) proves RELIABILITY only.
  - Positive PnL in backtests proves HISTORICAL FIT only.
  - Positive PnL in historical held-out data proves SIMULATED OOS only.
  - Positive PnL in genuine wall-clock forward data is the MINIMUM for economic validation.
  - None of the above guarantees future profitability.

Every significance claim must include:
  - Hypothesis H0 and H1
  - Test name and statistic
  - Sample size
  - p-value
  - Confidence interval (where appropriate)
  - Multiple comparison correction (where multiple strategies/symbols tested)
  - Explicit INCONCLUSIVE label when sample size is too small
"""
import math
import time
from numbers import Integral, Real

import numpy as np

# Minimum trades required for any statistical inference
MIN_TRADES_FOR_INFERENCE = 30
# Minimum trades for Sharpe/Sortino to be meaningful
MIN_TRADES_FOR_SHARPE = 50


def _finite_rounded(value, ndigits: int) -> float | None:
    """Represent unmeasurable/overflowed metrics as JSON null, never NaN/Infinity."""
    observed = _finite_observation(value)
    return round(observed, ndigits) if observed is not None else None


def compute_trade_stats(trade_returns: list[float]) -> dict:
    """Describe finite observations; mark undefined or overflowed metrics explicitly."""
    return _compute_trade_stats(trade_returns)


def _compute_trade_stats(trade_returns: list[float], *, unrounded_decisions: bool = False) -> dict:
    """Keep decision metrics at measured precision until the presentation boundary."""
    values = _observed_values(trade_returns)
    if values is None:
        return {"error": "INVALID_TRADE_RETURN_EVIDENCE", "sample_size": 0}
    n = len(values)
    if n == 0:
        return {"error": "NO_TRADES", "sample_size": 0}

    arr = np.array(values, dtype=float)
    wins = arr[arr > 0]
    losses = arr[arr < 0]
    win_rate = len(wins) / n

    with np.errstate(over="ignore", divide="ignore", invalid="ignore", under="ignore"):
        gross_profit = float(wins.sum()) if len(wins) else 0.0
        gross_loss = float(abs(losses.sum())) if len(losses) else 0.0
        mean = float(arr.mean())
        std = float(arr.std(ddof=1)) if n > 1 else 0.0

        # With no observed loss denominator, PF is undefined, not measured infinity.
        profit_factor = None
        if not len(losses) or gross_loss == 0:
            profit_factor_note = "NO_LOSS_DENOMINATOR"
        elif not math.isfinite(gross_profit) or not math.isfinite(gross_loss):
            profit_factor_note = "NONFINITE_DERIVATION"
        else:
            profit_factor = _finite_observation(gross_profit / gross_loss)
            profit_factor_note = "OK" if profit_factor is not None else "NONFINITE_DERIVATION"

        sharpe = None
        sharpe_note = "INSUFFICIENT_SAMPLE"
        sortino = None
        sortino_note = "INSUFFICIENT_SAMPLE"

        if n >= MIN_TRADES_FOR_SHARPE:
            if not math.isfinite(mean) or not math.isfinite(std):
                sharpe_note = "NONFINITE_DERIVATION"
            elif std <= 0 or bool(np.all(arr == arr[0])):
                sharpe_note = "DEGENERATE_VARIANCE"
            else:
                sharpe = _finite_observation(mean / std)
                sharpe_note = "OK" if sharpe is not None else "NONFINITE_DERIVATION"

            if len(losses) <= 1 or bool(np.all(losses == losses[0])):
                sortino_note = "NO_DOWNSIDE_DISPERSION"
            else:
                down_std = float(losses.std(ddof=1))
                if not math.isfinite(mean) or not math.isfinite(down_std):
                    sortino_note = "NONFINITE_DERIVATION"
                elif down_std <= 0:
                    sortino_note = "NO_DOWNSIDE_DISPERSION"
                else:
                    sortino = _finite_observation(mean / down_std)
                    sortino_note = "OK" if sortino is not None else "NONFINITE_DERIVATION"

    return {
        "sample_size": n,
        "win_rate": round(win_rate, 4),
        "gross_profit_pct": _finite_rounded(gross_profit * 100, 4),
        "gross_loss_pct": _finite_rounded(gross_loss * 100, 4),
        "profit_factor": profit_factor if unrounded_decisions else _finite_rounded(profit_factor, 4),
        "profit_factor_note": profit_factor_note,
        "expectancy_pct": _finite_observation(mean * 100) if unrounded_decisions else _finite_rounded(mean * 100, 6),
        "mean_return_pct": _finite_rounded(mean * 100, 6),
        "std_return_pct": _finite_rounded(std * 100, 6),
        "min_return_pct": _finite_rounded(float(arr.min()) * 100, 4),
        "max_return_pct": _finite_rounded(float(arr.max()) * 100, 4),
        "sharpe": _finite_rounded(sharpe, 4),
        "sharpe_note": sharpe_note,
        "sortino": _finite_rounded(sortino, 4),
        "sortino_note": sortino_note,
    }


def t_test_positive_expectancy(trade_returns: list[float]) -> dict:
    """Test H0: mean return <= 0 against H1: mean return > 0.

    A zero/degenerate variance or nonfinite derived statistic cannot certify
    significance. The observation unit is per-trade net return after costs.
    """
    values = _observed_values(trade_returns)
    n = len(values) if values is not None else 0
    result = {
        "hypothesis_h0": "mean_return <= 0",
        "hypothesis_h1": "mean_return > 0",
        "test": "one_sample_t_test_one_tailed",
        "observation_unit": "per_trade_net_return_fraction",
        "sample_size": n,
        "min_sample_required": MIN_TRADES_FOR_INFERENCE,
    }

    def inconclusive(reason: str) -> dict:
        return {
            **result,
            "verdict": "INCONCLUSIVE",
            "reason": reason,
            "p_value": None,
            "p_value_one_tailed": None,
            "mean_return": None,
            "t_stat": None,
            "ci_95": None,
            "ci_95_low": None,
            "ci_95_high": None,
        }

    if values is None:
        return inconclusive("INVALID_TRADE_RETURN_EVIDENCE")
    if n < MIN_TRADES_FOR_INFERENCE:
        return inconclusive(f"Insufficient sample size: {n} < {MIN_TRADES_FOR_INFERENCE}")

    arr = np.array(values, dtype=float)
    if bool(np.all(arr == arr[0])):
        return inconclusive("DEGENERATE_VARIANCE")

    with np.errstate(over="ignore", divide="ignore", invalid="ignore", under="ignore"):
        mean = float(arr.mean())
        std = float(arr.std(ddof=1))
        if not math.isfinite(mean) or not math.isfinite(std):
            return inconclusive("NONFINITE_DERIVATION")
        if std <= 0:
            return inconclusive("DEGENERATE_VARIANCE")
        se = std / math.sqrt(n)
        if se <= 0 or not math.isfinite(se):
            return inconclusive("DEGENERATE_VARIANCE")

        try:
            from scipy import stats
        except ImportError:
            return inconclusive("scipy not available — install scipy for statistical testing")

        t_stat, p_two_tailed = stats.ttest_1samp(arr, 0.0)
        t_stat = _finite_observation(t_stat)
        p_two_tailed = _finite_observation(p_two_tailed)
        t_crit = _finite_observation(stats.t.ppf(0.975, df=n - 1))
        if t_stat is None or p_two_tailed is None or not 0 <= p_two_tailed <= 1 or t_crit is None:
            return inconclusive("NONFINITE_DERIVATION")
        p_one_tailed = p_two_tailed / 2.0 if t_stat > 0 else 1.0
        ci_low = _finite_observation(mean - t_crit * se)
        ci_high = _finite_observation(mean + t_crit * se)
        if ci_low is None or ci_high is None:
            return inconclusive("NONFINITE_DERIVATION")

    return {
        **result,
        "mean_return": round(mean, 8),
        "t_stat": round(t_stat, 6),
        "p_value_one_tailed": round(p_one_tailed, 6),
        "ci_95_low": round(ci_low, 8),
        "ci_95_high": round(ci_high, 8),
        "verdict": "PASS" if p_one_tailed < 0.05 else "INCONCLUSIVE",
        "note": (
            "PASS means p < 0.05 for H1: mean > 0. "
            "This does NOT guarantee future profitability."
        ),
    }


def compute_max_drawdown(equity_curve: list[float]) -> float:
    """Compute maximum drawdown from a list of equity values."""
    if len(equity_curve) < 2:
        return 0.0
    peak = equity_curve[0]
    max_dd = 0.0
    for eq in equity_curve:
        peak = max(peak, eq)
        if peak > 0:
            dd = (peak - eq) / peak
            max_dd = max(max_dd, dd)
    return max_dd


def _finite_observation(value) -> float | None:
    """Accept finite real numbers, not Boolean flags or coercible text."""
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, Real):
        return None
    try:
        numeric = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return numeric if math.isfinite(numeric) else None


def _observed_values(values) -> list[float] | None:
    """Require a numeric sequence; never drop invalid observations."""
    if not isinstance(values, (list, tuple, np.ndarray)):
        return None
    result = []
    try:
        for value in values:
            numeric = _finite_observation(value)
            if numeric is None:
                return None
            result.append(numeric)
    except (TypeError, ValueError, OverflowError):
        return None
    return result


def _observed_max_drawdown(equity_curve: list[float]) -> float | None:
    """Return unknown unless we have at least two finite numeric equity observations.

    The first observation must provide a positive drawdown denominator. Later
    zero or negative equity is retained as real adverse evidence, not discarded.
    """
    values = _observed_values(equity_curve)
    if values is None or len(values) < 2 or values[0] <= 0:
        return None
    try:
        result = compute_max_drawdown(values)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError, OverflowError):
        return None


def can_classify(
    config,
    elapsed_days: float = 30.0,
    n_closed_trades: int = 0,
) -> dict:
    """
    CLASSIFICATION GATE — dual condition enforcement.

    Classification is ONLY permitted when BOTH:
      1. wall-clock duration >= planned_duration_days (default 30)
      2. closed trades >= min_required_trades (default 30)
    """
    planned_days = getattr(config, "planned_duration_days", 30)
    min_trades = getattr(config, "min_required_trades", 30)

    observed_days = _finite_observation(elapsed_days)
    observed_count = (
        int(n_closed_trades)
        if isinstance(n_closed_trades, Integral)
        and not isinstance(n_closed_trades, (bool, np.bool_))
        and n_closed_trades >= 0
        else None
    )
    if observed_days is None or observed_days < 0 or observed_count is None:
        return {
            "allowed": False,
            "verdict": "BLOCKED_INVALID_EVIDENCE",
            "message": "Classification blocked: invalid elapsed duration or trade count.",
            "duration_gate": False,
            "trade_gate": False,
            "elapsed_days": observed_days if observed_days is not None and observed_days >= 0 else None,
            "n_closed_trades": observed_count,
            "planned_duration_days": planned_days,
            "min_required_trades": min_trades,
        }

    duration_gate = observed_days >= planned_days
    trade_gate = observed_count >= min_trades

    if duration_gate and trade_gate:
        allowed = True
        verdict = "ALLOWED"
        message = (
            f"Both gates satisfied: {elapsed_days:.1f} days >= {planned_days}, "
            f"{n_closed_trades} trades >= {min_trades}."
        )
    elif not duration_gate and not trade_gate:
        allowed = False
        verdict = "BLOCKED_BOTH"
        message = (
            f"Classification blocked: elapsed {elapsed_days:.1f}/{planned_days} days, "
            f"trades {n_closed_trades}/{min_trades}."
        )
    elif not duration_gate:
        allowed = False
        verdict = "BLOCKED_DURATION"
        message = (
            f"Classification blocked: duration not met ({elapsed_days:.1f}/{planned_days} days). "
            f"Trade count met ({n_closed_trades}/{min_trades})."
        )
    else:
        allowed = False
        verdict = "BLOCKED_TRADES"
        message = (
            f"Classification blocked: trade count not met ({n_closed_trades}/{min_trades}). "
            f"Duration met ({elapsed_days:.1f}/{planned_days} days)."
        )

    return {
        "allowed": allowed,
        "verdict": verdict,
        "message": message,
        "duration_gate": duration_gate,
        "trade_gate": trade_gate,
        "elapsed_days": float(elapsed_days),
        "n_closed_trades": int(n_closed_trades),
        "planned_duration_days": planned_days,
        "min_required_trades": min_trades,
    }


def evaluate_against_acceptance_criteria(
    config,  # FrozenExperimentConfig
    trade_returns: list[float],
    equity_curve: list[float],
    benchmark_result: dict,
    elapsed_days: float = 30.0,
) -> dict:
    """
    Evaluate forward experiment results against pre-registered acceptance criteria.
    """
    returns = _observed_values(trade_returns)
    if returns is None:
        return {
            "overall_verdict": "INCONCLUSIVE",
            "inconclusive_reason": "INVALID_TRADE_RETURN_EVIDENCE",
            "reason": "Trade returns must be a sequence of finite numeric observations.",
        }
    n = len(returns)
    planned_days = getattr(config, "planned_duration_days", 30)
    min_trades = getattr(config, "min_required_trades", 30)

    # Gate check
    gate = can_classify(config, elapsed_days=elapsed_days, n_closed_trades=n)
    if not gate["allowed"]:
        if gate["verdict"] in ("BLOCKED_DURATION", "BLOCKED_INVALID_EVIDENCE"):
            return {
                "overall_verdict": "CLASSIFICATION_BLOCKED",
                "gate": gate,
                "reason": gate["message"]
            }
        elif n < min_trades:
            return {
                "overall_verdict": "INCONCLUSIVE",
                "inconclusive_reason": "INSUFFICIENT_SAMPLE",
                "gate": gate,
                "reason": f"Insufficient closed trades: {n} < {min_trades}"
            }
        else:
            return {
                "overall_verdict": "CLASSIFICATION_BLOCKED",
                "gate": gate,
                "reason": gate["message"]
            }

    # ── Full evaluation ───────────────────────────────────────────────────
    decision_stats = _compute_trade_stats(returns, unrounded_decisions=True)
    stats_result = dict(decision_stats)
    stats_result["profit_factor"] = _finite_rounded(decision_stats.get("profit_factor"), 4)
    stats_result["expectancy_pct"] = _finite_rounded(decision_stats.get("expectancy_pct"), 6)
    significance = t_test_positive_expectancy(returns)
    max_dd = _observed_max_drawdown(equity_curve)

    criteria = {}

    # 1. Minimum sample size (re-checked)
    criteria["min_trades"] = {
        "required": config.min_required_trades,
        "actual": n,
        "verdict": "PASS" if n >= config.min_required_trades else "INCONCLUSIVE",
    }

    # 2. Expectancy > 0
    exp = decision_stats.get("expectancy_pct", None)
    if n < MIN_TRADES_FOR_INFERENCE:
        criteria["expectancy"] = {"verdict": "INCONCLUSIVE", "required": "> 0%", "actual": exp}
    else:
        criteria["expectancy"] = {
            "required": "> 0%",
            "actual": f"{exp:.4f}%" if exp is not None else None,
            "observed_pct": exp,
            "verdict": "INCONCLUSIVE" if exp is None else ("PASS" if exp > 0 else "FAIL"),
        }

    # 3. Profit factor
    pf = decision_stats.get("profit_factor")
    if n < MIN_TRADES_FOR_INFERENCE:
        criteria["profit_factor"] = {
            "verdict": "INCONCLUSIVE",
            "required": f">= {config.required_profit_factor}",
        }
    else:
        criteria["profit_factor"] = {
            "required": f">= {config.required_profit_factor}",
            "actual": f"{pf:.4f}" if pf is not None else None,
            "observed": pf,
            "verdict": "INCONCLUSIVE" if pf is None else ("PASS" if pf >= config.required_profit_factor else "FAIL"),
            "reason": stats_result.get("profit_factor_note"),
        }

    # 4. Max drawdown
    if max_dd is None:
        criteria["max_drawdown"] = {
            "required": f"<= {config.max_acceptable_drawdown_pct * 100:.1f}%",
            "actual": None,
            "verdict": "INCONCLUSIVE",
            "reason": "INSUFFICIENT_OR_INVALID_EQUITY_EVIDENCE",
        }
    else:
        criteria["max_drawdown"] = {
            "required": f"<= {config.max_acceptable_drawdown_pct * 100:.1f}%",
            "actual": f"{max_dd * 100:.2f}%",
            "verdict": "PASS" if max_dd <= config.max_acceptable_drawdown_pct else "FAIL",
        }

    # 5. Statistical significance
    criteria["statistical_significance"] = {
        "test": significance.get("test"),
        "p_value": significance.get("p_value_one_tailed"),
        "sample_size": n,
        "verdict": significance.get("verdict", "INCONCLUSIVE"),
        "reason": significance.get("reason"),
        "note": (
            "p < 0.05 means we reject H0 (non-positive expectancy) at the 5% level. "
            "This is a necessary but NOT sufficient condition for deployment."
        ),
    }

    # 6. Beats random benchmark
    supplied_fraction = (
        benchmark_result.get("fraction_beating_strategy")
        if isinstance(benchmark_result, dict)
        else None
    )
    frac = _finite_observation(supplied_fraction)
    if frac is not None and 0 <= frac <= 1:
        criteria["beats_random"] = {
            "fraction_of_sims_beating_strategy": frac,
            "verdict": (
                "PASS" if frac < 0.5
                else ("INCONCLUSIVE" if n < MIN_TRADES_FOR_INFERENCE else "FAIL")
            ),
            "note": "< 50% means strategy outperforms the median random entry.",
        }
    else:
        criteria["beats_random"] = {
            "verdict": "INCONCLUSIVE",
            "reason": (
                "Benchmark not computed"
                if isinstance(benchmark_result, dict) and supplied_fraction is None
                else "INVALID_BENCHMARK_EVIDENCE"
            ),
        }

    # Overall verdict
    verdicts = [v["verdict"] for v in criteria.values()]
    if "FAIL" in verdicts:
        overall = "FAIL"
    elif all(v == "PASS" for v in verdicts):
        overall = "PASS"
    else:
        overall = "INCONCLUSIVE"

    return {
        "overall_verdict": overall,
        "evaluated_at": time.time(),
        "n_closed_trades": n,
        "criteria": criteria,
        "statistics": stats_result,
        "significance_test": significance,
        "max_drawdown": round(max_dd, 6) if max_dd is not None else None,
        "classification_rule": (
            "Final classification requires >= "
            f"{config.min_required_trades} closed trades."
        ),
        "disclaimer": (
            "PASS does not mean the system will be profitable in future. "
            "It means the forward experiment met pre-registered minimum criteria. "
            "Live deployment requires additional human review."
        ),
    }

