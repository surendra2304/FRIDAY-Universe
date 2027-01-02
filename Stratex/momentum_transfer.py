"""Test paired demo signals under two explicit exit cost assumptions."""

import argparse
from decimal import Decimal
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
from crowded_trend import evaluate, HOLD
from demo_agreement import payments
from demo_signal_parity import directions, frame, END, FOUR, HERE
from lot_replay import rules, eligible
from mark_source import parse, ENDS
from mark_trigger import passes, prepare, step
from momentum_panel import remainder
import strategy_bar_patterns_inside_bar_4h as inside
import strategy_tsmom2_dual_crypto as dual


def signals(d):
    if len(d) != 934 or dual.ROC_LOOKBACK != 90 or dual.EMA_PERIOD != 200:
        raise ValueError("window or parameters")
    # 336 parallel evaluations with the same 599-candle history as the daemon.
    c, h, l = (d[k].to_numpy(float) for k in ("close", "high", "low"))
    avg = c[:336].copy()
    atr = h[:336] - l[:336]
    for j in range(1, 599):
        s = slice(j, j + 336)
        prev = c[j - 1 : j + 335]
        avg = avg * (1 - 2 / 201) + c[s] * (2 / 201)
        atr = atr * (1 - 1 / 14) + (np.maximum(h[s], prev) - np.minimum(l[s], prev)) / 14
    action = directions(inside, d)[-336:]
    roc = c[-336:] / c[-426:-90] - 1
    prev = c[-337:-1] / c[-427:-91] - 1
    trend = ((roc > 0) & (c[-336:] > avg)).astype(int) - ((roc < 0) & (c[-336:] < avg)).astype(int)
    cross = trend * (trend * prev <= 0)
    for i in (0, 167, 335):
        w = d.iloc[i : i + 599]
        if (
            cross[i] != directions(dual, w)[-1]
            or action[i] != directions(inside, w)[-1]
            or abs(atr[i] - dual.atr14(w).iloc[-1]) > 1e-8
        ):
            raise ValueError("strategy mismatch")
    return dict(dual=cross, inside=action, aligned=action * (trend == action), atr=atr)


def extra(root):
    pins = json.loads((HERE / "momentum_files.json").read_text())

    def read(name, digest):
        raw = gzip.decompress((root / name).read_bytes())
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("market evidence changed")
        return json.loads(raw)

    meta = read("symbols.gz", pins["meta"])
    if list(pins["files"]) != remainder(meta) or len(pins["files"]) != 24:
        raise ValueError("universe drift")
    out = {}
    missing = {}
    for s, digest in pins["files"].items():
        data = read(s + ".gz", digest)
        (m,) = [x for x in meta if x["symbol"] == s]
        filters = [
            x for x in m["filters"] if x["filterType"] in ("LOT_SIZE", "MARKET_LOT_SIZE", "MIN_NOTIONAL")
        ]
        try:
            spec = rules(dict(status=m["status"], filters=filters))
            d = frame(json.dumps(data["bars"]))
            marks = parse(json.dumps(data["marks"]), END)
            pay = payments(s, data["rates"], {}, END - 336 * FOUR, END)
            if any(t % FOUR for t in pay) or len(pay) >= 1000:
                raise ValueError("settlement clock")
            bars = d.tail(336).copy()
            if (bars.volume <= 0).any():
                raise ValueError("no trades")
        except ValueError as e:
            missing[s] = str(e)
            continue
        bars["funding"] = [pay.get(t, 0.0) for t in range(END - 336 * FOUR, END, FOUR)]
        out[s] = dict(bars=list(bars.itertuples(index=False)), marks=marks, spec=spec, **signals(d))
    return out, missing


def original(label, roots):
    panel = prepare(label, roots)
    for s, data in panel.items():
        if label == "recent":
            raw = gzip.decompress((roots[0] / f"{s}-demo.json.gz").read_bytes())
        else:
            raw = json.dumps(
                json.loads(gzip.decompress((roots[2] / f"{label}-{s}.json.gz").read_bytes()))["bars"]
            )
        d = frame(raw, start=ENDS[label] - 934 * FOUR)
        if not all(b.close == x for b, x in zip(data["bars"], d.close.tail(336))):
            raise ValueError("wrong series")
        data.update(signals(d))
    return panel


def plan(panel, key, delay):
    if delay not in (1, 2, 6):
        raise ValueError("delay")
    orders = {}
    locks = {}
    for i in range(336 - HOLD - delay - 1):
        t = i + 1 + delay
        locks = {s: k for s, k in locks.items() if k >= t}
        if len(locks) >= 6:
            continue
        options = []
        for s, p in panel.items():
            side = int(p[key][i])
            atr = float(p["atr"][i])
            if not side or s in locks or atr <= 0:
                continue
            b = p["bars"][i]
            options.append((-abs(b.close - b.open) / atr, s, side, 2 * atr))
        if not options:
            continue
        _, s, side, width = min(options)
        data = panel[s]
        e = data["bars"][t].open
        if 2 * width >= e:
            continue
        spec = data["spec"]
        raw = min(125 / e, 5 / (width + 0.002 * e + 0.008 * (e + width)))
        qty = Decimal(str(raw)) // spec["step"] * spec["step"]
        if eligible(spec, qty, e):
            orders[t] = dict(sym=s, entry=e, dist=width, qty=side * float(qty))
            locks[s] = t + HOLD
    return orders


def pricing(panel, bps):
    if bps not in (20, 80):
        raise ValueError("unregistered costs")

    def charge(p, age, b, stress, t):
        return step(p, age, b, panel[p["sym"]]["marks"][21 + t], stress, False, exit_bps=bps)

    return charge


def study(panel, end):
    results = {}
    ledgers = {}
    for rule in ("dual", "inside", "aligned"):
        cases = results[rule] = {}
        ledgers[rule] = {}
        for delay in (1, 2, 6):
            orders = plan(panel, rule, delay)
            for bps in (20, 80):
                key = f"wait{delay}_exit{bps}"

                def run(flip):
                    return evaluate(panel, orders, end, flip, True, execution=pricing(panel, bps))

                a, left = run(False)
                b, right = run(True)
                if not a["halt"] and not b["halt"]:

                    def slots(rows, sign):
                        return sorted((r["start"], r["sym"], r["entry"], sign * r["qty"]) for r in rows)

                    if slots(left, 1) != slots(right, -1):
                        raise ValueError("unequal entry streams")
                cases[key] = dict(trend=a, opposite=b, passed=passes(a, b) and len(panel) >= 16)
                ledgers[rule][key] = dict(trend=left, opposite=right)
    return results, ledgers


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("paths", nargs=5, type=Path)
    cli.add_argument("ledger", type=Path)
    args = cli.parse_args()
    results = {}
    counts = {}
    with args.ledger.open("x") as out:
        for label, end in {**ENDS, "transfer": END}.items():
            if label == "transfer":
                panel, missing = extra(args.paths[-1])
            else:
                panel = original(label, args.paths[:4])
            counts[label] = len(panel)
            if not panel:
                raise ValueError("no data")
            results[label], trades = study(panel, end)
            print(json.dumps({label: trades}, allow_nan=False), file=out)
    qualified = {
        rule: all(x["passed"] for v in results.values() for x in v[rule].values())
        for rule in ("dual", "inside", "aligned")
    }
    print(
        json.dumps(
            dict(orders=0, qualified=qualified, counts=counts, missing=missing, groups=results),
            allow_nan=False,
            indent=2,
        )
    )
