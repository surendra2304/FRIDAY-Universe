"""Reconcile frozen paired fills and delay the spot leg. No exchange access."""

import argparse
from decimal import Decimal as D
import json
from pathlib import Path

import pandas as pd

from carry_stress import prices
from dated_cash import HERE, SPLITS


def reprice(spot, future, orders, quantity, entry, lag):
    if len(spot) != 240 or len(future) != 240 or lag not in (0, 1, 3):
        raise ValueError("invalid window")
    previous = 0
    total = missing = spot_value = future_value = D(0)
    moves = [D(0)] * 240

    def positive(x):
        n = D(str(x))
        if not n.is_finite() or n <= 0:
            raise ValueError("invalid fill input")
        return n

    def capacity(value):
        v = D(str(value))
        if not v.is_finite() or v < 0:
            raise ValueError("invalid volume")
        return v / 100

    for row in orders:
        t = row["minute"]
        q = positive(row["units"])
        requested = positive(row["requested"])
        if (
            type(t) is not int
            or not previous < t < 240
            or q % D(".001")
            or requested % D(".001")
            or not q <= requested <= min(capacity(spot.volume.iloc[t - 1]), capacity(future.volume.iloc[t - 1]))
            or q > capacity(future.volume.iloc[t])
            or q * positive(future.low.iloc[t]) < 5
        ):
            raise ValueError("unreconciled dated slice")
        total += q
        previous = t
        future_value += q * positive((future.low if entry else future.high).iloc[t])
        moves[t] += q
        k = t + lag
        if k >= 240 or capacity(spot.volume.iloc[k]) < q or q * positive(spot.low.iloc[k]) < 5:
            missing += q
            continue
        moves[k] -= q
        spot_value += q * positive((spot.high if entry else spot.low).iloc[k])
    if total != positive(quantity):
        raise ValueError("incomplete schedule")
    outstanding = peak = D(0)
    for change in moves:
        outstanding += change
        peak = max(peak, outstanding)
    if outstanding != missing:
        raise ValueError("inconsistent exposure")
    valid = not missing and (not entry or max(spot_value, future_value) <= 500)
    raw = (future_value - spot_value) * (1 if entry else -1)
    cash = raw - spot_value * D(".0025") - future_value * D(".002")
    return dict(
        missing=float(missing),
        peak_unmatched_qty=float(peak),
        budget_violation=bool(entry and max(spot_value, future_value) > 500),
        cash=float(cash) if valid else None,
        thin=float(cash - future_value * D(".0025")) if valid else None,
    )


def audit(root):
    base = HERE / "research" / "dated_minute"
    schedule = json.loads((base / "pacing.json").read_bytes())
    files = json.loads((HERE / "dated_execution_files.json").read_bytes())

    def load(market, kind, t):
        start = t.floor("D")
        name = f"{market}-1m-{start.date()}.zip"
        d = prices(root / kind, {name: files[market][kind][name]}, pd.date_range(start, periods=1440, freq="min"))
        offset = t.hour * 60 + t.minute
        return d.iloc[offset : offset + 240]

    result = {}
    for split, (s, _, _) in SPLITS.items():
        rows = json.loads((base / (split + ".json")).read_bytes())["persistent"]["stress"]["rows"]
        cases = {str(lag): [] for lag in (0, 1, 3)}
        for trade, plan in zip(rows, schedule[split]["rows"], strict=True):
            contract = trade["contract"]
            if plan["contract"] != contract or plan["units"] != trade["qty"]:
                raise ValueError("unexpected fill schedule")
            # Never turn a failed execution into a completed trade by resampling.
            if not plan["complete"]:
                for group in cases.values():
                    group.append(dict(contract=contract, reason="original_incomplete", net=None, thin=None))
                continue
            books = {}
            for field in ("entry", "exit"):
                t = pd.Timestamp(trade[field])
                books[field] = (load(s, "spot", t), load(contract, "klines", t))
            for key, group in cases.items():
                legs = {k: reprice(*books[k], plan[k]["fills"], plan["units"], k == "entry", int(key)) for k in books}
                valid = all(x["cash"] is not None for x in legs.values())
                net = sum(x["cash"] for x in legs.values()) if valid else None
                thin = sum(x["thin"] for x in legs.values()) if valid else None
                if key == "0" and (not valid or abs(net - plan["net"]) > 1.0e-8 or abs(thin - plan["thin"]) > 1.0e-8):
                    raise ValueError("original cash flow mismatch")
                group.append(dict(contract=contract, net=net, thin=thin, **legs))
        result[split] = {}
        for key, group in cases.items():
            count = sum(x["net"] is not None for x in group)
            result[split][key] = dict(
                complete=count,
                episodes=len(group),
                net=sum(x["net"] for x in group) if count == len(group) else None,
                thin=sum(x["thin"] for x in group) if count == len(group) else None,
                rows=group,
            )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    print(json.dumps(audit(parser.parse_args().root), indent=2, allow_nan=False))
