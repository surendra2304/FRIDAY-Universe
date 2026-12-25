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

from atomic_io import append_jsonl, encode_jsonl_record, locked_path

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
    # bool is an int subclass but never a measured price/time/setting.
    if isinstance(value, bool):
        return False
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return False
    return math.isfinite(number)


def _nonnegative_setting(value: Any) -> float | None:
    if not _finite(value) or float(value) < 0:
        return None
    return float(value)


def _positive_price(value: Any) -> bool:
    return _finite(value) and float(value) > 0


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
    time_part = str(int(float(fill_time) * 1000)) if _finite(fill_time) else str(int(time.time() * 1000))
    return f"paper-fill-{symbol}-{side}-{time_part}"


def _normalize_paper_fill(fill: dict[str, Any]) -> dict[str, Any]:
    record = dict(fill)
    # The caller may omit paper-only provenance (this is the paper writer),
    # but explicitly conflicting evidence cannot be relabelled as a fill.
    if record.get("paper_only", PAPER_ONLY) is not True or record.get("status", "FILLED") != "FILLED":
        raise ValueError("not an explicitly compatible paper fill")
    supplied_id = record.get("fill_id")
    if supplied_id is not None and (not isinstance(supplied_id, str)
                                     or not supplied_id or supplied_id != supplied_id.strip()):
        raise ValueError("invalid paper fill identity")
    if supplied_id is None and (not _finite(record.get("fill_time"))
                                or float(record["fill_time"]) < 0):
        raise ValueError("stable paper fill identity unavailable")
    record["fill_id"] = _stable_fill_id(record)
    record["paper_only"] = PAPER_ONLY
    record.setdefault("status", "FILLED")
    # Normalize the exact representation the strict append writer will store,
    # including numpy scalars/datetimes, and reject non-finite/unsupported input
    # before the ledger can be touched.
    return json.loads(encode_jsonl_record(record))


def record_paper_fill_once(fill: dict[str, Any], path: str | None = None) -> dict[str, Any] | None:
    """Record one paper fill once, atomically across cooperative writers."""
    ledger_path = path or paper_fill_ledger_path()
    try:
        record = _normalize_paper_fill(fill)
    except (TypeError, ValueError, OverflowError, RecursionError):
        logger.error("PAPER FILL LEDGER INVALID RECEIPT")
        return None
    fill_id = record["fill_id"]

    try:
        # Lock the entire read/compare/append, not merely the final write.
        # append_paper_fill uses the same re-entrant cross-process lock.
        with locked_path(ledger_path):
            try:
                existing_records = read_paper_fills(ledger_path)
            except Exception as exc:
                logger.error("PAPER FILL LEDGER READ FAILED fill_id=%s path=%s error=%s",
                             fill_id, ledger_path, type(exc).__name__)
                return None
            if any(existing.get("reconciliation_reason") == "corrupt_fill_record"
                   for existing in existing_records):
                # A corrupt physical row may hide this very identity. Do not
                # append or claim an exact replay while the ledger is unreadable.
                logger.error("PAPER FILL LEDGER READ FAILED corrupt record")
                return None
            matches = [existing for existing in existing_records if existing.get("fill_id") == fill_id]
            if matches:
                if len(matches) == 1 and _same_fill_receipt(matches[0], record):
                    return matches[0]
                logger.error("PAPER FILL LEDGER REPLAY CONFLICT")
                return None
            try:
                return append_paper_fill(record, path=ledger_path)
            except Exception as exc:
                logger.error("PAPER FILL LEDGER WRITE FAILED fill_id=%s path=%s error=%s",
                             fill_id, ledger_path, type(exc).__name__)
                print(f"PAPER FILL LEDGER WRITE FAILED fill_id={fill_id} path={ledger_path} error={type(exc).__name__}",
                      flush=True)
                return None
    except Exception as exc:
        # A lock failure never permits an unlocked fallback append.
        logger.error("PAPER FILL LEDGER LOCK FAILED error=%s", type(exc).__name__)
        return None


def _same_fill_receipt(existing: dict[str, Any], incoming: dict[str, Any]) -> bool:
    # Compare the exact persisted payload representation, not Python equality
    # (which treats True and 1 alike). The writer generates created_at_utc
    # when omitted; a caller-supplied timestamp remains part of the evidence.
    prior = dict(existing)
    if "created_at_utc" not in incoming:
        prior.pop("created_at_utc", None)
    try:
        return json.dumps(prior, sort_keys=True, allow_nan=False, default=str) == json.dumps(
            incoming, sort_keys=True, allow_nan=False, default=str
        )
    except (TypeError, ValueError, OverflowError, RecursionError):
        return False


def _unique_json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _finite_json_number(raw):
    value = float(raw)
    if not math.isfinite(value):
        raise ValueError("nonfinite JSON number")
    return value


def _reject_json_constant(_raw):
    raise ValueError("nonfinite JSON constant")


def _corrupt_record(line_number):
    # A physical row is evidence of corruption, not a verified fill identity
    # or scope. Do not collide with legitimate IDs or invent FILLED provenance.
    return {
        "fill_id": None,
        "ledger_line": line_number,
        "paper_only": None,
        "status": None,
        "reconciled": False,
        "reconciliation_reason": "corrupt_fill_record",
    }


def read_paper_fills(path: str | None = None) -> list[dict[str, Any]]:
    """Read paper fill records from the JSONL ledger."""
    ledger_path = path or paper_fill_ledger_path()
    if not os.path.exists(ledger_path):
        return []
    records: list[dict[str, Any]] = []
    # Decode one physical row at a time: an invalid UTF-8 record must not
    # suppress valid rows before or after it or abort the entire report.
    with open(ledger_path, "rb") as handle:
        for line_number, raw in enumerate(handle, 1):
            if not raw.strip():
                continue
            try:
                record = json.loads(
                    raw.decode("utf-8"), object_pairs_hook=_unique_json_object,
                    parse_float=_finite_json_number, parse_constant=_reject_json_constant,
                )
            except (ValueError, UnicodeError, RecursionError):
                record = _corrupt_record(line_number)
            if not isinstance(record, dict):
                record = _corrupt_record(line_number)
            # Persisted provenance must be attested by the record, not invented
            # by a reader. Legacy unstamped rows remain visible but unverified.
            record.setdefault("paper_only", None)
            record.setdefault("status", None)
            records.append(record)
    return records


def append_paper_fill(fill: dict[str, Any], path: str | None = None) -> dict[str, Any]:
    """Append a paper-only fill through the common durable JSONL writer."""
    ledger_path = path or paper_fill_ledger_path()
    record = _normalize_paper_fill(fill)
    record.setdefault("created_at_utc", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    append_jsonl(ledger_path, record, fsync=True)
    return record


def reconcile_fill(
    fill: dict[str, Any],
    reference_price: float | None = None,
    reference_time: float | None = None,
    tolerance_bps: float | None = None,
    stale_seconds: float | None = None,
) -> dict[str, Any]:
    if tolerance_bps is None:
        tolerance_bps = get_reconciliation_tolerance_bps()
    if stale_seconds is None:
        stale_seconds = get_reconciliation_stale_seconds()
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

    valid_tolerance = _nonnegative_setting(tolerance_bps)
    valid_staleness = _nonnegative_setting(stale_seconds)
    if fill.get("paper_only", PAPER_ONLY) is not True:
        reason = "not_paper_fill"
    elif fill.get("status", "FILLED") != "FILLED":
        reason = "invalid_fill_status"
    elif valid_tolerance is None or valid_staleness is None:
        reason = "invalid_reconciliation_settings"
    elif not _finite(fill_price):
        reason = "missing_fill_price"
    elif not _positive_price(fill_price):
        reason = "invalid_fill_price"
    elif not _finite(fill_time) or float(fill_time) < 0:
        reason = "missing_fill_time"
    elif not _finite(reference_price):
        reason = "no fresh reference price"
    elif not _positive_price(reference_price):
        reason = "invalid_reference_price"
    else:
        fill_price_f = float(fill_price)
        reference_price_f = float(reference_price)
        difference = fill_price_f - reference_price_f
        bps = abs(difference) / reference_price_f * 10000.0
        if not math.isfinite(bps):
            reason = "invalid_price_difference"
        else:
            price_difference = difference
            price_difference_bps = bps
            stale = (
                not _finite(reference_time)
                or float(reference_time) < 0
                or abs(float(reference_time) - float(fill_time)) > valid_staleness
            )
            if stale:
                reason = "no fresh reference price"
            elif price_difference_bps <= valid_tolerance:
                reconciled = True
                reason = None
            else:
                reason = "price_difference_exceeds_tolerance"

    result.update(
        {
            "reference_price": reference_price if _positive_price(reference_price) else None,
            "reference_time": reference_time if _finite(reference_time) and float(reference_time) >= 0 else None,
            "price_difference": price_difference,
            "price_difference_bps": price_difference_bps,
            "reconciled": reconciled,
            "reconciliation_reason": reason,
            "reconciliation_tolerance_bps": valid_tolerance,
            "reconciliation_stale_seconds": valid_staleness,
        }
    )
    return result


def _valid_fill_id(fill):
    value = fill.get("fill_id")
    return value if isinstance(value, str) and value and value == value.strip() else None


def _failed_evidence(fill, reason, tolerance_bps, stale_seconds):
    return {
        **fill,
        "paper_only": fill.get("paper_only", PAPER_ONLY),
        "reconciled": False,
        "reconciliation_reason": reason,
        "price_difference": None,
        "price_difference_bps": None,
        "reconciliation_tolerance_bps": _nonnegative_setting(tolerance_bps),
        "reconciliation_stale_seconds": _nonnegative_setting(stale_seconds),
    }


def reconcile_paper_fills(
    fills: Iterable[dict[str, Any]] | None = None,
    path: str | None = None,
    reference_prices: dict[str, tuple[float, float]] | None = None,
    tolerance_bps: float | None = None,
    stale_seconds: float | None = None,
) -> dict[str, Any]:
    if tolerance_bps is None:
        tolerance_bps = get_reconciliation_tolerance_bps()
    if stale_seconds is None:
        stale_seconds = get_reconciliation_stale_seconds()
    """Reconcile all paper fills and return counts, details and price differences."""
    if fills is None:
        fills = read_paper_fills(path)

    fill_list = [
        fill if isinstance(fill, dict) else _corrupt_record(index)
        for index, fill in enumerate(fills, 1)
    ]
    fill_ids = Counter(_valid_fill_id(fill) for fill in fill_list)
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
            "reconciliation_tolerance_bps": _nonnegative_setting(tolerance_bps),
            "reconciliation_stale_seconds": _nonnegative_setting(stale_seconds),
            "paper_only": PAPER_ONLY,
            "fills": [],
        }

    reconciled_fills: list[dict[str, Any]] = []
    unreconciled_fills: list[dict[str, Any]] = []
    differences: list[float] = []

    for fill in fill_list:
        fill_id = _valid_fill_id(fill)
        reason = None
        if fill.get("reconciliation_reason") == "corrupt_fill_record":
            reason = "corrupt_fill_record"
        elif fill.get("paper_only", PAPER_ONLY) is not True:
            reason = "not_paper_fill"
        elif fill.get("status", "FILLED") != "FILLED":
            reason = "invalid_fill_status"
        elif fill_id is None:
            reason = "invalid_fill_id"
        elif fill_ids[fill_id] != 1:
            reason = "duplicate_fill_id"
        candidate = fill
        if reason is None and fill_id in reference_prices:
            reference = reference_prices[fill_id]
            if not isinstance(reference, (tuple, list)) or len(reference) != 2:
                reason = "invalid_reference_evidence"
            else:
                # Explicit missing reference must not silently use stored data.
                candidate = dict(fill, reference_price=reference[0], reference_time=reference[1])
        if reason is not None:
            reconciled = _failed_evidence(fill, reason, tolerance_bps, stale_seconds)
        else:
            reconciled = reconcile_fill(
                candidate,
                tolerance_bps=tolerance_bps,
                stale_seconds=stale_seconds,
            )
        if reconciled["reconciled"]:
            reconciled_fills.append(reconciled)
        else:
            unreconciled_fills.append(reconciled)
        if _finite(reconciled.get("price_difference_bps")):
            differences.append(abs(float(reconciled["price_difference_bps"])))

    worst_difference = max(differences) if differences else 0.0
    # Scale finite differences before summing, so a batch cannot overflow the
    # average even when each individual report is representable.
    average_difference = (
        worst_difference * (sum(value / worst_difference for value in differences) / len(differences))
        if worst_difference > 0 else 0.0
    )

    return {
        "status": "ok" if not unreconciled_fills else "unreconciled_fills_present",
        "total_paper_fills": len(fill_list),
        "reconciled": len(reconciled_fills),
        "unreconciled": len(unreconciled_fills),
        "unreconciled_fills": unreconciled_fills,
        "average_price_difference_bps": average_difference,
        "worst_price_difference_bps": worst_difference,
        "reconciliation_tolerance_bps": _nonnegative_setting(tolerance_bps),
        "reconciliation_stale_seconds": _nonnegative_setting(stale_seconds),
        "paper_only": PAPER_ONLY,
        "fills": reconciled_fills + unreconciled_fills,
    }
