"""Four-hour paired participation feasibility. Never places or authorizes orders."""

import argparse
from decimal import Decimal, ROUND_CEILING
import json
from pathlib import Path

import numpy as np
import pandas as pd

from carry_stress import prices
from dated_cash import HERE, SPLITS
from dated_minute import reconcile

# The pinned BTC and ETH quarterly step is 0.001. Both spot steps divide it.
STEP = Decimal(".001")


def paced(a, b, qty, entry):
    for x in (a, b):
        if (
            len(x) != 240
            or not np.isfinite(x[["open", "high", "low", "close", "volume"]]).all().all()
            or (x.volume < 0).any()
            or (x.low <= 0).any()
            or (x.low > x[["open", "close"]].min(axis=1)).any()
            or (x.high < x[["open", "close"]].max(axis=1)).any()
        ):
            raise ValueError("invalid window")
    q = Decimal(str(qty))
    if not q.is_finite() or q <= 0 or q % STEP:
        raise ValueError("invalid units")
    remaining = int(q / STEP)
    fills = []
    spot = future = 0.0
    sign = 1 if entry else -1

    def output(reason):
        complete = reason == "filled"
        return dict(
            complete=complete,
            reason=reason,
            fills=fills,
            remaining=float(remaining * STEP),
            cash=sign * (future - spot) - 0.0025 * spot - 0.002 * future if complete else None,
            thin=sign * (future - spot) - 0.0025 * spot - 0.0045 * future if complete else None,
        )

    def available(x):
        return int(Decimal(str(x)) / 100 // STEP)

    def minimum(x):
        return int((Decimal(5) / Decimal(str(x)) / STEP).to_integral_value(rounding=ROUND_CEILING))

    for i in range(1, 240):
        # Only the preceding closed minute is available to the sizing rule.
        plan = min(remaining, available(a.volume.iloc[i - 1]), available(b.volume.iloc[i - 1]))
        floor = minimum(min(a.close.iloc[i - 1], b.close.iloc[i - 1]))
        if plan < floor:
            continue
        if 0 < remaining - plan < floor:
            plan = remaining - floor
            if plan < floor:
                continue
        # Dated leg first. The next minute may fill less than was requested.
        lots = min(plan, available(b.volume.iloc[i]))
        if lots < minimum(b.low.iloc[i]):
            continue
        if lots > available(a.volume.iloc[i]) or lots < minimum(a.low.iloc[i]):
            return output("unmatched_spot")
        units = float(STEP * lots)
        spot += units * (a.high.iloc[i] if entry else a.low.iloc[i])
        future += units * (b.low.iloc[i] if entry else b.high.iloc[i])
        remaining -= lots
        fills.append(dict(minute=i, requested=float(plan * STEP), units=units))
        if not remaining:
            if entry and max(spot, future) > 500:
                return output("over_budget")
            return output("filled")
    return output("incomplete")


def report(root, split):
    raw = json.loads((HERE / "research" / "dated_minute" / (split + ".json")).read_bytes())
    reconcile(raw)
    files = json.loads((HERE / "dated_execution_files.json").read_bytes())
    asset = SPLITS[split][0]
    limits = json.loads((HERE / "dated_limits.json").read_bytes())[asset]
    if (
        Decimal(limits["futures"]["LOT_SIZE"]["stepSize"]) != STEP
        or Decimal(limits["futures"]["MARKET_LOT_SIZE"]["stepSize"]) != STEP
        or STEP % Decimal(limits["spot"]["LOT_SIZE"]["stepSize"])
        or Decimal(limits["spot"]["NOTIONAL"]["minNotional"]) != 5
        or Decimal(limits["futures"]["MIN_NOTIONAL"]["notional"]) != 5
    ):
        raise ValueError("different lot or notional constraints")

    def get(s, kind, t):
        stamp = t.floor("D")
        name = f"{s}-1m-{stamp.date()}.zip"
        frame = prices(root / kind, {name: files[s][kind][name]}, pd.date_range(stamp, periods=1440, freq="min"))
        offset = t.hour * 60 + t.minute
        return frame.iloc[offset : offset + 240]

    rows = []
    for r in raw["persistent"]["stress"]["rows"]:
        sym, q = r["contract"], r["qty"]
        steps = []
        for field in ("entry", "exit"):
            t = pd.Timestamp(r[field])
            steps.append(paced(get(asset, "spot", t), get(sym, "klines", t), q, field == "entry"))
        ok = all(v["complete"] for v in steps)
        rows.append(
            dict(
                contract=sym,
                units=q,
                entry=steps[0],
                exit=steps[1],
                complete=ok,
                net=sum(v["cash"] for v in steps) if ok else None,
                thin=sum(v["thin"] for v in steps) if ok else None,
            )
        )
    full = all(v["complete"] for v in rows)
    return dict(
        episodes=len(rows),
        complete=sum(v["complete"] for v in rows),
        net=sum(v["net"] for v in rows) if full else None,
        thin=sum(v["thin"] for v in rows) if full else None,
        rows=rows,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    print(json.dumps({s: report(args.root, s) for s in SPLITS}, indent=2, allow_nan=False))
