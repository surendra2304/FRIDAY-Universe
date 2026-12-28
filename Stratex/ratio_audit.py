"""Reconcile paired ledgers from archive windows without the vectorized simulator."""

from decimal import Decimal
import math
import pandas as pd


def verify(dataset, rows):
    grid, names, _, (opens, lows, highs, funding), _, _ = dataset
    last = {}

    def number(x):
        return Decimal(str(x))

    for row in rows:
        key = row["rule"], row["scenario"]
        delay = {"base": 1, "stress": 1, "delay": 2}[key[1]]
        fee = Decimal(".001") if key[1] == "base" else Decimal(".002")
        start, end = (grid.get_loc(pd.Timestamp(row[k])) for k in ("start", "end"))
        detect = grid.get_loc(pd.Timestamp(row["detected"]))
        if (
            start != detect + delay
            or start <= last.get(key, -1)
            or end - start != row["bars"]
            or not 1 <= end - start <= 30
        ):
            raise ValueError("invalid timing or overlap")
        last[key] = end
        assets = [names.index(s) for s in row["markets"]]
        qty = [number(x) for x in row["qty"]]
        entry = [number(opens[start, k]) for k in assets]
        if (
            len(assets) != 2
            or len(set(assets)) != 2
            or len(qty) != 2
            or not qty[0] > 0 > qty[1]
            or max(abs(q * p) for q, p in zip(qty, entry)) > 125
            or abs(sum(q * p for q, p in zip(qty, entry))) > 10
        ):
            raise ValueError("invalid matched exposure")
        paid = Decimal(0)
        triggered = False
        for t in range(start, end + 1):
            value = cost = Decimal(0)
            for k, q, p in zip(assets, qty, entry):
                if t > start:
                    flow = -q * number(funding[t, k])
                    paid += flow * 2 if flow < 0 and key[1] != "base" else flow
                exit_price = number((opens if t == end else lows if q > 0 else highs)[t, k])
                value += q * (exit_price - p)
                cost += abs(q) * (p + exit_price) * fee
            net = value + paid - cost
            if t < end and net <= -10:
                if t + 1 != end:
                    raise ValueError("missed adverse exit")
                triggered = True
        if triggered != row["guard"] or (not triggered and end - start != 30):
            raise ValueError("incorrect exit")
        for k, v in dict(funding=paid, cost=cost, net=net).items():
            if not math.isclose(row[k], float(v), abs_tol=1.0e-9, rel_tol=1.0e-12):
                raise ValueError("cash flow discrepancy")
