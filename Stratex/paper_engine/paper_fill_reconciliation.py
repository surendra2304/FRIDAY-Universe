"""Paper-only simulated fill reconciliation for Stratex.

This module keeps a separate record for each simulated paper fill and checks
the fill price against a reference market price for the same time. It never
places an exchange order and never reads trading credentials.
"""

from __future__ import annotations

import json
import logging
import math
import os
import time
from collections import Counter
from typing import Any, Iterable

PAPER_ONLY = True
DEFAULT_TOLERANCE_BPS = 20.0
DEFAULT_STALE_SECONDS = 300.0

_TOLERANCE_ENV_NAMES = (
    "PAPER_FILL_TOLERANCE_BPS",
    "PAPER_FILL_RECONCILIATION_TOLERANCE_BPS",
)
_STALE_ENV_NAMES = (
    "PAPER_FILL_STALE_SECONDS",
    "PAPER_FILL_RECONCILIATION_STALE_SECONDS",
)


def _finite(value: Any) -> bool:
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return False
    return math.isfinite(number)


def paper_fill_ledger_path() -> str:
    return os.getenv("PAPER_FILL_LEDGER", "paper_fills.jsonl")


logger = logging.getLogger("stratex.paper_fill_reconciliation")


def _env_float(names: tuple[str, ...], default: float) -> float:
    for name in names:
        value = os.getenv(name)
        if value is None or value.strip() == "":
            continue
        try:
            number = float(value)
        except (TypeError, ValueError):
            continue
        if math.isfinite(number) and number >= 0:
            return number
    return default


def get_reconciliation_tolerance_bps() -> float:
    """Return the configured paper fill tolerance in basis points."""
    return _env_float(_TOLERANCE_ENV_NAMES, DEFAULT_TOLERANCE_BPS)


def get_reconciliation_stale_seconds() -> float:
    """Return the configured maximum reference candle age in seconds."""
    return _env_float(_STALE_ENV_NAMES, DEFAULT_STALE_SECONDS)


def _stable_fill_id(fill: dict[str, Any]) -> str:
    fill_id = fill.get("fill_id")
    if fill_id is not None and str(fill_id).strip() != "":
        return str(fill_id)
    symbol = str(fill.get("symbol") or "unknown")
    side = str(fill.get("side") or "unknown")
    fill_time = fill.get("fill_time")
    # A clock-based fallback makes a retry of an incomplete record a new
    # fill. An implicit identifier must be derived from its own timestamp.
    if isinstance(fill_time, bool) or not _finite(fill_time) or float(fill_time) < 0:
        raise ValueError("invalid implicit fill timestamp")
    millis = float(fill_time) * 1000
    if not math.isfinite(millis):
        raise ValueError("invalid implicit fill timestamp")
    return f"paper-fill-{symbol}-{side}-{int(millis)}"


def _normalize_paper_fill(fill: dict[str, Any]) -> dict[str, Any]:
    record = dict(fill)
    record["fill_id"] = _stable_fill_id(record)
    record["paper_only"] = PAPER_ONLY
    record.setdefault("status", "FILLED")
    return record


_PAPER_FILL_IDENTITY_FIELDS = (
    "symbol", "side", "quantity", "fill_price", "fill_time", "reference_price",
    "reference_time", "source", "strategy", "timeframe",
)


def record_paper_fill_once(fill: dict[str, Any], path: str | None = None) -> dict[str, Any] | None:
    """Record one paper fill once, using its stable fill id for idempotency.

    A write failure is logged loudly and returns None. The paper flow must keep
    working; a fill is never silently dropped and never marked reconciled here.
    """
    ledger_path = path or paper_fill_ledger_path()
    if fill.get("paper_only", PAPER_ONLY) is not True:
        logger.error("PAPER FILL LEDGER REJECTED reason=invalid_paper_provenance")
        return None
    if fill.get("status", "FILLED") != "FILLED":
        logger.error("PAPER FILL LEDGER REJECTED reason=invalid_fill_status")
        return None
    if "fill_id" in fill:
        supplied = fill["fill_id"]
        if not isinstance(supplied, str) or not supplied.strip() or supplied != supplied.strip():
            logger.error("PAPER FILL LEDGER REJECTED reason=invalid_fill_id")
            return None
    try:
        record = _normalize_paper_fill(fill)
    except (TypeError, ValueError, OverflowError):
        logger.error("PAPER FILL LEDGER REJECTED reason=invalid_implicit_fill_id")
        return None
    fill_id = record["fill_id"]

    try:
        # Each worker opens its own lock descriptor. The OS releases it if that
        # worker exits, so a recovery worker can replay safely after a restart.
        ledger_path = os.path.realpath(ledger_path)
        os.makedirs(os.path.dirname(ledger_path), exist_ok=True)
        import fcntl

        with open(ledger_path + ".lock", "a", encoding="utf-8") as guard:
            fcntl.flock(guard.fileno(), fcntl.LOCK_EX)
            records = read_paper_fills(ledger_path)
            if any(item.get("reconciliation_reason") == "corrupt_fill_record" for item in records):
                logger.error("PAPER FILL LEDGER READ FAILED reason=corrupt_fill_record fill_id=%s", fill_id)
                return None
            matching = [item for item in records if item.get("fill_id") == fill_id]
            if len(matching) > 1:
                logger.error("PAPER FILL LEDGER CONFLICT reason=duplicate_fill_id fill_id=%s", fill_id)
                return None
            if matching:
                existing = matching[0]
                if existing.get("paper_only", PAPER_ONLY) is not True:
                    logger.error("PAPER FILL LEDGER CONFLICT reason=invalid_paper_provenance fill_id=%s", fill_id)
                    return None
                # A cancelled or pending order row is not a fill receipt.
                # Do not clear a durable outbox just because its ID matches.
                if existing.get("status", "FILLED") != "FILLED":
                    logger.error("PAPER FILL LEDGER CONFLICT reason=invalid_fill_status fill_id=%s", fill_id)
                    return None
                comparable = json.loads(json.dumps(record, default=str))
                # JSON booleans are not numeric fill values even though
                # Python equality treats True as 1 and False as 0. Do not
                # acknowledge a conflicting persisted fill on replay.
                if any(
                    isinstance(existing.get(key), bool) != isinstance(comparable.get(key), bool)
                    or existing.get(key) != comparable.get(key)
                    for key in _PAPER_FILL_IDENTITY_FIELDS
                ):
                    logger.error("PAPER FILL LEDGER CONFLICT fill_id=%s", fill_id)
                    return None
                return existing
            return append_paper_fill(record, path=ledger_path)
    except Exception as exc:
        logger.error(
            "PAPER FILL LEDGER WRITE FAILED fill_id=%s path=%s error=%s",
            fill_id,
            ledger_path,
            type(exc).__name__,
        )
        print(
            f"PAPER FILL LEDGER WRITE FAILED fill_id={fill_id} path={ledger_path} error={type(exc).__name__}",
            flush=True,
        )
        return None

def read_paper_fills(path: str | None = None) -> list[dict[str, Any]]:
    """Read paper fill records from the JSONL ledger."""
    ledger_path = path or paper_fill_ledger_path()
    if not os.path.exists(ledger_path):
        return []
    records: list[dict[str, Any]] = []
    # Read physical lines independently so corrupt UTF-8 cannot hide
    # the valid fills before or after the damaged record.
    with open(ledger_path, "rb") as handle:
        for line_number, raw_line in enumerate(handle, 1):
            line = raw_line.strip()
            if not line:
                continue
            try:
                # An append to an unterminated record would join two JSON
                # objects on one line. Hold the outbox until the ledger is
                # repaired instead of acknowledging a fill we cannot replay.
                record = json.loads(line.decode("utf-8")) if raw_line.endswith(b"\n") else None
            except (UnicodeDecodeError, json.JSONDecodeError):
                record = None
            if not isinstance(record, dict):
                records.append(
                    {
                        "fill_id": f"corrupt-line-{line_number}",
                        "paper_only": PAPER_ONLY,
                        "status": "FILLED",
                        "reconciled": False,
                        "reconciliation_reason": "corrupt_fill_record",
                    }
                )
                continue
            record.setdefault("paper_only", PAPER_ONLY)
            records.append(record)
    return records


def append_paper_fill(fill: dict[str, Any], path: str | None = None) -> dict[str, Any]:
    """Append one paper-only fill record and return the normalized record."""
    ledger_path = path or paper_fill_ledger_path()
    record = dict(fill)
    record["paper_only"] = PAPER_ONLY
    record.setdefault("status", "FILLED")
    record.setdefault("fill_id", f"paper-fill-{int(time.time() * 1000)}")
    record.setdefault("created_at_utc", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    os.makedirs(os.path.dirname(os.path.abspath(ledger_path)), exist_ok=True)
    with open(ledger_path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, sort_keys=True, default=str) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    return record


def _validated_limit(value: float | None, configured, name: str) -> float:
    if value is None:
        value = configured()
    if isinstance(value, bool) or not _finite(value) or float(value) < 0:
        raise ValueError(f"invalid reconciliation limit: {name}")
    return float(value)


def reconcile_fill(
    fill: dict[str, Any],
    reference_price: float | None = None,
    reference_time: float | None = None,
    tolerance_bps: float | None = None,
    stale_seconds: float | None = None,
) -> dict[str, Any]:
    tolerance_bps = _validated_limit(tolerance_bps, get_reconciliation_tolerance_bps, "tolerance_bps")
    stale_seconds = _validated_limit(stale_seconds, get_reconciliation_stale_seconds, "stale_seconds")
    """Reconcile one paper fill against a reference market price."""
    result = dict(fill)
    result.setdefault("paper_only", PAPER_ONLY)

    fill_price = fill.get("fill_price")
    fill_time = fill.get("fill_time")

    if reference_price is None:
        reference_price = fill.get("reference_price")
    if reference_time is None:
        reference_time = fill.get("reference_time")

    reason: str | None = None
    reconciled = False
    price_difference: float | None = None
    price_difference_bps: float | None = None

    if result["paper_only"] is not True:
        reason = "invalid_paper_provenance"
    elif fill.get("status", "FILLED") != "FILLED":
        reason = "invalid_fill_status"
    elif not _finite(fill_price):
        reason = "missing_fill_price"
    elif isinstance(fill_price, bool) or float(fill_price) <= 0:
        reason = "invalid_fill_price"
    elif isinstance(fill_time, bool):
        reason = "invalid_fill_time"
    elif not _finite(fill_time):
        reason = "missing_fill_time"
    elif float(fill_time) < 0:
        reason = "invalid_fill_time"
    elif isinstance(reference_time, bool) or (_finite(reference_time) and float(reference_time) < 0):
        reason = "invalid_reference_time"
    elif not _finite(reference_price):
        reason = "no fresh reference price"
    elif isinstance(reference_price, bool) or float(reference_price) <= 0:
        reason = "invalid_reference_price"
    else:
        reference_price_f = float(reference_price)
        delta = float(fill_price) - reference_price_f
        bps = abs(delta) / reference_price_f * 10000.0
        if not math.isfinite(bps):
            reason = "invalid_price_difference"
        else:
            price_difference, price_difference_bps = delta, bps
            stale = not _finite(reference_time) or abs(float(reference_time) - float(fill_time)) > stale_seconds
            if stale:
                reason = "no fresh reference price"
            elif bps <= tolerance_bps:
                reconciled = True
            else:
                reason = "price_difference_exceeds_tolerance"

    result.update(
        {
            "reference_price": reference_price if _finite(reference_price) else None,
            "reference_time": reference_time if not isinstance(reference_time, bool) and _finite(reference_time) else None,
            "price_difference": price_difference,
            "price_difference_bps": price_difference_bps,
            "reconciled": reconciled,
            "reconciliation_reason": reason,
            "reconciliation_tolerance_bps": tolerance_bps,
            "reconciliation_stale_seconds": stale_seconds,
        }
    )
    return result


def reconcile_paper_fills(
    fills: Iterable[dict[str, Any]] | None = None,
    path: str | None = None,
    reference_prices: dict[str, tuple[float, float]] | None = None,
    tolerance_bps: float | None = None,
    stale_seconds: float | None = None,
) -> dict[str, Any]:
    tolerance_bps = _validated_limit(tolerance_bps, get_reconciliation_tolerance_bps, "tolerance_bps")
    stale_seconds = _validated_limit(stale_seconds, get_reconciliation_stale_seconds, "stale_seconds")
    """Reconcile all paper fills and return counts, details and price differences."""
    if fills is None:
        fills = read_paper_fills(path)

    fill_list = list(fills)
    reference_prices = reference_prices or {}

    if not fill_list:
        return {
            "status": "no_paper_fills",
            "message": "No paper fills recorded.",
            "total_paper_fills": 0,
            "reconciled": 0,
            "unreconciled": 0,
            "unreconciled_fills": [],
            "average_price_difference_bps": 0.0,
            "worst_price_difference_bps": 0.0,
            "reconciliation_tolerance_bps": tolerance_bps,
            "reconciliation_stale_seconds": stale_seconds,
            "paper_only": PAPER_ONLY,
            "fills": [],
        }

    reconciled_fills: list[dict[str, Any]] = []
    unreconciled_fills: list[dict[str, Any]] = []
    differences: list[float] = []
    id_counts = Counter(
        key for fill in fill_list if isinstance(key := fill.get("fill_id"), str) and key.strip()
    )

    for fill in fill_list:
        fill_id = fill.get("fill_id")
        if fill.get("reconciliation_reason") == "corrupt_fill_record":
            unresolved_reason = "corrupt_fill_record"
        elif fill.get("paper_only", PAPER_ONLY) is not True:
            unresolved_reason = "invalid_paper_provenance"
        elif not isinstance(fill_id, str) or not fill_id.strip() or fill_id != fill_id.strip():
            unresolved_reason = "invalid_fill_id"
        elif id_counts[fill_id] > 1:
            # No row in an ambiguous identity group counts as a reconciled fill.
            unresolved_reason = "duplicate_fill_id"
        else:
            unresolved_reason = None
        reference_price, reference_time = None, None
        if unresolved_reason is None and fill_id in reference_prices:
            override = reference_prices[fill_id]
            if (
                not isinstance(override, (tuple, list)) or len(override) != 2
                or any(isinstance(value, bool) or not _finite(value) for value in override)
                or float(override[1]) < 0
            ):
                # Don't substitute stale ledger fields for an explicit but
                # unusable override, and don't lose the rest of the report.
                unresolved_reason = "invalid_reference_override"
            else:
                reference_price, reference_time = override
        if unresolved_reason:
            reconciled = dict(
                fill, reconciled=False, reconciliation_reason=unresolved_reason,
                price_difference=None, price_difference_bps=None,
                reconciliation_tolerance_bps=tolerance_bps, reconciliation_stale_seconds=stale_seconds,
            )
            reconciled.setdefault("paper_only", PAPER_ONLY)
        else:
            reconciled = reconcile_fill(
                fill,
                reference_price=reference_price,
                reference_time=reference_time,
                tolerance_bps=tolerance_bps,
                stale_seconds=stale_seconds,
            )
        if reconciled["reconciled"]:
            reconciled_fills.append(reconciled)
        else:
            unreconciled_fills.append(reconciled)
        if _finite(reconciled.get("price_difference_bps")):
            differences.append(abs(float(reconciled["price_difference_bps"])))

    average_difference = sum(differences) / len(differences) if differences else 0.0
    worst_difference = max(differences) if differences else 0.0

    return {
        "status": "ok" if not unreconciled_fills else "unreconciled_fills_present",
        "total_paper_fills": len(fill_list),
        "reconciled": len(reconciled_fills),
        "unreconciled": len(unreconciled_fills),
        "unreconciled_fills": unreconciled_fills,
        "average_price_difference_bps": average_difference,
        "worst_price_difference_bps": worst_difference,
        "reconciliation_tolerance_bps": tolerance_bps,
        "reconciliation_stale_seconds": stale_seconds,
        "paper_only": PAPER_ONLY,
        "fills": reconciled_fills + unreconciled_fills,
    }
