"""Read-only owner demo portfolio evidence, no on-demand venue or engine work."""
from __future__ import annotations
import datetime
import json
import math
import os
from pathlib import Path
from urllib.parse import urlsplit

SCHEMA = "stratex.demo_snapshot.v1"
MAX_OBSERVATION_AGE = 60.0
SUPPORTED_VENUE = "binance_futures"
DEMO_HOST = "demo-fapi.binance.com"


def _number(value):
    return type(value) in (int, float) and math.isfinite(value)


def _count(value):
    return type(value) is int and value >= 0


def _time(value):
    if not isinstance(value, str):
        return None
    try:
        dt = datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
        return dt.astimezone(datetime.timezone.utc) if dt.tzinfo else None
    except (ValueError, OverflowError):
        return None


def _iso(epoch):
    return datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc).isoformat()


def _age(now, dt):
    return (now - dt).total_seconds() if dt is not None else float("inf")


def attested_demo_adapter(name, adapter):
    """Exact supported nonproduction endpoint, not substring matching."""
    try:
        url = urlsplit(str(getattr(adapter, "base_url", "") or ""))
        return (
            name == SUPPORTED_VENUE
            and getattr(adapter, "environment", None) == "demo"
            and getattr(adapter, "testnet", None) is True
            and url.scheme == "https" and url.hostname == DEMO_HOST
            and url.port in (None, 443) and url.username is None and url.password is None
            and not url.query and not url.fragment and url.path in ("", "/")
        )
    except (TypeError, ValueError):
        return False


def make_observation(venues, balances, positions, started_epoch):
    """Shape only verified results from this existing risk-read cycle."""
    if set(venues) != {SUPPORTED_VENUE}:
        return None
    adapter = venues[SUPPORTED_VENUE]
    balance = balances.get(SUPPORTED_VENUE)
    count = positions.get(SUPPORTED_VENUE)
    if (
        not attested_demo_adapter(SUPPORTED_VENUE, adapter)
        or not _number(balance) or balance < 0 or not _count(count)
        or not _number(started_epoch) or started_epoch <= 0
    ):
        return None
    return {
        "schema": SCHEMA, "demo_attested": True, "venues": [SUPPORTED_VENUE],
        "currency_basis": "USDT", "observed_at": _iso(started_epoch),
        "balance": balance, "open_positions_count": count,
        "balance_read_verified": True, "position_read_verified": True,
    }


def ledger_summary(path):
    unavailable = {"status": "UNAVAILABLE", "as_of": None, "fill_count": None}
    try:
        before = path.stat()
        if not path.is_file() or before.st_size > 50 * 1024 * 1024:
            return unavailable
        count = 0
        invalid = False
        with path.open("r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    row = json.loads(line)
                except ValueError:
                    invalid = True
                    continue
                kind = row.get("record_type") if isinstance(row, dict) else None
                if not isinstance(kind, str) or kind not in {"FILL", "RESET_BOUNDARY"}:
                    invalid = True
                elif kind == "FILL":
                    count += 1
        after = path.stat()
        if (before.st_ino, before.st_size, before.st_mtime_ns) != (after.st_ino, after.st_size, after.st_mtime_ns):
            return unavailable
        return {"status": "INVALID" if invalid else "AVAILABLE",
                "as_of": _iso(after.st_mtime), "fill_count": None if invalid else count}
    except (OSError, UnicodeError, ValueError):
        return unavailable


def _ledger_path():
    override = os.getenv("STRATEX_FILL_LEDGER_FILE")
    if override:
        return Path(override)
    return Path(os.getenv("STRATEX_STATE_DIR") or Path(__file__).resolve().parent / "state") / "fill_ledger.jsonl"


def _scorecard_summary(book, count, now):
    score = book.get("scorecard")
    if not isinstance(score, dict):
        return {"status": "UNAVAILABLE", "observed_at": None, "position_rows_count": None}
    stamp = _time(score.get("generated_at"))
    if stamp is None:
        return {"status": "UNAVAILABLE", "observed_at": None, "position_rows_count": None}
    if score.get("fresh") is not True or not 0 <= _age(now, stamp) <= 1800:
        return {"status": "STALE", "observed_at": stamp.isoformat(), "position_rows_count": None}
    rows = book.get("rows")
    if book.get("rows_withheld") is not False or not isinstance(rows, list):
        return {"status": "UNAVAILABLE", "observed_at": stamp.isoformat(), "position_rows_count": None}
    return {"status": "MATCHED" if len(rows) == count else "COUNT_MISMATCH",
            "observed_at": stamp.isoformat(), "position_rows_count": len(rows)}


def read_owner_snapshot(*, book_reader=None, ledger_path=None, now=None, live_blocked=False):
    """Reads persisted evidence only, not the legacy supervision route."""
    def refuse(reason):
        return {"status": "UNAVAILABLE", "reason": reason, "data": None}, 503
    if live_blocked is not True:
        return refuse("live_money_guard_unverified")
    if book_reader is None:
        from daemon_book import live_book
        book_reader = live_book
    now = now or datetime.datetime.now(datetime.timezone.utc)
    try:
        book = book_reader()
        hb = book.get("heartbeat")
    except Exception:
        return refuse("daemon_heartbeat_unavailable")
    if not isinstance(hb, dict) or hb.get("status") != "RUNNING" or not _count(hb.get("pid")) or hb["pid"] == 0:
        return refuse("daemon_heartbeat_unavailable")
    obs = hb.get("owner_demo_snapshot")
    if not isinstance(obs, dict) or obs.get("schema") != SCHEMA:
        return refuse("demo_runtime_attestation_missing")
    if (obs.get("demo_attested") is not True or obs.get("venues") != [SUPPORTED_VENUE]
        or hb.get("venues") != [SUPPORTED_VENUE] or hb.get("binance_connected") is not True
        or obs.get("currency_basis") != "USDT"):
        return refuse("demo_runtime_attestation_invalid")
    observed, published = _time(obs.get("observed_at")), _time(hb.get("timestamp"))
    if not (0 <= _age(now, observed) <= MAX_OBSERVATION_AGE and
            0 <= _age(now, published) <= MAX_OBSERVATION_AGE and observed <= published):
        return refuse("risk_observation_stale_or_invalid")
    balance, count = obs.get("balance"), obs.get("open_positions_count")
    if (obs.get("balance_read_verified") is not True or obs.get("position_read_verified") is not True
        or not _number(balance) or balance < 0 or not _count(count)):
        return refuse("portfolio_read_not_verified")
    ledger = ledger_summary(ledger_path or _ledger_path())
    score = _scorecard_summary(book, count, now)
    legacy_count = hb.get("open_positions")
    return {"status":"SUCCESS","data":{
        "schema":SCHEMA, "source":"daemon_heartbeat", "trading_mode":"DEMO",
        "live_trading_enabled":False,"live_money_permanently_blocked":True,
        "demo_attested":True,"currency_basis":"USDT",
        "observed_at":observed.isoformat(),"published_at":published.isoformat(),
        "balance":balance,"open_positions_count":count,
        "legacy_headline_count":legacy_count if _count(legacy_count) else None,
        "scorecard":score,"ledger":ledger,
    }},200


def register_owner_demo_snapshot(blueprint, scope_decorator, live_blocked, *, book_reader=None, ledger_path=None, clock=None):
    from flask import jsonify
    @blueprint.route("/v1/friday/supervision/demo-snapshot", methods=["GET"])
    @scope_decorator
    def owner_demo_snapshot_route():
        body, status = read_owner_snapshot(
            book_reader=book_reader, ledger_path=ledger_path,
            now=clock() if clock else None, live_blocked=live_blocked(),
        )
        response = jsonify(body)
        response.headers["Cache-Control"] = "no-store"
        return response, status
