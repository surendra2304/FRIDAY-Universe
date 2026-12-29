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


def _secret_shaped():
    return "s" + "k-" + "a" * 32


def test_snapshot_daily_limits_top_level_alias(tmp_path):
    ledger = _ledger(tmp_path)
    snap = ledger.snapshot(now=NOW)
    assert snap["daily_limits"]["provider-a"] == 10
    assert snap["limits"]["daily_limits"]["provider-a"] == 10


def test_secret_shaped_identity_refused_never_echoed_or_stored(tmp_path):
    ledger = _ledger(tmp_path)
    bad = _secret_shaped()
    for kwargs in ({"provider": bad, "model": "fixture"},
                   {"provider": "provider-a", "model": bad}):
        adm = ledger.admission(now=NOW, **kwargs)
        assert adm["allowed"] is False and adm["status_code"] == 400
        assert bad not in repr(adm)
    ledger.record(provider=bad, model="fixture", outcome="success", ts=NOW)
    ledger.record(provider="provider-a", model=bad, outcome="success", ts=NOW)
    assert bad not in repr(ledger.snapshot(now=NOW))


def test_fullwidth_blank_int_and_non_ascii_identities_fail_closed(tmp_path):
    ledger = _ledger(tmp_path)
    # Fullwidth shadow of a capped provider must not bypass the cap
    # by landing in an uncapped bucket: it is refused outright.
    for provider in ("ｐrovider-a", "", "   ", 123, None, "provider-aé"):
        adm = ledger.admission(provider=provider, model="fixture", now=NOW)
        assert adm["allowed"] is False and adm["status_code"] == 400
    for model in ("", "  ", 42, "fix\u0301ture", "fixture\ud800", "ｆixture"):
        adm = ledger.admission(provider="provider-a", model=model, now=NOW)
        assert adm["allowed"] is False and adm["status_code"] == 400


def test_hostile_subclass_typed_refusal_no_echo(tmp_path):
    class Hostile(str):
        def __new__(cls):
            return super().__new__(cls, "provider-a")
        def strip(self, *a, **k):
            raise RuntimeError("hostile-marker")
        def lower(self, *a, **k):
            raise RuntimeError("hostile-marker")

    ledger = _ledger(tmp_path)
    adm = ledger.admission(provider=Hostile(), model="fixture", now=NOW)
    assert adm["allowed"] is False and adm["status_code"] == 400
    assert "hostile-marker" not in repr(adm)
    adm = ledger.admission(provider="provider-a", model=Hostile(), now=NOW)
    assert adm["allowed"] is False and "hostile-marker" not in repr(adm)


def test_forgeable_or_padded_key_fp_refused(tmp_path):
    from app.providers.quota_ledger import key_fingerprint

    ledger = _ledger(tmp_path)
    good_fp = key_fingerprint("fixture-key")
    adm = ledger.admission(provider="provider-a", model="fixture",
                           key_fp=good_fp, now=NOW)
    assert adm["allowed"] is True
    for bad_fp in (" " + good_fp, good_fp + " ", good_fp.upper(),
                   good_fp + "ab", "zzzzzzzzzz", "", 123):
        adm = ledger.admission(provider="provider-a", model="fixture",
                               key_fp=bad_fp, now=NOW)
        assert adm["allowed"] is False and adm["status_code"] == 400
    # Padded api_key likewise fails closed, never a fresh bucket.
    adm = ledger.admission(provider="provider-a", model="fixture",
                           api_key=" fixture-key ", now=NOW)
    assert adm["allowed"] is False and adm["status_code"] == 400


def test_admission_reserves_atomically_at_cap(tmp_path):
    ledger = QuotaLedger(ledger_dir=tmp_path,
                         daily_limits={"provider-a": 2}, warn_fraction=0.8)
    ledger.record(provider="provider-a", model="fixture",
                  api_key="fixture-key", outcome="success", ts=NOW)
    first = ledger.admission(provider="provider-a", model="fixture",
                             api_key="fixture-key", now=NOW)
    second = ledger.admission(provider="provider-a", model="fixture",
                              api_key="fixture-key", now=NOW)
    assert first["allowed"] is True
    assert second["allowed"] is False and second["status_code"] == 429
    assert second["used"] == 2
    # Recording the admitted attempt consumes the reservation rather
    # than double-counting.
    ledger.record(provider="provider-a", model="fixture",
                  api_key="fixture-key", outcome="success", ts=NOW)
    _snap, row = _row(ledger, "provider-a")
    assert row["requests"] == 2 and row["reserved"] == 0
    assert row["state"] == "exhausted"


def test_daily_limits_entries_capped_with_reason(tmp_path):
    limits = {f"provider-{i}": 5 for i in range(200001)}
    ledger = QuotaLedger(ledger_dir=tmp_path, daily_limits=limits)
    snap = ledger.snapshot(now=NOW)
    assert len(snap["daily_limits"]) <= 256
    assert snap["limits"]["daily_limits_cap"] == 256
    assert snap["limits"]["daily_limits_dropped"] > 0


def test_gateway_continues_to_next_candidate_on_quota_refusal():
    from pathlib import Path

    src = (Path(__file__).resolve().parent.parent
           / "app" / "providers" / "gateway.py").read_text(encoding="utf-8")
    block = src[src.index("UTP-034: pre-call quota admission"):]
    block = block[:block.index("start_time = time.perf_counter()")]
    assert "continue" in block
    assert "\n                break" not in block


def test_x12_credential_identities_refused_never_stored(tmp_path):
    ledger = _ledger(tmp_path)
    for bad in ("auth-1", "key-1", "credential-1", "s.e.c.r.e.t-1",
                "s_e_c_r_e_t-1"):
        adm = ledger.admission(provider=bad, model="fixture", now=NOW)
        assert adm["allowed"] is False and adm["status_code"] == 400, bad
        adm = ledger.admission(provider="provider-a", model=bad, now=NOW)
        assert adm["allowed"] is False and adm["status_code"] == 400, bad
        ledger.record(provider=bad, model="fixture",
                      outcome="success", ts=NOW)
        ledger.record(provider="provider-a", model=bad,
                      outcome="success", ts=NOW)
        assert bad not in repr(ledger.snapshot(now=NOW))
    for good in ("author-1", "keyboard-1"):
        adm = ledger.admission(provider="provider-a", model=good, now=NOW)
        assert adm["allowed"] is True, good


def test_x12_fleet_reservation_consumed_by_keyed_record(tmp_path):
    ledger = QuotaLedger(ledger_dir=tmp_path,
                         daily_limits={"provider-a": 2},
                         warn_fraction=0.8)
    # Fleet-view admission (no key identity) reserves.
    adm = ledger.admission(provider="provider-a", model="fixture", now=NOW)
    assert adm["allowed"] is True and adm["reserved"] == 1
    # Keyed record consumes the fleet reservation: no double count.
    ledger.record(provider="provider-a", model="fixture",
                  api_key="fixture-key-a", outcome="success", ts=NOW)
    snap = ledger.snapshot(now=NOW)
    rows = snap["providers"]["provider-a"]["daily_buckets"]
    assert sum(row["requests"] for row in rows) == 1
    assert sum(row.get("reserved", 0) for row in rows) == 0, rows
    # One more fleet admission + keyed record reaches cap exactly.
    adm = ledger.admission(provider="provider-a", model="fixture", now=NOW)
    assert adm["allowed"] is True
    ledger.record(provider="provider-a", model="fixture",
                  api_key="fixture-key-a", outcome="success", ts=NOW)
    snap = ledger.snapshot(now=NOW)
    rows = snap["providers"]["provider-a"]["daily_buckets"]
    assert sum(row["requests"] for row in rows) == 2
    assert sum(row.get("reserved", 0) for row in rows) == 0, rows


def test_m16_fleet_reservations_count_against_cap(tmp_path):
    ledger = QuotaLedger(ledger_dir=tmp_path, daily_limits={"provider-a": 2}, warn_fraction=0.8)
    ledger.record(provider="provider-a", model="fixture", api_key="fixture-key-a", outcome="success", ts=NOW)
    # one keyed request used; fleet reservation reaches cap
    assert ledger.admission(provider="provider-a", model="fixture", now=NOW)["allowed"] is True
    adm = ledger.admission(provider="provider-a", model="fixture", now=NOW)
    assert adm["allowed"] is False and adm["used"] >= 2
