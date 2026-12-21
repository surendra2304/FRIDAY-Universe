"""Paper-only simulated fill reconciliation for Stratex.

This module keeps a separate record for each simulated paper fill and checks
the fill price against a reference market price for the same time. It never
places an exchange order and never reads trading credentials.
"""

from __future__ import annotations

import json
import math
import os
import time
from typing import Any, Iterable

PAPER_ONLY = True
DEFAULT_TOLERANCE_BPS = 50.0
DEFAULT_STALE_SECONDS = 300.0


def _finite(value: Any) -> bool:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return False
    return math.isfinite(number)


def paper_fill_ledger_path() -> str:
    return os.getenv("PAPER_FILL_LEDGER", "paper_fills.jsonl")


def read_paper_fills(path: str | None = None) -> list[dict[str, Any]]:
    """Read paper fill records from the JSONL ledger."""
    ledger_path = path or paper_fill_ledger_path()
    if not os.path.exists(ledger_path):
        return []
    records: list[dict[str, Any]] = []
    with open(ledger_path, encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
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
            if isinstance(record, dict):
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
    return record


def reconcile_fill(
    fill: dict[str, Any],
    reference_price: float | None = None,
    reference_time: float | None = None,
    tolerance_bps: float = DEFAULT_TOLERANCE_BPS,
    stale_seconds: float = DEFAULT_STALE_SECONDS,
) -> dict[str, Any]:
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

    if not _finite(fill_price):
        reason = "missing_fill_price"
    elif not _finite(fill_time):
        reason = "missing_fill_time"
    elif not _finite(reference_price):
        reason = "no_reference_candle"
    else:
        fill_price_f = float(fill_price)
        reference_price_f = float(reference_price)
        price_difference = fill_price_f - reference_price_f
        if reference_price_f == 0:
            price_difference_bps = None
            reason = "invalid_reference_price"
        else:
            price_difference_bps = abs(price_difference) / reference_price_f * 10000.0
            stale = (
                _finite(reference_time)
                and _finite(fill_time)
                and abs(float(reference_time) - float(fill_time)) > stale_seconds
            )
            if stale:
                reason = "stale_reference_candle"
            elif price_difference_bps <= tolerance_bps:
                reconciled = True
                reason = None
            else:
                reason = "price_difference_exceeds_tolerance"

    result.update(
        {
            "reference_price": reference_price if _finite(reference_price) else None,
            "reference_time": reference_time if _finite(reference_time) else None,
            "price_difference": price_difference,
            "price_difference_bps": price_difference_bps,
            "reconciled": reconciled,
            "reconciliation_reason": reason,
            "reconciliation_tolerance_bps": tolerance_bps,
        }
    )
    return result


def reconcile_paper_fills(
    fills: Iterable[dict[str, Any]] | None = None,
    path: str | None = None,
    reference_prices: dict[str, tuple[float, float]] | None = None,
    tolerance_bps: float = DEFAULT_TOLERANCE_BPS,
    stale_seconds: float = DEFAULT_STALE_SECONDS,
) -> dict[str, Any]:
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
            "paper_only": PAPER_ONLY,
            "fills": [],
        }

    reconciled_fills: list[dict[str, Any]] = []
    unreconciled_fills: list[dict[str, Any]] = []
    differences: list[float] = []

    for fill in fill_list:
        reference_price = None
        reference_time = None
        if fill.get("fill_id") in reference_prices:
            reference_price, reference_time = reference_prices[fill["fill_id"]]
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
        "paper_only": PAPER_ONLY,
        "fills": reconciled_fills + unreconciled_fills,
    }
