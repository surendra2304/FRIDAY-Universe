"""One public demo depth observation. No account or order interface."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

from carry_depth import _book, _vwap
from carry_forward import _times
from dated_cash import HERE, size
from demo_pair_watch import public, VENUES

CONTRACTS = {"BTCUSDT": "BTCUSDT_270326", "ETHUSDT": "ETHUSDT_270326"}


def examine(pair, qty):
    _, end = _times(pair)
    a = _book(pair["spot"], False)
    b = _book(pair["futures"], True)
    ask = _vwap(a["asks"], qty)
    bid = _vwap(b["bids"], qty)
    close_ask = _vwap(b["asks"], qty)
    close_bid = _vwap(a["bids"], qty)
    return dict(
        orders=0,
        observed_ms=end,
        quantity=qty,
        bid_vwap=bid,
        ask_vwap=ask,
        premium_pct=100 * (bid / ask - 1),
        gross_capture=qty * (bid - ask),
        immediate_net=qty
        * (bid - ask + close_bid - close_ask - 0.001 * (ask + close_bid) - 0.0005 * (bid + close_ask)),
    )


def observe():
    limits = json.loads((HERE / "dated_limits.json").read_text())
    out = {}
    for s, t in CONTRACTS.items():
        with ThreadPoolExecutor(2) as pool:
            tasks = {k: pool.submit(public, k, "depth", symbol=s if k == "spot" else t, limit=20) for k in VENUES}
            pair = {k: v.result() for k, v in tasks.items()}
        qty = size(limits[s], _book(pair["spot"], False)["asks"][0][0], _book(pair["futures"], True)["bids"][0][0])
        row = examine(pair, qty)
        if qty * max(row["ask_vwap"], row["bid_vwap"]) > 500:
            raise ValueError("exceeds size cap")
        out[s] = dict(contract=t, pair=pair, result=row)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    snapshot = observe()
    with args.path.open("x") as f:
        json.dump(snapshot, f, allow_nan=False, indent=2)
    for symbol, x in snapshot.items():
        print(symbol, x["result"])
