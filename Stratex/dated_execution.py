"""Offline liquidity and adverse-fill diagnostics on frozen hedge quantities."""

import argparse
from decimal import Decimal
import json
from pathlib import Path

import numpy as np
import pandas as pd

from carry_stress import prices
from dated_cash import HERE, SPLITS
from dated_minute import reconcile
from lot_replay import rules


def window(spot, future, qty, step, entry):
    """Capacity is a diagnostic. Never assume a missing leg traded."""
    if not (np.isfinite([qty, step]).all() and qty > 0 and step > 0):
        raise ValueError("invalid size")
    for d in [spot, future]:
        if (
            len(d) != 5
            or not np.isfinite(d[["open", "high", "low", "close", "volume"]]).all().all()
            or (d.volume < 0).any()
            or (d.low <= 0).any()
            or (d.low > d[["open", "close"]].min(axis=1)).any()
            or (d.high < d[["open", "close"]].max(axis=1)).any()
        ):
            raise ValueError("unusable five-minute window")
    lot = Decimal(str(step))
    capacity = Decimal(0)
    first = None
    for i, (a, b) in enumerate(zip(spot.volume, future.volume), 1):
        capacity += Decimal(str(min(a, b))) / 100 // lot * lot
        if first is None and capacity >= Decimal(str(qty)):
            first = i
    # Envelope over all five minutes, including residual unfilled scenarios.
    return dict(
        capacity=float(capacity),
        first_complete_minute=first,
        spot=float(spot.high.max() if entry else spot.low.min()),
        future=float(future.low.min() if entry else future.high.max()),
    )


def audit(root, split):
    raw = json.loads((HERE / "research" / "dated_minute" / (split + ".json")).read_bytes())
    reconcile(raw)
    files = json.loads((HERE / "dated_execution_files.json").read_bytes())
    asset = SPLITS[split][0]
    limits = json.loads((HERE / "dated_limits.json").read_bytes())[asset]
    step = rules(dict(status="TRADING", filters=list(limits["futures"].values())))["step"]
    for key in ("LOT_SIZE", "MARKET_LOT_SIZE"):
        increment = Decimal(limits["spot"][key]["stepSize"])
        if increment and step % increment:
            raise ValueError("mismatched steps")

    def get(s, kind, t):
        day = t.floor("D")
        name = f"{s}-1m-{day.date()}.zip"
        frame = prices(root / kind, {name: files[s][kind][name]}, pd.date_range(day, periods=1440, freq="min"))
        offset = t.hour * 60 + t.minute
        return frame.iloc[offset : offset + 5]

    checks = []
    for r in raw["persistent"]["stress"]["rows"]:
        s, q = r["contract"], r["qty"]
        if not s.startswith(asset + "_") or Decimal(str(q)) % step:
            raise ValueError("inconsistent ledger")
        snapshots = []
        for field in ("entry", "exit"):
            t = pd.Timestamp(r[field])
            snapshots.append(window(get(asset, "spot", t), get(s, "klines", t), q, float(step), field == "entry"))
        first, last = snapshots
        a, b, c, d = first["spot"], first["future"], last["spot"], last["future"]
        gross = q * (c - a + b - d)
        stressed = gross - q * (0.0025 * (a + c) + 0.002 * (b + d))
        thin = stressed - q * 0.0025 * (b + d)
        capped = bool(q * max(a, b) <= 500)
        feasible = capped and all(x["first_complete_minute"] for x in snapshots)
        checks.append(
            dict(
                contract=s,
                quantity=q,
                entry=first,
                exit=last,
                original_net=r["net"],
                within_budget=capped,
                complete=feasible,
                adverse_stress=stressed,
                adverse_thin=thin,
            )
        )
    complete = sum(x["complete"] for x in checks)
    return dict(
        episodes=len(checks),
        complete=complete,
        volume_supported_net=sum(x["adverse_stress"] for x in checks) if complete == len(checks) else None,
        hypothetical_stress=sum(x["adverse_stress"] for x in checks),
        hypothetical_thin=sum(x["adverse_thin"] for x in checks),
        checks=checks,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    print(json.dumps({split: audit(args.root, split) for split in SPLITS}, indent=2, allow_nan=False))
