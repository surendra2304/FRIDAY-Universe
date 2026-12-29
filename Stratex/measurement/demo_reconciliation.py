"""Offline, single-strategy demo books. All money in integer micro-USD."""

import hashlib
import json
import time

import config_strategy
from measurement import forward_guard as guard

DAY = 86400
MONEY = ("gross_pnl", "fees", "funding", "slippage", "net_pnl")
FIELDS = {
    "execution_id",
    "trade_id",
    "event",
    "ts",
    "strategy",
    "config_hash",
    "mode",
    "symbol",
    "quantity",
    "price",
    *MONEY,
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def integer(value):
    require(type(value) is int and abs(value) < 2**63, "invalid integer")
    return value


def freeze(strategy, start, equity):
    spec = config_strategy.PRODUCTION_STRATEGY_REGISTRY[strategy]
    params = getattr(config_strategy, strategy.upper() + "_STRATEGY", None)
    require(
        spec["status"] == "VALIDATED" and spec["forward_protocol"] is True and spec["validated_assets"] and params,
        "unqualified strategy",
    )
    require(0 < integer(start) <= time.time() and integer(equity) > 0, "invalid baseline")
    book = dict(strategy=strategy, mode="demo", start=start, equity=equity)
    encoded = json.dumps([book, spec, params], sort_keys=True, allow_nan=False)
    return dict(book, config_hash=hashlib.sha256(encoded.encode()).hexdigest())


def index(rows, book, end):
    require(type(rows) is list and rows, "missing fills")
    result = {}
    for row in rows:
        require(type(row) is dict and row.keys() == FIELDS, "invalid fill schema")
        for key in ("strategy", "config_hash", "mode"):
            require(row[key] == book[key], "wrong " + key)
        for key in ("execution_id", "trade_id", "symbol"):
            value = row[key]
            require(isinstance(value, str) and value.strip() == value and value, "invalid " + key)
        eid = row["execution_id"]
        require(eid not in result, "duplicate execution " + eid)
        require(book["start"] < integer(row["ts"]) <= end, "outside window")
        require(integer(row["quantity"]) > 0 and integer(row["price"]) > 0, "invalid fill")
        gross, fees, funding, slip, net = (integer(row[k]) for k in MONEY)
        # Gross is reference-price P&L. Positive funding is a credit.
        require(fees >= 0 and gross - fees + funding - slip == net, "invalid net " + eid)
        result[eid] = row
    return result


def performance(nets, span):
    """Net of both fills in integer micro-USD. Only for already risk-checked books."""
    require(type(span) is int and span >= 0 and all(type(v) is int for v in nets), "invalid metrics")
    won = sum(v for v in nets if v > 0)
    lost = -sum(v for v in nets if v < 0)
    shortfalls = []
    if len(nets) < guard.BAR_TRADES:
        shortfalls.append("insufficient_closes")
    if span < guard.BAR_DAYS * DAY:
        shortfalls.append("short_execution_span")
    if won <= lost:
        shortfalls.append("nonpositive_net")
    if 5 * won < 6 * lost:
        shortfalls.append("profit_factor_below_1_2")
    return dict(
        numeric_targets_met=not shortfalls,
        entries_authorized=False,
        shortfalls=shortfalls,
        profit_factor=won / lost if lost else None,
        winning_micro_usd=won,
        losing_micro_usd=lost,
        execution_span_seconds=span,
    )


def assess(book, observations, export):
    """Raise on any gap. Only return research statistics after all gates."""
    name, start, initial = book["strategy"], book["start"], book["equity"]
    require(book == freeze(name, start, initial), "freeze drift")
    end = integer(export["end"])
    require(start + guard.BAR_DAYS * DAY <= end <= time.time(), "invalid window")
    for source in (observations, export):
        require(
            source["book"] == book and source["complete"] is True and integer(source["end"]) == end, "incomplete book"
        )
    local = index(observations["fills"], book, end)
    venue = index(export["fills"], book, end)
    require(local.keys() == venue.keys(), "execution set mismatch")
    for eid, row in local.items():
        require(row == venue[eid], "fill mismatch " + eid)

    # One isolated venue account, no transfers. Replay every scan and fill.
    marks = export["marks"]
    require(type(marks) is list and marks and marks == observations["marks"], "mark mismatch")
    balance = peak = opening = initial
    previous = start
    pending = sorted(local.values(), key=lambda r: r["ts"], reverse=True)
    opened, closed = {}, set()
    nets = []
    max_dd = max_daily_loss = 0.0
    assets = config_strategy.PRODUCTION_STRATEGY_REGISTRY[name]["validated_assets"]
    for i, mark in enumerate(marks):
        require(type(mark) is list and len(mark) == 3, "invalid mark")
        ts, unrealized, equity = map(integer, mark)
        require(all(type(v) is int for v in observations["marks"][i]), "invalid local mark")
        require((ts == start if not i else 0 < ts - previous <= 30) and ts <= end, "missing scan")
        midnight = ts // DAY != previous // DAY
        if midnight:
            require(ts % DAY == 0, "missing midnight")
        previous = ts
        while pending and pending[-1]["ts"] <= ts:
            fill = pending.pop()
            tid = fill["trade_id"]
            require(fill["ts"] == ts and fill["symbol"] in assets, "unmarked or invalid fill")
            balance += fill["net_pnl"]
            if fill["event"] == "open":
                require(tid not in opened and tid not in closed and fill["gross_pnl"] == 0, "invalid open")
                opened[tid] = fill
            else:
                entry = opened.pop(tid, None)
                require(
                    fill["event"] == "close"
                    and entry
                    and entry["ts"] < ts
                    and all(entry[k] == fill[k] for k in ("symbol", "quantity")),
                    "unpaired close",
                )
                closed.add(tid)
                nets.append(entry["net_pnl"] + fill["net_pnl"])
        require(equity == balance + unrealized and (opened or unrealized == 0), "equity mismatch")
        peak = max(peak, equity)
        max_dd = max(max_dd, 100 * (peak - equity) / peak)
        max_daily_loss = max(max_daily_loss, 100 * (opening - equity) / opening)
        require((peak - equity) * 100 < peak * round(100 * guard.DD_LIMIT_PCT), "drawdown stop")
        require((opening - equity) * 100 < opening * round(100 * guard.DAILY_BREAKER_PCT), "daily breaker")
        if midnight:
            opening = equity
    require(previous == end and not pending and not opened, "unfinished book")
    require(len(nets) >= guard.BAR_TRADES, "insufficient closes")
    require(sum(nets) == balance - initial, "trade cash discrepancy")
    stamps = [r["ts"] for r in local.values()]
    return dict(
        research_only=True,
        book=book,
        end=end,
        executions=len(local),
        closed=len(nets),
        net_micro_usd=balance - initial,
        expectancy_usd=(balance - initial) / (len(nets) * 1_000_000),
        max_drawdown_pct=max_dd,
        max_daily_loss_pct=max_daily_loss,
        **performance(nets, max(stamps) - min(stamps)),
    )
