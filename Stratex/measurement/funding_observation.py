"""Read-only observation of one demo funding event. Keep inputs private."""

from decimal import Decimal
import hashlib
import json

from measurement.demo_settled_book import money, require

TARGET = 1798704000000
ZERO = Decimal(0)


def _quantities(positions):
    amounts = {s: money(q) for s, q in positions.items()}
    require(
        amounts and all(s.isalnum() and s.endswith("USDT") and q != 0 for s, q in amounts.items()),
        "invalid exposure",
    )
    return amounts


def _estimates(positions, quotes, asof, wallet, target):
    require(
        type(asof) is int and type(target) is int and target == TARGET and 0 < target - asof <= 600000,
        "bad forecast time",
    )
    require(money(wallet) > 0, "invalid opening wallet")
    amounts = _quantities(positions)
    values = {}
    for row in quotes:
        sym = row["symbol"]
        require(sym not in values and sym in amounts, "unexpected quote")
        require(
            row["nextFundingTime"] == target
            and type(row["time"]) is int
            and 0 <= asof - row["time"] <= 20000,
            "stale or mistimed quote",
        )
        mark = money(row["markPrice"])
        rate = money(row["lastFundingRate"])
        require(mark > 0 and abs(rate) < 1, "invalid mark or rate")
        q = amounts[sym]
        values[sym] = (-q * mark * rate, abs(q) * mark)
    require(set(values) == set(amounts), "missing quote")
    return values


def freeze(**raw):
    _estimates(**raw)
    material = json.dumps(raw, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(material).hexdigest()


def _snapshot(raw, digest, *, positions, observed, wallet, income):
    require(freeze(**raw) == digest, "changed projection")
    require(_quantities(positions) == _quantities(raw["positions"]), "position change")
    target = raw["target"]
    require(type(observed) is int and 0 < observed - target < 3600000, "outside verification interval")
    values = _estimates(**raw)
    posted = {}
    seen = set()
    for row in income:
        sym = row["symbol"]
        ref = str(row["tranId"])
        ts = row["time"]
        require(
            row["asset"] == "USDT"
            and row["incomeType"] == "FUNDING_FEE"
            and ref.isdigit()
            and ref not in seen
            and sym in values
            and sym not in posted,
            "unmatched or repeated receipt",
        )
        require(type(ts) is int and target <= ts <= observed and ts < target + 60000, "outside settlement")
        seen.add(ref)
        posted[sym] = money(row["income"])
    residual = money(wallet) - money(raw["wallet"]) - sum(posted.values(), ZERO)
    return values, posted, residual


def progression(raw, digest, snapshots):
    """Offline, post-settlement diagnostic. Missing receipts never authorize a score."""
    require(bool(snapshots), "missing observations")
    previous = raw["target"]
    known = {}
    samples = []
    score = None
    for snap in snapshots:
        values, posted, residual = _snapshot(raw, digest, **snap)
        observed = snap["observed"]
        require(observed > previous, "unordered observations")
        current = {str(r["tranId"]): (r["symbol"], r["time"], money(r["income"])) for r in snap["income"]}
        require(known.items() <= current.items(), "missing or changed receipt")
        samples.append(dict(elapsed_ms=observed - raw["target"], count=len(posted), residual=str(residual)))
        if len(posted) == len(values):
            score = compare(raw, digest, **snap)
        known, previous = current, observed
    return dict(entries_authorized=False, samples=samples, score=score)


def compare(raw, digest, *, positions, observed, wallet, income):
    values, posted, residual = _snapshot(
        raw, digest, positions=positions, observed=observed, wallet=wallet, income=income
    )
    total = sum(posted.values(), ZERO)
    require(residual == 0, "wallet mismatch")
    missing = sorted(values.keys() - posted.keys())
    errors = {s: paid - values[s][0] for s, paid in posted.items()}

    def sign(x):
        return int(x > 0) - int(x < 0)

    def count(bps):
        return sum(-projected * 10000 > size * bps for projected, size in values.values())

    return dict(
        entries_authorized=False,
        complete=not missing,
        missing=missing,
        receipts=len(posted),
        projected=str(sum(a for a, _ in values.values())),
        actual=str(total),
        signed_error=None if missing else str(sum(errors.values(), ZERO)),
        absolute_error=None if missing else str(sum(map(abs, errors.values()), ZERO)),
        largest_error=None if missing else str(max(map(abs, errors.values()))),
        wrong_sign=sum(sign(v) != sign(values[s][0]) for s, v in posted.items()),
        projected_over_20=count(20),
        projected_over_40=count(40),
        actual_over_20=sum(-v * 10000 > values[s][1] * 20 for s, v in posted.items()),
        actual_over_40=sum(-v * 10000 > values[s][1] * 40 for s, v in posted.items()),
    )
