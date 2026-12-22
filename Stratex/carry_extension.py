"""FU-X108. Revalue the same six paper markets through December 20."""
import argparse
import json
from pathlib import Path
from statistics import mean

import pandas as pd

from carry_filter import replication_history
from carry_stress import STEPS, REPLICATION, evaluate, load_window, prices
from funding_replay import attach_funding


def december(root, symbol):
    data = json.loads(Path(__file__).with_name("december_prices.json").read_text())[symbol]
    payments = json.loads(Path(__file__).with_name("december_funding.json").read_text())[symbol]
    grid = pd.date_range("2026-12-01", "2026-12-21", freq="4h", tz="UTC", inclusive="left")
    bars, marks, spot = (prices(root / kind, data[kind], grid)
                         for kind in ("klines", "markPriceKlines", "spot"))
    rates = pd.DataFrame(payments, columns=["calc_time", "last_funding_rate"])
    rates["last_funding_rate"] = rates.last_funding_rate.astype(float)
    # attach_funding checks timestamps against every expected eight-hour
    # boundary, allowing subsecond publication offsets only.
    rates["funding_interval_hours"] = 8
    return attach_funding(bars, marks, rates).assign(
        spot_open=spot.open, spot_close=spot.close, mark_open=marks.open,
        mark_close=marks.close, mark_high=marks.high)


def compare(before, after, symbol, policy, extra_bps):
    joined = pd.concat([before, after], ignore_index=True)
    if after.empty or not joined.timestamp.diff().iloc[1:].eq(pd.Timedelta(hours=4)).all():
        raise ValueError("Incomplete extension")
    previous, extended = (evaluate(frame, symbol, True, policy=policy, extra_bps=extra_bps)
                          for frame in (before, joined))
    prior, end = previous["net"], extended["net"]
    return dict(symbol=symbol, policy=policy, extra_bps=extra_bps, previous_net=prior,
                incremental_net=None if prior is None or end is None else end - prior,
                extended=extended)


def study(root):
    rows = []
    for symbol in STEPS | REPLICATION:
        load = load_window if symbol in STEPS else replication_history
        before, after = load(root, symbol, 2026), december(root, symbol)
        for policy in ("continuous", "filtered"):
            for extra in (0, 1, 3):
                rows.append(compare(before, after, symbol, policy, extra))
    summary = []
    for policy in ("filtered", "continuous"):
        for extra in (0, 1, 3):
            matched = [r for r in rows if r["symbol"] in REPLICATION
                       and r["policy"] == policy and r["extra_bps"] == extra]
            item = dict(policy=policy, extra_bps=extra)
            if all(r["incremental_net"] is not None for r in matched):
                item.update(prior=mean(float(r["previous_net"]) for r in matched),
                            incremental=mean(float(r["incremental_net"]) for r in matched),
                            extended=mean(float(r["extended"]["net"]) for r in matched))
            else:
                item.update(incomplete=True)
            summary.append(item)
    return dict(replication_usdt_per_10000=summary, results=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    print(json.dumps(study(parser.parse_args().archive), allow_nan=False, indent=2))
