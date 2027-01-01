"""Compare two observed marks per venue. Public book data only."""

import hashlib
import json
import math
from pathlib import Path
import time

from carry_depth import REPLICATION, STEPS, _book, _vwap, measure
from carry_forward import report
from demo_pair_watch import decimal_check, receipt_sum, replay

ROOT = Path(__file__).parent / "research"
PINS = {
    "dec22_forward/start.json": "1df81b2250debfefc511016b3c49030e771b1fe46936e949f69a95772ac5018e",
    "dec22_forward/mark11.json": "f5246617768564b10283a35f808b8b7e432c891fe883447e8eac24118bf4df74",
    "dec22_forward/mark12.json": "10244b9ce1c0b06bfd9c3f807f766a24e05747ff12b6434e271ae5e968398d57",
    "demo_pair_132/initial.json": "08382775efb471b5000d4462eaf8cca339ee0ed3c41f30595e8f51325acaf3e2",
    "demo_pair_132/mark02.json": "f4c276bb3d6065e81bbf35dade73b97faca2ab670ff96398fd40fcda55b3a9ee",
    "demo_pair_132/mark03.json": "b1e6bb501b0670fe97c893d6e6f3e300b22003ad3f0fd29948997284f16261bc",
}


def extension(old, new, before, after):
    if after <= before or after > time.time_ns() // 1000000 + 500:
        raise ValueError("mark time")
    if new[: len(old)] != old:
        raise ValueError("revised receipts")


def change(old, new, prior, current):
    extension(prior, current, old["observed_ms"], new["observed_ms"])
    if old["quantity"] != new["quantity"] or old["entry_ms"] != new["entry_ms"]:
        raise ValueError("changed entry")
    return dict(
        **new,
        prior_net=old["net"],
        prior_ms=old["observed_ms"],
        new_receipts=len(current) - len(prior),
        funding_since_prior=new["funding"] - old["funding"],
        basis_since_prior=new["gross"] - old["gross"],
        fee_change=new["fees"] - old["fees"],
    )


def reference(start, mark):
    names = set(STEPS | REPLICATION)
    result = report(start, mark)
    if (
        any(set(group) != names for group in (start, mark["quotes"], mark["receipts"]))
        or result["status"] != "OBSERVATION_ONLY"
        or mark["errors"]
    ):
        raise ValueError("incomplete mark")
    data = {}
    for s, x in result["results"].items():
        first, last, payments = start[s], mark["quotes"][s], mark["receipts"][s]
        q = x["coins"]
        opening = measure(s, first["spot"], first["futures"])
        sell = _vwap(_book(last["spot"], False)["bids"], q)
        cover = _vwap(_book(last["futures"], True)["asks"], q)
        turnover = q * (opening["spot_buy"] + opening["futures_sell"] + sell + cover)
        _, adverse = receipt_sum(s, x["opened_ms"], x["marked_ms"], payments, q)
        row = dict(
            quantity=q,
            entry_ms=x["opened_ms"],
            observed_ms=x["marked_ms"],
            receipts=x["payments"],
            net=x["net"],
            gross=x["gross"],
            fees=x["fees"],
            funding=x["funding"],
            stress_net=x["gross"] + adverse - x["fees"] - 0.0009 * turnover,
        )
        if not all(math.isfinite(v) for v in row.values()):
            raise ValueError("invalid mark")
        decimal_check(first, last, payments, row)
        data[s] = row
    return data


def snapshot():
    payload = {}
    for name, pin in PINS.items():
        path = ROOT / name
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != pin:
            raise ValueError("changed published observation")
        payload[path.stem] = json.loads(content)
    a, b = [reference(payload["start"], payload[k]) for k in ("mark11", "mark12")]
    ref = {s: change(a[s], b[s], *(payload[k]["receipts"][s] for k in ("mark11", "mark12"))) for s in a}
    root = ROOT / "demo_pair_132"
    c, d = [replay(root / "initial.json", root / name) for name in ("mark02.json", "mark03.json")]
    demo = {s: change(c[s], d[s], *(payload[k]["marks"][s]["payments"] for k in ("mark02", "mark03"))) for s in c}
    return dict(status="OBSERVATION_ONLY", orders=0, reference=ref, demo=demo)


if __name__ == "__main__":
    print(json.dumps(snapshot(), sort_keys=True, allow_nan=False, indent=2))
