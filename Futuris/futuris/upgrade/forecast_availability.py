"""UTP-005: separate a measured forecast from an unavailable one.

Offline fixture only. A forecast number exists only when a measured
series with observation provenance backs it; missing real data yields
an explicit abstention with no numeric value, never a number derived
from a synthetic fixture. API and dashboard views are built from the
same record so target, horizon, units and provenance always agree.
Downstream risk logic receives a typed signal: an abstention is not
a numerical signal and must not be consumed as one.
"""

from __future__ import annotations

import math
from typing import Any


def _clean(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def _finite_number(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(float(value))
    except OverflowError:
        return False


def forecast(*, target: Any, horizon: Any, units: Any,
             measured_series: Any = None,
             synthetic_series: Any = None) -> dict:
    """Build one forecast record from measured data, or abstain.

    ``measured_series`` must be a non-empty list of finite numbers
    plus provenance supplied as a dict with ``values``, ``source``
    and ``observed_at``. ``synthetic_series`` is accepted only so it
    can be explicitly ignored: it never produces a number.
    """
    target, horizon, units = _clean(target), _clean(horizon), _clean(units)
    base = {"target": target or None, "horizon": horizon or None,
            "units": units or None}
    if not (target and horizon and units):
        return {**base, "status": "invalid_request", "value": None,
                "provenance": None, "signal": "none"}
    values = source = observed_at = None
    if isinstance(measured_series, dict):
        values = measured_series.get("values")
        source = _clean(measured_series.get("source"))
        observed_at = _clean(measured_series.get("observed_at"))
    if not (isinstance(values, list) and values
            and all(_finite_number(v) for v in values)
            and source and observed_at):
        return {**base, "status": "abstained_missing_measured_data",
                "value": None, "provenance": None, "signal": "abstain"}
    value = sum(float(v) / len(values) for v in values)
    if not __import__('math').isfinite(value):
        return {**base, 'status': 'abstained_missing_measured_data', 'value': None, 'provenance': None, 'signal': 'abstain'}
    return {**base, "status": "measured", "value": value,
            "provenance": {"source": source, "observed_at": observed_at,
                           "observations": len(values)},
            "signal": "numeric"}


def api_view(record: dict) -> dict:
    return dict(record)


def dashboard_view(record: dict) -> dict:
    """Same record, display-shaped; fields can never disagree."""
    return {"target": record.get("target"),
            "horizon": record.get("horizon"),
            "units": record.get("units"),
            "status": record.get("status"),
            "value": record.get("value"),
            "provenance": record.get("provenance")}


def risk_signal(record: Any) -> dict:
    """Typed downstream signal; abstention is never numeric."""
    if isinstance(record, dict) and record.get("status") == "measured" \
            and _finite_number(record.get("value")):
        return {"kind": "numeric", "value": float(record["value"])}
    return {"kind": "abstain", "value": None}
