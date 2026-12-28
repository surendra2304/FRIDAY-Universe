"""Offline sensitivity of sequential fills on a bounded public demo snapshot stream."""

import argparse
import hashlib
import json
import math
from pathlib import Path

from carry_depth import _book, _vwap
from carry_forward import INTERVAL, _times
from demo_pair_watch import amount, roundtrip, SYMBOLS, VENUES


def compare(symbol, first, second, exit_pair, qty):
    # Each alternative starts with the same lot size. Decide on the second
    # quote and only use the third quote for the hypothetical unwind.
    pairs = first, second, exit_pair
    windows = [_times(x) for x in pairs]
    if windows[0][0] // INTERVAL != windows[-1][1] // INTERVAL:
        raise ValueError("funding boundary in short window")
    for i in (1, 2):
        if not 0 < windows[i][0] - windows[i - 1][1] <= 6000:
            raise ValueError("out of order or missing snapshot")
        for venue in VENUES:
            prev, new = [p[venue]["book"] for p in pairs[i - 1 : i + 1]]
            if new["lastUpdateId"] < prev["lastUpdateId"]:
                raise ValueError("sequence regression")
            if new["lastUpdateId"] == prev["lastUpdateId"] and any(new[k] != prev[k] for k in ("asks", "bids")):
                raise ValueError("inconsistent sequence")
    base = roundtrip(symbol, first, exit_pair, [], qty)
    ask = _vwap(_book(second["spot"], False)["asks"], qty)
    bid = _vwap(_book(second["futures"], True)["bids"], qty)
    buy, short, sell, cover = [base[k] for k in ("spot_buy", "futures_sell", "spot_sell", "futures_buy")]

    def result(spot_first):
        drift = (1 - bid / short if spot_first else ask / buy - 1) * 10000
        abort = drift > 10 + 1e-9
        if spot_first:
            a, b, c, d = (buy, 0, sell, 0) if abort else (buy, bid, sell, cover)
        else:
            a, b, c, d = (0, short, 0, cover) if abort else (ask, short, sell, cover)
        fees = qty * ((a + c) * 0.001 + (b + d) * 0.0005)
        net = qty * ((c - a) + (b - d)) - fees
        stress = net - qty * 0.0009 * (a + b + c + d)
        if not all(math.isfinite(x) for x in (drift, net, stress)):
            raise ValueError("nonfinite cash flow")
        return dict(
            aborted=abort,
            second_leg_bps=drift,
            fees=fees,
            net=net,
            stress_net=stress,
            delta_vs_simultaneous=net - base["net"],
        )

    return dict(
        spot_first=result(True),
        futures_first=result(False),
        simultaneous=base,
        observed_lag_ms=windows[1][1] - windows[0][1],
    )


def report(raw):
    header, *samples = [json.loads(line) for line in raw.splitlines()]
    if (
        header["mode"] != "OBSERVATION_ONLY"
        or header["venues"] != VENUES
        or header["period_ms"] != 3000
        or header["samples"] != 36
        or len(samples) != 36
        or any(i != v["index"] or set(v["pairs"]) != set(SYMBOLS) for i, v in enumerate(samples))
    ):
        raise ValueError("incomplete or reordered stream")
    summary = {}
    for s in SYMBOLS:
        rows, errors = [], []
        for i in range(34):
            triple = [v["pairs"][s] for v in samples[i : i + 3]]
            try:
                if any("unavailable" in v for v in triple):
                    raise ValueError("missing book")
                size = amount(s, header["filters"][s], triple[0])
                rows.append(dict(index=i, **compare(s, *triple, size)))
            except (ValueError, KeyError) as exc:
                errors.append(dict(index=i, reason=str(exc)))
        item = dict(valid=len(rows), errors=errors, rows=rows)
        if rows:
            item["lag_ms"] = [f(r["observed_lag_ms"] for r in rows) for f in (min, max)]
            for order in ("spot_first", "futures_first"):
                values = [r[order] for r in rows]
                item[order] = dict(
                    aborts=sum(r["aborted"] for r in values),
                    worst_bps=max(r["second_leg_bps"] for r in values),
                    worst_delta=min(r["delta_vs_simultaneous"] for r in values),
                    worst_stress=min(r["stress_net"] for r in values),
                    best_net=max(r["net"] for r in values),
                )
        summary[s] = item
    return dict(orders=0, source_sha256=hashlib.sha256(raw).hexdigest(), markets=summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    print(json.dumps(report(parser.parse_args().source.read_bytes()), indent=2, allow_nan=False))
