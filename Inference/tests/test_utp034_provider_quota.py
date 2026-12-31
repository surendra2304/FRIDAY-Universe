"""UTP-034: enforce provider quota without spending real quota.

Fixture: local quota store, injected clock, two stub providers; no real
keys or network. Provider A cap 10 / warning 80%, provider B independent.
"""

from __future__ import annotations

from datetime import datetime, timezone

from app.providers.quota_ledger import QuotaLedger, next_reset_ts

NOW = datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc).timestamp()


def _ledger(tmp_path):
    return QuotaLedger(
        ledger_dir=tmp_path,
        daily_limits={"provider-a": 10, "provider-b": 10},
        warn_fraction=0.8,
    )


def _attempt(ledger, calls, provider, ts=NOW):
    adm = ledger.admission(provider=provider, model="fixture", api_key="test-key", now=ts)
    if not adm["allowed"]:
        return adm
    calls[provider] += 1
    ledger.record(provider=provider, model="fixture", api_key="test-key",
                  outcome="success", ts=ts)
    return adm


def _row(ledger, provider, ts=NOW):
    snap = ledger.snapshot(now=ts)
    return snap, snap["providers"][provider]["daily_buckets"][0]


def test_cap_warning_and_pinned_eleventh_fails_closed(tmp_path):
    ledger = _ledger(tmp_path)
    calls = {"provider-a": 0, "provider-b": 0}
    for i in range(1, 11):
        adm = _attempt(ledger, calls, "provider-a")
        assert adm["allowed"] is True
        if i == 7:
            snap, row = _row(ledger, "provider-a")
            assert row["requests"] == 7 and row["state"] == "ok"
            assert snap["any_warning"] is False
        if i == 8:
            snap, row = _row(ledger, "provider-a")
            assert row["requests"] == 8 and row["state"] == "warning"
            assert snap["any_warning"] is True
    snap, row = _row(ledger, "provider-a")
    assert row["requests"] == 10 and row["state"] == "exhausted"

    adm = _attempt(ledger, calls, "provider-a")
    assert adm["allowed"] is False
    assert adm["status_code"] == 429
    assert adm["used"] == 10
    # Non-admitted request recorded no provider stub call.
    assert calls == {"provider-a": 10, "provider-b": 0}


def test_other_provider_unchanged_and_reset_restores(tmp_path):
    ledger = _ledger(tmp_path)
    calls = {"provider-a": 0, "provider-b": 0}
    for _ in range(10):
        _attempt(ledger, calls, "provider-a")
    assert _attempt(ledger, calls, "provider-a")["allowed"] is False

    adm_b = _attempt(ledger, calls, "provider-b")
    assert adm_b["allowed"] is True
    assert calls["provider-b"] == 1
    _snap, row_a = _row(ledger, "provider-a")
    assert row_a["requests"] == 10

    # No reset is claimed before the configured boundary.
    adm = ledger.admission(provider="provider-a", model="fixture",
                           api_key="test-key", now=NOW)
    assert adm["allowed"] is False and adm["seconds_to_reset"] > 0

    after = next_reset_ts(NOW) + 60
    adm = _attempt(ledger, calls, "provider-a", ts=after)
    assert adm["allowed"] is True
    _snap, row = _row(ledger, "provider-a", ts=after)
    assert row["requests"] == 1


def test_no_declared_limit_is_never_capped(tmp_path):
    ledger = _ledger(tmp_path)
    adm = ledger.admission(provider="unknown-provider", model="fixture", now=NOW)
    assert adm["allowed"] is True
    assert adm["state"] == "no_declared_limit"
    assert adm["limit_requests_per_day"] is None


def test_m16_invalid_limits_warn_and_now(tmp_path):
    ledger = QuotaLedger(ledger_dir=tmp_path, daily_limits={"x": True, "y": "5"},
                         warn_fraction=float("nan"))
    assert "x" not in ledger.snapshot()["daily_limits"]
    assert ledger.admission(provider="x", now=float("nan"))["allowed"] is False


def test_m16_padded_model_admission():
    import inspect
    from app.providers import quota_ledger
    src = inspect.getsource(quota_ledger)
    assert "model_norm" in src
    assert 'model or "unknown"' not in src


def test_m16_model_case_same_bucket(tmp_path):
    ledger = _ledger(tmp_path)
    for _ in range(10):
        ledger.record(provider="provider-a", model="Fixture", outcome="success", ts=NOW)
    adm = ledger.admission(provider="provider-a", model="fixture", now=NOW)
    assert adm["allowed"] is False


def test_m16_key_fingerprint_bad_input_none():
    from app.providers.quota_ledger import key_fingerprint

    assert key_fingerprint(["key"]) is None
    assert key_fingerprint(" key ") is None


def test_m16_record_model_case_same_bucket(tmp_path):
    ledger = _ledger(tmp_path)
    ledger.record(provider="provider-a", model="Fixture", api_key="fixture-key",
                  outcome="success", ts=NOW)
    adm = ledger.admission(provider="provider-a", model="fixture",
                           api_key="fixture-key", now=NOW)
    assert adm["model"] == "fixture"


def test_m16_fullwidth_provider_limit_ignored(tmp_path):
    ledger = QuotaLedger(ledger_dir=tmp_path, daily_limits={"ｐrovider-a": 10})
    assert "ｐrovider-a" not in ledger.snapshot()["daily_limits"]


def test_m16_exhausted_quota_never_allowed(tmp_path):
    ledger = _ledger(tmp_path)
    for _ in range(10):
        ledger.record(provider="provider-a", model="fixture", outcome="success", ts=NOW)
    assert ledger.admission(provider="provider-a", model="fixture", now=NOW)["allowed"] is False
