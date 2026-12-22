"""Historical execution comparison. Uses frozen picks without fitting on new markets."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json

from family_screen import HOLD, REPLICA, MONTHS, episode, features, load_data, score

FRESH = dict(XLMUSDT="1", VETUSDT="1", FILUSDT=".1", ALGOUSDT="1",
             SANDUSDT="1", ICPUSDT=".01", INJUSDT=".1", HBARUSDT="1")
HERE = Path(__file__).resolve().parent


def confirmed(closes, i, side):
    return side * (closes[i-2] - closes[i-3]) > 0


def _credit(row, saving, start):
    row["costs"] -= saving
    row["net"] += saving
    for key in ("path", "lows"):
        row[key] = [v + saving if i >= start else v for i, v in enumerate(row[key])]


def net_orders(rows):
    """Refund each avoided fill once, without changing funding or mark exposure."""
    result = []
    last = {}
    for row in sorted(rows, key=lambda x: x["start"]):
        r = dict(row, carried=0.)
        key = (r["symbol"], r["stress"])
        prev = last.get(key)
        if prev and prev["start"] == r["start"]:
            raise ValueError("Duplicate round")
        if (prev and not r.get("force_split") and prev["end"] == r["start"] and prev["side"] == r["side"]
                and prev["exit_bar"] == 18 and prev["price"] == r["entry"]
                and r["side"] * (r["entry"] - prev["stop"]) > 0):
            r["carried"] = min(prev["units"], r["units"])
            fee = .002 if r["stress"] else .001
            saving = r["carried"] * r["entry"] * fee
            _credit(prev, saving, 18)
            _credit(r, saving, 0)
        last[key] = r
        result.append(r)
    return result


def verify_orders(rows):
    """Rebuild signed inventory changes and costs without using credited quantities."""
    turnover = net = charges = 0.
    orders = campaigns = 0
    groups = {}
    for row in rows:
        groups.setdefault(row["symbol"], []).append(row)
    for group in groups.values():
        group.sort(key=lambda r: r["start"])
        direction = 0
        previous = None
        symbol_net = 0.
        for row in group:
            target = row["side"] * row["units"]
            rate = .002 if row["stress"] else .001
            # Keep the outgoing inventory only for uninterrupted, unbreached
            # positions. A reversal is booked as a separate exit and entry.
            if previous is not None:
                held = (not row.get("force_split") and previous["stress"] == row["stress"] and direction*target > 0
                        and previous["end"] == row["start"] and previous["exit_bar"] == 18
                        and previous["price"] == row["entry"]
                        and direction*(previous["price"]-previous["stop"]) > 0)
                if not held:
                    amount = direction * previous["price"]
                    fee = abs(amount) * (.002 if previous["stress"] else .001)
                    turnover += abs(amount)
                    charges += fee
                    symbol_net += amount - fee
                    orders += 1
                    direction = 0
            if not direction:
                campaigns += 1
            change = target - direction
            if change:
                amount = change * row["entry"]
                fee = abs(amount) * rate
                turnover += abs(amount)
                charges += fee
                symbol_net -= amount + fee
                orders += 1
            symbol_net += row["funding"]
            direction = target
            previous = row
        amount = direction * previous["price"]
        fee = abs(amount) * rate
        orders += 1
        turnover += abs(amount)
        charges += fee
        symbol_net += amount - fee
        if abs(symbol_net - sum(r["net"] for r in group)) > 1e-6:
            raise ValueError("Netting does not reconcile")
        net += symbol_net
    if abs(charges - sum(r["costs"] for r in rows)) > 1e-6:
        raise ValueError("Fees do not reconcile")
    return dict(orders=orders, campaigns=campaigns, turnover=turnover, net=net, costs=charges)


def replay(job):
    root, symbol, picks = job
    manifest = HERE / "entry_panel.json" if symbol in FRESH else None
    d = load_data(root, symbol, manifest=manifest)
    bars = list(d.itertuples(index=False))
    signals = list(features(d).itertuples(index=False))
    closes = d.close.to_numpy()
    lot = (HOLD | REPLICA | FRESH)[symbol]
    rows = []
    for i in range(198, len(bars)-18, 18):
        t = bars[i].timestamp
        if t < MONTHS[0]:
            continue
        f = signals[i]
        chosen = picks[t.strftime("%Y-%m")][f.regime]
        for family in ("momentum", chosen):
            if family == "cash":
                continue
            side = int(getattr(f, family))
            if not side:
                continue
            for stress in (False, True):
                trade = episode(bars, i, side, f.atr, lot, stress)
                if trade is not None:
                    rows.append(dict(symbol=symbol, start=t, end=bars[i+18].timestamp,
                                     family=family, stress=stress, side=side, entry=bars[i].open,
                                     stop=bars[i].open-side*2.5*f.atr,
                                     confirmed=family != "reversion" or confirmed(closes, i, side),
                                     **trade))
    return rows


def compare(root, panel, picks, prior=None):
    with ProcessPoolExecutor(max_workers=4) as pool:
        jobs = [(root, symbol, picks) for symbol in panel]
        rows = [r for records in pool.map(replay, jobs) for r in records]
    results = {}
    for mode, stress in (("base", False), ("stress", True)):
        selector = [r for r in rows if r["stress"] == stress and r["family"] != "momentum"]
        momentum = [r for r in rows if r["stress"] == stress and r["family"] == "momentum"]
        arms = dict(selector=selector, confirmed=[r for r in selector if r["confirmed"]],
                    momentum=momentum, netted=net_orders(momentum))
        if prior:
            for name in ("selector", "momentum"):
                actual = score(arms[name], panel)
                if json.loads(json.dumps(actual)) != prior[mode][name]:
                    raise ValueError(f"Control drift for {mode} {name}")
        report = results[mode] = {}
        for name, trades in arms.items():
            report[name] = score(trades, panel, lower_quantile=.0125)
            report[name]["carried_rounds"] = sum(r.get("carried", 0) > 0 for r in trades)
        report["netted"]["inventory_check"] = verify_orders(arms["netted"])
        for candidate, control in (("confirmed", "selector"), ("netted", "momentum")):
            a, b = report[candidate], report[control]
            a["net_change"] = a["net"] - b["net"]
            if a["net_change"] <= 0:
                a["failed"].append("control")
    return results


def study(root):
    first, second = [json.loads((HERE / name).read_text())
                     for name in ("family_results.json", "family_replica_results.json")]
    picks = first["picks"]
    if picks != second["picks"] or any(v not in ("cash", "funding", "reversion")
                                       for m in picks.values() for v in m.values()):
        raise ValueError("Unexpected decision set")
    return dict(original=compare(root, HOLD, picks, first),
                replication=compare(root, REPLICA, picks, second),
                fresh=compare(root, FRESH, picks))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("archive", type=Path)
    print(json.dumps(study(p.parse_args().archive), allow_nan=False, indent=2))
