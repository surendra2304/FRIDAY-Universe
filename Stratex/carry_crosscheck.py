"""FU-X123. Independent event loop for the two hedges surviving annual stress."""
import argparse
from decimal import Decimal
import json
from pathlib import Path

import numpy as np

from carry_years import history


def replay(d, symbol, delay=0, credit=1.):
    if delay not in (0, 1, 6) or credit not in (.5, 1.):
        raise ValueError("unsupported scenario")
    step = Decimal({"BTCUSDT": ".001", "XRPUSDT": "1"}[symbol])
    cash = peak = 5000.
    dd = totals = paid = fees = basis = 0.
    qty = 0.
    low = float('inf')
    pending = None
    earliest = 180
    events = []
    rates = (d.funding_per_unit / d.mark_open).to_numpy()
    if not np.isfinite(rates).all() or not d.timestamp.diff().iloc[1:].dt.total_seconds().eq(14400).all():
        raise ValueError("invalid funding or dates")
    for i, b in enumerate(d.itertuples(index=False)):
        if qty:
            flow = qty * b.funding_per_unit
            paid += flow * (2 if flow < 0 else credit)
        if i >= earliest and b.timestamp.day == 1 and b.timestamp.hour == 0 and pending is None:
            trailing = sum(rates[i-180:i])
            if qty and trailing <= 1e-14:
                pending = ("filter", i+delay)
            elif not qty and trailing * 3 > .0054 + 1e-14:
                pending = ("open", i+delay)
        action = None
        if pending and i == pending[1]:
            action, pending = pending[0], None
        if action == "open":
            spot, perp = b.spot_open, b.open
            qty = float((Decimal(str(cash))/4 / Decimal(str(spot)) // step) * step)
            if qty <= 0:
                raise ValueError("below minimum size")
            entry = str(b.timestamp)
            opening = qty*(spot*.0019 + perp*.0014)
            collateral = cash - qty*spot - opening
            paid = 0.
        if not qty:
            continue
        closing = action in ("filter", "guard")
        mark = b.mark_open if closing else b.mark_high
        buffer = collateral + paid + qty * (perp-mark) - qty*mark*.0114
        if buffer <= 0:
            raise ValueError("insufficient collateral")
        low = min(low, buffer)
        s, f = (b.spot_open, b.open) if closing else (b.spot_close, b.close)
        costs = opening + qty * (s*.0019 + f*.0014)
        pnl = qty * ((s-spot) + (perp-f))
        equity = cash + pnl + paid - costs
        peak = max(peak, equity)
        dd = max(dd, (peak-equity)*100/peak)
        if closing or i == len(d)-1:
            events.append(dict(entry=entry, last_bar=str(b.timestamp), reason=action if closing else "end",
                               units=qty, funding=paid, basis=pnl, costs=costs, net=equity-cash))
            totals += paid
            fees += costs
            basis += pnl
            qty = 0.
            cash = equity
            if action == "guard":
                earliest = i+181
        elif b.mark_close >= 2.5 * perp:
            # A scheduled filter exit cannot defer the collateral guard.
            pending = ("guard", i+1)
    return dict(entries=len(events), events=events, net=cash-5000, costs=fees, funding=totals,
                basis=basis, minimum_buffer=low if events else None, drawdown_pct=dd)


def check(root):
    reference = json.loads(Path(__file__).with_name("carry_years.json").read_text())
    result = {}
    for symbol in ("BTCUSDT", "XRPUSDT"):
        d = history(root, symbol)
        standard = reference[symbol]["extra_3bp"]["cooled"]
        baseline = replay(d, symbol)
        for key in ("net", "costs", "basis", "funding", "entries", "drawdown_pct", "minimum_buffer"):
            if abs(baseline[key]-standard[key]) > 1e-7:
                raise ValueError(f"{symbol} mismatch on {key}")
        result[symbol] = dict(reference=baseline, delay_4h=replay(d, symbol, 1),
                              delay_24h=replay(d, symbol, 6), half_credit=replay(d, symbol, 0, .5),
                              combined=replay(d, symbol, 6, .5))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    print(json.dumps(check(parser.parse_args().root), allow_nan=False, indent=2))
