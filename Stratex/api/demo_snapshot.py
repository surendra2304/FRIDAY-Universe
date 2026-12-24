"""Fail-closed projection of an independently attested daemon demo observation.

Legacy heartbeats contain a multi-venue aggregate, not an independently
observed USDT wallet balance. Pulse timestamps are publication evidence only.
The daemon must provide a separate demo_risk_observation with verified venue
scope and currency before this reader can produce a SUCCESS receipt.
"""
from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any

import config
import daemon_book
from demo_risk_evidence import EVIDENCE_SOURCE, VENUE


class DemoSnapshotUnavailable(ValueError):
    """The stored evidence does not establish an attested demo snapshot."""


def _time(value: Any) -> datetime:
    if not isinstance(value, str) or not value:
        raise ValueError("missing observation timestamp")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp lacks offset")
    return parsed.astimezone(timezone.utc)


def _count(value: Any) -> bool:
    return type(value) is int and value >= 0


def _balance(value: Any) -> bool:
    if type(value) not in {int, float}:
        return False
    try:
        return math.isfinite(value) and value >= 0
    except OverflowError:
        return False


def _scorecard(now: datetime, count: int, venues: set[str]) -> dict[str, Any]:
    try:
        result = daemon_book.read_forward_scorecard()
        if result is None:
            return {"status": "UNAVAILABLE"}
        observed = _time(result["generated_at"])
        if not 0 <= (now - observed).total_seconds() <= 1800:
            return {"status": "STALE"}
        if result["fresh"] is not True:
            return {"status": "UNAVAILABLE"}
        entrants = result["card"].get("entrants")
        if not isinstance(entrants, list):
            return {"status": "UNAVAILABLE"}
        identities = set()
        for entrant in entrants:
            if not isinstance(entrant, dict) or not isinstance(entrant.get("open_positions"), list):
                return {"status": "UNAVAILABLE"}
            for row in entrant["open_positions"]:
                if not isinstance(row, dict):
                    return {"status": "UNAVAILABLE"}
                venue, symbol = row.get("venue"), row.get("symbol")
                if not isinstance(venue, str) or not venue.strip() or not isinstance(symbol, str) or not symbol.strip():
                    return {"status": "UNAVAILABLE"}
                if venue not in venues:
                    return {"status": "UNAVAILABLE"}
                key = (venue, symbol)
                if key in identities:
                    return {"status": "UNAVAILABLE"}
                identities.add(key)
        rows = len(identities)
        return {"status": "MATCHED" if rows == count else "COUNT_MISMATCH",
                "position_rows_count": rows, "observed_at": observed.isoformat()}
    except (KeyError, TypeError, ValueError, OverflowError, OSError):
        return {"status": "UNAVAILABLE"}


def _ledger(now: datetime) -> dict[str, Any]:
    """Strict historical store count, no ledger write or fresh venue request."""
    try:
        from atomic_io import read_jsonl
        from measurement.fill_ledger import fill_ledger_path

        path = fill_ledger_path()
        if not path.is_file() or path.stat().st_size > 16 * 1024 * 1024:
            return {"status": "UNAVAILABLE"}
        result = read_jsonl(path, expected_type=dict)
        if not result.clean or not result.records:
            return {"status": "UNAVAILABLE"}
        times = []
        for row in result.records:
            if row.get("record_type") != "FILL":
                return {"status": "UNAVAILABLE"}
            at = _time(row.get("recorded_at"))
            if at > now:
                return {"status": "UNAVAILABLE"}
            times.append(at)
        return {"status": "AVAILABLE", "fill_count": len(times), "as_of": max(times).isoformat()}
    except (KeyError, TypeError, ValueError, OverflowError, OSError):
        return {"status": "UNAVAILABLE"}


def _require_demo_mode() -> None:
    if (getattr(config, "LIVE_TRADING_ENABLED", None) is not False
            or getattr(config, "TRADING_MODE", None) not in {"TESTNET", "FUTURES", "PAPER"}):
        raise DemoSnapshotUnavailable("DEMO_MODE_UNVERIFIED")


def validated_demo_wallet_observation(heartbeat: Any, now: datetime) -> tuple[dict[str, Any], datetime, datetime, set[str], int | float, int]:
    """Pure validation of only the current producer's narrow wallet/count scope.

    Shared by authenticated demo snapshot and generic supervision, without
    reading another heartbeat, querying a venue, or examining any ledger.
    """
    _require_demo_mode()
    if not isinstance(heartbeat, dict) or heartbeat.get("status") != "RUNNING":
        raise DemoSnapshotUnavailable("DAEMON_HEARTBEAT_UNAVAILABLE")
    risk = heartbeat.get("demo_risk_observation")
    if not isinstance(risk, dict):
        raise DemoSnapshotUnavailable("DEMO_RISK_OBSERVATION_UNAVAILABLE")
    if (risk.get("demo_attested") is not True or risk.get("live_trading_enabled") is not False
            or risk.get("live_money_permanently_blocked") is not True or risk.get("trading_mode") != "DEMO"):
        raise DemoSnapshotUnavailable("DEMO_MODE_UNVERIFIED")
    if risk.get("currency_basis") != "USDT":
        raise DemoSnapshotUnavailable("CURRENCY_BASIS_UNVERIFIED")
    # Only the current reviewed signed-account producer can supply this
    # provenance. Do not infer it from a venue name or the legacy totals.
    if risk.get("evidence_source") != EVIDENCE_SOURCE:
        raise DemoSnapshotUnavailable("ACCOUNT_EVIDENCE_SOURCE_UNVERIFIED")
    # The writer must attest the exact nonempty venue scope represented by
    # this observation; names alone (or config labels) do not attest demo.
    venues, attested = risk.get("venues"), risk.get("demo_venues")
    heartbeat_venues = heartbeat.get("venues")
    if (not isinstance(venues, list) or not venues or not isinstance(attested, list)
            or not isinstance(heartbeat_venues, list)
            or any(not isinstance(v, str) or not v for v in venues + attested + heartbeat_venues)
            or len(set(venues)) != len(venues) or len(set(attested)) != len(attested)
            or len(set(heartbeat_venues)) != len(heartbeat_venues)
            or set(venues) != {VENUE} or set(venues) != set(attested) or set(venues) != set(heartbeat_venues)):
        raise DemoSnapshotUnavailable("DEMO_VENUE_SCOPE_UNVERIFIED")
    try:
        observed = _time(risk.get("observed_at"))
        published = _time(heartbeat.get("timestamp"))
    except (TypeError, ValueError, OverflowError):
        raise DemoSnapshotUnavailable("RISK_TIMESTAMPS_UNVERIFIED") from None
    if not (0 <= (now - observed).total_seconds() <= 60
            and 0 <= (now - published).total_seconds() <= 60 and observed <= published):
        raise DemoSnapshotUnavailable("RISK_OBSERVATION_STALE")
    balance, count = risk.get("balance"), risk.get("open_positions_count")
    if not _balance(balance) or not _count(count):
        raise DemoSnapshotUnavailable("RISK_VALUES_UNVERIFIED")
    return risk, observed, published, set(venues), balance, count


def read_demo_snapshot() -> dict[str, Any]:
    """Project only independently attested risk evidence from local state."""
    _require_demo_mode()
    result = daemon_book.read_daemon_heartbeat(max_age_seconds=60)
    if result is None:
        raise DemoSnapshotUnavailable("DAEMON_HEARTBEAT_UNAVAILABLE")
    heartbeat, age = result
    if not 0 <= age <= 60:
        raise DemoSnapshotUnavailable("DAEMON_HEARTBEAT_UNAVAILABLE")
    now = datetime.now(timezone.utc)
    risk, observed, published, venues, balance, count = validated_demo_wallet_observation(heartbeat, now)
    legacy_count = heartbeat.get("open_positions")
    legacy_count = legacy_count if _count(legacy_count) else None
    scorecard = _scorecard(now, count, set(venues))
    ledger = _ledger(now)
    # Separate measurements do not prove a position-identity match or a
    # ledger-to-wallet reconciliation, even if their counts happen to agree.
    legacy_comparison = ("UNAVAILABLE" if legacy_count is None else
                         "MATCHED" if legacy_count == count else "COUNT_MISMATCH")
    return {
        "schema": "stratex.demo_snapshot.v1", "source": "daemon_heartbeat",
        "evidence_source": risk["evidence_source"],
        "evidence_scope": "single_venue_usdt_wallet_and_open_position_count",
        "venues": sorted(venues), "demo_venues": sorted(attested),
        "account_identity_verified": False,
        "demo_attested": True, "live_trading_enabled": False,
        "live_money_permanently_blocked": True, "trading_mode": "DEMO",
        "observed_at": observed.isoformat(), "published_at": published.isoformat(),
        "balance": balance, "open_positions_count": count, "currency_basis": "USDT",
        "legacy_headline_count": legacy_count,
        "scorecard": scorecard, "ledger": ledger,
        "reconciliation": {
            "status": "UNVERIFIED",
            "scorecard_count_status": scorecard["status"],
            "scorecard_comparison_scope": "POSITION_COUNT_ONLY",
            "legacy_headline_count_status": legacy_comparison,
            "legacy_same_observation_verified": False,
            "ledger_status": ledger["status"],
            "position_identity_verified": False,
            "wallet_ledger_reconciled": False,
        },
    }
