"""Independent diagnostic for one flat USDT demo grant. No account mutations.

Rebuild flat-to-flat episodes from exchange trades. Match each commission and
realized P&L to income by market and trade id, and allocate funding to inventory
open at settlement. An account identity alone never clears a measurement alert.
"""

from collections import defaultdict
from decimal import Decimal, InvalidOperation


def require(condition, message):
    if not condition:
        raise ValueError(message)


def money(x):
    try:
        value = Decimal(str(x))
    except InvalidOperation as exc:
        raise ValueError("malformed amount") from exc
    require(value.is_finite(), "invalid amount")
    return value


def _bridge(rows, episodes, start, pnl):
    """Classify claims before allocating cash. No fuzzy or first-wins matches."""
    lookup = defaultdict(set)
    totals = defaultdict(Decimal)
    counts = defaultdict(int)
    issues = defaultdict(int)
    errors = defaultdict(Decimal)
    for i, ep in enumerate(episodes):
        for key in ("entry_order_id", "order_id"):
            for oid in ep[key]:
                lookup[ep["symbol"], key, oid].add(i)
    claims = []
    uses = defaultdict(int)
    for row in rows:
        if row.get("venue") != "binance_futures" or row.get("record_type", "FILL") != "FILL":
            continue
        end = money(row["exit_time"]) * 1000
        if end < start:
            continue
        entry = money(row["entry_time"]) * 1000
        require(0 < entry <= end and end > start and entry != start, "invalid reset boundary or timing")
        local = money(row["net_pnl"])
        totals["local_net"] += local
        if entry < start:
            counts["stale"] += 1
            totals["stale_net"] += local
            continue
        refs = {k: str(row.get(k) or "") for k in ("entry_order_id", "order_id")}
        hits = [lookup[row["symbol"], k, v] for k, v in refs.items() if v]
        candidates = set().union(*hits)
        # Even conflicting references can invalidate another claimant.
        for i in candidates:
            uses[i] += 1
        index = next(iter(candidates)) if len(candidates) == 1 and all(hits) else None
        claims.append((row, refs, index, local))

    linked = set()
    for row, refs, i, local in claims:
        if i is None:
            reason = "identity_conflict" if any(refs.values()) else "no_link"
        elif uses[i] > 1:
            reason = "duplicate"
        elif episodes[i]["end"] is None:
            reason = "still_open"
        else:
            ep = episodes[i]
            linked.add(i)
            gross, fees = money(row["gross_pnl"]), money(row["fees"])
            adjustments = dict(
                gross_adjustment=ep["gross"] - gross,
                fee_adjustment=fees - ep["fees"],
                net_adjustment=gross - fees - local,
            )
            for key, value in adjustments.items():
                totals[key] += value
            bad = (
                ep["side"] != row["side"]
                or ep["owner"] != row["strategy"]
                or ep["owner"] == "unattributed"
                or ep["quantity"] != money(row["qty"])
            )
            cash = any(abs(x) > Decimal("0.00000001") for x in adjustments.values())
            if money(row["exit_time"]) * 1000 + 1000 < ep["end"]:
                issues["early_exit"] += 1
            if bad:
                issues["metadata"] += 1
            if cash:
                issues["cash"] += 1
            if not refs["order_id"]:
                reason = "entry_only"
            elif not refs["entry_order_id"]:
                reason = "exit_only"
            elif bad:
                reason = "metadata_conflict"
            elif cash:
                reason = "cash_mismatch"
            else:
                reason = "matched"
            errors[reason] += sum(adjustments.values())
            counts[reason] += 1
            continue
        counts[reason] += 1
        totals["unlinked_local"] += local

    unknown = 0
    for i, ep in enumerate(episodes):
        if ep["end"] is None:
            totals["open_cash"] += ep["net"]
        elif i not in linked:
            unknown += 1
            totals["unlinked_net"] += ep["net"]
        else:
            totals["closed_funding"] += ep["funding"]
    # Unlinked exchange net already includes its funding.
    settled = (
        totals["local_net"]
        - totals["stale_net"]
        - totals["unlinked_local"]
        + totals["gross_adjustment"]
        + totals["fee_adjustment"]
        + totals["net_adjustment"]
        + totals["closed_funding"]
        + totals["unlinked_net"]
        + totals["open_cash"]
    )
    require(abs(settled - pnl) < Decimal("1e-18"), "ledger bridge does not balance")
    return dict(
        rows=dict(counts),
        linked_issues=dict(issues),
        cash_correction_by_link={k: str(v) for k, v in errors.items()},
        unlinked_closed=unknown,
        settled_net=str(pnl),
        **{key: str(value) for key, value in totals.items()},
    )


def reconcile(income, trades, positions, tags, wallet, start, *, include_episodes=False, booked_rows=None):
    require(type(start) is int and start > 0, "invalid start")
    seen = set()
    receipts = {}
    events = defaultdict(list)
    totals = defaultdict(Decimal)
    for r in income:
        kind = r["incomeType"]
        identity = (kind, str(r["tranId"]))
        require(identity not in seen and identity[1] not in ("", "None"), "duplicate or missing income id")
        seen.add(identity)
        require(r["asset"] == "USDT" and type(r["time"]) is int, "unsupported settlement")
        ts = r["time"]
        value = money(r["income"])
        totals[kind] += value
        if kind == "TRANSFER":
            require(ts == start and value == 5000 and identity[1] == "0", "unexpected transfer")
            continue
        symbol = r["symbol"]
        require(symbol.endswith("USDT") and ts > start, "not a post-grant receipt")
        if kind == "FUNDING_FEE":
            events[symbol].append((ts, -1, value))
        else:
            require(kind in ("REALIZED_PNL", "COMMISSION"), "unexplained cash movement")
            key = (symbol, str(r["tradeId"]), kind)
            require(key not in receipts and key[1].isdigit(), "ambiguous trade income")
            receipts[key] = (ts, value)
    require(totals["TRANSFER"] == 5000, "missing grant")
    expected = {}
    for p in positions:
        sym = p["symbol"]
        q = money(p["positionAmt"])
        require(q and p["positionSide"] == "BOTH" and sym not in expected, "invalid position")
        expected[sym] = q
    owners = defaultdict(list)
    for t in tags:
        if (
            t.get("venue") == "binance_futures"
            and t.get("venue_env") == "https://demo-fapi.binance.com"
            and t.get("order_id")
            and money(t["ts"]) * 1000 > start
        ):
            owners[t["symbol"], str(t["order_id"])].append(t)
    trade_ids = set()
    for t in trades:
        sym = t["symbol"]
        tid = str(t["id"])
        ts = t["time"]
        require(
            (sym, tid) not in trade_ids and tid.isdigit() and type(ts) is int and ts > start, "duplicate or stale trade"
        )
        trade_ids.add((sym, tid))
        require(
            t["commissionAsset"] == "USDT"
            and t["positionSide"] == "BOTH"
            and t["side"] in ("BUY", "SELL")
            and money(t["qty"]) > 0,
            "unsupported trade",
        )
        for kind, v in (("COMMISSION", -money(t["commission"])), ("REALIZED_PNL", money(t["realizedPnl"]))):
            key = (sym, tid, kind)
            if not v and key not in receipts:
                continue
            require(key in receipts, "missing cash receipt")
            stamp, amount = receipts.pop(key)
            require(amount == v and stamp // 1000 == ts // 1000, "cash receipt mismatch")
        events[sym].append((ts, int(tid), t))
    require(not receipts, "unmatched cash receipt")

    def blank():
        return dict(count=0, gross=Decimal(0), fees=Decimal(0), funding=Decimal(0), net=Decimal(0), wins=0, losses=0)

    books = {key: defaultdict(blank) for key in ("open", "closed")}

    episodes = []
    links = []

    def record(status, names, gross, fees, funding, opened, closed):
        name = next(iter(names)) if len(names) == 1 else "unattributed"
        b = books[status][name]
        net = gross - fees + funding
        if booked_rows is not None:
            links.append(
                dict(
                    symbol=sym,
                    owner=name,
                    side=side,
                    quantity=quantity,
                    entry_order_id=entries,
                    order_id=exits,
                    gross=gross,
                    fees=fees,
                    funding=funding,
                    net=net,
                    end=closed,
                )
            )
        if include_episodes:
            episodes.append(dict(start=opened, end=closed, net=str(net), owner=name))
        b["count"] += 1
        b["net"] += net
        b["gross"] += gross
        b["fees"] += fees
        b["funding"] += funding
        if status == "closed":
            b["wins"] += int(net > 0)
            b["losses"] += int(net < 0)

    for sym, stream in events.items():
        seconds = {ts // 1000 for ts, i, _ in stream if i >= 0}
        qty = gross = fees = funding = Decimal(0)
        names = set()
        for ts, i, event in sorted(stream, key=lambda x: x[:2]):
            if i < 0:
                require(ts // 1000 not in seconds and qty != 0, "ambiguous funding ownership")
                funding += event
                continue
            t = event
            delta = money(t["qty"]) * (1 if t["side"] == "BUY" else -1)
            pnl = money(t["realizedPnl"])
            if not qty:
                opened = ts
                entries, exits = set(), set()
                quantity = Decimal(0)
            if booked_rows is not None:
                require(str(t.get("orderId", "")).isdigit() and int(t["orderId"]) > 0, "missing order identity")
            if qty * delta >= 0:
                require(not pnl, "opening fill has realized income")
                entries.add(str(t["orderId"]))
                quantity += abs(delta)
                labels = owners[sym, str(t["orderId"])]
                side = "LONG" if delta > 0 else "SHORT"
                names.add(
                    labels[0]["strategy"]
                    if len(labels) == 1 and labels[0].get("strategy") and labels[0].get("side") == side
                    else "unattributed"
                )
            else:
                if booked_rows is not None:
                    exits.add(str(t["orderId"]))
                require(abs(delta) <= abs(qty), "inventory reversal requires split accounting")
            gross += pnl
            fees += money(t["commission"])
            qty += delta
            if not qty:
                record("closed", names, gross, fees, funding, opened, ts)
                names = set()
                gross = fees = funding = Decimal(0)
        require(qty == expected.pop(sym, Decimal(0)), "inventory mismatch")
        if qty:
            record("open", names, gross, fees, funding, opened, None)
    require(not expected, "missing opening fills")
    pnl = sum(b["net"] for group in books.values() for b in group.values())
    require(pnl + 5000 == sum(totals.values()), "cash allocation mismatch")
    residual = money(wallet) - 5000 - pnl
    require(not residual, "wallet discrepancy")

    def encode(values):
        return {k: str(v) if isinstance(v, Decimal) else v for k, v in values.items()}

    return dict(
        entries_authorized=False,
        **({"bridge": _bridge(booked_rows, links, start, pnl)} if booked_rows is not None else {}),
        **({"episodes": episodes} if include_episodes else {}),
        residual=str(residual),
        income=encode(totals),
        trades=len(trade_ids),
        receipts=len(seen),
        **{k: {s: encode(b) for s, b in g.items()} for k, g in books.items()},
    )


def collect(reader, tags, start, *, include_episodes=False, booked_rows=None):
    """Read one bounded page per market. Reject saturation or moving balances."""
    require(reader.base_url == "https://demo-fapi.binance.com", "demo reader required")

    def wallet():
        values = [money(a["walletBalance"]) for a in reader.account()["assets"] if a["asset"] == "USDT"]
        require(len(values) == 1, "expected one USDT balance")
        return values[0]

    opening = wallet()
    rows = reader.income(start)
    first = {}
    for row in rows:
        if row["incomeType"] in ("COMMISSION", "REALIZED_PNL"):
            symbol = row["symbol"]
            value = int(row["tradeId"])
            first[symbol] = min(value, first.get(symbol, value))
    trades = []
    for symbol, low in sorted(first.items()):
        page = reader.signed_get("/fapi/v1/userTrades", {"symbol": symbol, "fromId": low, "limit": 1000})
        require(len(page) < 1000 and all(x["symbol"] == symbol for x in page), "incomplete venue history")
        trades.extend(page)
    current = reader.open_positions()
    require(wallet() == opening, "wallet changed during audit")
    return reconcile(
        rows, trades, current, tags, opening, start, include_episodes=include_episodes, booked_rows=booked_rows
    )
