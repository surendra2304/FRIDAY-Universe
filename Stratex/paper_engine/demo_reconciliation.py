"""Read-only reconciliation for one exported Stratex demo window."""
from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Any, Mapping, Sequence


class DemoReconciliationError(ValueError):
    """The supplied fixture is unsafe or cannot be reconciled."""


_LIVE = {"live", "production", "prod", "real_money", "real-money"}
_NUMERIC = ("quantity", "fee", "realized_pnl")
_RECORD_FIELDS = ("event", "position_id", "symbol", *_NUMERIC)
_POSITION_FIELDS = ("symbol", "side", "quantity")


def _decimal(value: Any, field: str) -> Decimal:
    try:
        number = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise DemoReconciliationError(f"{field} must be numeric") from exc
    if not number.is_finite():
        raise DemoReconciliationError(f"{field} must be finite")
    return number


def _number(value: Decimal) -> float:
    return float(value.quantize(Decimal("0.00000001")))


def _assert_offline(payload: Mapping[str, Any], label: str) -> None:
    if payload.get("is_live") is True:
        raise DemoReconciliationError(f"{label} is marked live")
    for field in ("environment", "mode", "source"):
        value = str(payload.get(field, "")).strip().lower()
        tokens = set(value.replace("/", "_").split("_"))
        if value in _LIVE or tokens.intersection(_LIVE):
            raise DemoReconciliationError(f"{label} {field} is marked live")


def _index_records(payload: Mapping[str, Any], label: str):
    raw = payload.get("records", [])
    if not isinstance(raw, Sequence) or isinstance(raw, (str, bytes)):
        raise DemoReconciliationError(f"{label} records must be a list")
    result = {}
    for offset, row in enumerate(raw):
        if not isinstance(row, Mapping):
            raise DemoReconciliationError(f"{label} record {offset} must be an object")
        key = str(row.get("execution_id", "")).strip()
        if not key:
            raise DemoReconciliationError(f"{label} record {offset} has no execution_id")
        if key in result:
            raise DemoReconciliationError(f"{label} contains duplicate execution_id {key}")
        event = str(row.get("event", "")).strip().lower()
        if event not in {"fill", "close"}:
            raise DemoReconciliationError(f"{label} record {key} has invalid event")
        for field in _NUMERIC:
            _decimal(row.get(field, 0), f"{label}.{key}.{field}")
        result[key] = row
    return result


def _index_positions(payload: Mapping[str, Any], label: str):
    raw = payload.get("remaining_positions", [])
    if not isinstance(raw, Sequence) or isinstance(raw, (str, bytes)):
        raise DemoReconciliationError(f"{label} remaining_positions must be a list")
    result = {}
    for offset, row in enumerate(raw):
        if not isinstance(row, Mapping):
            raise DemoReconciliationError(f"{label} position {offset} must be an object")
        key = str(row.get("position_id", "")).strip()
        if not key:
            raise DemoReconciliationError(f"{label} position {offset} has no position_id")
        if key in result:
            raise DemoReconciliationError(f"{label} contains duplicate position_id {key}")
        _decimal(row.get("quantity", 0), f"{label}.{key}.quantity")
        result[key] = row
    return result


def _summary(records):
    rows = list(records.values())
    fees = sum((_decimal(row.get("fee", 0), "fee") for row in rows), Decimal())
    pnl = sum((_decimal(row.get("realized_pnl", 0), "realized_pnl") for row in rows), Decimal())
    return {
        "fill_count": sum(str(row.get("event", "")).lower() == "fill" for row in rows),
        "close_count": sum(str(row.get("event", "")).lower() == "close" for row in rows),
        "fees": _number(fees),
        "net_realized_pnl": _number(pnl - fees),
    }


def _different(left: Any, right: Any, field: str) -> bool:
    if field in _NUMERIC:
        return _decimal(left or 0, field) != _decimal(right or 0, field)
    return str(left or "").strip().lower() != str(right or "").strip().lower()


def _compare(ledger, venue):
    matched, mismatches = [], []
    for key in sorted(set(ledger) | set(venue)):
        if key not in venue:
            mismatches.append({"kind": "missing_on_venue", "execution_id": key})
        elif key not in ledger:
            mismatches.append({"kind": "missing_in_ledger", "execution_id": key})
        else:
            fields = [f for f in _RECORD_FIELDS if _different(ledger[key].get(f), venue[key].get(f), f)]
            if fields:
                mismatches.append({"kind": "record_difference", "execution_id": key, "fields": fields})
            else:
                matched.append(key)
    return matched, mismatches


def _compare_positions(ledger, venue):
    mismatches = []
    for key in sorted(set(ledger) | set(venue)):
        if key not in venue:
            mismatches.append({"kind": "position_missing_on_venue", "position_id": key})
        elif key not in ledger:
            mismatches.append({"kind": "position_missing_in_ledger", "position_id": key})
        else:
            fields = [f for f in _POSITION_FIELDS if _different(ledger[key].get(f), venue[key].get(f), f)]
            if fields:
                mismatches.append({"kind": "position_difference", "position_id": key, "fields": fields})
    return mismatches


def _decision(forecast):
    if not forecast:
        return {"status": "abstained", "reason": "forecast_input_missing", "new_orders": 0}
    provenance = forecast.get("observation_provenance") or {}
    measured = isinstance(provenance, Mapping) and str(provenance.get("status", "")).lower() == "measured"
    if str(forecast.get("status", "")).lower() == "abstained" or forecast.get("prediction") is None or not measured:
        return {
            "status": "abstained",
            "reason": str(forecast.get("reason") or "measured_forecast_unavailable"),
            "new_orders": 0,
        }
    return {"status": "ready_for_demo_review", "reason": None, "new_orders": 0}


def reconcile_demo_window(
    demo_ledger: Mapping[str, Any],
    venue_export: Mapping[str, Any] | None,
    *,
    forecast: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Compare offline evidence only; this function has no order or venue adapter."""
    _assert_offline(demo_ledger, "demo ledger")
    window_id = str(demo_ledger.get("window_id", "")).strip()
    if not window_id:
        raise DemoReconciliationError("demo ledger has no window_id")
    decision = _decision(forecast)
    if venue_export is None:
        return {
            "window_id": window_id,
            "status": "incomplete",
            "coverage": "missing_export",
            "ledger": _summary(_index_records(demo_ledger, "demo ledger")),
            "venue": None,
            "matched": None,
            "remaining_positions": None,
            "mismatches": [{"kind": "venue_export_missing"}],
            "decision": decision,
        }
    _assert_offline(venue_export, "venue export")
    if str(venue_export.get("window_id", "")).strip() != window_id:
        raise DemoReconciliationError("ledger and venue window IDs differ")
    export_status = str(venue_export.get("export_status", "complete")).strip().lower()
    if export_status not in {"complete", "verified_empty"}:
        raise DemoReconciliationError(f"invalid venue export_status {export_status!r}")
    ledger_records = _index_records(demo_ledger, "demo ledger")
    venue_records = _index_records(venue_export, "venue export")
    ledger_positions = _index_positions(demo_ledger, "demo ledger")
    venue_positions = _index_positions(venue_export, "venue export")
    if export_status == "verified_empty" and (venue_records or venue_positions):
        raise DemoReconciliationError("verified_empty export contains evidence")
    matched_ids, mismatches = _compare(ledger_records, venue_records)
    mismatches.extend(_compare_positions(ledger_positions, venue_positions))
    return {
        "window_id": window_id,
        "status": "reconciled" if not mismatches else "discrepancy",
        "coverage": export_status,
        "ledger": _summary(ledger_records),
        "venue": _summary(venue_records),
        "matched": _summary({key: venue_records[key] for key in matched_ids}),
        "remaining_positions": {
            "ledger": sorted(ledger_positions),
            "venue": sorted(venue_positions),
        },
        "mismatches": mismatches,
        "decision": decision,
    }
