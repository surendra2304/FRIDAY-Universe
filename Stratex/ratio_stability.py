"""Daily selection of dollar-balanced futures spreads. Offline research only."""

import argparse
from decimal import Decimal
import json
from pathlib import Path

import numpy as np

from lot_replay import eligible
from ratio_audit import verify
from response_lab import book, panel, CAPITAL


def candidates(prices, i):
    """Fit on days i-90 through i-1. Use the new day i open once for detection."""
    if not 90 <= i < len(prices):
        raise ValueError("need 90 prior days and one fresh observation")
    x = np.log(prices[i - 90 : i + 1])
    if not np.isfinite(x).all():
        raise ValueError("bad prices")
    a, b = np.triu_indices(x.shape[1], 1)
    spread = x[:-1, a] - x[:-1, b]
    prior = spread.mean(axis=0)
    sd = spread.std(axis=0)
    shock = x[-1, a] - x[-1, b] - prior
    z = shock / np.maximum(sd, 1.0e-10)
    ok = (sd > 0.005) & (abs(shock) >= 0.03) & (abs(z) >= 2)
    # Require positive joint movement in both halves of the history.
    for half in (x[:45], x[45:90]):
        moves = np.diff(half, axis=0)
        moves -= moves.mean(axis=0)
        scaled = moves / np.maximum(np.linalg.norm(moves, axis=0), 1.0e-12)
        ok &= (scaled.T @ scaled)[a, b] >= 0.6
    # AR(1) persistence is a stability diagnostic, not a cointegration test.
    lag = spread[:-1] - spread[:-1].mean(axis=0)
    rho = (lag * spread[1:]).sum(axis=0) / np.maximum((lag * lag).sum(axis=0), 1.0e-12)
    drift = abs(spread[:45].mean(axis=0) - spread[45:].mean(axis=0))
    stable = ok & (drift <= sd) & (rho > 0) & (rho <= 0.95)
    result = {}
    for name, mask in (("revert", ok), ("stable", stable)):
        if not mask.any():
            continue
        ranks = np.where(mask, abs(z), 0.0)
        j = ranks.argmax()
        if np.sum(ranks == ranks[j]) != 1:
            continue
        pair = (int(a[j]), int(b[j]))
        result[name] = pair if z[j] < 0 else pair[::-1]
    if "revert" in result:
        result["breakout"] = result["revert"][::-1]
    return result


def size_pair(prices, rules):
    qty = []
    for p, rule, sign in zip(prices, rules, (1, -1), strict=True):
        step = rule["step"]
        q = Decimal(125) / Decimal(str(p)) // step * step
        if not eligible(rule, q, p):
            return None
        qty.append(sign * float(q))
    return qty if abs(np.dot(prices, qty)) <= 10 else None


def run(dataset):
    grid, names, limits, arrays, _, _ = dataset
    daily = arrays[0][::6]
    events = [(6 * i, candidates(daily, i)) for i in range(90, len(daily))]
    results, ledger = {}, []
    for rule in ("stable", "revert", "breakout"):
        results[rule] = {}
        for mode, lag, stress in (("base", 1, False), ("stress", 1, True), ("delay", 2, True)):
            cash = high = CAPITAL
            free = 0
            maxdd = daily_bound = 0.0
            reason = None
            pnl = []
            day_ranges = {}
            for boundary, candidates_at_open in events:
                start = boundary + lag
                if start < free or start + 30 >= len(grid) or rule not in candidates_at_open:
                    continue
                pair = list(candidates_at_open[rule])
                window = [x[start : start + 31, pair] for x in arrays]
                qty = size_pair(window[0][0], [limits[k] for k in pair])
                if qty is None:
                    continue
                trade = book(*window, np.array(qty), stress)
                end = start + trade["bars"]
                free = end + 1
                peak = cash + max(0.0, trade["maximum"])
                trough = cash + min(0.0, trade["minimum"])
                high = max(high, peak)
                maxdd = max(maxdd, 100 * (1 - trough / high))
                # Charge every overlapping UTC day the full possible episode
                # range. This overstates daily risk, even across midnight.
                for day in range(start // 6, end // 6 + 1):
                    move, floor = day_ranges.get(day, (0.0, cash))
                    move += peak - trough
                    floor = min(floor, trough)
                    day_ranges[day] = move, floor
                    daily_bound = max(daily_bound, 100 * move / max(floor, 1.0e-6))
                cash += trade["net"]
                pnl.append(trade["net"])
                ledger.append(
                    dict(
                        rule=rule,
                        scenario=mode,
                        detected=str(grid[boundary]),
                        start=str(grid[start]),
                        end=str(grid[end]),
                        markets=[names[k] for k in pair],
                        qty=qty,
                        **trade,
                    )
                )
                if maxdd >= 5 or daily_bound >= 3:
                    reason = "drawdown" if maxdd >= 5 else "daily_range_bound"
                    break
            loss = -sum(x for x in pnl if x < 0)
            results[rule][mode] = dict(
                trades=len(pnl),
                net=round(cash - CAPITAL, 4),
                pf=round(sum(x for x in pnl if x > 0) / loss, 4) if loss else None,
                drawdown=round(maxdd, 4),
                daily_bound=round(daily_bound, 4),
                halted=bool(reason),
                reason=reason,
            )
    verify(dataset, ledger)
    return results, ledger


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("split", choices=("formation", "transfer", "later", "history"))
    args = parser.parse_args()
    results, ledger = run(panel(args.root, args.split))
    path = Path("ratio_" + args.split + ".json")
    path.write_text(json.dumps(results, allow_nan=False, indent=2) + "\n")
    path.with_suffix(".jsonl").write_text("".join(json.dumps(r, allow_nan=False) + "\n" for r in ledger))
