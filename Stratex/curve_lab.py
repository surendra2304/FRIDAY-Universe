"""FU-X125. Offline paired USD-M futures screens, no spot account or orders."""
from decimal import Decimal
from pathlib import Path
import argparse
import json

import numpy as np
import pandas as pd

from carry_years import history
from carry_stress import prices
from lot_replay import rules, eligible

HERE = Path(__file__).parent
CAPITAL = 5000.


def signals(perp, near, rate, i, horizon):
    """+1 buys perp and sells near. Negative signs collect perp funding."""
    if i < 180 or horizon <= 0:
        raise ValueError("insufficient history")
    basis = near[i-2]/perp[i-2]-1
    projection = rate[i-180:i].sum()*horizon/180
    edge = .65*basis - projection
    if not np.isfinite(edge):
        raise ValueError("invalid signal")
    return dict(basis_capture=int(basis > .012),
                funding_capture=-int(projection > .008),
                projected_spread=int(np.sign(edge)) if abs(edge) > .008 else 0,
                discount_repair=-int(basis < -.003 and projection >= 0),
                benchmark_long=1, benchmark_short=-1)


def settle(first, second, receipts, qty, stress):
    """Equal units on opposite legs. Ring-fence 2500 per side, including liquidation fees."""
    rate = .002 if stress else .001
    paths = []
    margin = CAPITAL
    funding = np.zeros(len(receipts))
    for index, ((p, low, high), q) in enumerate(zip((first, second), (qty, -qty))):
        if len(p) != len(receipts) or not np.isfinite(p+low+high+receipts).all():
            raise ValueError("unaligned or invalid data")
        adverse = np.where(q > 0, low, high)
        adverse[-1] = p[-1]
        if index == 0:
            flows = -q*receipts
            flows[0] = 0
            funding = np.cumsum(flows + np.minimum(flows, 0)*int(stress))
        def equity(x):
            return q*(x-p[0]) - abs(q)*rate*(x+p[0]) + (funding if index == 0 else 0.)
        buffer = CAPITAL/2 + equity(adverse) - .01*abs(q)*adverse
        margin = min(margin, float(buffer.min()))
        if margin <= 0:
            raise ValueError("isolated margin exhausted")
        paths.append(equity(p))
    cost = abs(qty)*rate*sum(a[0][0]+a[0][-1] for a in (first, second))
    path = paths[0]+paths[1]
    peak = np.maximum.accumulate(np.r_[0., path])[1:]
    return dict(net=float(path[-1]), funding=float(funding[-1]), cost=float(cost),
                min_margin=margin, drawdown=float((peak-path).max()), peak=float(path.max()),
                trough=float(path.min()))


def dated(root, s, date, shift):
    expiry = date + pd.offsets.QuarterEnd(shift+1)
    friday = expiry - pd.Timedelta(days=(expiry.day_of_week-4) % 7)
    symbol = s + "_" + friday.strftime("%y%m%d")
    grid = pd.date_range(date, date+pd.DateOffset(months=2), freq="4h", inclusive="left")
    if grid[-1] >= friday - pd.Timedelta(days=14):
        raise ValueError("too near delivery")
    manifest = json.loads((HERE/"curve_data.json").read_text())[symbol]
    keys = {symbol+"-4h-"+(date+pd.DateOffset(months=i)).strftime("%Y-%m")+".zip" for i in (0, 1)}
    frame = prices(root/"klines", {k: manifest[k] for k in keys}, grid)
    if (frame.volume <= 0).any():
        raise ValueError("empty dated bar")
    return symbol, frame


def screen(root, s, audit):
    frame = history(root, s)
    filters = json.loads((HERE/"curve_filters.json").read_text())["symbols"]
    limits = [rules(filters[s+suffix]) for suffix in ("", "_270326", "_270625")]
    rows = []
    for stamp in pd.date_range("2022-01-01", "2026-10-01", freq="QS", tz="UTC"):
        if (s == "ETHUSDT" or stamp.year >= 2025) != audit:
            continue
        near, front = dated(root, s, stamp, 0)
        start = int(frame.timestamp.searchsorted(stamp))
        # First two days are reserved for observation. The very first quarter
        # needs a full 30-day warm-up and is dropped for identical holding periods.
        if start < 180:
            continue
        i = start+12
        last = start+len(front)-1
        near_array = np.full(len(frame), np.nan)
        near_array[start:last+1] = front.close
        signal = signals(frame.close.to_numpy(), near_array,
                         (frame.funding_per_unit/frame.mark_open).to_numpy(), i, last-i)
        perp = frame.iloc[start:last+1].reset_index(drop=True)
        choices = [(s, near, perp, front, signal, limits[:2], perp.funding_per_unit.to_numpy())]
        if stamp.year >= 2024:
            far, back = dated(root, s, stamp, 1)
            slope = back.close[10]/front.close[10]-1
            calendar = dict(calendar_capture=int(slope > .01),
                            calendar_repair=-int(slope < -.003),
                            calendar_long=1, calendar_short=-1)
            choices.append((near, far, front, back, calendar, limits[1:], np.zeros(len(front))))
        for a, b, x, y, directions, pair, fees in choices:
            for delay in (0, 1):
                sl = slice(12+delay, None)
                first, second = [[d[k].to_numpy()[sl] for k in ("open", "low", "high")]
                                 for d in (x, y)]
                steps = [r["step"] for r in pair]
                step = max(steps)
                if any(step % unit != 0 for unit in steps):
                    raise ValueError("incompatible lot")
                units = Decimal(1000) / Decimal(str(max(first[0][0],second[0][0]))) // step * step
                if not all(eligible(r, units, p[0][0]) for r, p in zip(pair, (first, second))):
                    raise ValueError("ineligible leg")
                for name, side in directions.items():
                    for stress in (False, True):
                        record = dict(symbol=s, date=str(stamp.date()), first=a, second=b, rule=name,
                                      delay=delay, stress=stress, qty=float(units)*side)
                        if side:
                            record.update(settle(first, second, fees[sl], float(units)*side, stress))
                        rows.append(record)
    return rows


def summarize(rows):
    output = {}
    for s in sorted({r["symbol"] for r in rows}):
        for name in sorted({r["rule"] for r in rows if r["symbol"] == s}):
            cells = {}
            for delay, stress, label in [(0, False, "base"), (0, True, "stress"), (1, True, "late")]:
                trades = [r for r in rows if r["symbol"] == s and r["rule"] == name
                          and r["delay"] == delay and r["stress"] == stress and r["qty"]]
                cash = peak = CAPITAL
                dd = 0.
                for r in trades:
                    dd = max(dd, r["drawdown"], peak-cash-r["trough"])
                    peak = max(peak, cash+r["peak"])
                    cash += r["net"]
                cells[label] = dict(trades=len(trades), wins=sum(r["net"]>0 for r in trades),
                                    net=round(cash-CAPITAL, 4), dd_pct=round(100*dd/CAPITAL, 4),
                                    fees=round(sum(r["cost"] for r in trades), 4))
            output[s+"-"+name] = cells
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    ledger = []
    for symbol in (("BTCUSDT", "ETHUSDT") if args.audit else ("BTCUSDT",)):
        ledger.extend(screen(args.root, symbol, args.audit))
    args.out.write_text(json.dumps(summarize(ledger), allow_nan=False, indent=2)+"\n")
    args.out.with_suffix(".jsonl").write_text("".join(json.dumps(r, allow_nan=False)+"\n" for r in ledger))
