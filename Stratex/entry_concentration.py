"""Private diagnostic of historical demo entry concentration. No order path."""

from decimal import Decimal
from settled_signal_review import performance, validate, units
from stop_budget_audit import audit, num

FOUR = 14400000
PROOFS = {"V43_GATE2_PROOF", "V43_GATE3_PROOF"}


def select(rows, *, cap=None, per_bar=False):
    """The only information used at entry is the clock and prior occupied slots."""
    accepted = []
    active = []
    peak = 0
    last_bar = None
    prior = -1
    for r in rows:
        t = r["time"]
        if type(t) is not int or t <= prior:
            raise ValueError("ambiguous order")
        prior = t
        active = [end for end in active if end is None or end >= t]
        if (cap is not None and len(active) >= cap) or (per_bar and last_bar == t // FOUR):
            continue
        accepted.append(t)
        last_bar = t // FOUR
        active.append(r["end"])
        peak = max(peak, len(active))
    return accepted, peak


def analyze(entries, marks):
    rows = sorted((e for e in entries if e["owner"] not in PROOFS), key=lambda e: e["time"])
    for e in rows:
        if (
            type(e["net"]) is not int
            or e["open"] is not (e["end"] is None)
            or (not e["open"] and (type(e["end"]) is not int or e["end"] < e["time"]))
        ):
            raise ValueError("bad episode")
    pending = [e["symbol"] for e in rows if e["open"]]
    if (
        not rows
        or len(pending) != len(set(pending))
        or set(pending) != set(marks)
        or any(type(x) is not int for x in marks.values())
    ):
        raise ValueError("incomplete open mark coverage")

    def summarize(kept):
        closed = [e["net"] for e in kept if not e["open"]]
        open_net = [e["net"] + marks[e["symbol"]] for e in kept if e["open"]]
        result = performance(closed)
        marked = sum(closed) + sum(open_net)
        floor = sum(closed) - sum(sorted((x for x in closed if x > 0), reverse=True)[:2])
        return dict(
            **result,
            accepted=len(kept),
            skipped=len(rows) - len(kept),
            outstanding=len(open_net),
            marked_net=marked,
            minus_two=floor,
            mean_closed=sum(closed) / len(closed) if closed else None,
            passes=len(closed) >= 100 and (result["profit_factor"] or 0) >= 1.2 and min(sum(closed), marked, floor) > 0,
        )

    out = {}
    for tag, cap, one in (("baseline", None, False), ("first", None, True), ("three", 3, False), ("combined", 3, True)):
        selected, peak = select(rows, cap=cap, per_bar=one)
        ids = set(selected)
        out[tag] = dict(peak=peak, **summarize([r for r in rows if r["time"] in ids]))
        if tag == "first":
            out["later"] = summarize([r for r in rows if r["time"] not in ids])
    for k in ("accepted", "count", "net", "marked_net", "outstanding"):
        if out["baseline"][k] != out["first"][k] + out["later"][k]:
            raise ValueError("cash split mismatch")
    return out


def review(entries, book, snapshot):
    validate(entries, book)
    verified = audit(snapshot)
    if "mark_mismatch" in verified["flags"] or not snapshot["paused"]:
        raise ValueError("expected reconciled paused snapshot")
    if any(e["open"] and e["owner"] in PROOFS for e in entries):
        raise ValueError("open proof")
    if any(max(e["time"], e["end"] or 0) > num(snapshot["t"]) * 1000 for e in entries):
        raise ValueError("snapshot predates fills")
    marks = {k: units(value) for k, value in snapshot["floating_by_symbol"].items()}
    if set(marks) != {v[0] for v in snapshot["positions"]} or sum(marks.values()) != units(snapshot["floating"]):
        raise ValueError("unreconciled exchange marks")
    for symbol, _, q, mark, entry in snapshot["positions"]:
        implied = num(q) * (num(mark) - num(entry))
        if abs(implied - Decimal(marks[symbol]) * Decimal(".00000001")) >= Decimal("0.0001"):
            raise ValueError("inconsistent exchange mark")
    if sum(e["net"] for e in entries) + units(book["income"]["TRANSFER"]) != units(snapshot["wallet"]):
        raise ValueError("wallet mismatch")
    return dict(unit="1e-8 USDT", orders=0, entries_authorized=False, cases=analyze(entries, marks))
