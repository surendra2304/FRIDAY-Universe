"""Actual Flask route over synthetic local daemon heartbeat, never a real venue."""
from datetime import datetime, timezone, timedelta
import json
import os
from types import SimpleNamespace

import pytest
from flask import Flask

from api import friday_supervision, stored_aggregate
import security_hardening

PATH = "/v1/friday/supervision/stored-aggregate"
KEY = {"X-API-Key": "fixture"}
SYNTHETIC_PRIVATE = "PRIVATE_FIXTURE_MUST_NOT_APPEAR"


@pytest.fixture
def mounted(tmp_path, monkeypatch):
    app = Flask(__name__)
    app.register_blueprint(friday_supervision.friday_supervision_bp)
    monkeypatch.setattr(security_hardening, "get_configured_api_keys",
        lambda: {"fixture": {"role": "FRIDAY", "scopes": [security_hardening.SCOPE_FRIDAY]},
                 "wrong-scope": {"role": "READONLY", "scopes": []}})
    monkeypatch.setattr(security_hardening._security_monitor, "is_ip_blocked", lambda _: False)
    monkeypatch.setattr(security_hardening._security_monitor, "record_auth_failure", lambda *args: None)
    for limiter in (security_hardening._ip_rate_limiter, security_hardening._read_rate_limiter):
        monkeypatch.setattr(limiter, "is_allowed", lambda *args, **kwargs: (True, 10, 0))
    def forbidden(*args, **kwargs):
        raise AssertionError("aggregate read attempted estate beyond heartbeat")
    for name in ("_get_engine_status_summary", "_ensure_market_analysis", "_safe_engine", "_real_trading_data"):
        monkeypatch.setattr(friday_supervision, name, forbidden)
    monkeypatch.setattr(stored_aggregate.daemon_book, "read_forward_scorecard", forbidden)
    monkeypatch.setattr(stored_aggregate.daemon_book, "live_book", forbidden)
    path = tmp_path / "legacy_heartbeat.json"
    alternate = tmp_path / "fallback.json"
    monkeypatch.setattr(stored_aggregate.daemon_book, "daemon_heartbeat_candidates",
                        lambda: [str(path), str(alternate)])
    state = {"pid": 42, "alive": True, "systemd_failure": False}
    calls = []
    def run(args, **kwargs):
        calls.append((args, kwargs))
        assert args == ["systemctl", "show", "Stratex-Daemon.service", "--property=MainPID", "--value"]
        assert kwargs == {"capture_output": True, "text": True, "check": True, "timeout": 1}
        if state["systemd_failure"]:
            raise OSError(SYNTHETIC_PRIVATE)
        return SimpleNamespace(stdout=str(state["pid"]))
    monkeypatch.setattr(stored_aggregate.subprocess, "run", run)
    monkeypatch.setattr(stored_aggregate.daemon_book, "pid_alive", lambda pid: state["alive"] and pid == state["pid"])
    now = datetime.now(timezone.utc)
    posted = (now - timedelta(seconds=1)).isoformat()
    hb = {"status": "RUNNING", "pid": 42, "timestamp": posted, "updated_at": posted,
          "total_balance": 12345.125, "total_equity": 9087.5,
          "positions": [SYNTHETIC_PRIVATE], "currency": "USD",
          "demo_attested": True, "reconciliation_status": "VERIFIED",
          "demo_risk_observation": {"balance": 1.0}}
    return app.test_client(), path, alternate, hb, state, calls


def write(path, hb):
    path.write_text(json.dumps(hb), encoding="utf-8")


def test_actual_fresh_legacy_aggregate_is_auth_scoped_and_not_wallet(mounted):
    client, path, _, hb, _, calls = mounted
    # This file intentionally contains misleading unrelated "attestation" fields.
    hb.pop("demo_risk_observation")
    write(path, hb)
    initial = path.read_bytes()
    assert client.get(PATH).status_code == 401
    assert client.get(PATH, headers={"X-API-Key": "wrong-scope"}).status_code == 401
    assert client.post(PATH, headers=KEY).status_code == 405
    assert calls == []
    response = client.get(PATH, headers=KEY)
    assert response.status_code == 200 and response.headers["Cache-Control"] == "no-store"
    assert len(calls) == 1 and path.read_bytes() == initial
    body = response.get_json()
    data = body["data"]
    assert body["status"] == "SUCCESS"
    assert data["schema"] == "stratex.stored_aggregate.v1"
    assert data["source"] == "daemon_heartbeat"
    assert data["evidence_scope"] == "legacy_daemon_stored_aggregate"
    assert data["total_balance"] == 12345.125 and data["total_equity"] == 9087.5
    assert data["published_at"] == hb["timestamp"]
    assert 0 <= data["heartbeat_age_seconds"] <= 60
    assert 0 <= data["file_age_seconds"] <= 60
    assert datetime.fromisoformat(data["read_at"]) >= datetime.fromisoformat(data["published_at"])
    assert data["observed_at"] is None and data["observation_status"] == "UNVERIFIED"
    assert data["daemon_pid"] == 42 and data["daemon_pid_match"] is True
    assert data["currency_basis"] is None and data["account_scope"] == "UNVERIFIED"
    assert data["demo_attestation"] == "UNVERIFIED"
    assert data["reconciliation_status"] == "UNVERIFIED"
    assert data["account_identity_verified"] is False and data["wallet_ledger_reconciled"] is False
    assert SYNTHETIC_PRIVATE not in response.get_data(as_text=True) and "positions" not in data
    assert set(data) == {"schema", "source", "evidence_scope", "total_balance", "total_equity",
        "published_at", "heartbeat_age_seconds", "file_age_seconds", "read_at",
        "observed_at", "observation_status", "daemon_pid", "daemon_pid_match",
        "currency_basis", "account_scope", "demo_attestation", "account_identity_verified",
        "wallet_ledger_reconciled", "reconciliation_status"}


@pytest.mark.parametrize("case,reason", [
    ("missing", "DAEMON_HEARTBEAT_UNAVAILABLE"),
    ("status", "DAEMON_HEARTBEAT_UNAVAILABLE"),
    ("bad_json", "DAEMON_HEARTBEAT_UNAVAILABLE"),
    ("duplicate", "DAEMON_HEARTBEAT_UNAVAILABLE"),
    ("nan", "DAEMON_HEARTBEAT_UNAVAILABLE"),
    ("oversize", "DAEMON_HEARTBEAT_UNAVAILABLE"),
    ("symlink", "DAEMON_HEARTBEAT_UNAVAILABLE"),
    ("pid_missing", "DAEMON_PID_UNVERIFIED"),
    ("pid_bool", "DAEMON_PID_UNVERIFIED"),
    ("pid_mismatch", "DAEMON_PID_UNVERIFIED"),
    ("dead", "DAEMON_PID_UNVERIFIED"),
    ("systemd_error", "DAEMON_PID_UNVERIFIED"),
    ("stale_file", "DAEMON_PUBLICATION_UNVERIFIED"),
    ("stale_timestamp", "DAEMON_PUBLICATION_UNVERIFIED"),
    ("future", "DAEMON_PUBLICATION_UNVERIFIED"),
    ("naive", "DAEMON_PUBLICATION_UNVERIFIED"),
    ("conflicting", "DAEMON_PUBLICATION_UNVERIFIED"),
    ("timestamp_skew", "DAEMON_PUBLICATION_UNVERIFIED"),
    ("balance_bool", "AGGREGATE_VALUES_UNVERIFIED"),
    ("equity_string", "AGGREGATE_VALUES_UNVERIFIED"),
    ("missing_equity", "AGGREGATE_VALUES_UNVERIFIED"),
    ("overflow_int", "AGGREGATE_VALUES_UNVERIFIED"),
])
def test_rejects_unverified_publication_and_values(mounted, case, reason, caplog):
    client, path, alternate, hb, state, _ = mounted
    now = datetime.now(timezone.utc)
    if case == "status": hb["status"] = "STOPPED"
    elif case == "pid_missing": hb.pop("pid")
    elif case == "pid_bool": hb["pid"] = True
    elif case == "pid_mismatch": hb["pid"] = 43
    elif case == "dead": state["alive"] = False
    elif case == "systemd_error": state["systemd_failure"] = True
    elif case == "stale_timestamp": hb["timestamp"] = hb["updated_at"] = (now-timedelta(seconds=120)).isoformat()
    elif case == "future": hb["timestamp"] = hb["updated_at"] = (now+timedelta(seconds=30)).isoformat()
    elif case == "naive": hb["timestamp"] = hb["updated_at"] = now.replace(tzinfo=None).isoformat()
    elif case == "conflicting": hb["updated_at"] = now.isoformat()
    elif case == "timestamp_skew": hb["timestamp"] = hb["updated_at"] = (now-timedelta(seconds=20)).isoformat()
    elif case == "balance_bool": hb["total_balance"] = False
    elif case == "equity_string": hb["total_equity"] = "9087.5"
    elif case == "missing_equity": hb.pop("total_equity")
    elif case == "overflow_int": hb["total_equity"] = 10**400
    if case != "missing": write(path, hb)
    if case == "bad_json": path.write_text(SYNTHETIC_PRIVATE, encoding="utf-8")
    elif case == "duplicate": path.write_text(json.dumps(hb)[:-1] + ', "total_balance": 1}', encoding="utf-8")
    elif case == "nan": path.write_text(json.dumps({**hb,"total_equity":float("nan")}), encoding="utf-8")
    elif case == "oversize": path.write_bytes(b" " * (stored_aggregate._MAX_BYTES + 1))
    elif case == "symlink":
        path.unlink()
        write(alternate, hb)
        path.symlink_to(alternate)
    elif case == "stale_file": os.utime(path, (now.timestamp()-120, now.timestamp()-120))
    # An invalid authoritative file must not silently fall through to a fresh alternate.
    if case not in {"missing", "symlink"}: write(alternate, hb)
    response = client.get(PATH, headers=KEY)
    assert response.status_code == 503
    assert response.get_json() == {"status":"UNAVAILABLE", "reason":reason, "data":None}
    assert response.headers["Cache-Control"] == "no-store"
    assert SYNTHETIC_PRIVATE not in response.get_data(as_text=True) and SYNTHETIC_PRIVATE not in caplog.text


def test_zero_and_negative_finite_aggregates_preserve_stored_record_not_profit(mounted):
    client, path, _, hb, _, _ = mounted
    hb["total_balance"] = 0
    hb["total_equity"] = -12.5
    write(path, hb)
    response = client.get(PATH, headers=KEY)
    assert response.status_code == 200
    data = response.get_json()["data"]
    assert data["total_balance"] == 0 and data["total_equity"] == -12.5
    assert data["wallet_ledger_reconciled"] is False
