"""UTP-022: reconcile escalation decisions with delivery receipts.

Local fixture only — no real customer contact. Distinct fired decisions
and confirmed delivery receipts are compared by tenant and action ID
over a half-open window. Retries never inflate deliveries, pending and
failed attempts stay separate, a missing receipt is never delivered, a
zero denominator reports undefined, and incomplete log coverage is
reported as incomplete instead of a rate.
"""

from __future__ import annotations

import math
from typing import Any


def _valid_time(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(float(value))
    except OverflowError:
        return False


def _key(record: Any) -> tuple[str, str] | None:
    if not isinstance(record, dict):
        return None
    tenant, action = record.get("tenant"), record.get("action_id")
    if not isinstance(tenant, str) or not tenant.strip():
        return None
    if not isinstance(action, str) or not action.strip():
        return None
    return tenant.strip(), action.strip()


def reconcile(decisions: Any, receipts: Any, *, window_start: Any,
              window_end: Any, incomplete_tenants: Any = ()) -> dict[str, Any]:
    if not (_valid_time(window_start) and _valid_time(window_end)
            and window_start < window_end):
        return {"status": "invalid_window", "rate": None}
    incomplete = {t.strip() for t in incomplete_tenants
                  if isinstance(t, str) and t.strip()} \
        if isinstance(incomplete_tenants, (list, tuple, set)) else set()

    eligible: set[tuple[str, str]] = set()
    invalid = 0
    for record in decisions if isinstance(decisions, list) else []:
        key = _key(record)
        fired = record.get("fired_at") if isinstance(record, dict) else None
        if key is None or not _valid_time(fired):
            invalid += 1
            continue
        if window_start <= fired < window_end:
            eligible.add(key)

    delivered: set[tuple[str, str]] = set()
    pending: set[tuple[str, str]] = set()
    failed: set[tuple[str, str]] = set()
    for record in receipts if isinstance(receipts, list) else []:
        key = _key(record)
        status = record.get("status").strip().lower() if isinstance(record, dict) and isinstance(record.get("status"),str) else None
        if key is None or key not in eligible:
            continue
        if status == "delivered":
            delivered.add(key)
        elif status == "pending":
            pending.add(key)
        elif status == "failed":
            failed.add(key)
    pending -= delivered
    failed -= delivered

    tenants = {t for t, _ in eligible} | incomplete
    coverage = "incomplete" if incomplete & tenants or incomplete else "complete"
    denominator = len(eligible)
    numerator = len(delivered)
    if coverage == "incomplete":
        status, rate = "incomplete_coverage", None
    elif denominator == 0:
        status, rate = "undefined_zero_denominator", None
    else:
        status, rate = "reconciled", numerator / denominator
    return {
        "status": status,
        "coverage": coverage,
        "numerator_confirmed_deliveries": numerator,
        "denominator_eligible_decisions": denominator,
        "rate": rate,
        "pending": len(pending),
        "failed": len(failed),
        "undelivered": denominator - numerator,
        "invalid_decisions": invalid,
    }
